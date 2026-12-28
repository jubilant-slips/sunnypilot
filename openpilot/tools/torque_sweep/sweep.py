"""
The steps of a torque sweep and the rules for moving between them. Nothing in here talks to the car, so it can be
tested without one: torque_sweepd.py feeds it the car's state 20 times a second and sends the torque it returns.
"""
from dataclasses import dataclass, field
from enum import StrEnum
from statistics import median

DT = 0.05  # s
MPH_TO_MS = 0.44704

STEER_MAX = 2047  # torque units that actuators.torque = 1 stands for
RAMP_RATE = 2500  # torque units/s, set by the car controller's limits

SPEEDS = (15, 20)  # mph
REPEAT_SPEED = 10  # mph, on its own with longer holds. The first sweep's holds here ended before the wheel had settled
LEVELS = (2047, 2243, 2350)  # the steering faulted between 2480 and 2550
REPEATS = 2  # of every hold, single runs differ by about 10%

# to start a run
READY_TIME = 2.0  # s
READY_SPEED_DEV = 0.5  # m/s
READY_ANGLE = 20.  # deg
READY_ROLL = 0.05  # rad
READY_ACCEL = 0.5  # m/s^2
REST_TIME = 4.0  # s between runs, so the steering motor can cool

# during a run
HOLD_TIME = 2.0  # s at full torque
REPEAT_HOLD_TIME = 3.0  # s
OVERRIDE_TIME = 3.0  # s the driver has to turn the wheel against it
OVERRIDE_PUSH_TIME = 0.5  # s of pushing that counts
OVERRIDE_PUSH_TORQUE = 90  # driver torque that has to make openpilot give up more than OVERRIDE_RELEASE
PRESSED_TIME = 0.1  # s, the sensor jumps past the limit for up to 0.04 s with nobody holding the wheel
OVERRIDE_RELEASE = 0.5  # share of the torque openpilot has to give up
MAX_SPEED_DEV = 1.5  # m/s
MAX_LAT_ACCEL = 2.8  # m/s^2, openpilot's own limit is 3.0
MAX_ANGLE = 360.  # deg
ATTEMPTS = 3  # except for a missed override, which can be tried until it works

# the rack has stopped following if it gives less than this share of the torque for this long
MIN_RACK_SHARE = 0.5
RACK_LAG = 0.2  # s
RACK_TIME = 0.3  # s

# below this share of the extra torque arriving at the rack, more torque is pointless
MIN_RACK_GAIN = 0.3


class End(StrEnum):
  DONE = 'done'
  OVERRIDDEN = 'overridden'  # what an override step is for
  # try again
  PRESSED = 'hands on wheel'
  BRAKE = 'brake pressed'
  INACTIVE = 'steering not active'
  SPEED = 'speed changed'
  NOT_OVERRIDDEN = 'no push felt'
  # no more torque at this speed
  LAT_ACCEL = 'cornering limit'
  ANGLE = 'wheel angle limit'
  # no more runs at all
  FAULT = 'car fault'
  NO_RESPONSE = 'steering stopped responding'
  NO_RELEASE = 'openpilot did not give way'


RETRY = (End.PRESSED, End.BRAKE, End.INACTIVE, End.SPEED, End.NOT_OVERRIDDEN)
STOP = (End.FAULT, End.NO_RESPONSE, End.NO_RELEASE)


@dataclass(frozen=True)
class Step:
  speed: int  # mph
  level: int  # torque units
  left: bool
  override: bool = False

  @property
  def side(self) -> str:
    return 'LEFT' if self.left else 'RIGHT'

  @property
  def push(self) -> str:
    return 'RIGHT' if self.left else 'LEFT'

  @property
  def name(self) -> str:
    return f"{'override' if self.override else 'hold'} {self.side.lower()} {self.level} {self.speed}mph"

  @property
  def duration(self) -> float:
    return self.level / RAMP_RATE + (OVERRIDE_TIME if self.override else REPEAT_HOLD_TIME if self.speed == REPEAT_SPEED else HOLD_TIME)


def build_steps(speeds: tuple[int, ...] = SPEEDS, fault_torque: int = 0) -> list[Step]:
  """fault_torque is where an earlier sweep ended in a fault, nothing goes that high again"""
  levels = [level for level in LEVELS if not fault_torque or level < fault_torque]
  steps = []
  for speed in speeds:
    for level in levels:
      # the driver proves they can overpower the lowest and the highest before anything is measured at them
      if speed == speeds[0] and level in (levels[0], levels[-1]):
        steps += [Step(speed, level, left, override=True) for left in (True, False)]
      steps += [Step(speed, level, left) for left in (True, False)] * REPEATS
  return steps


