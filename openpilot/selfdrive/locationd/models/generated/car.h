#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_err_fun(double *nom_x, double *delta_x, double *out_3843052896872222254);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_1137303391112700796);
void car_H_mod_fun(double *state, double *out_4294304719133681841);
void car_f_fun(double *state, double dt, double *out_2543196371880601413);
void car_F_fun(double *state, double dt, double *out_1294514977217074203);
void car_h_25(double *state, double *unused, double *out_3110149047553677009);
void car_H_25(double *state, double *unused, double *out_3627033313840177964);
void car_h_24(double *state, double *unused, double *out_2007165767518060834);
void car_H_24(double *state, double *unused, double *out_1454383714834678398);
void car_h_30(double *state, double *unused, double *out_8636206484104700122);
void car_H_30(double *state, double *unused, double *out_6145366272347426591);
void car_h_26(double *state, double *unused, double *out_7468462683028558385);
void car_H_26(double *state, double *unused, double *out_114470005033878260);
void car_h_27(double *state, double *unused, double *out_7155172154686127256);
void car_H_27(double *state, double *unused, double *out_3970602960547001680);
void car_h_29(double *state, double *unused, double *out_5753207696535670288);
void car_H_29(double *state, double *unused, double *out_6655597616661818775);
void car_h_28(double *state, double *unused, double *out_6289898651362578715);
void car_H_28(double *state, double *unused, double *out_1573198599592288201);
void car_h_31(double *state, double *unused, double *out_5897893999066323255);
void car_H_31(double *state, double *unused, double *out_740678107267229736);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}