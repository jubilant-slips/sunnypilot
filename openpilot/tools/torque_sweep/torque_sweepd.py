#!/usr/bin/env python3
import time

from openpilot.cereal import custom, messaging
from opendbc.car.structs import car
from opendbc.sunnypilot.car.subaru.values_ext import SubaruFlagsSP
from openpilot.common.params import Params
from openpilot.common.realtime import Ratekeeper
from openpilot.common.swaglog import cloudlog
from openpilot.tools.torque_sweep.sweep import DT, REPEAT_SPEED, SPEEDS, State, Sweep, build_steps


def main():
  params = Params()
  cloudlog.info("torque_sweepd is waiting for CarParams")
  CP = messaging.log_from_bytes(params.get("CarParams", block=True), car.CarParams)
  CP_SP = messaging.log_from_bytes(params.get("CarParamsSP", block=True), custom.CarParamsSP)

  # the car, its safety code and controlsd all have to be set up for this
  while not (CP.brand == 'subaru' and CP_SP.flags & SubaruFlagsSP.TORQUE_SWEEP):
    time.sleep(1)

  sm = messaging.SubMaster(['carState', 'carControl', 'carOutput', 'controlsState'], frequency=1 / DT)
  pm = messaging.PubMaster(['lateralManeuverPlan', 'alertDebug'])
  speeds = (REPEAT_SPEED,) if params.get_bool("SubaruTorqueSweepOnly10") else SPEEDS
  fault_torque = params.get("SubaruTorqueSweepFaultTorque", return_default=True)
  sweep = Sweep(steps=build_steps(speeds, fault_torque))
  logged = 0
  rk = Ratekeeper(1 / DT, print_delay_threshold=None)

  while True:
    sm.update(0)
    CS, CC = sm['carState'], sm['carControl']
    alive = sm.all_alive() and sm.all_valid()

    out = sweep.update(State(
      v_ego=CS.vEgo,
      a_ego=CS.aEgo,
      angle=CS.steeringAngleDeg,
      roll=CC.orientationNED[0] if len(CC.orientationNED) == 3 else 1.,  # not calibrated, never ready
      lat_accel=sm['controlsState'].curvature * CS.vEgo ** 2,
      driver_torque=CS.steeringTorque,
      rack_torque=CS.steeringTorqueEps,
      sent_torque=sm['carOutput'].actuatorsOutput.torqueOutputCan,
      lat_active=alive and CC.latActive,
      steering_pressed=CS.steeringPressed,
      brake_pressed=CS.brakePressed,
      # with openpilot longitudinal, the last one is EyeSight's
      fault=CS.steerFaultTemporary or CS.steerFaultPermanent or CS.accFaulted or CS.carFaultedNonCritical,
    ))

    plan = messaging.new_message('lateralManeuverPlan')
    plan.valid = out.active
    plan.lateralManeuverPlan.torque = out.torque
    plan.lateralManeuverPlan.desiredCurvature = sm['controlsState'].curvature
    pm.send('lateralManeuverPlan', plan)

    alert = messaging.new_message('alertDebug')
    alert.valid = True
    alert.alertDebug.alertText1 = out.text1
    alert.alertDebug.alertText2 = out.text2
    pm.send('alertDebug', alert)

    # outlives a restart of the car, and only ever goes down
    if sweep.fault_torque and (not fault_torque or sweep.fault_torque < fault_torque):
      fault_torque = sweep.fault_torque
      params.put("SubaruTorqueSweepFaultTorque", fault_torque, block=True)

    for step, end in sweep.results[logged:]:
      cloudlog.event("torque sweep step", step=step.name, end=str(end))
    logged = len(sweep.results)

    rk.keep_time()


if __name__ == "__main__":
  main()