@dataclass
class State:
  v_ego: float = 0.  # m/s
  a_ego: float = 0.  # m/s^2
  angle: float = 0.  # deg
  roll: float = 0.  # rad
  lat_accel: float = 0.  # m/s^2
  driver_torque: float = 0.  # torque sensor units, positive is left
  rack_torque: float = 0.  # torque units
  sent_torque: float = 0.  # torque units, what openpilot sent to the car after its own limits
  lat_active: bool = False
  steering_pressed: bool = False
  brake_pressed: bool = False
  fault: bool = False


@dataclass
class Output:
  active: bool = False
  torque: float = 0.  # in units of STEER_MAX, positive is left
  text1: str = ''
  text2: str = ''


@dataclass
class Sweep:
  steps: list[Step] = field(default_factory=build_steps)
  results: list[tuple[Step, End]] = field(default_factory=list)
  stopped: str = ''
  fault_torque: int = 0  # highest torque sent in the run that a fault ended, or the last one before it

  _index: int = 0
  _attempt: int = 0
  _active: bool = False
  _ready_frames: int = 0
  _run_frames: int = 0
  _rest_frames: int = 0
  _push_frames: int = 0
  _lost_frames: int = 0
  _pressed_frames: int = 0
  _peak: float = 0.
  _message: str = ''
  _rack: list[float] = field(default_factory=list)
  _rack_by_step: dict[Step, float] = field(default_factory=dict)
  # by speed, only lower levels still run
  _max_level: dict[int, int] = field(default_factory=dict)  # at this speed and above
  _max_level_here: dict[int, int] = field(default_factory=dict)  # at this speed only

  @property
  def step(self) -> Step | None:
    return self.steps[self._index] if self._index < len(self.steps) and not self.stopped else None

  def _allowed(self, step: Step) -> bool:
    # a level that wasn't safe or didn't finish at one speed isn't tried at a higher one either
    if step.level >= self._max_level_here.get(step.speed, step.level + 1):
      return False
    return all(step.level < level for speed, level in self._max_level.items() if speed <= step.speed)

  def _stop(self, end: End) -> None:
    self.stopped = str(end)
    self.fault_torque = int(self._peak)

  def _next(self) -> None:
    self._index += 1
    self._attempt = 0
    while self._index < len(self.steps) and not self._allowed(self.steps[self._index]):
      self._index += 1

  def _block(self, step: Step, level: int) -> None:
    self._max_level[step.speed] = min(level, self._max_level.get(step.speed, level))

  def _check_rack(self, step: Step) -> None:
    """Stops going up once the rack no longer gives more in either direction"""
    levels = [level for level in LEVELS if level < step.level]
    if not levels or step.left:  # right is the second of the pair
      return
    gains = []
    for left in (True, False):
      now = self._rack_by_step.get(Step(step.speed, step.level, left))
      before = self._rack_by_step.get(Step(step.speed, levels[-1], left))
      if now is None or before is None:
        return
      gains.append((now - before) / (step.level - levels[-1]))
    if max(gains) < MIN_RACK_GAIN:
      self._block(step, step.level + 1)

  def _finish(self, end: End) -> None:
    step = self.step
    assert step is not None
    self.results.append((step, end))
    self._active = False
    self._ready_frames = 0
    self._rest_frames = int(REST_TIME / DT)
    self._message = f'Ended: {end}'

    if end in STOP:
      self._stop(end)
      return
    if end == End.NOT_OVERRIDDEN:
      return
    if end in RETRY:
      self._attempt += 1
      if self._attempt < ATTEMPTS:
        return
      self._block(step, step.level)
    elif end == End.LAT_ACCEL:
      self._block(step, step.level)
    elif end == End.ANGLE:
      self._max_level_here[step.speed] = step.level  # the wheel turns further the slower the car goes
    elif end == End.DONE:
      self._message = 'Complete'
      self._rack_by_step[step] = median(self._rack)
      self._check_rack(step)
    else:
      self._message = 'Complete'
    self._next()

  def _run_end(self, step: Step, s: State) -> End | None:
    if s.fault:
      return End.FAULT
    if not s.lat_active:
      return End.INACTIVE
    if s.brake_pressed:
      return End.BRAKE
    self._pressed_frames = self._pressed_frames + 1 if s.steering_pressed else 0
    if step.override:
      # the torque stays on, so the driver works against what they would in normal driving. Only counts once it's all there
      pushing = s.driver_torque * (1 if step.left else -1) < -OVERRIDE_PUSH_TORQUE
      self._push_frames += pushing and self._run_frames * DT > step.level / RAMP_RATE
      if self._push_frames * DT >= OVERRIDE_PUSH_TIME and abs(s.sent_torque) < OVERRIDE_RELEASE * step.level:
        return End.OVERRIDDEN
    elif self._pressed_frames * DT >= PRESSED_TIME:
      return End.PRESSED
    else:
      # doesn't depend on the car reporting a fault
      lost = abs(s.rack_torque) < MIN_RACK_SHARE * step.level and self._run_frames * DT > step.level / RAMP_RATE + RACK_LAG
      self._lost_frames = self._lost_frames + 1 if lost else 0
      if self._lost_frames * DT >= RACK_TIME:
        return End.NO_RESPONSE
    if abs(s.lat_accel) > MAX_LAT_ACCEL:
      return End.LAT_ACCEL
    if abs(s.angle) > MAX_ANGLE:
      return End.ANGLE
    if abs(s.v_ego - step.speed * MPH_TO_MS) > MAX_SPEED_DEV:
      return End.SPEED
    if self._run_frames * DT >= step.duration:
      if not step.override:
        return End.DONE
      return End.NO_RELEASE if self._push_frames * DT >= OVERRIDE_PUSH_TIME else End.NOT_OVERRIDDEN
    return None

  def _not_ready(self, step: Step, s: State) -> str:
    if not s.lat_active:
      return 'Turn on steering'
    if abs(s.v_ego - step.speed * MPH_TO_MS) > READY_SPEED_DEV:
      return f'Set speed to {step.speed} mph'
    if abs(s.a_ego) > READY_ACCEL:
      return 'Hold a steady speed'
    if abs(s.angle) > READY_ANGLE:
      return 'Straighten the wheel'
    if abs(s.roll) > READY_ROLL:
      return 'Waiting: not flat here'
    if s.brake_pressed:
      return 'Release the brake'
    if s.steering_pressed:
      return 'Loosen your grip'
    return ''

  def update(self, s: State) -> Output:
    if s.fault and not self._active and not self.stopped:
      self._stop(End.FAULT)

    if not self.steps:
      return Output(text1='No runs left below the last fault', text2='You are steering')
    step = self.step
    if step is None:
      done = sum(end in (End.DONE, End.OVERRIDDEN) for _, end in self.results)
      return Output(text1='Sweep stopped: ' + self.stopped if self.stopped else 'Sweep finished', text2=f'You are steering. {done} runs done')

    title = f'{step.side} {step.level} at {step.speed} mph ({self._index + 1}/{len(self.steps)})'

    if self._active:
      self._peak = max(self._peak, abs(s.sent_torque))
      end = self._run_end(step, s)
      if end is not None:
        self._finish(end)
        return Output(text1=self._message, text2=title)
      self._run_frames += 1
      if self._run_frames * DT > step.duration - 0.5:
        self._rack.append(abs(s.rack_torque))
      return self._command(step, title)

    # let the driver turn round and the motor cool
    if self._rest_frames > 0:
      self._rest_frames -= 1
      if self._rest_frames * DT > REST_TIME - 1.5:
        return Output(text1=self._message, text2='You are steering')
      return Output(text1='You are steering', text2=f'Next: {title}')

    not_ready = self._not_ready(step, s)
    self._ready_frames = 0 if not_ready else self._ready_frames + 1
    if self._ready_frames * DT > READY_TIME:
      self._active = True
      self._run_frames = 0
      self._push_frames = 0
      self._lost_frames = 0
      self._pressed_frames = 0
      self._peak = 0.
      self._rack = []
      return self._command(step, title)

    if not_ready:
      return Output(text1=not_ready, text2=f'Next: {title}')
    count = int(READY_TIME - self._ready_frames * DT) + 1
    return Output(text1=f'Get ready to push {step.push}: {count}' if step.override else f'Starting: {count}', text2=f'Next: {title}')

  def _command(self, step: Step, title: str) -> Output:
    text1 = f'Active {step.side}'
    if step.override:
      text1 = f'Active: PUSH {step.push} HARD'
    return Output(active=True, torque=(1 if step.left else -1) * step.level / STEER_MAX, text1=text1, text2=title)
