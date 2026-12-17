#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_2368919219724114316);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_3773801917448538797);
void pose_H_mod_fun(double *state, double *out_4863302789331998022);
void pose_f_fun(double *state, double dt, double *out_5331301895352231281);
void pose_F_fun(double *state, double dt, double *out_5789665470003045239);
void pose_h_4(double *state, double *unused, double *out_8247629913336956001);
void pose_H_4(double *state, double *unused, double *out_8566487245320042444);
void pose_h_10(double *state, double *unused, double *out_1209828372085623763);
void pose_H_10(double *state, double *unused, double *out_9055750386842480244);
void pose_h_13(double *state, double *unused, double *out_7108589318497589587);
void pose_H_13(double *state, double *unused, double *out_5354213419987709643);
void pose_h_14(double *state, double *unused, double *out_4638180110674377799);
void pose_H_14(double *state, double *unused, double *out_4603246388980557915);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}