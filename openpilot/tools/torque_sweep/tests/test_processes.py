import os
import signal
import subprocess
import sys
import time
import unittest

from openpilot.cereal import log, messaging
from opendbc.car import gen_empty_fingerprint
from opendbc.car.car_helpers import interfaces
from opendbc.car.subaru.values import CAR
from opendbc.sunnypilot.car.interfaces import setup_interfaces
from openpilot.common.params import Params
from openpilot.common.prefix import OpenpilotPrefix
from openpilot.common.realtime import DT_CTRL, Ratekeeper
from openpilot.selfdrive.car.helpers import convert_to_capnp
from openpilot.tools.torque_sweep.sweep import MPH_TO_MS, SPEEDS as SWEEP_SPEEDS, STEER_MAX

SPEED = SWEEP_SPEEDS[0]
MODEL_CURVATURE = 0.02  # what openpilot would steer to if it could


class TestProcesses(unittest.TestCase):
  """The real controlsd and torque_sweepd, with a made up car that always does what the first step asks"""
  def setUp(self):
    self.prefix = OpenpilotPrefix()
    self.prefix.__enter__()
    self.addCleanup(self.prefix.__exit__, None, None, None)
    self.procs = []
    self.fault = False

  def tearDown(self):
    for proc in self.procs:
      proc.kill()
      proc.wait()

  def _start(self, module):
    self.procs.append(subprocess.Popen([sys.executable, '-m', module], env=os.environ))
    return self.procs[-1]

  def _setup(self, sweep):
    CI = interfaces[CAR.SUBARU_OUTBACK_PREGLOBAL_2018]
    CP = CI.get_params(CAR.SUBARU_OUTBACK_PREGLOBAL_2018, gen_empty_fingerprint(), [], alpha_long=False, is_release=False, docs=False)
    CP_SP = CI.get_params_sp(CP, CAR.SUBARU_OUTBACK_PREGLOBAL_2018, gen_empty_fingerprint(), [], alpha_long=False, is_release_sp=False, docs=False)
    setup_interfaces(CI, CP, CP_SP, [{"SubaruTorqueSweep": sweep}])
    Params().put("CarParams", CP.as_reader().as_builder().to_bytes(), block=True)
    Params().put("CarParamsSP", convert_to_capnp(CP_SP).to_bytes(), block=True)
    self.pm = messaging.PubMaster(['carState', 'selfdriveState', 'selfdriveStateSP', 'modelV2', 'deviceMotion', 'extrinsicsCalibration',
                                   'vehicleParameters', 'carOutput', 'longitudinalPlan', 'lateralDelay'])
    self.sm = messaging.SubMaster(['carControl', 'alertDebug', 'lateralManeuverPlan'])
    self._start('openpilot.selfdrive.controls.controlsd')

  def _send(self, name, **values):
    msg = messaging.new_message(name)
    msg.valid = True
    for k, v in values.items():
      setattr(getattr(msg, name), k, v)
    self.pm.send(name, msg)

  def _drive(self, seconds, on_frame=None):
    """Returns the time, torque and alert of every carControl"""
    rk = Ratekeeper(1 / DT_CTRL, print_delay_threshold=None)
    out = []
    for frame in range(int(seconds / DT_CTRL)):
      self._send('carState', vEgo=SPEED * MPH_TO_MS, vEgoRaw=SPEED * MPH_TO_MS, canValid=True, steerFaultPermanent=self.fault)
      output = messaging.new_message('carOutput')
      output.valid = True
      output.carOutput.actuatorsOutput.torqueOutputCan = self.sm['carControl'].actuators.torque * STEER_MAX
      self.pm.send('carOutput', output)
      self._send('vehicleParameters', stiffnessFactor=1., steerRatio=18.)
      if frame % 5 == 0:
        model = messaging.new_message('modelV2')
        model.valid = True
        model.modelV2.action.desiredCurvature = MODEL_CURVATURE
        self.pm.send('modelV2', model)
        cal = messaging.new_message('extrinsicsCalibration')
        cal.valid = True
        cal.extrinsicsCalibration.rpyCalib = [0., 0., 0.]
        cal.extrinsicsCalibration.calStatus = log.ExtrinsicsCalibration.Status.calibrated
        self.pm.send('extrinsicsCalibration', cal)
        motion = messaging.new_message('deviceMotion')
        motion.valid = True
        for field in ('orientationNED', 'velocityDevice', 'accelerationDevice', 'angularVelocityDevice'):
          setattr(motion.deviceMotion, field, {'x': 0., 'y': 0., 'z': 0., 'valid': True})
        self.pm.send('deviceMotion', motion)
      mads = messaging.new_message('selfdriveStateSP')
      mads.valid = True
      mads.selfdriveStateSP.mads.available = mads.selfdriveStateSP.mads.enabled = mads.selfdriveStateSP.mads.active = True
      self.pm.send('selfdriveStateSP', mads)
      self._send('selfdriveState', enabled=True, active=True)
      self.sm.update(0)
      if self.sm.updated['carControl']:
        out.append((time.monotonic(), self.sm['carControl'].actuators.torque, self.sm['carControl'].latActive, self.sm['alertDebug'].alertText1))
      if on_frame and on_frame():
        break
      rk.keep_time()
    return out

  def test_sweep(self):
    self._setup(1)
    out = self._drive(6)
    self.assertTrue(out[-1][2], 'steering is active')
    self.assertEqual({0.}, {torque for _, torque, _, _ in out}, 'nothing steers before the sweep does')

    sweepd = self._start('openpilot.tools.torque_sweep.torque_sweepd')
    waiting = self._drive(20, lambda: self.sm['carControl'].actuators.torque != 0)
    self.assertEqual({0.}, {torque for _, torque, _, _ in waiting[:-1]})
    self.assertTrue(any('Get ready' in text for _, _, _, text in waiting))
    active = self._drive(1)
    for _, torque, _, text in active:
      self.assertAlmostEqual(2047 / STEER_MAX, torque)
      self.assertIn('Active', text)

    # the sweep dies in the middle of a run
    sweepd.send_signal(signal.SIGKILL)
    sweepd.wait()
    died = time.monotonic()
    after = self._drive(2)
    stopped = next(t for t, torque, _, _ in after if torque == 0)
    print(f'torque request stopped {stopped - died:.2f} s after the sweep was killed')
    self.assertLess(stopped - died, 0.35)
    self.assertEqual({0.}, {torque for t, torque, _, _ in after if t > stopped})

  def test_fault_is_remembered(self):
    self._setup(1)
    sweepd = self._start('openpilot.tools.torque_sweep.torque_sweepd')
    self._drive(20, lambda: self.sm['carControl'].actuators.torque != 0)
    self._drive(0.5)
    self.fault = True
    out = self._drive(1)
    self.assertEqual(0., out[-1][1])
    self.assertIn('car fault', out[-1][3])
    self.assertEqual(2047, Params().get("SubaruTorqueSweepFaultTorque"))

    # the car restarts
    sweepd.kill()
    sweepd.wait()
    self.fault = False
    Params().put_bool("SubaruTorqueSweepOnly20", True, block=True)
    for fault_torque, expected in ((2047, 'No runs left'), (2350, '2047 at 20 mph (1/')):
      Params().put("SubaruTorqueSweepFaultTorque", fault_torque, block=True)
      sweepd = self._start('openpilot.tools.torque_sweep.torque_sweepd')
      out = self._drive(5)
      self.assertEqual({0.}, {torque for _, torque, _, _ in out[-100:]})
      alert = self.sm['alertDebug']
      self.assertIn(expected, alert.alertText1 + alert.alertText2)
      sweepd.kill()
      sweepd.wait()

  def test_toggle_off(self):
    self._setup(0)
    self._start('openpilot.tools.torque_sweep.torque_sweepd')
    out = self._drive(8)
    self.assertEqual(0, self.sm.recv_frame['lateralManeuverPlan'])
    self.assertNotEqual(0., out[-1][1], 'openpilot steers as usual')
    self.assertLessEqual(max(abs(torque) for _, torque, _, _ in out), 1.)


if __name__ == "__main__":
  unittest.main()
