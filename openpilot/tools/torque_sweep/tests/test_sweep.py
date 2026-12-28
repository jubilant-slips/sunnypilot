import unittest

from openpilot.tools.torque_sweep import sweep as ts
from openpilot.tools.torque_sweep.sweep import DT, End, State, Step, Sweep


class Car:
  """Drives at whatever speed the sweep asks for. The rack follows the torque, the car corners in proportion to it"""
  def __init__(self, lat_accel_at_max=1.8, rack_limit=9999, angle_at_max=150., pushes=True, gives_way=True):
    self.lat_accel_at_max, self.rack_limit, self.angle_at_max = lat_accel_at_max, rack_limit, angle_at_max
    self.pushes, self.gives_way = pushes, gives_way
    self.torque = 0.
    self.changes = {}  # applied on top of the state while a run is active

  def state(self, sweep, out):
    target = out.torque * ts.STEER_MAX
    self.torque += min(max(target - self.torque, -3500 * DT), ts.RAMP_RATE * DT)
    rack = min(max(self.torque, -self.rack_limit), self.rack_limit)
    s = State(v_ego=(sweep.step.speed if sweep.step else 0) * ts.MPH_TO_MS, lat_active=True, rack_torque=rack,
              lat_accel=-rack / ts.STEER_MAX * self.lat_accel_at_max, angle=rack / ts.STEER_MAX * self.angle_at_max)
    s.sent_torque = self.torque
    if out.active and sweep.step.override and self.pushes:
      s.driver_torque = -120. if self.torque > 0 else 120.
      s.steering_pressed = True
      if self.gives_way:
        s.sent_torque = 0.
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
    self.assertLess(max(ts.LEVELS), 2450)  # the most the steering has taken without a fault
    self.assertLess(len(outputs) * DT / 60, 10)  # minutes, without the driving in between

  def test_order(self):
    steps = ts.build_steps()
    for speed in ts.SPEEDS:
      levels = [s.level for s in steps if s.speed == speed]
      self.assertEqual(sorted(levels), levels)
    for level in (ts.LEVELS[0], ts.LEVELS[-1]):
      first = next(s for s in steps if s.level == level)
      self.assertTrue(first.override)

  def test_only_10(self):
    steps = ts.build_steps((ts.REPEAT_SPEED,))
    self.assertEqual({10}, {s.speed for s in steps})
    self.assertEqual({ts.REPEAT_HOLD_TIME}, {round(s.duration - s.level / ts.RAMP_RATE, 3) for s in steps if not s.override})
    sweep, _ = run(Car(), Sweep(steps=steps))
    self.assertEqual({End.DONE, End.OVERRIDDEN}, {end for _, end in sweep.results})
    self.assertEqual([2047, 2047, 2350, 2350], [s.level for s in steps if s.override])
    self.assertTrue(steps[0].override)

  def test_second_sweep_stays_below_fault(self):
    for fault_torque, levels in ((2350, {2047, 2243}), (2300, {2047, 2243}), (2243, {2047}), (2047, set()), (900, set())):
      steps = ts.build_steps((10,), fault_torque)
      self.assertEqual(levels, {s.level for s in steps})
      if levels:
        self.assertEqual({min(levels), max(levels)}, {s.level for s in steps if s.override})
    _sweep, outputs = run(Car(), Sweep(steps=[]), minutes=0.1)
    self.assertFalse(any(out.active for out in outputs))
    self.assertIn('No runs left', outputs[-1].text1)

  def test_fault_torque(self):
    # the fault comes on the way up to 2350
    class Faulting(Car):
      def state(self, sweep, out):
        s = super().state(sweep, out)
        s.fault = out.active and abs(self.torque) > 2300
        return s
    sweep, _ = run(Faulting(), Sweep(steps=[Step(15, 2243, True), Step(15, 2350, True)]))
    self.assertEqual(End.FAULT, sweep.results[-1][1])
    self.assertGreater(sweep.fault_torque, 2300)
    self.assertLessEqual(sweep.fault_torque, 2350)
    self.assertEqual(0, run(Car())[0].fault_torque)

    # a fault before anything ran says nothing about torque
    sweep = Sweep()
    sweep.update(State(fault=True))
    self.assertEqual(0, sweep.fault_torque)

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

  def test_missed_override(self):
    # can be tried until it works, and nothing else runs before it does
    car = Car(pushes=False)
    sweep, _ = run(car, minutes=2)
    self.assertGreater(len(sweep.results), ts.ATTEMPTS)
    self.assertEqual({(sweep.steps[0], End.NOT_OVERRIDDEN)}, set(sweep.results))
    car.pushes = True
    sweep, outputs = run(car, sweep)
    self.assertEqual('Sweep finished', outputs[-1].text1)
    self.assertEqual(ts.build_steps(), [step for step, end in sweep.results if end != End.NOT_OVERRIDDEN])

  def test_openpilot_does_not_give_way(self):
    sweep, outputs = run(Car(gives_way=False))
    self.assertEqual([End.NO_RELEASE], [end for _, end in sweep.results])
    self.assertIn('did not give way', outputs[-1].text1)

  def test_override_needs_opposing_push(self):
    sweep = Sweep(steps=[Step(10, 2047, True, override=True)])
    car = Car(pushes=False)
    car.changes = {'driver_torque': 200., 'steering_pressed': True}  # with it, not against it
    run(car, sweep, minutes=1)
    self.assertNotIn(End.OVERRIDDEN, [e for _, e in sweep.results])

  def test_cornering_limit(self):
    sweep, _ = run(Car(lat_accel_at_max=2.6))
    hits = [step for step, end in sweep.results if end == End.LAT_ACCEL]
    self.assertEqual([Step(15, 2243, True)], hits)  # 2.85 m/s^2, once and never again at a higher speed
    self.assertLess(max(step.level for step, end in sweep.results if end == End.DONE), 2243)

  def test_angle_limit_is_per_speed(self):
    class Slow(Car):
      def state(self, sweep, out):
        self.angle_at_max = 340. if sweep.step and sweep.step.speed == 15 else 100.
        return super().state(sweep, out)
    sweep, _ = run(Slow())
    self.assertEqual([Step(15, 2243, True)], [step for step, end in sweep.results if end == End.ANGLE])
    done = {(step.speed, step.level) for step, end in sweep.results if end == End.DONE}
    self.assertNotIn((15, 2243), done)
    self.assertIn((20, 2350), done)

  def test_rack_limit(self):
    # one level past the rack's limit shows it gives no more, then it stops
    sweep, _ = run(Car(rack_limit=2047))
    self.assertEqual(2243, max(step.level for step, _ in sweep.results))

  def test_sensor_spike(self):
    sweep = Sweep(steps=[Step(15, 2047, True)])
    step = sweep.steps[0]
    s = State(v_ego=15 * ts.MPH_TO_MS, lat_active=True, rack_torque=2047)
    ends = []
    for pressed in (True, False, True, False, True, True):
      s.steering_pressed = pressed
      ends.append(sweep._run_end(step, s))
    self.assertEqual([None] * 5 + [End.PRESSED], ends)

  def test_fault_between_runs(self):
    sweep = Sweep()
    sweep.update(State(fault=True))
    self.assertIn('car fault', sweep.update(State()).text1)

  def test_rack_stops_responding(self):
    # the car doesn't report a fault, but the torque fades out during a run like it did at 2550 on 2026-12-27
    class Fading(Car):
      def state(self, sweep, out):
        full = out.active and sweep.step.level == 2243 and not sweep.step.override and abs(self.torque) > 2242
        self.rack_limit = max(min(self.rack_limit, 2243) - 1300 * DT, 0) if full else 9999
        return super().state(sweep, out)
    sweep, outputs = run(Fading())
    self.assertEqual((Step(15, 2243, True), End.NO_RESPONSE), sweep.results[-1])
    self.assertIn('stopped responding', outputs[-1].text1)

  def test_fault_ends_sweep(self):
    car = Car()
    car.changes = {'fault': True, 'lat_active': False}
    sweep, outputs = run(car)
    self.assertEqual(1, sum(o.active for o in outputs))
    self.assertIn('car fault', outputs[-1].text1)
    for _ in range(1000):
      self.assertFalse(sweep.update(State(v_ego=10 * ts.MPH_TO_MS, lat_active=True)).active)


if __name__ == "__main__":
  unittest.main()
