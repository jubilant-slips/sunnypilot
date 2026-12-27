import unittest

from openpilot.tools.torque_sweep import sweep as ts
from openpilot.tools.torque_sweep.sweep import DT, End, State, Step, Sweep


class Car:
  """Drives at whatever speed the sweep asks for. The rack follows the torque, the car corners in proportion to it"""
  def __init__(self, lat_accel_at_max=1.8, rack_limit=9999, angle_at_max=150., pushes=True):
    self.lat_accel_at_max, self.rack_limit, self.angle_at_max, self.pushes = lat_accel_at_max, rack_limit, angle_at_max, pushes
    self.torque = 0.
    self.changes = {}  # applied on top of the state while a run is active

  def state(self, sweep, out):
    target = out.torque * ts.STEER_MAX
    self.torque += min(max(target - self.torque, -3500 * DT), ts.RAMP_RATE * DT)
    rack = min(max(self.torque, -self.rack_limit), self.rack_limit)
    s = State(v_ego=(sweep.step.speed if sweep.step else 0) * ts.MPH_TO_MS, lat_active=True, rack_torque=rack,
              lat_accel=-rack / ts.STEER_MAX * self.lat_accel_at_max, angle=rack / ts.STEER_MAX * self.angle_at_max)
    if out.active and sweep.step.override and self.pushes:
      s.driver_torque = -120. if self.torque > 0 else 120.
      s.steering_pressed = True
    if out.active:
      for k, v in self.changes.items():
        setattr(s, k, v)
    return s


def run(car, sweep=None, minutes=60, each=None):
  sweep = sweep or Sweep()
  out = ts.Output()
  outputs = []
  for _ in range(int(minutes * 60 / DT)):
    out = sweep.update(car.state(sweep, out))
    outputs.append(out)
    if each:
      each(sweep, out)
    if sweep.step is None:
      outputs.append(sweep.update(car.state(sweep, out)))
      break
  return sweep, outputs


class TestSweep(unittest.TestCase):
  def test_all_steps(self):
    sweep, outputs = run(Car())
    self.assertEqual(ts.build_steps(), [step for step, _ in sweep.results])
    self.assertEqual({End.DONE, End.OVERRIDDEN}, {end for _, end in sweep.results})
    self.assertEqual('Sweep finished', outputs[-1].text1)
    self.assertLess(len(outputs) * DT / 60, 10)  # minutes, without the driving in between

  def test_order(self):
    steps = ts.build_steps()
    for speed in ts.SPEEDS:
      levels = [s.level for s in steps if s.speed == speed]
      self.assertEqual(sorted(levels), levels)
    for level in ts.OVERRIDE_LEVELS:
      first = next(s for s in steps if s.level == level)
      self.assertTrue(first.override)

  def test_torque(self):
    for out in run(Car())[1]:
      self.assertLessEqual(abs(out.torque) * ts.STEER_MAX, max(ts.LEVELS) + 1e-6)
      if not out.active:
        self.assertEqual(0., out.torque)
      else:
        self.assertEqual('LEFT' in out.text2, out.torque > 0)

  def test_not_ready(self):
    for change in ({'v_ego': 0.}, {'lat_active': False}, {'steering_pressed': True}, {'brake_pressed': True},
                   {'angle': 45.}, {'angle': -45.}, {'roll': 0.1}, {'a_ego': 1.}):
      sweep = Sweep()
      for _ in range(1000):
        s = State(v_ego=10 * ts.MPH_TO_MS, lat_active=True)
        for k, v in change.items():
          setattr(s, k, v)
        self.assertFalse(sweep.update(s).active, change)

  def test_aborts_then_gives_up(self):
    for changes, end in (({'brake_pressed': True}, End.BRAKE), ({'lat_active': False}, End.INACTIVE), ({'v_ego': 0.}, End.SPEED)):
      car = Car()
      car.changes = changes
      sweep, outputs = run(car)
      # the lowest level never finished, so nothing else runs
      self.assertEqual([end] * ts.ATTEMPTS, [e for _, e in sweep.results])
      active = [o.active for o in outputs]
      self.assertEqual(ts.ATTEMPTS, sum(active))  # stops on the next frame

  def test_hands_on_wheel_ends_hold(self):
    sweep = Sweep(steps=[Step(15, 2047, True)])
    car = Car()
    car.changes = {'steering_pressed': True}
    run(car, sweep)
    self.assertEqual([End.PRESSED] * ts.ATTEMPTS, [e for _, e in sweep.results])

  def test_no_override_no_sweep(self):
    sweep, _ = run(Car(pushes=False))
    self.assertEqual({End.NOT_OVERRIDDEN}, {end for _, end in sweep.results})
    self.assertEqual({2047}, {step.level for step, _ in sweep.results})

  def test_override_needs_opposing_push(self):
    sweep = Sweep(steps=[Step(10, 2047, True, override=True)])
    car = Car(pushes=False)
    car.changes = {'driver_torque': 200., 'steering_pressed': True}  # with it, not against it
    run(car, sweep)
    self.assertNotIn(End.OVERRIDDEN, [e for _, e in sweep.results])

  def test_cornering_limit(self):
    sweep, _ = run(Car(lat_accel_at_max=2.4))
    hits = [step for step, end in sweep.results if end == End.LAT_ACCEL]
    self.assertEqual([Step(10, 2450, True, override=True)], hits)  # 2.87 m/s^2, once and never again at a higher speed
    self.assertLess(max(step.level for step, end in sweep.results if end == End.DONE), 2450)

  def test_angle_limit_is_per_speed(self):
    class Slow(Car):
      def state(self, sweep, out):
        self.angle_at_max = 320. if sweep.step and sweep.step.speed == 10 else 100.
        return super().state(sweep, out)
    sweep, _ = run(Slow())
    self.assertEqual([Step(10, 2350, True)], [step for step, end in sweep.results if end == End.ANGLE])
    done = {(step.speed, step.level) for step, end in sweep.results if end == End.DONE}
    self.assertNotIn((10, 2350), done)
    self.assertIn((15, 2650), done)

  def test_rack_limit(self):
    # one level past the rack's limit shows it gives no more, then it stops
    sweep, _ = run(Car(rack_limit=2350))
    self.assertEqual(2450, max(step.level for step, _ in sweep.results))

  def test_fault_ends_sweep(self):
    car = Car()
    car.changes = {'fault': True, 'lat_active': False}
    sweep, outputs = run(car)
    self.assertEqual(1, sum(o.active for o in outputs))
    self.assertIn('steering fault', outputs[-1].text1)
    for _ in range(1000):
      self.assertFalse(sweep.update(State(v_ego=10 * ts.MPH_TO_MS, lat_active=True)).active)


if __name__ == "__main__":
  unittest.main()
