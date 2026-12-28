"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import toggle_item_sp
from opendbc.car.subaru.values import CAR, SubaruFlags


class SubaruSettings(BrandSettings):
  def __init__(self):
    super().__init__()
    self.has_stop_and_go = False
    self.is_preglobal = False
    self.has_torque_sweep = False

    self.stop_and_go_toggle = toggle_item_sp(tr("Stop and Go (Beta)"), "", param="SubaruStopAndGo", callback=self._on_toggle_changed)

    self.stop_and_go_manual_parking_brake_toggle = toggle_item_sp(tr("Stop and Go for Manual Parking Brake (Beta)"), "",
                                                                  param="SubaruStopAndGoManualParkingBrake", callback=self._on_toggle_changed)

    self.eyesight_cruise_off_toggle = toggle_item_sp(tr("Keep EyeSight Cruise Off (Experimental)"), "", param="SubaruEyeSightCruiseOff",
                                                     callback=self._on_toggle_changed)

    self.low_set_speed_toggle = toggle_item_sp(tr("Set Speeds Below 20 mph (Experimental)"), "", param="SubaruLowSetSpeed",
                                               callback=self._on_toggle_changed)

    self.torque_sweep_toggle = toggle_item_sp(tr("Steering Torque Sweep (Closed Lot Only)"), "", param="SubaruTorqueSweep",
                                              callback=self._on_toggle_changed)

    self.torque_sweep_only_10_toggle = toggle_item_sp(tr("Torque Sweep: 10 mph Only"), "", param="SubaruTorqueSweepOnly10",
                                                      callback=self._on_toggle_changed)

    self.items = [self.stop_and_go_toggle, self.stop_and_go_manual_parking_brake_toggle, self.eyesight_cruise_off_toggle,
                  self.low_set_speed_toggle, self.torque_sweep_toggle, self.torque_sweep_only_10_toggle]

  def _on_toggle_changed(self, _):
    self.update_settings()

  @staticmethod
  def disabled_msg(available: bool) -> str:
    if not available:
      return tr("This feature is currently not available on this platform.")
    elif not ui_state.is_offroad():
      return tr("Enable \"Always Offroad\" in Device panel, or turn vehicle off to toggle.")
    return ""

  def update_settings(self):
    bundle = ui_state.params.get("CarPlatformBundle")
    if bundle:
      platform = bundle.get("platform")
      config = CAR[platform].config
      self.has_stop_and_go = not (config.flags & (SubaruFlags.GLOBAL_GEN2 | SubaruFlags.HYBRID))
      self.is_preglobal = bool(config.flags & SubaruFlags.PREGLOBAL)
      self.has_torque_sweep = platform == CAR.SUBARU_OUTBACK_PREGLOBAL_2018
    elif ui_state.CP is not None:
      self.has_stop_and_go = not (ui_state.CP.flags & (SubaruFlags.GLOBAL_GEN2 | SubaruFlags.HYBRID))
      self.is_preglobal = bool(ui_state.CP.flags & SubaruFlags.PREGLOBAL)
      self.has_torque_sweep = ui_state.CP.carFingerprint == CAR.SUBARU_OUTBACK_PREGLOBAL_2018

    has_eyesight_cruise_off = self.is_preglobal and ui_state.has_longitudinal_control
    has_low_set_speed = has_eyesight_cruise_off and self.eyesight_cruise_off_toggle.action_item.get_state()
    torque_sweep = self.has_torque_sweep and self.torque_sweep_toggle.action_item.get_state()
    available = [self.has_stop_and_go, self.has_stop_and_go, has_eyesight_cruise_off, has_low_set_speed, self.has_torque_sweep, torque_sweep]
    descriptions = [
      tr("Experimental feature to enable auto-resume during stop-and-go for certain supported Subaru platforms."),
      tr("Experimental feature to enable stop and go for Subaru Global models with manual handbrake. " +
         "Models with electric parking brake should keep this disabled. Thanks to martinl for this implementation!"),
      tr("With sunnypilot longitudinal control, tells EyeSight that cruise is off, so that it asks for less gas " +
         "if the comma loses power while driving. EyeSight still turns cruise on by itself then, and can speed up to the car's set speed. " +
         "If the comma goes dark, brake straight away."),
      tr("Lets the set speed go down to 5 mph, only on cars set to mph. Needs \"Keep EyeSight Cruise Off\". " +
         "If the comma loses power, the car speeds up to 20 mph: brake straight away. " +
         "Use it only on an empty road with a foot over the brake."),
      tr("DANGER: turns the wheel hard, by itself, with more torque than normal. Only for a large, empty, closed lot. " +
         "Follow openpilot/tools/torque_sweep/TEST_PLAN.md. For the next drive only: sunnypilot does not steer except " +
         "during the test's runs, and this turns itself off with the car."),
      tr("Runs only at 10 mph, with longer holds. After a fault, the sweep also leaves out the torque that caused it and everything above. " +
         "This turns itself off with the car."),
    ]

    for toggle, desc, is_available in zip(self.items, descriptions, available, strict=True):
      disabled_msg = self.disabled_msg(is_available)
      if toggle is self.low_set_speed_toggle and has_eyesight_cruise_off and not has_low_set_speed:
        disabled_msg = tr("Turn on \"Keep EyeSight Cruise Off\" first.")
      elif toggle is self.torque_sweep_only_10_toggle and self.has_torque_sweep and not torque_sweep:
        disabled_msg = tr("Turn on \"Steering Torque Sweep\" first.")
      toggle.action_item.set_enabled(is_available and ui_state.is_offroad())
      toggle.set_description(f"<b>{disabled_msg}</b><br><br>{desc}" if disabled_msg else desc)
