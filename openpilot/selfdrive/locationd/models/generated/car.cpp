#include "car.h"

namespace {
#define DIM 9
#define EDIM 9
#define MEDIM 9
typedef void (*Hfun)(double *, double *, double *);

double rotational_inertia;

void set_rotational_inertia(double x){ rotational_inertia = x;}

double center_to_front;

void set_center_to_front(double x){ center_to_front = x;}

double center_to_rear;

void set_center_to_rear(double x){ center_to_rear = x;}

double stiffness_front;

void set_stiffness_front(double x){ stiffness_front = x;}

double stiffness_rear;

void set_stiffness_rear(double x){ stiffness_rear = x;}
const static double MAHA_THRESH_25 = 3.8414588206941227;
const static double MAHA_THRESH_24 = 5.991464547107981;
const static double MAHA_THRESH_30 = 3.8414588206941227;
const static double MAHA_THRESH_26 = 3.8414588206941227;
const static double MAHA_THRESH_27 = 3.8414588206941227;
const static double MAHA_THRESH_29 = 3.8414588206941227;
const static double MAHA_THRESH_28 = 3.8414588206941227;
const static double MAHA_THRESH_31 = 3.8414588206941227;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_3843052896872222254) {
   out_3843052896872222254[0] = delta_x[0] + nom_x[0];
   out_3843052896872222254[1] = delta_x[1] + nom_x[1];
   out_3843052896872222254[2] = delta_x[2] + nom_x[2];
   out_3843052896872222254[3] = delta_x[3] + nom_x[3];
   out_3843052896872222254[4] = delta_x[4] + nom_x[4];
   out_3843052896872222254[5] = delta_x[5] + nom_x[5];
   out_3843052896872222254[6] = delta_x[6] + nom_x[6];
   out_3843052896872222254[7] = delta_x[7] + nom_x[7];
   out_3843052896872222254[8] = delta_x[8] + nom_x[8];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_1137303391112700796) {
   out_1137303391112700796[0] = -nom_x[0] + true_x[0];
   out_1137303391112700796[1] = -nom_x[1] + true_x[1];
   out_1137303391112700796[2] = -nom_x[2] + true_x[2];
   out_1137303391112700796[3] = -nom_x[3] + true_x[3];
   out_1137303391112700796[4] = -nom_x[4] + true_x[4];
   out_1137303391112700796[5] = -nom_x[5] + true_x[5];
   out_1137303391112700796[6] = -nom_x[6] + true_x[6];
   out_1137303391112700796[7] = -nom_x[7] + true_x[7];
   out_1137303391112700796[8] = -nom_x[8] + true_x[8];
}
void H_mod_fun(double *state, double *out_4294304719133681841) {
   out_4294304719133681841[0] = 1.0;
   out_4294304719133681841[1] = 0.0;
   out_4294304719133681841[2] = 0.0;
   out_4294304719133681841[3] = 0.0;
   out_4294304719133681841[4] = 0.0;
   out_4294304719133681841[5] = 0.0;
   out_4294304719133681841[6] = 0.0;
   out_4294304719133681841[7] = 0.0;
   out_4294304719133681841[8] = 0.0;
   out_4294304719133681841[9] = 0.0;
   out_4294304719133681841[10] = 1.0;
   out_4294304719133681841[11] = 0.0;
   out_4294304719133681841[12] = 0.0;
   out_4294304719133681841[13] = 0.0;
   out_4294304719133681841[14] = 0.0;
   out_4294304719133681841[15] = 0.0;
   out_4294304719133681841[16] = 0.0;
   out_4294304719133681841[17] = 0.0;
   out_4294304719133681841[18] = 0.0;
   out_4294304719133681841[19] = 0.0;
   out_4294304719133681841[20] = 1.0;
   out_4294304719133681841[21] = 0.0;
   out_4294304719133681841[22] = 0.0;
   out_4294304719133681841[23] = 0.0;
   out_4294304719133681841[24] = 0.0;
   out_4294304719133681841[25] = 0.0;
   out_4294304719133681841[26] = 0.0;
   out_4294304719133681841[27] = 0.0;
   out_4294304719133681841[28] = 0.0;
   out_4294304719133681841[29] = 0.0;
   out_4294304719133681841[30] = 1.0;
   out_4294304719133681841[31] = 0.0;
   out_4294304719133681841[32] = 0.0;
   out_4294304719133681841[33] = 0.0;
   out_4294304719133681841[34] = 0.0;
   out_4294304719133681841[35] = 0.0;
   out_4294304719133681841[36] = 0.0;
   out_4294304719133681841[37] = 0.0;
   out_4294304719133681841[38] = 0.0;
   out_4294304719133681841[39] = 0.0;
   out_4294304719133681841[40] = 1.0;
   out_4294304719133681841[41] = 0.0;
   out_4294304719133681841[42] = 0.0;
   out_4294304719133681841[43] = 0.0;
   out_4294304719133681841[44] = 0.0;
   out_4294304719133681841[45] = 0.0;
   out_4294304719133681841[46] = 0.0;
   out_4294304719133681841[47] = 0.0;
   out_4294304719133681841[48] = 0.0;
   out_4294304719133681841[49] = 0.0;
   out_4294304719133681841[50] = 1.0;
   out_4294304719133681841[51] = 0.0;
   out_4294304719133681841[52] = 0.0;
   out_4294304719133681841[53] = 0.0;
   out_4294304719133681841[54] = 0.0;
   out_4294304719133681841[55] = 0.0;
   out_4294304719133681841[56] = 0.0;
   out_4294304719133681841[57] = 0.0;
   out_4294304719133681841[58] = 0.0;
   out_4294304719133681841[59] = 0.0;
   out_4294304719133681841[60] = 1.0;
   out_4294304719133681841[61] = 0.0;
   out_4294304719133681841[62] = 0.0;
   out_4294304719133681841[63] = 0.0;
   out_4294304719133681841[64] = 0.0;
   out_4294304719133681841[65] = 0.0;
   out_4294304719133681841[66] = 0.0;
   out_4294304719133681841[67] = 0.0;
   out_4294304719133681841[68] = 0.0;
   out_4294304719133681841[69] = 0.0;
   out_4294304719133681841[70] = 1.0;
   out_4294304719133681841[71] = 0.0;
   out_4294304719133681841[72] = 0.0;
   out_4294304719133681841[73] = 0.0;
   out_4294304719133681841[74] = 0.0;
   out_4294304719133681841[75] = 0.0;
   out_4294304719133681841[76] = 0.0;
   out_4294304719133681841[77] = 0.0;
   out_4294304719133681841[78] = 0.0;
   out_4294304719133681841[79] = 0.0;
   out_4294304719133681841[80] = 1.0;
}
void f_fun(double *state, double dt, double *out_2543196371880601413) {
   out_2543196371880601413[0] = state[0];
   out_2543196371880601413[1] = state[1];
   out_2543196371880601413[2] = state[2];
   out_2543196371880601413[3] = state[3];
   out_2543196371880601413[4] = state[4];
   out_2543196371880601413[5] = dt*(stiffness_front*(-state[2] - state[3] + state[7])*state[0]/state[1] + (-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/state[4] + ((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4])*state[6] - 9.8100000000000005*state[8]) + state[5];
   out_2543196371880601413[6] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*state[4])) + state[6];
   out_2543196371880601413[7] = state[7];
   out_2543196371880601413[8] = state[8];
}
void F_fun(double *state, double dt, double *out_1294514977217074203) {
   out_1294514977217074203[0] = 1;
   out_1294514977217074203[1] = 0;
   out_1294514977217074203[2] = 0;
   out_1294514977217074203[3] = 0;
   out_1294514977217074203[4] = 0;
   out_1294514977217074203[5] = 0;
   out_1294514977217074203[6] = 0;
   out_1294514977217074203[7] = 0;
   out_1294514977217074203[8] = 0;
   out_1294514977217074203[9] = 0;
   out_1294514977217074203[10] = 1;
   out_1294514977217074203[11] = 0;
   out_1294514977217074203[12] = 0;
   out_1294514977217074203[13] = 0;
   out_1294514977217074203[14] = 0;
   out_1294514977217074203[15] = 0;
   out_1294514977217074203[16] = 0;
   out_1294514977217074203[17] = 0;
   out_1294514977217074203[18] = 0;
   out_1294514977217074203[19] = 0;
   out_1294514977217074203[20] = 1;
   out_1294514977217074203[21] = 0;
   out_1294514977217074203[22] = 0;
   out_1294514977217074203[23] = 0;
   out_1294514977217074203[24] = 0;
   out_1294514977217074203[25] = 0;
   out_1294514977217074203[26] = 0;
   out_1294514977217074203[27] = 0;
   out_1294514977217074203[28] = 0;
   out_1294514977217074203[29] = 0;
   out_1294514977217074203[30] = 1;
   out_1294514977217074203[31] = 0;
   out_1294514977217074203[32] = 0;
   out_1294514977217074203[33] = 0;
   out_1294514977217074203[34] = 0;
   out_1294514977217074203[35] = 0;
   out_1294514977217074203[36] = 0;
   out_1294514977217074203[37] = 0;
   out_1294514977217074203[38] = 0;
   out_1294514977217074203[39] = 0;
   out_1294514977217074203[40] = 1;
   out_1294514977217074203[41] = 0;
   out_1294514977217074203[42] = 0;
   out_1294514977217074203[43] = 0;
   out_1294514977217074203[44] = 0;
   out_1294514977217074203[45] = dt*(stiffness_front*(-state[2] - state[3] + state[7])/state[1] + (-stiffness_front - stiffness_rear)*state[5]/state[4] + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[6]/state[4]);
   out_1294514977217074203[46] = -dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/pow(state[1], 2);
   out_1294514977217074203[47] = -dt*stiffness_front*state[0]/state[1];
   out_1294514977217074203[48] = -dt*stiffness_front*state[0]/state[1];
   out_1294514977217074203[49] = dt*(-(-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/pow(state[4], 2) + (-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/pow(state[4], 2) - 1)*state[6]);
   out_1294514977217074203[50] = dt*(-stiffness_front*state[0] - stiffness_rear*state[0])/state[4] + 1;
   out_1294514977217074203[51] = dt*((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4]);
   out_1294514977217074203[52] = dt*stiffness_front*state[0]/state[1];
   out_1294514977217074203[53] = -9.8100000000000005*dt;
   out_1294514977217074203[54] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front - pow(center_to_rear, 2)*stiffness_rear)*state[6]/(rotational_inertia*state[4]));
   out_1294514977217074203[55] = -center_to_front*dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*pow(state[1], 2));
   out_1294514977217074203[56] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_1294514977217074203[57] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_1294514977217074203[58] = dt*(-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*pow(state[4], 2)) - (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*pow(state[4], 2)));
   out_1294514977217074203[59] = dt*(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/(rotational_inertia*state[4]);
   out_1294514977217074203[60] = dt*(-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])/(rotational_inertia*state[4]) + 1;
   out_1294514977217074203[61] = center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_1294514977217074203[62] = 0;
   out_1294514977217074203[63] = 0;
   out_1294514977217074203[64] = 0;
   out_1294514977217074203[65] = 0;
   out_1294514977217074203[66] = 0;
   out_1294514977217074203[67] = 0;
   out_1294514977217074203[68] = 0;
   out_1294514977217074203[69] = 0;
   out_1294514977217074203[70] = 1;
   out_1294514977217074203[71] = 0;
   out_1294514977217074203[72] = 0;
   out_1294514977217074203[73] = 0;
   out_1294514977217074203[74] = 0;
   out_1294514977217074203[75] = 0;
   out_1294514977217074203[76] = 0;
   out_1294514977217074203[77] = 0;
   out_1294514977217074203[78] = 0;
   out_1294514977217074203[79] = 0;
   out_1294514977217074203[80] = 1;
}
void h_25(double *state, double *unused, double *out_3110149047553677009) {
   out_3110149047553677009[0] = state[6];
}
void H_25(double *state, double *unused, double *out_3627033313840177964) {
   out_3627033313840177964[0] = 0;
   out_3627033313840177964[1] = 0;
   out_3627033313840177964[2] = 0;
   out_3627033313840177964[3] = 0;
   out_3627033313840177964[4] = 0;
   out_3627033313840177964[5] = 0;
   out_3627033313840177964[6] = 1;
   out_3627033313840177964[7] = 0;
   out_3627033313840177964[8] = 0;
}
void h_24(double *state, double *unused, double *out_2007165767518060834) {
   out_2007165767518060834[0] = state[4];
   out_2007165767518060834[1] = state[5];
}
void H_24(double *state, double *unused, double *out_1454383714834678398) {
   out_1454383714834678398[0] = 0;
   out_1454383714834678398[1] = 0;
   out_1454383714834678398[2] = 0;
   out_1454383714834678398[3] = 0;
   out_1454383714834678398[4] = 1;
   out_1454383714834678398[5] = 0;
   out_1454383714834678398[6] = 0;
   out_1454383714834678398[7] = 0;
   out_1454383714834678398[8] = 0;
   out_1454383714834678398[9] = 0;
   out_1454383714834678398[10] = 0;
   out_1454383714834678398[11] = 0;
   out_1454383714834678398[12] = 0;
   out_1454383714834678398[13] = 0;
   out_1454383714834678398[14] = 1;
   out_1454383714834678398[15] = 0;
   out_1454383714834678398[16] = 0;
   out_1454383714834678398[17] = 0;
}
void h_30(double *state, double *unused, double *out_8636206484104700122) {
   out_8636206484104700122[0] = state[4];
}
void H_30(double *state, double *unused, double *out_6145366272347426591) {
   out_6145366272347426591[0] = 0;
   out_6145366272347426591[1] = 0;
   out_6145366272347426591[2] = 0;
   out_6145366272347426591[3] = 0;
   out_6145366272347426591[4] = 1;
   out_6145366272347426591[5] = 0;
   out_6145366272347426591[6] = 0;
   out_6145366272347426591[7] = 0;
   out_6145366272347426591[8] = 0;
}
void h_26(double *state, double *unused, double *out_7468462683028558385) {
   out_7468462683028558385[0] = state[7];
}
void H_26(double *state, double *unused, double *out_114470005033878260) {
   out_114470005033878260[0] = 0;
   out_114470005033878260[1] = 0;
   out_114470005033878260[2] = 0;
   out_114470005033878260[3] = 0;
   out_114470005033878260[4] = 0;
   out_114470005033878260[5] = 0;
   out_114470005033878260[6] = 0;
   out_114470005033878260[7] = 1;
   out_114470005033878260[8] = 0;
}
void h_27(double *state, double *unused, double *out_7155172154686127256) {
   out_7155172154686127256[0] = state[3];
}
void H_27(double *state, double *unused, double *out_3970602960547001680) {
   out_3970602960547001680[0] = 0;
   out_3970602960547001680[1] = 0;
   out_3970602960547001680[2] = 0;
   out_3970602960547001680[3] = 1;
   out_3970602960547001680[4] = 0;
   out_3970602960547001680[5] = 0;
   out_3970602960547001680[6] = 0;
   out_3970602960547001680[7] = 0;
   out_3970602960547001680[8] = 0;
}
void h_29(double *state, double *unused, double *out_5753207696535670288) {
   out_5753207696535670288[0] = state[1];
}
void H_29(double *state, double *unused, double *out_6655597616661818775) {
   out_6655597616661818775[0] = 0;
   out_6655597616661818775[1] = 1;
   out_6655597616661818775[2] = 0;
   out_6655597616661818775[3] = 0;
   out_6655597616661818775[4] = 0;
   out_6655597616661818775[5] = 0;
   out_6655597616661818775[6] = 0;
   out_6655597616661818775[7] = 0;
   out_6655597616661818775[8] = 0;
}
void h_28(double *state, double *unused, double *out_6289898651362578715) {
   out_6289898651362578715[0] = state[0];
}
void H_28(double *state, double *unused, double *out_1573198599592288201) {
   out_1573198599592288201[0] = 1;
   out_1573198599592288201[1] = 0;
   out_1573198599592288201[2] = 0;
   out_1573198599592288201[3] = 0;
   out_1573198599592288201[4] = 0;
   out_1573198599592288201[5] = 0;
   out_1573198599592288201[6] = 0;
   out_1573198599592288201[7] = 0;
   out_1573198599592288201[8] = 0;
}
void h_31(double *state, double *unused, double *out_5897893999066323255) {
   out_5897893999066323255[0] = state[8];
}
void H_31(double *state, double *unused, double *out_740678107267229736) {
   out_740678107267229736[0] = 0;
   out_740678107267229736[1] = 0;
   out_740678107267229736[2] = 0;
   out_740678107267229736[3] = 0;
   out_740678107267229736[4] = 0;
   out_740678107267229736[5] = 0;
   out_740678107267229736[6] = 0;
   out_740678107267229736[7] = 0;
   out_740678107267229736[8] = 1;
}
#include <eigen3/Eigen/Dense>
#include <iostream>

