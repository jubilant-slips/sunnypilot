#include "pose.h"

namespace {
#define DIM 18
#define EDIM 18
#define MEDIM 18
typedef void (*Hfun)(double *, double *, double *);
const static double MAHA_THRESH_4 = 7.814727903251177;
const static double MAHA_THRESH_10 = 7.814727903251177;
const static double MAHA_THRESH_13 = 7.814727903251177;
const static double MAHA_THRESH_14 = 7.814727903251177;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_2368919219724114316) {
   out_2368919219724114316[0] = delta_x[0] + nom_x[0];
   out_2368919219724114316[1] = delta_x[1] + nom_x[1];
   out_2368919219724114316[2] = delta_x[2] + nom_x[2];
   out_2368919219724114316[3] = delta_x[3] + nom_x[3];
   out_2368919219724114316[4] = delta_x[4] + nom_x[4];
   out_2368919219724114316[5] = delta_x[5] + nom_x[5];
   out_2368919219724114316[6] = delta_x[6] + nom_x[6];
   out_2368919219724114316[7] = delta_x[7] + nom_x[7];
   out_2368919219724114316[8] = delta_x[8] + nom_x[8];
   out_2368919219724114316[9] = delta_x[9] + nom_x[9];
   out_2368919219724114316[10] = delta_x[10] + nom_x[10];
   out_2368919219724114316[11] = delta_x[11] + nom_x[11];
   out_2368919219724114316[12] = delta_x[12] + nom_x[12];
   out_2368919219724114316[13] = delta_x[13] + nom_x[13];
   out_2368919219724114316[14] = delta_x[14] + nom_x[14];
   out_2368919219724114316[15] = delta_x[15] + nom_x[15];
   out_2368919219724114316[16] = delta_x[16] + nom_x[16];
   out_2368919219724114316[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_3773801917448538797) {
   out_3773801917448538797[0] = -nom_x[0] + true_x[0];
   out_3773801917448538797[1] = -nom_x[1] + true_x[1];
   out_3773801917448538797[2] = -nom_x[2] + true_x[2];
   out_3773801917448538797[3] = -nom_x[3] + true_x[3];
   out_3773801917448538797[4] = -nom_x[4] + true_x[4];
   out_3773801917448538797[5] = -nom_x[5] + true_x[5];
   out_3773801917448538797[6] = -nom_x[6] + true_x[6];
   out_3773801917448538797[7] = -nom_x[7] + true_x[7];
   out_3773801917448538797[8] = -nom_x[8] + true_x[8];
   out_3773801917448538797[9] = -nom_x[9] + true_x[9];
   out_3773801917448538797[10] = -nom_x[10] + true_x[10];
   out_3773801917448538797[11] = -nom_x[11] + true_x[11];
   out_3773801917448538797[12] = -nom_x[12] + true_x[12];
   out_3773801917448538797[13] = -nom_x[13] + true_x[13];
   out_3773801917448538797[14] = -nom_x[14] + true_x[14];
   out_3773801917448538797[15] = -nom_x[15] + true_x[15];
   out_3773801917448538797[16] = -nom_x[16] + true_x[16];
   out_3773801917448538797[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_4863302789331998022) {
   out_4863302789331998022[0] = 1.0;
   out_4863302789331998022[1] = 0.0;
   out_4863302789331998022[2] = 0.0;
   out_4863302789331998022[3] = 0.0;
   out_4863302789331998022[4] = 0.0;
   out_4863302789331998022[5] = 0.0;
   out_4863302789331998022[6] = 0.0;
   out_4863302789331998022[7] = 0.0;
   out_4863302789331998022[8] = 0.0;
   out_4863302789331998022[9] = 0.0;
   out_4863302789331998022[10] = 0.0;
   out_4863302789331998022[11] = 0.0;
   out_4863302789331998022[12] = 0.0;
   out_4863302789331998022[13] = 0.0;
   out_4863302789331998022[14] = 0.0;
   out_4863302789331998022[15] = 0.0;
   out_4863302789331998022[16] = 0.0;
   out_4863302789331998022[17] = 0.0;
   out_4863302789331998022[18] = 0.0;
   out_4863302789331998022[19] = 1.0;
   out_4863302789331998022[20] = 0.0;
   out_4863302789331998022[21] = 0.0;
   out_4863302789331998022[22] = 0.0;
   out_4863302789331998022[23] = 0.0;
   out_4863302789331998022[24] = 0.0;
   out_4863302789331998022[25] = 0.0;
   out_4863302789331998022[26] = 0.0;
   out_4863302789331998022[27] = 0.0;
   out_4863302789331998022[28] = 0.0;
   out_4863302789331998022[29] = 0.0;
   out_4863302789331998022[30] = 0.0;
   out_4863302789331998022[31] = 0.0;
   out_4863302789331998022[32] = 0.0;
   out_4863302789331998022[33] = 0.0;
   out_4863302789331998022[34] = 0.0;
   out_4863302789331998022[35] = 0.0;
   out_4863302789331998022[36] = 0.0;
   out_4863302789331998022[37] = 0.0;
   out_4863302789331998022[38] = 1.0;
   out_4863302789331998022[39] = 0.0;
   out_4863302789331998022[40] = 0.0;
   out_4863302789331998022[41] = 0.0;
   out_4863302789331998022[42] = 0.0;
   out_4863302789331998022[43] = 0.0;
   out_4863302789331998022[44] = 0.0;
   out_4863302789331998022[45] = 0.0;
   out_4863302789331998022[46] = 0.0;
   out_4863302789331998022[47] = 0.0;
   out_4863302789331998022[48] = 0.0;
   out_4863302789331998022[49] = 0.0;
   out_4863302789331998022[50] = 0.0;
   out_4863302789331998022[51] = 0.0;
   out_4863302789331998022[52] = 0.0;
   out_4863302789331998022[53] = 0.0;
   out_4863302789331998022[54] = 0.0;
   out_4863302789331998022[55] = 0.0;
   out_4863302789331998022[56] = 0.0;
   out_4863302789331998022[57] = 1.0;
   out_4863302789331998022[58] = 0.0;
   out_4863302789331998022[59] = 0.0;
   out_4863302789331998022[60] = 0.0;
   out_4863302789331998022[61] = 0.0;
   out_4863302789331998022[62] = 0.0;
   out_4863302789331998022[63] = 0.0;
   out_4863302789331998022[64] = 0.0;
   out_4863302789331998022[65] = 0.0;
   out_4863302789331998022[66] = 0.0;
   out_4863302789331998022[67] = 0.0;
   out_4863302789331998022[68] = 0.0;
   out_4863302789331998022[69] = 0.0;
   out_4863302789331998022[70] = 0.0;
   out_4863302789331998022[71] = 0.0;
   out_4863302789331998022[72] = 0.0;
   out_4863302789331998022[73] = 0.0;
   out_4863302789331998022[74] = 0.0;
   out_4863302789331998022[75] = 0.0;
   out_4863302789331998022[76] = 1.0;
   out_4863302789331998022[77] = 0.0;
   out_4863302789331998022[78] = 0.0;
   out_4863302789331998022[79] = 0.0;
   out_4863302789331998022[80] = 0.0;
   out_4863302789331998022[81] = 0.0;
   out_4863302789331998022[82] = 0.0;
   out_4863302789331998022[83] = 0.0;
   out_4863302789331998022[84] = 0.0;
   out_4863302789331998022[85] = 0.0;
   out_4863302789331998022[86] = 0.0;
   out_4863302789331998022[87] = 0.0;
   out_4863302789331998022[88] = 0.0;
   out_4863302789331998022[89] = 0.0;
   out_4863302789331998022[90] = 0.0;
   out_4863302789331998022[91] = 0.0;
   out_4863302789331998022[92] = 0.0;
   out_4863302789331998022[93] = 0.0;
   out_4863302789331998022[94] = 0.0;
   out_4863302789331998022[95] = 1.0;
   out_4863302789331998022[96] = 0.0;
   out_4863302789331998022[97] = 0.0;
   out_4863302789331998022[98] = 0.0;
   out_4863302789331998022[99] = 0.0;
   out_4863302789331998022[100] = 0.0;
   out_4863302789331998022[101] = 0.0;
   out_4863302789331998022[102] = 0.0;
   out_4863302789331998022[103] = 0.0;
   out_4863302789331998022[104] = 0.0;
   out_4863302789331998022[105] = 0.0;
   out_4863302789331998022[106] = 0.0;
   out_4863302789331998022[107] = 0.0;
   out_4863302789331998022[108] = 0.0;
   out_4863302789331998022[109] = 0.0;
   out_4863302789331998022[110] = 0.0;
   out_4863302789331998022[111] = 0.0;
   out_4863302789331998022[112] = 0.0;
   out_4863302789331998022[113] = 0.0;
   out_4863302789331998022[114] = 1.0;
   out_4863302789331998022[115] = 0.0;
   out_4863302789331998022[116] = 0.0;
   out_4863302789331998022[117] = 0.0;
   out_4863302789331998022[118] = 0.0;
   out_4863302789331998022[119] = 0.0;
   out_4863302789331998022[120] = 0.0;
   out_4863302789331998022[121] = 0.0;
   out_4863302789331998022[122] = 0.0;
   out_4863302789331998022[123] = 0.0;
   out_4863302789331998022[124] = 0.0;
   out_4863302789331998022[125] = 0.0;
   out_4863302789331998022[126] = 0.0;
   out_4863302789331998022[127] = 0.0;
   out_4863302789331998022[128] = 0.0;
   out_4863302789331998022[129] = 0.0;
   out_4863302789331998022[130] = 0.0;
   out_4863302789331998022[131] = 0.0;
   out_4863302789331998022[132] = 0.0;
   out_4863302789331998022[133] = 1.0;
   out_4863302789331998022[134] = 0.0;
   out_4863302789331998022[135] = 0.0;
   out_4863302789331998022[136] = 0.0;
   out_4863302789331998022[137] = 0.0;
   out_4863302789331998022[138] = 0.0;
   out_4863302789331998022[139] = 0.0;
   out_4863302789331998022[140] = 0.0;
   out_4863302789331998022[141] = 0.0;
   out_4863302789331998022[142] = 0.0;
   out_4863302789331998022[143] = 0.0;
   out_4863302789331998022[144] = 0.0;
   out_4863302789331998022[145] = 0.0;
   out_4863302789331998022[146] = 0.0;
   out_4863302789331998022[147] = 0.0;
   out_4863302789331998022[148] = 0.0;
   out_4863302789331998022[149] = 0.0;
   out_4863302789331998022[150] = 0.0;
   out_4863302789331998022[151] = 0.0;
   out_4863302789331998022[152] = 1.0;
   out_4863302789331998022[153] = 0.0;
   out_4863302789331998022[154] = 0.0;
   out_4863302789331998022[155] = 0.0;
   out_4863302789331998022[156] = 0.0;
   out_4863302789331998022[157] = 0.0;
   out_4863302789331998022[158] = 0.0;
   out_4863302789331998022[159] = 0.0;
   out_4863302789331998022[160] = 0.0;
   out_4863302789331998022[161] = 0.0;
   out_4863302789331998022[162] = 0.0;
   out_4863302789331998022[163] = 0.0;
   out_4863302789331998022[164] = 0.0;
   out_4863302789331998022[165] = 0.0;
   out_4863302789331998022[166] = 0.0;
   out_4863302789331998022[167] = 0.0;
   out_4863302789331998022[168] = 0.0;
   out_4863302789331998022[169] = 0.0;
   out_4863302789331998022[170] = 0.0;
   out_4863302789331998022[171] = 1.0;
   out_4863302789331998022[172] = 0.0;
   out_4863302789331998022[173] = 0.0;
   out_4863302789331998022[174] = 0.0;
   out_4863302789331998022[175] = 0.0;
   out_4863302789331998022[176] = 0.0;
   out_4863302789331998022[177] = 0.0;
   out_4863302789331998022[178] = 0.0;
   out_4863302789331998022[179] = 0.0;
   out_4863302789331998022[180] = 0.0;
   out_4863302789331998022[181] = 0.0;
   out_4863302789331998022[182] = 0.0;
   out_4863302789331998022[183] = 0.0;
   out_4863302789331998022[184] = 0.0;
   out_4863302789331998022[185] = 0.0;
   out_4863302789331998022[186] = 0.0;
   out_4863302789331998022[187] = 0.0;
   out_4863302789331998022[188] = 0.0;
   out_4863302789331998022[189] = 0.0;
   out_4863302789331998022[190] = 1.0;
   out_4863302789331998022[191] = 0.0;
   out_4863302789331998022[192] = 0.0;
   out_4863302789331998022[193] = 0.0;
   out_4863302789331998022[194] = 0.0;
   out_4863302789331998022[195] = 0.0;
   out_4863302789331998022[196] = 0.0;
   out_4863302789331998022[197] = 0.0;
   out_4863302789331998022[198] = 0.0;
   out_4863302789331998022[199] = 0.0;
   out_4863302789331998022[200] = 0.0;
   out_4863302789331998022[201] = 0.0;
   out_4863302789331998022[202] = 0.0;
   out_4863302789331998022[203] = 0.0;
   out_4863302789331998022[204] = 0.0;
   out_4863302789331998022[205] = 0.0;
   out_4863302789331998022[206] = 0.0;
   out_4863302789331998022[207] = 0.0;
   out_4863302789331998022[208] = 0.0;
   out_4863302789331998022[209] = 1.0;
   out_4863302789331998022[210] = 0.0;
   out_4863302789331998022[211] = 0.0;
   out_4863302789331998022[212] = 0.0;
   out_4863302789331998022[213] = 0.0;
   out_4863302789331998022[214] = 0.0;
   out_4863302789331998022[215] = 0.0;
   out_4863302789331998022[216] = 0.0;
   out_4863302789331998022[217] = 0.0;
   out_4863302789331998022[218] = 0.0;
   out_4863302789331998022[219] = 0.0;
   out_4863302789331998022[220] = 0.0;
   out_4863302789331998022[221] = 0.0;
   out_4863302789331998022[222] = 0.0;
   out_4863302789331998022[223] = 0.0;
   out_4863302789331998022[224] = 0.0;
   out_4863302789331998022[225] = 0.0;
   out_4863302789331998022[226] = 0.0;
   out_4863302789331998022[227] = 0.0;
   out_4863302789331998022[228] = 1.0;
   out_4863302789331998022[229] = 0.0;
   out_4863302789331998022[230] = 0.0;
   out_4863302789331998022[231] = 0.0;
   out_4863302789331998022[232] = 0.0;
   out_4863302789331998022[233] = 0.0;
   out_4863302789331998022[234] = 0.0;
   out_4863302789331998022[235] = 0.0;
   out_4863302789331998022[236] = 0.0;
   out_4863302789331998022[237] = 0.0;
   out_4863302789331998022[238] = 0.0;
   out_4863302789331998022[239] = 0.0;
   out_4863302789331998022[240] = 0.0;
   out_4863302789331998022[241] = 0.0;
   out_4863302789331998022[242] = 0.0;
   out_4863302789331998022[243] = 0.0;
   out_4863302789331998022[244] = 0.0;
   out_4863302789331998022[245] = 0.0;
   out_4863302789331998022[246] = 0.0;
   out_4863302789331998022[247] = 1.0;
   out_4863302789331998022[248] = 0.0;
   out_4863302789331998022[249] = 0.0;
   out_4863302789331998022[250] = 0.0;
   out_4863302789331998022[251] = 0.0;
   out_4863302789331998022[252] = 0.0;
   out_4863302789331998022[253] = 0.0;
   out_4863302789331998022[254] = 0.0;
   out_4863302789331998022[255] = 0.0;
   out_4863302789331998022[256] = 0.0;
   out_4863302789331998022[257] = 0.0;
   out_4863302789331998022[258] = 0.0;
   out_4863302789331998022[259] = 0.0;
   out_4863302789331998022[260] = 0.0;
   out_4863302789331998022[261] = 0.0;
   out_4863302789331998022[262] = 0.0;
   out_4863302789331998022[263] = 0.0;
   out_4863302789331998022[264] = 0.0;
   out_4863302789331998022[265] = 0.0;
   out_4863302789331998022[266] = 1.0;
   out_4863302789331998022[267] = 0.0;
   out_4863302789331998022[268] = 0.0;
   out_4863302789331998022[269] = 0.0;
   out_4863302789331998022[270] = 0.0;
   out_4863302789331998022[271] = 0.0;
   out_4863302789331998022[272] = 0.0;
   out_4863302789331998022[273] = 0.0;
   out_4863302789331998022[274] = 0.0;
   out_4863302789331998022[275] = 0.0;
   out_4863302789331998022[276] = 0.0;
   out_4863302789331998022[277] = 0.0;
   out_4863302789331998022[278] = 0.0;
   out_4863302789331998022[279] = 0.0;
   out_4863302789331998022[280] = 0.0;
   out_4863302789331998022[281] = 0.0;
   out_4863302789331998022[282] = 0.0;
   out_4863302789331998022[283] = 0.0;
   out_4863302789331998022[284] = 0.0;
   out_4863302789331998022[285] = 1.0;
   out_4863302789331998022[286] = 0.0;
   out_4863302789331998022[287] = 0.0;
   out_4863302789331998022[288] = 0.0;
   out_4863302789331998022[289] = 0.0;
   out_4863302789331998022[290] = 0.0;
   out_4863302789331998022[291] = 0.0;
   out_4863302789331998022[292] = 0.0;
   out_4863302789331998022[293] = 0.0;
   out_4863302789331998022[294] = 0.0;
   out_4863302789331998022[295] = 0.0;
   out_4863302789331998022[296] = 0.0;
   out_4863302789331998022[297] = 0.0;
   out_4863302789331998022[298] = 0.0;
   out_4863302789331998022[299] = 0.0;
   out_4863302789331998022[300] = 0.0;
   out_4863302789331998022[301] = 0.0;
   out_4863302789331998022[302] = 0.0;
   out_4863302789331998022[303] = 0.0;
   out_4863302789331998022[304] = 1.0;
   out_4863302789331998022[305] = 0.0;
   out_4863302789331998022[306] = 0.0;
   out_4863302789331998022[307] = 0.0;
   out_4863302789331998022[308] = 0.0;
   out_4863302789331998022[309] = 0.0;
   out_4863302789331998022[310] = 0.0;
   out_4863302789331998022[311] = 0.0;
   out_4863302789331998022[312] = 0.0;
   out_4863302789331998022[313] = 0.0;
   out_4863302789331998022[314] = 0.0;
   out_4863302789331998022[315] = 0.0;
   out_4863302789331998022[316] = 0.0;
   out_4863302789331998022[317] = 0.0;
   out_4863302789331998022[318] = 0.0;
   out_4863302789331998022[319] = 0.0;
   out_4863302789331998022[320] = 0.0;
   out_4863302789331998022[321] = 0.0;
   out_4863302789331998022[322] = 0.0;
   out_4863302789331998022[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_5331301895352231281) {
   out_5331301895352231281[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_5331301895352231281[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_5331301895352231281[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_5331301895352231281[3] = dt*state[12] + state[3];
   out_5331301895352231281[4] = dt*state[13] + state[4];
   out_5331301895352231281[5] = dt*state[14] + state[5];
   out_5331301895352231281[6] = state[6];
   out_5331301895352231281[7] = state[7];
   out_5331301895352231281[8] = state[8];
   out_5331301895352231281[9] = state[9];
   out_5331301895352231281[10] = state[10];
   out_5331301895352231281[11] = state[11];
   out_5331301895352231281[12] = state[12];
   out_5331301895352231281[13] = state[13];
   out_5331301895352231281[14] = state[14];
   out_5331301895352231281[15] = state[15];
   out_5331301895352231281[16] = state[16];
   out_5331301895352231281[17] = state[17];
}
void F_fun(double *state, double dt, double *out_5789665470003045239) {
   out_5789665470003045239[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_5789665470003045239[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_5789665470003045239[2] = 0;
   out_5789665470003045239[3] = 0;
   out_5789665470003045239[4] = 0;
   out_5789665470003045239[5] = 0;
   out_5789665470003045239[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_5789665470003045239[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_5789665470003045239[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_5789665470003045239[9] = 0;
   out_5789665470003045239[10] = 0;
   out_5789665470003045239[11] = 0;
   out_5789665470003045239[12] = 0;
   out_5789665470003045239[13] = 0;
   out_5789665470003045239[14] = 0;
   out_5789665470003045239[15] = 0;
   out_5789665470003045239[16] = 0;
   out_5789665470003045239[17] = 0;
   out_5789665470003045239[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_5789665470003045239[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_5789665470003045239[20] = 0;
   out_5789665470003045239[21] = 0;
   out_5789665470003045239[22] = 0;
   out_5789665470003045239[23] = 0;
   out_5789665470003045239[24] = 0;
   out_5789665470003045239[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_5789665470003045239[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_5789665470003045239[27] = 0;
   out_5789665470003045239[28] = 0;
   out_5789665470003045239[29] = 0;
   out_5789665470003045239[30] = 0;
   out_5789665470003045239[31] = 0;
   out_5789665470003045239[32] = 0;
   out_5789665470003045239[33] = 0;
   out_5789665470003045239[34] = 0;
   out_5789665470003045239[35] = 0;
   out_5789665470003045239[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_5789665470003045239[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_5789665470003045239[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_5789665470003045239[39] = 0;
   out_5789665470003045239[40] = 0;
   out_5789665470003045239[41] = 0;
   out_5789665470003045239[42] = 0;
   out_5789665470003045239[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_5789665470003045239[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_5789665470003045239[45] = 0;
   out_5789665470003045239[46] = 0;
   out_5789665470003045239[47] = 0;
   out_5789665470003045239[48] = 0;
   out_5789665470003045239[49] = 0;
   out_5789665470003045239[50] = 0;
   out_5789665470003045239[51] = 0;
   out_5789665470003045239[52] = 0;
   out_5789665470003045239[53] = 0;
   out_5789665470003045239[54] = 0;
   out_5789665470003045239[55] = 0;
   out_5789665470003045239[56] = 0;
   out_5789665470003045239[57] = 1;
   out_5789665470003045239[58] = 0;
   out_5789665470003045239[59] = 0;
   out_5789665470003045239[60] = 0;
   out_5789665470003045239[61] = 0;
   out_5789665470003045239[62] = 0;
   out_5789665470003045239[63] = 0;
   out_5789665470003045239[64] = 0;
   out_5789665470003045239[65] = 0;
   out_5789665470003045239[66] = dt;
   out_5789665470003045239[67] = 0;
   out_5789665470003045239[68] = 0;
   out_5789665470003045239[69] = 0;
   out_5789665470003045239[70] = 0;
   out_5789665470003045239[71] = 0;
   out_5789665470003045239[72] = 0;
   out_5789665470003045239[73] = 0;
   out_5789665470003045239[74] = 0;
   out_5789665470003045239[75] = 0;
   out_5789665470003045239[76] = 1;
   out_5789665470003045239[77] = 0;
   out_5789665470003045239[78] = 0;
   out_5789665470003045239[79] = 0;
   out_5789665470003045239[80] = 0;
   out_5789665470003045239[81] = 0;
   out_5789665470003045239[82] = 0;
   out_5789665470003045239[83] = 0;
   out_5789665470003045239[84] = 0;
   out_5789665470003045239[85] = dt;
   out_5789665470003045239[86] = 0;
   out_5789665470003045239[87] = 0;
   out_5789665470003045239[88] = 0;
   out_5789665470003045239[89] = 0;
   out_5789665470003045239[90] = 0;
   out_5789665470003045239[91] = 0;
   out_5789665470003045239[92] = 0;
   out_5789665470003045239[93] = 0;
   out_5789665470003045239[94] = 0;
   out_5789665470003045239[95] = 1;
   out_5789665470003045239[96] = 0;
   out_5789665470003045239[97] = 0;
   out_5789665470003045239[98] = 0;
   out_5789665470003045239[99] = 0;
   out_5789665470003045239[100] = 0;
   out_5789665470003045239[101] = 0;
   out_5789665470003045239[102] = 0;
   out_5789665470003045239[103] = 0;
   out_5789665470003045239[104] = dt;
   out_5789665470003045239[105] = 0;
   out_5789665470003045239[106] = 0;
   out_5789665470003045239[107] = 0;
   out_5789665470003045239[108] = 0;
   out_5789665470003045239[109] = 0;
   out_5789665470003045239[110] = 0;
   out_5789665470003045239[111] = 0;
   out_5789665470003045239[112] = 0;
   out_5789665470003045239[113] = 0;
   out_5789665470003045239[114] = 1;
   out_5789665470003045239[115] = 0;
   out_5789665470003045239[116] = 0;
   out_5789665470003045239[117] = 0;
   out_5789665470003045239[118] = 0;
   out_5789665470003045239[119] = 0;
   out_5789665470003045239[120] = 0;
   out_5789665470003045239[121] = 0;
   out_5789665470003045239[122] = 0;
   out_5789665470003045239[123] = 0;
   out_5789665470003045239[124] = 0;
   out_5789665470003045239[125] = 0;
   out_5789665470003045239[126] = 0;
   out_5789665470003045239[127] = 0;
   out_5789665470003045239[128] = 0;
   out_5789665470003045239[129] = 0;
   out_5789665470003045239[130] = 0;
   out_5789665470003045239[131] = 0;
   out_5789665470003045239[132] = 0;
   out_5789665470003045239[133] = 1;
   out_5789665470003045239[134] = 0;
   out_5789665470003045239[135] = 0;
   out_5789665470003045239[136] = 0;
   out_5789665470003045239[137] = 0;
   out_5789665470003045239[138] = 0;
   out_5789665470003045239[139] = 0;
   out_5789665470003045239[140] = 0;
   out_5789665470003045239[141] = 0;
   out_5789665470003045239[142] = 0;
   out_5789665470003045239[143] = 0;
   out_5789665470003045239[144] = 0;
   out_5789665470003045239[145] = 0;
   out_5789665470003045239[146] = 0;
   out_5789665470003045239[147] = 0;
   out_5789665470003045239[148] = 0;
   out_5789665470003045239[149] = 0;
   out_5789665470003045239[150] = 0;
   out_5789665470003045239[151] = 0;
   out_5789665470003045239[152] = 1;
   out_5789665470003045239[153] = 0;
   out_5789665470003045239[154] = 0;
   out_5789665470003045239[155] = 0;
   out_5789665470003045239[156] = 0;
   out_5789665470003045239[157] = 0;
   out_5789665470003045239[158] = 0;
   out_5789665470003045239[159] = 0;
   out_5789665470003045239[160] = 0;
   out_5789665470003045239[161] = 0;
   out_5789665470003045239[162] = 0;
   out_5789665470003045239[163] = 0;
   out_5789665470003045239[164] = 0;
   out_5789665470003045239[165] = 0;
   out_5789665470003045239[166] = 0;
   out_5789665470003045239[167] = 0;
   out_5789665470003045239[168] = 0;
   out_5789665470003045239[169] = 0;
   out_5789665470003045239[170] = 0;
   out_5789665470003045239[171] = 1;
   out_5789665470003045239[172] = 0;
   out_5789665470003045239[173] = 0;
   out_5789665470003045239[174] = 0;
   out_5789665470003045239[175] = 0;
   out_5789665470003045239[176] = 0;
   out_5789665470003045239[177] = 0;
   out_5789665470003045239[178] = 0;
   out_5789665470003045239[179] = 0;
   out_5789665470003045239[180] = 0;
   out_5789665470003045239[181] = 0;
   out_5789665470003045239[182] = 0;
   out_5789665470003045239[183] = 0;
   out_5789665470003045239[184] = 0;
   out_5789665470003045239[185] = 0;
   out_5789665470003045239[186] = 0;
   out_5789665470003045239[187] = 0;
   out_5789665470003045239[188] = 0;
   out_5789665470003045239[189] = 0;
   out_5789665470003045239[190] = 1;
   out_5789665470003045239[191] = 0;
   out_5789665470003045239[192] = 0;
   out_5789665470003045239[193] = 0;
   out_5789665470003045239[194] = 0;
   out_5789665470003045239[195] = 0;
   out_5789665470003045239[196] = 0;
   out_5789665470003045239[197] = 0;
   out_5789665470003045239[198] = 0;
   out_5789665470003045239[199] = 0;
   out_5789665470003045239[200] = 0;
   out_5789665470003045239[201] = 0;
   out_5789665470003045239[202] = 0;
   out_5789665470003045239[203] = 0;
   out_5789665470003045239[204] = 0;
   out_5789665470003045239[205] = 0;
   out_5789665470003045239[206] = 0;
   out_5789665470003045239[207] = 0;
   out_5789665470003045239[208] = 0;
   out_5789665470003045239[209] = 1;
   out_5789665470003045239[210] = 0;
   out_5789665470003045239[211] = 0;
   out_5789665470003045239[212] = 0;
   out_5789665470003045239[213] = 0;
   out_5789665470003045239[214] = 0;
   out_5789665470003045239[215] = 0;
   out_5789665470003045239[216] = 0;
   out_5789665470003045239[217] = 0;
   out_5789665470003045239[218] = 0;
   out_5789665470003045239[219] = 0;
   out_5789665470003045239[220] = 0;
   out_5789665470003045239[221] = 0;
   out_5789665470003045239[222] = 0;
   out_5789665470003045239[223] = 0;
   out_5789665470003045239[224] = 0;
   out_5789665470003045239[225] = 0;
   out_5789665470003045239[226] = 0;
   out_5789665470003045239[227] = 0;
   out_5789665470003045239[228] = 1;
   out_5789665470003045239[229] = 0;
   out_5789665470003045239[230] = 0;
   out_5789665470003045239[231] = 0;
   out_5789665470003045239[232] = 0;
   out_5789665470003045239[233] = 0;
   out_5789665470003045239[234] = 0;
   out_5789665470003045239[235] = 0;
   out_5789665470003045239[236] = 0;
   out_5789665470003045239[237] = 0;
   out_5789665470003045239[238] = 0;
   out_5789665470003045239[239] = 0;
   out_5789665470003045239[240] = 0;
   out_5789665470003045239[241] = 0;
   out_5789665470003045239[242] = 0;
   out_5789665470003045239[243] = 0;
   out_5789665470003045239[244] = 0;
   out_5789665470003045239[245] = 0;
   out_5789665470003045239[246] = 0;
   out_5789665470003045239[247] = 1;
   out_5789665470003045239[248] = 0;
   out_5789665470003045239[249] = 0;
   out_5789665470003045239[250] = 0;
   out_5789665470003045239[251] = 0;
   out_5789665470003045239[252] = 0;
   out_5789665470003045239[253] = 0;
   out_5789665470003045239[254] = 0;
   out_5789665470003045239[255] = 0;
   out_5789665470003045239[256] = 0;
   out_5789665470003045239[257] = 0;
   out_5789665470003045239[258] = 0;
   out_5789665470003045239[259] = 0;
   out_5789665470003045239[260] = 0;
   out_5789665470003045239[261] = 0;
   out_5789665470003045239[262] = 0;
   out_5789665470003045239[263] = 0;
   out_5789665470003045239[264] = 0;
   out_5789665470003045239[265] = 0;
   out_5789665470003045239[266] = 1;
   out_5789665470003045239[267] = 0;
   out_5789665470003045239[268] = 0;
   out_5789665470003045239[269] = 0;
   out_5789665470003045239[270] = 0;
   out_5789665470003045239[271] = 0;
   out_5789665470003045239[272] = 0;
   out_5789665470003045239[273] = 0;
   out_5789665470003045239[274] = 0;
   out_5789665470003045239[275] = 0;
   out_5789665470003045239[276] = 0;
   out_5789665470003045239[277] = 0;
   out_5789665470003045239[278] = 0;
   out_5789665470003045239[279] = 0;
   out_5789665470003045239[280] = 0;
   out_5789665470003045239[281] = 0;
   out_5789665470003045239[282] = 0;
   out_5789665470003045239[283] = 0;
   out_5789665470003045239[284] = 0;
   out_5789665470003045239[285] = 1;
   out_5789665470003045239[286] = 0;
   out_5789665470003045239[287] = 0;
   out_5789665470003045239[288] = 0;
   out_5789665470003045239[289] = 0;
   out_5789665470003045239[290] = 0;
   out_5789665470003045239[291] = 0;
   out_5789665470003045239[292] = 0;
   out_5789665470003045239[293] = 0;
   out_5789665470003045239[294] = 0;
   out_5789665470003045239[295] = 0;
   out_5789665470003045239[296] = 0;
   out_5789665470003045239[297] = 0;
   out_5789665470003045239[298] = 0;
   out_5789665470003045239[299] = 0;
   out_5789665470003045239[300] = 0;
   out_5789665470003045239[301] = 0;
   out_5789665470003045239[302] = 0;
   out_5789665470003045239[303] = 0;
   out_5789665470003045239[304] = 1;
   out_5789665470003045239[305] = 0;
   out_5789665470003045239[306] = 0;
   out_5789665470003045239[307] = 0;
   out_5789665470003045239[308] = 0;
   out_5789665470003045239[309] = 0;
   out_5789665470003045239[310] = 0;
   out_5789665470003045239[311] = 0;
   out_5789665470003045239[312] = 0;
   out_5789665470003045239[313] = 0;
   out_5789665470003045239[314] = 0;
   out_5789665470003045239[315] = 0;
   out_5789665470003045239[316] = 0;
   out_5789665470003045239[317] = 0;
   out_5789665470003045239[318] = 0;
   out_5789665470003045239[319] = 0;
   out_5789665470003045239[320] = 0;
   out_5789665470003045239[321] = 0;
   out_5789665470003045239[322] = 0;
   out_5789665470003045239[323] = 1;
}
void h_4(double *state, double *unused, double *out_8247629913336956001) {
   out_8247629913336956001[0] = state[6] + state[9];
   out_8247629913336956001[1] = state[7] + state[10];
   out_8247629913336956001[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_8566487245320042444) {
   out_8566487245320042444[0] = 0;
   out_8566487245320042444[1] = 0;
   out_8566487245320042444[2] = 0;
   out_8566487245320042444[3] = 0;
   out_8566487245320042444[4] = 0;
   out_8566487245320042444[5] = 0;
   out_8566487245320042444[6] = 1;
   out_8566487245320042444[7] = 0;
   out_8566487245320042444[8] = 0;
   out_8566487245320042444[9] = 1;
   out_8566487245320042444[10] = 0;
   out_8566487245320042444[11] = 0;
   out_8566487245320042444[12] = 0;
   out_8566487245320042444[13] = 0;
   out_8566487245320042444[14] = 0;
   out_8566487245320042444[15] = 0;
   out_8566487245320042444[16] = 0;
   out_8566487245320042444[17] = 0;
   out_8566487245320042444[18] = 0;
   out_8566487245320042444[19] = 0;
   out_8566487245320042444[20] = 0;
   out_8566487245320042444[21] = 0;
   out_8566487245320042444[22] = 0;
   out_8566487245320042444[23] = 0;
   out_8566487245320042444[24] = 0;
   out_8566487245320042444[25] = 1;
   out_8566487245320042444[26] = 0;
   out_8566487245320042444[27] = 0;
   out_8566487245320042444[28] = 1;
   out_8566487245320042444[29] = 0;
   out_8566487245320042444[30] = 0;
   out_8566487245320042444[31] = 0;
   out_8566487245320042444[32] = 0;
   out_8566487245320042444[33] = 0;
   out_8566487245320042444[34] = 0;
   out_8566487245320042444[35] = 0;
   out_8566487245320042444[36] = 0;
   out_8566487245320042444[37] = 0;
   out_8566487245320042444[38] = 0;
   out_8566487245320042444[39] = 0;
   out_8566487245320042444[40] = 0;
   out_8566487245320042444[41] = 0;
   out_8566487245320042444[42] = 0;
   out_8566487245320042444[43] = 0;
   out_8566487245320042444[44] = 1;
   out_8566487245320042444[45] = 0;
   out_8566487245320042444[46] = 0;
   out_8566487245320042444[47] = 1;
   out_8566487245320042444[48] = 0;
   out_8566487245320042444[49] = 0;
   out_8566487245320042444[50] = 0;
   out_8566487245320042444[51] = 0;
   out_8566487245320042444[52] = 0;
   out_8566487245320042444[53] = 0;
}
void h_10(double *state, double *unused, double *out_1209828372085623763) {
   out_1209828372085623763[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_1209828372085623763[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_1209828372085623763[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_9055750386842480244) {
   out_9055750386842480244[0] = 0;
   out_9055750386842480244[1] = 9.8100000000000005*cos(state[1]);
   out_9055750386842480244[2] = 0;
   out_9055750386842480244[3] = 0;
   out_9055750386842480244[4] = -state[8];
   out_9055750386842480244[5] = state[7];
   out_9055750386842480244[6] = 0;
   out_9055750386842480244[7] = state[5];
   out_9055750386842480244[8] = -state[4];
   out_9055750386842480244[9] = 0;
   out_9055750386842480244[10] = 0;
   out_9055750386842480244[11] = 0;
   out_9055750386842480244[12] = 1;
   out_9055750386842480244[13] = 0;
   out_9055750386842480244[14] = 0;
   out_9055750386842480244[15] = 1;
   out_9055750386842480244[16] = 0;
   out_9055750386842480244[17] = 0;
   out_9055750386842480244[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_9055750386842480244[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_9055750386842480244[20] = 0;
   out_9055750386842480244[21] = state[8];
   out_9055750386842480244[22] = 0;
   out_9055750386842480244[23] = -state[6];
   out_9055750386842480244[24] = -state[5];
   out_9055750386842480244[25] = 0;
   out_9055750386842480244[26] = state[3];
   out_9055750386842480244[27] = 0;
   out_9055750386842480244[28] = 0;
   out_9055750386842480244[29] = 0;
   out_9055750386842480244[30] = 0;
   out_9055750386842480244[31] = 1;
   out_9055750386842480244[32] = 0;
   out_9055750386842480244[33] = 0;
   out_9055750386842480244[34] = 1;
   out_9055750386842480244[35] = 0;
   out_9055750386842480244[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_9055750386842480244[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_9055750386842480244[38] = 0;
   out_9055750386842480244[39] = -state[7];
   out_9055750386842480244[40] = state[6];
   out_9055750386842480244[41] = 0;
   out_9055750386842480244[42] = state[4];
   out_9055750386842480244[43] = -state[3];
   out_9055750386842480244[44] = 0;
   out_9055750386842480244[45] = 0;
   out_9055750386842480244[46] = 0;
   out_9055750386842480244[47] = 0;
   out_9055750386842480244[48] = 0;
   out_9055750386842480244[49] = 0;
   out_9055750386842480244[50] = 1;
   out_9055750386842480244[51] = 0;
   out_9055750386842480244[52] = 0;
   out_9055750386842480244[53] = 1;
}
void h_13(double *state, double *unused, double *out_7108589318497589587) {
   out_7108589318497589587[0] = state[3];
   out_7108589318497589587[1] = state[4];
   out_7108589318497589587[2] = state[5];
}
void H_13(double *state, double *unused, double *out_5354213419987709643) {
   out_5354213419987709643[0] = 0;
   out_5354213419987709643[1] = 0;
   out_5354213419987709643[2] = 0;
   out_5354213419987709643[3] = 1;
   out_5354213419987709643[4] = 0;
   out_5354213419987709643[5] = 0;
   out_5354213419987709643[6] = 0;
   out_5354213419987709643[7] = 0;
   out_5354213419987709643[8] = 0;
   out_5354213419987709643[9] = 0;
   out_5354213419987709643[10] = 0;
   out_5354213419987709643[11] = 0;
   out_5354213419987709643[12] = 0;
   out_5354213419987709643[13] = 0;
   out_5354213419987709643[14] = 0;
   out_5354213419987709643[15] = 0;
   out_5354213419987709643[16] = 0;
   out_5354213419987709643[17] = 0;
   out_5354213419987709643[18] = 0;
   out_5354213419987709643[19] = 0;
   out_5354213419987709643[20] = 0;
   out_5354213419987709643[21] = 0;
   out_5354213419987709643[22] = 1;
   out_5354213419987709643[23] = 0;
   out_5354213419987709643[24] = 0;
   out_5354213419987709643[25] = 0;
   out_5354213419987709643[26] = 0;
   out_5354213419987709643[27] = 0;
   out_5354213419987709643[28] = 0;
   out_5354213419987709643[29] = 0;
   out_5354213419987709643[30] = 0;
   out_5354213419987709643[31] = 0;
   out_5354213419987709643[32] = 0;
   out_5354213419987709643[33] = 0;
   out_5354213419987709643[34] = 0;
   out_5354213419987709643[35] = 0;
   out_5354213419987709643[36] = 0;
   out_5354213419987709643[37] = 0;
   out_5354213419987709643[38] = 0;
   out_5354213419987709643[39] = 0;
   out_5354213419987709643[40] = 0;
   out_5354213419987709643[41] = 1;
   out_5354213419987709643[42] = 0;
   out_5354213419987709643[43] = 0;
   out_5354213419987709643[44] = 0;
   out_5354213419987709643[45] = 0;
   out_5354213419987709643[46] = 0;
   out_5354213419987709643[47] = 0;
   out_5354213419987709643[48] = 0;
   out_5354213419987709643[49] = 0;
   out_5354213419987709643[50] = 0;
   out_5354213419987709643[51] = 0;
   out_5354213419987709643[52] = 0;
   out_5354213419987709643[53] = 0;
}
void h_14(double *state, double *unused, double *out_4638180110674377799) {
   out_4638180110674377799[0] = state[6];
   out_4638180110674377799[1] = state[7];
   out_4638180110674377799[2] = state[8];
}
void H_14(double *state, double *unused, double *out_4603246388980557915) {
   out_4603246388980557915[0] = 0;
   out_4603246388980557915[1] = 0;
   out_4603246388980557915[2] = 0;
   out_4603246388980557915[3] = 0;
   out_4603246388980557915[4] = 0;
   out_4603246388980557915[5] = 0;
   out_4603246388980557915[6] = 1;
   out_4603246388980557915[7] = 0;
   out_4603246388980557915[8] = 0;
   out_4603246388980557915[9] = 0;
   out_4603246388980557915[10] = 0;
   out_4603246388980557915[11] = 0;
   out_4603246388980557915[12] = 0;
   out_4603246388980557915[13] = 0;
   out_4603246388980557915[14] = 0;
   out_4603246388980557915[15] = 0;
   out_4603246388980557915[16] = 0;
   out_4603246388980557915[17] = 0;
   out_4603246388980557915[18] = 0;
   out_4603246388980557915[19] = 0;
   out_4603246388980557915[20] = 0;
   out_4603246388980557915[21] = 0;
   out_4603246388980557915[22] = 0;
   out_4603246388980557915[23] = 0;
   out_4603246388980557915[24] = 0;
   out_4603246388980557915[25] = 1;
   out_4603246388980557915[26] = 0;
   out_4603246388980557915[27] = 0;
   out_4603246388980557915[28] = 0;
   out_4603246388980557915[29] = 0;
   out_4603246388980557915[30] = 0;
   out_4603246388980557915[31] = 0;
   out_4603246388980557915[32] = 0;
   out_4603246388980557915[33] = 0;
   out_4603246388980557915[34] = 0;
   out_4603246388980557915[35] = 0;
   out_4603246388980557915[36] = 0;
   out_4603246388980557915[37] = 0;
   out_4603246388980557915[38] = 0;
   out_4603246388980557915[39] = 0;
   out_4603246388980557915[40] = 0;
   out_4603246388980557915[41] = 0;
   out_4603246388980557915[42] = 0;
   out_4603246388980557915[43] = 0;
   out_4603246388980557915[44] = 1;
   out_4603246388980557915[45] = 0;
   out_4603246388980557915[46] = 0;
   out_4603246388980557915[47] = 0;
   out_4603246388980557915[48] = 0;
   out_4603246388980557915[49] = 0;
   out_4603246388980557915[50] = 0;
   out_4603246388980557915[51] = 0;
   out_4603246388980557915[52] = 0;
   out_4603246388980557915[53] = 0;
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

void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_4, H_4, NULL, in_z, in_R, in_ea, MAHA_THRESH_4);
}
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_10, H_10, NULL, in_z, in_R, in_ea, MAHA_THRESH_10);
}
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_13, H_13, NULL, in_z, in_R, in_ea, MAHA_THRESH_13);
}
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_14, H_14, NULL, in_z, in_R, in_ea, MAHA_THRESH_14);
}
void pose_err_fun(double *nom_x, double *delta_x, double *out_2368919219724114316) {
  err_fun(nom_x, delta_x, out_2368919219724114316);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_3773801917448538797) {
  inv_err_fun(nom_x, true_x, out_3773801917448538797);
}
void pose_H_mod_fun(double *state, double *out_4863302789331998022) {
  H_mod_fun(state, out_4863302789331998022);
}
void pose_f_fun(double *state, double dt, double *out_5331301895352231281) {
  f_fun(state,  dt, out_5331301895352231281);
}
void pose_F_fun(double *state, double dt, double *out_5789665470003045239) {
  F_fun(state,  dt, out_5789665470003045239);
}
void pose_h_4(double *state, double *unused, double *out_8247629913336956001) {
  h_4(state, unused, out_8247629913336956001);
}
void pose_H_4(double *state, double *unused, double *out_8566487245320042444) {
  H_4(state, unused, out_8566487245320042444);
}
void pose_h_10(double *state, double *unused, double *out_1209828372085623763) {
  h_10(state, unused, out_1209828372085623763);
}
void pose_H_10(double *state, double *unused, double *out_9055750386842480244) {
  H_10(state, unused, out_9055750386842480244);
}
void pose_h_13(double *state, double *unused, double *out_7108589318497589587) {
  h_13(state, unused, out_7108589318497589587);
}
void pose_H_13(double *state, double *unused, double *out_5354213419987709643) {
  H_13(state, unused, out_5354213419987709643);
}
void pose_h_14(double *state, double *unused, double *out_4638180110674377799) {
  h_14(state, unused, out_4638180110674377799);
}
void pose_H_14(double *state, double *unused, double *out_4603246388980557915) {
  H_14(state, unused, out_4603246388980557915);
}
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
}

const EKF pose = {
  .name = "pose",
  .kinds = { 4, 10, 13, 14 },
  .feature_kinds = {  },
  .f_fun = pose_f_fun,
  .F_fun = pose_F_fun,
  .err_fun = pose_err_fun,
  .inv_err_fun = pose_inv_err_fun,
  .H_mod_fun = pose_H_mod_fun,
  .predict = pose_predict,
  .hs = {
    { 4, pose_h_4 },
    { 10, pose_h_10 },
    { 13, pose_h_13 },
    { 14, pose_h_14 },
  },
  .Hs = {
    { 4, pose_H_4 },
    { 10, pose_H_10 },
    { 13, pose_H_13 },
    { 14, pose_H_14 },
  },
  .updates = {
    { 4, pose_update_4 },
    { 10, pose_update_10 },
    { 13, pose_update_13 },
    { 14, pose_update_14 },
  },
  .Hes = {
  },
  .sets = {
  },
  .extra_routines = {
  },
};

ekf_lib_init(pose)
