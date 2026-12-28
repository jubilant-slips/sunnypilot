import unittest
from types import SimpleNamespace as NS

from openpilot.tools.torque_sweep import sweep as ts
from openpilot.tools.torque_sweep.report import push_start, read_runs, torque_for
from openpilot.tools.torque_sweep.tests.test_sweep import Car

ROLL = 0.03


def msg(which, t, **values):
  return NS(which=lambda: which, logMonoTime=int(t * 1e9), **{which: NS(**values)})


def log(car):
  """What a drive through the whole sweep would log, on a slope"""
  sweep, out, msgs, t = ts.Sweep(), ts.Output(), [], 0.
  while True:
    s = car.state(sweep, out)
    pushed = s.driver_torque != 0 and abs(car.torque) > 0
    out = sweep.update(s)
    msgs += [
      msg('carOutput', t, actuatorsOutput=NS(torqueOutputCan=s.sent_torque)),
      msg('carState', t, steeringTorqueEps=s.rack_torque, steeringTorque=s.driver_torque if pushed else 0., steeringAngleDeg=s.angle, vEgo=s.v_ego),
      msg('carControl', t, angularVelocity=[0., 0., (s.lat_accel + ROLL * 9.81) / max(s.v_ego, 1.)], orientationNED=[ROLL, 0., 0.]),
      msg('alertDebug', t, alertText1=out.text1, alertText2=out.text2),
    ]
    t += ts.DT
    if sweep.step is None and not out.active:
      return sweep, msgs + [msg('alertDebug', t, alertText1='', alertText2='')]


class TestReport(unittest.TestCase):
  def test_whole_sweep(self):
    car = Car(lat_accel_at_max=1.8)
    sweep, msgs = log(car)
    runs = read_runs(msgs)
    self.assertEqual([(s.speed, s.side, s.level, s.override) for s, _ in sweep.results], [(r.speed, r.side, r.level, r.override) for r in runs])
    self.assertEqual({'Complete'}, {r.end for r in runs})
    for r in runs:
      if not r.override:
        self.assertAlmostEqual(r.level, r.sent, delta=1)
        self.assertAlmostEqual(r.level, r.rack, delta=1)
        self.assertAlmostEqual(1.8 * r.level / ts.STEER_MAX, r.lat_accel, places=2)
    for speed in ts.SPEEDS:
      self.assertAlmostEqual(ts.STEER_MAX * 2.0 / 1.8, torque_for(runs, speed, 2.0), delta=5)

  def test_push_start(self):
    t = [i / 50 for i in range(20)]
    spikes = [i in (2, 3, 7) for i in range(20)]
    self.assertIsNone(push_start(t, spikes))
    self.assertEqual(10 / 50, push_start(t, [spike or i >= 10 for i, spike in enumerate(spikes)]))

  def test_does_not_give_way(self):
    _, msgs = log(Car(gives_way=False))
    run, = read_runs(msgs)
    self.assertEqual(float('inf'), run.release_time)
    self.assertEqual('openpilot did not give way', run.end)

  def test_aborted_runs(self):
    car = Car()
    car.changes = {'v_ego': 0.}
    _, msgs = log(car)
    # too short to measure, and never enough for an answer
    self.assertIsNone(torque_for(read_runs(msgs), 15, 2.0))


if __name__ == "__main__":
  unittest.main()
