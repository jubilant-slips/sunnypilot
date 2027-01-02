"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from itertools import pairwise

from openpilot.cereal import log, custom
from opendbc.car import structs
from openpilot.common.realtime import DT_CTRL
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.selfdrived.events import Events
from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake
from openpilot.sunnypilot.mads.mads import ModularAssistiveDrivingSystem
from openpilot.sunnypilot.selfdrive.selfdrived.events import EventsSP

State = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState
EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName
SafetyModel = structs.CarParams.SafetyModel

CAR_SAFETY_MODEL = SafetyModel.subaruPreglobal


class Startup:
  """Steps MADS at 100 Hz with selfdrived's controlsMismatch, from selfdrived's initialization."""

  def __init__(self, mocker, main_cruise_allowed=True, steering_mode=MadsSteeringModeOnBrake.REMAIN_ACTIVE):
    sd = mocker.MagicMock()
    sd.CP = structs.CarParams()
    sd.CP.brand = "subaru"
    sd.CP.safetyConfigs = [structs.CarParams.SafetyConfig(safetyModel=CAR_SAFETY_MODEL)]
    sd.CP_SP = structs.CarParamsSP()
    sd.params.get_bool = mocker.MagicMock(side_effect=lambda k: {
      "Mads": True, "MadsMainCruiseAllowed": main_cruise_allowed, "MadsUnifiedEngagementMode": True,
    }.get(k, False))
    sd.params.get = mocker.MagicMock(return_value=steering_mode)
    sd.events = Events()
    sd.events_sp = EventsSP()
    sd.enabled = False
    sd.initialized = True
    sd.CS_prev = structs.CarState()
    self.panda = mocker.MagicMock()
    self.panda.controlsAllowedLateral = True
    sd.sm = {'pandaStates': [self.panda]}

    self.sd = sd
    self.mads = ModularAssistiveDrivingSystem(sd)
    self.set_panda(SafetyModel.elm327)
    self.main = False

  def set_panda(self, safety_model, rx_invalid=False):
    self.panda.safetyModel = safety_model
    self.panda.safetyRxChecksInvalid = rx_invalid

  def run(self, seconds, buttons=(), events=()):
    """Returns the MADS states it went through."""
    states = []
    for i in range(round(seconds / DT_CTRL)):
      CS = structs.CarState()
      CS.cruiseState.available = self.main
      CS.buttonEvents = list(buttons) if i == 0 else []

      self.sd.events.clear()
      self.sd.events_sp.clear()
      for e in events:
        self.sd.events.add(e)
      if self.panda.safetyRxChecksInvalid:
        self.sd.events.add(EventName.controlsMismatch)
      self.mads.update(CS)
      self.sd.CS_prev = CS
      states.append(self.mads.state_machine.state)
    return states

  def start_panda(self, rx_invalid=False):
    self.set_panda(CAR_SAFETY_MODEL, rx_invalid)


class TestMadsStartup(OpenpilotTestCase):
  def test_enables_once_after_missing_messages_at_startup(self, mocker):
    # timing from a 2019 Outback: the main cruise turned on just before panda's first check, which had missed a message
    s = Startup(mocker)
    s.run(0.14)
    s.main = True
    states = s.run(0.03)
    s.start_panda(rx_invalid=True)
    states += s.run(1.0)
    assert set(states) == {State.disabled}

    s.start_panda()
    states = s.run(1.0)
    assert states[-1] == State.enabled
    assert sum(a != b for a, b in pairwise(states)) == 1

  def test_reverse_gear_at_startup(self, mocker):
    # same drive: it was in reverse, so MADS has to come up paused and steer once in drive
    s = Startup(mocker)
    gear = [EventName.reverseGear, EventName.wrongGear]
    s.run(0.14, events=gear)
    s.main = True
    s.run(0.03, events=gear)
    s.start_panda(rx_invalid=True)
    assert set(s.run(1.0, events=gear)) == {State.disabled}
    s.start_panda()
    assert s.run(1.0, events=gear)[-1] == State.paused
    assert s.run(0.1)[-1] == State.enabled

  def test_check_fails_after_first_valid_state(self, mocker):
    # panda's state is published before its first check
    s = Startup(mocker)
    s.start_panda()
    s.run(0.05)
    s.main = True
    states = s.run(0.15)
    s.start_panda(rx_invalid=True)
    states += s.run(1.0)
    assert set(states) == {State.disabled}

    s.start_panda()
    assert s.run(0.5)[-1] == State.enabled

  def test_no_delay_when_panda_is_ready(self, mocker):
    s = Startup(mocker)
    s.start_panda()
    s.run(3.0)
    s.main = True
    assert s.run(DT_CTRL) == [State.enabled]

  def test_main_cruise_off_cancels(self, mocker):
    s = Startup(mocker)
    s.main = True
    s.run(0.1)
    s.main = False
    s.run(0.1)
    s.start_panda()
    assert set(s.run(3.0)) == {State.disabled}

  def test_brake_cancels_in_disengage_mode(self, mocker):
    s = Startup(mocker, steering_mode=MadsSteeringModeOnBrake.DISENGAGE)
    s.main = True
    s.run(0.1)
    s.run(0.1, events=[EventName.pedalPressed])
    s.start_panda()
    assert set(s.run(3.0)) == {State.disabled}

  def test_waits_for_panda_to_allow_lateral(self, mocker):
    s = Startup(mocker)
    s.main = True
    s.run(0.1)
    s.start_panda()
    s.panda.controlsAllowedLateral = False
    assert set(s.run(3.0)) == {State.disabled}
    s.panda.controlsAllowedLateral = True
    assert s.run(DT_CTRL) == [State.enabled]

  def test_main_cruise_not_allowed(self, mocker):
    s = Startup(mocker, main_cruise_allowed=False)
    s.main = True
    s.run(0.1)
    s.start_panda()
    assert set(s.run(3.0)) == {State.disabled}

  def test_lkas_button_waits_too(self, mocker):
    s = Startup(mocker)
    s.main = True
    s.sd.CS_prev.cruiseState.available = True  # main cruise was on before startup
    button = structs.CarState.ButtonEvent(type=structs.CarState.ButtonEvent.Type.lkas, pressed=True)
    assert set(s.run(0.1, buttons=[button])) == {State.disabled}
    s.start_panda()
    assert s.run(3.0)[-1] == State.enabled

  def test_never_enables_with_messages_missing(self, mocker):
    s = Startup(mocker)
    s.main = True
    s.start_panda(rx_invalid=True)
    assert set(s.run(10.0)) == {State.disabled}

  def test_stays_disabled_with_other_no_entry(self, mocker):
    s = Startup(mocker)
    s.main = True
    s.run(0.1)
    s.start_panda()
    assert set(s.run(3.0, events=[EventName.steerUnavailable])) == {State.disabled}

  def test_mismatch_after_startup_still_disables(self, mocker):
    s = Startup(mocker)
    s.start_panda()
    s.run(3.0)
    s.main = True
    assert s.run(1.0)[-1] == State.enabled

    s.start_panda(rx_invalid=True)
    assert s.run(DT_CTRL) == [State.disabled]
    s.start_panda()
    assert set(s.run(3.0)) == {State.disabled}