typedef Eigen::Matrix<double, DIM, DIM, Eigen::RowMajor> DDM;
typedef Eigen::Matrix<double, EDIM, EDIM, Eigen::RowMajor> EEM;
typedef Eigen::Matrix<double, DIM, EDIM, Eigen::RowMajor> DEM;

void predict(double *in_x, double *in_P, double *in_Q, double dt) {
  typedef Eigen::Matrix<double, MEDIM, MEDIM, Eigen::RowMajor> RRM;

  double nx[DIM] = {0};
  double in_F[EDIM*EDIM] = {0};

  // functions from sympy
  f_fun(in_x, dt, nx);
  F_fun(in_x, dt, in_F);


  EEM F(in_F);
  EEM P(in_P);
  EEM Q(in_Q);

  RRM F_main = F.topLeftCorner(MEDIM, MEDIM);
  P.topLeftCorner(MEDIM, MEDIM) = (F_main * P.topLeftCorner(MEDIM, MEDIM)) * F_main.transpose();
  P.topRightCorner(MEDIM, EDIM - MEDIM) = F_main * P.topRightCorner(MEDIM, EDIM - MEDIM);
  P.bottomLeftCorner(EDIM - MEDIM, MEDIM) = P.bottomLeftCorner(EDIM - MEDIM, MEDIM) * F_main.transpose();

  P = P + dt*Q;

  // copy out state
  memcpy(in_x, nx, DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
}

// note: extra_args dim only correct when null space projecting
// otherwise 1
template <int ZDIM, int EADIM, bool MAHA_TEST>
void update(double *in_x, double *in_P, Hfun h_fun, Hfun H_fun, Hfun Hea_fun, double *in_z, double *in_R, double *in_ea, double MAHA_THRESHOLD) {
  typedef Eigen::Matrix<double, ZDIM, ZDIM, Eigen::RowMajor> ZZM;
  typedef Eigen::Matrix<double, ZDIM, DIM, Eigen::RowMajor> ZDM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, EDIM, Eigen::RowMajor> XEM;
  //typedef Eigen::Matrix<double, EDIM, ZDIM, Eigen::RowMajor> EZM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, 1> X1M;
  typedef Eigen::Matrix<double, Eigen::Dynamic, Eigen::Dynamic, Eigen::RowMajor> XXM;

  double in_hx[ZDIM] = {0};
  double in_H[ZDIM * DIM] = {0};
  double in_H_mod[EDIM * DIM] = {0};
  double delta_x[EDIM] = {0};
  double x_new[DIM] = {0};


  // state x, P
  Eigen::Matrix<double, ZDIM, 1> z(in_z);
  EEM P(in_P);
  ZZM pre_R(in_R);

  // functions from sympy
  h_fun(in_x, in_ea, in_hx);
  H_fun(in_x, in_ea, in_H);
  ZDM pre_H(in_H);

  // get y (y = z - hx)
  Eigen::Matrix<double, ZDIM, 1> pre_y(in_hx); pre_y = z - pre_y;
  X1M y; XXM H; XXM R;
  if (Hea_fun){
    typedef Eigen::Matrix<double, ZDIM, EADIM, Eigen::RowMajor> ZAM;
    double in_Hea[ZDIM * EADIM] = {0};
    Hea_fun(in_x, in_ea, in_Hea);
    ZAM Hea(in_Hea);
    XXM A = Hea.transpose().fullPivLu().kernel();


    y = A.transpose() * pre_y;
    H = A.transpose() * pre_H;
    R = A.transpose() * pre_R * A;
  } else {
    y = pre_y;
    H = pre_H;
    R = pre_R;
  }
  // get modified H
  H_mod_fun(in_x, in_H_mod);
  DEM H_mod(in_H_mod);
  XEM H_err = H * H_mod;

  // Do mahalobis distance test
  if (MAHA_TEST){
    XXM a = (H_err * P * H_err.transpose() + R).inverse();
    double maha_dist = y.transpose() * a * y;
    if (maha_dist > MAHA_THRESHOLD){
      R = 1.0e16 * R;
    }
  }

  // Outlier resilient weighting
  double weight = 1;//(1.5)/(1 + y.squaredNorm()/R.sum());

  // kalman gains and I_KH
  XXM S = ((H_err * P) * H_err.transpose()) + R/weight;
  XEM KT = S.fullPivLu().solve(H_err * P.transpose());
  //EZM K = KT.transpose(); TODO: WHY DOES THIS NOT COMPILE?
  //EZM K = S.fullPivLu().solve(H_err * P.transpose()).transpose();
  //std::cout << "Here is the matrix rot:\n" << K << std::endl;
  EEM I_KH = Eigen::Matrix<double, EDIM, EDIM>::Identity() - (KT.transpose() * H_err);

  // update state by injecting dx
  Eigen::Matrix<double, EDIM, 1> dx(delta_x);
  dx  = (KT.transpose() * y);
  memcpy(delta_x, dx.data(), EDIM * sizeof(double));
  err_fun(in_x, delta_x, x_new);
  Eigen::Matrix<double, DIM, 1> x(x_new);

  // update cov
  P = ((I_KH * P) * I_KH.transpose()) + ((KT.transpose() * R) * KT);

  // copy out state
  memcpy(in_x, x.data(), DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
  memcpy(in_z, y.data(), y.rows() * sizeof(double));
}




}
extern "C" {

void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_25, H_25, NULL, in_z, in_R, in_ea, MAHA_THRESH_25);
}
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<2, 3, 0>(in_x, in_P, h_24, H_24, NULL, in_z, in_R, in_ea, MAHA_THRESH_24);
}
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_30, H_30, NULL, in_z, in_R, in_ea, MAHA_THRESH_30);
}
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_26, H_26, NULL, in_z, in_R, in_ea, MAHA_THRESH_26);
}
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_27, H_27, NULL, in_z, in_R, in_ea, MAHA_THRESH_27);
}
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_29, H_29, NULL, in_z, in_R, in_ea, MAHA_THRESH_29);
}
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_28, H_28, NULL, in_z, in_R, in_ea, MAHA_THRESH_28);
}
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_31, H_31, NULL, in_z, in_R, in_ea, MAHA_THRESH_31);
}
void car_err_fun(double *nom_x, double *delta_x, double *out_3843052896872222254) {
  err_fun(nom_x, delta_x, out_3843052896872222254);
}
void car_inv_err_fun(double *nom_x, double *true_x, double *out_1137303391112700796) {
  inv_err_fun(nom_x, true_x, out_1137303391112700796);
}
void car_H_mod_fun(double *state, double *out_4294304719133681841) {
  H_mod_fun(state, out_4294304719133681841);
}
void car_f_fun(double *state, double dt, double *out_2543196371880601413) {
  f_fun(state,  dt, out_2543196371880601413);
}
void car_F_fun(double *state, double dt, double *out_1294514977217074203) {
  F_fun(state,  dt, out_1294514977217074203);
}
void car_h_25(double *state, double *unused, double *out_3110149047553677009) {
  h_25(state, unused, out_3110149047553677009);
}
void car_H_25(double *state, double *unused, double *out_3627033313840177964) {
  H_25(state, unused, out_3627033313840177964);
}
void car_h_24(double *state, double *unused, double *out_2007165767518060834) {
  h_24(state, unused, out_2007165767518060834);
}
void car_H_24(double *state, double *unused, double *out_1454383714834678398) {
  H_24(state, unused, out_1454383714834678398);
}
void car_h_30(double *state, double *unused, double *out_8636206484104700122) {
  h_30(state, unused, out_8636206484104700122);
}
void car_H_30(double *state, double *unused, double *out_6145366272347426591) {
  H_30(state, unused, out_6145366272347426591);
}
void car_h_26(double *state, double *unused, double *out_7468462683028558385) {
  h_26(state, unused, out_7468462683028558385);
}
void car_H_26(double *state, double *unused, double *out_114470005033878260) {
  H_26(state, unused, out_114470005033878260);
}
void car_h_27(double *state, double *unused, double *out_7155172154686127256) {
  h_27(state, unused, out_7155172154686127256);
}
void car_H_27(double *state, double *unused, double *out_3970602960547001680) {
  H_27(state, unused, out_3970602960547001680);
}
void car_h_29(double *state, double *unused, double *out_5753207696535670288) {
  h_29(state, unused, out_5753207696535670288);
}
void car_H_29(double *state, double *unused, double *out_6655597616661818775) {
  H_29(state, unused, out_6655597616661818775);
}
void car_h_28(double *state, double *unused, double *out_6289898651362578715) {
  h_28(state, unused, out_6289898651362578715);
}
void car_H_28(double *state, double *unused, double *out_1573198599592288201) {
  H_28(state, unused, out_1573198599592288201);
}
void car_h_31(double *state, double *unused, double *out_5897893999066323255) {
  h_31(state, unused, out_5897893999066323255);
}
void car_H_31(double *state, double *unused, double *out_740678107267229736) {
  H_31(state, unused, out_740678107267229736);
}
void car_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
void car_set_rotational_inertia(double x) {
  set_rotational_inertia(x);
}
void car_set_center_to_front(double x) {
  set_center_to_front(x);
}
void car_set_center_to_rear(double x) {
  set_center_to_rear(x);
}
void car_set_stiffness_front(double x) {
  set_stiffness_front(x);
}
void car_set_stiffness_rear(double x) {
  set_stiffness_rear(x);
}
}

const EKF car = {
  .name = "car",
  .kinds = { 25, 24, 30, 26, 27, 29, 28, 31 },
  .feature_kinds = {  },
  .f_fun = car_f_fun,
  .F_fun = car_F_fun,
  .err_fun = car_err_fun,
  .inv_err_fun = car_inv_err_fun,
  .H_mod_fun = car_H_mod_fun,
  .predict = car_predict,
  .hs = {
    { 25, car_h_25 },
    { 24, car_h_24 },
    { 30, car_h_30 },
    { 26, car_h_26 },
    { 27, car_h_27 },
    { 29, car_h_29 },
    { 28, car_h_28 },
    { 31, car_h_31 },
  },
  .Hs = {
    { 25, car_H_25 },
    { 24, car_H_24 },
    { 30, car_H_30 },
    { 26, car_H_26 },
    { 27, car_H_27 },
    { 29, car_H_29 },
    { 28, car_H_28 },
    { 31, car_H_31 },
  },
  .updates = {
    { 25, car_update_25 },
    { 24, car_update_24 },
    { 30, car_update_30 },
    { 26, car_update_26 },
    { 27, car_update_27 },
    { 29, car_update_29 },
    { 28, car_update_28 },
    { 31, car_update_31 },
  },
  .Hes = {
  },
  .sets = {
    { "rotational_inertia", car_set_rotational_inertia },
    { "center_to_front", car_set_center_to_front },
    { "center_to_rear", car_set_center_to_rear },
    { "stiffness_front", car_set_stiffness_front },
    { "stiffness_rear", car_set_stiffness_rear },
  },
  .extra_routines = {
  },
};

ekf_lib_init(car)
