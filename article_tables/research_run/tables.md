# Tabel artikel (dibangun dari satu run)

Sumber: `D:\_BIMA2027\Ferry\_FINAL Q2 V9\ga_anfis_final_v2_kode\ga_anfis_final\results\research_run`

## T1_konfigurasi

| Parameter | Nilai |
|---|---|
| n_entities | 300 |
| n_periods | 20 |
| n_criteria | 5 |
| repetitions | 10 |
| seed | 20260919 |
| warmup_periods | 3 |
| window_periods | 5 |
| top_k | 20 |
| population_size | 30 |
| generations | 40 |
| crossover_rate | 0,8000 |
| mutation_rate | 0,1200 |
| ridge_lambda | 0,0010 |
| adapt_policy | detector |
| fitness_mode | manuscript |
| fitness_weights | [0.4, 0.4, 0.1, 0.1] |
| warm_fraction | 0,5000 |
| ph_delta | 0,0500 |
| ph_lambda | 1,0000 |
| ph_min_obs | 2 |
| saw_weights | nan |
| recovery_tolerance | 0,1000 |
| recovery_consecutive | 2 |
| scenarios | stationary, gradual_drift, sudden_shift, nonlinear_noise |

## T2_kinerja

| Skenario | Model | NRMSE | NRMSE SD | NDCG@k | NDCG@k SD | Spearman | Spearman SD |
|---|---|---|---|---|---|---|---|
| stationary | SAW | 0,0328 | 0,0007 | 0,9998 | 0,0000 | 0,9992 | 0,0001 |
| stationary | WP | 0,1167 | 0,0053 | 0,9960 | 0,0004 | 0,9492 | 0,0034 |
| stationary | Ridge-Linear (adaptive) | 0,0092 | 0,0002 | 0,9998 | 0,0000 | 0,9992 | 0,0001 |
| stationary | ANFIS-standard | 0,0074 | 0,0003 | 0,9998 | 0,0000 | 0,9990 | 0,0001 |
| stationary | Adaptive ANFIS | 0,0072 | 0,0003 | 0,9998 | 0,0000 | 0,9991 | 0,0001 |
| stationary | GA-ANFIS-static | 0,0070 | 0,0003 | 0,9998 | 0,0000 | 0,9991 | 0,0001 |
| stationary | Adaptive GA-ANFIS | 0,0069 | 0,0003 | 0,9998 | 0,0000 | 0,9991 | 0,0001 |
| gradual_drift | SAW | 0,0887 | 0,0037 | 0,9848 | 0,0023 | 0,9500 | 0,0030 |
| gradual_drift | WP | 0,1511 | 0,0060 | 0,9825 | 0,0023 | 0,9154 | 0,0044 |
| gradual_drift | Ridge-Linear (adaptive) | 0,0214 | 0,0009 | 0,9990 | 0,0002 | 0,9945 | 0,0003 |
| gradual_drift | ANFIS-standard | 0,0414 | 0,0025 | 0,9946 | 0,0010 | 0,9694 | 0,0021 |
| gradual_drift | Adaptive ANFIS | 0,0136 | 0,0007 | 0,9994 | 0,0001 | 0,9970 | 0,0002 |
| gradual_drift | GA-ANFIS-static | 0,0411 | 0,0024 | 0,9947 | 0,0010 | 0,9695 | 0,0022 |
| gradual_drift | Adaptive GA-ANFIS | 0,0134 | 0,0007 | 0,9995 | 0,0001 | 0,9970 | 0,0002 |
| sudden_shift | SAW | 0,0924 | 0,0024 | 0,9845 | 0,0014 | 0,9377 | 0,0030 |
| sudden_shift | WP | 0,1533 | 0,0061 | 0,9814 | 0,0030 | 0,9060 | 0,0083 |
| sudden_shift | Ridge-Linear (adaptive) | 0,0291 | 0,0011 | 0,9968 | 0,0004 | 0,9828 | 0,0023 |
| sudden_shift | ANFIS-standard | 0,0536 | 0,0019 | 0,9884 | 0,0012 | 0,9384 | 0,0028 |
| sudden_shift | Adaptive ANFIS | 0,0206 | 0,0010 | 0,9970 | 0,0004 | 0,9857 | 0,0016 |
| sudden_shift | GA-ANFIS-static | 0,0530 | 0,0020 | 0,9882 | 0,0012 | 0,9388 | 0,0030 |
| sudden_shift | Adaptive GA-ANFIS | 0,0212 | 0,0010 | 0,9973 | 0,0003 | 0,9853 | 0,0018 |
| nonlinear_noise | SAW | 0,2436 | 0,0063 | 0,9663 | 0,0042 | 0,8642 | 0,0071 |
| nonlinear_noise | WP | 0,3013 | 0,0070 | 0,9648 | 0,0036 | 0,8542 | 0,0090 |
| nonlinear_noise | Ridge-Linear (adaptive) | 0,0526 | 0,0006 | 0,9938 | 0,0010 | 0,9695 | 0,0019 |
| nonlinear_noise | ANFIS-standard | 0,0326 | 0,0008 | 0,9969 | 0,0007 | 0,9850 | 0,0010 |
| nonlinear_noise | Adaptive ANFIS | 0,0272 | 0,0006 | 0,9979 | 0,0004 | 0,9898 | 0,0005 |
| nonlinear_noise | GA-ANFIS-static | 0,0304 | 0,0007 | 0,9978 | 0,0005 | 0,9866 | 0,0008 |
| nonlinear_noise | Adaptive GA-ANFIS | 0,0251 | 0,0007 | 0,9984 | 0,0003 | 0,9912 | 0,0004 |

## T3_adaptation_gain

| Skenario | static | adaptive | n_reps | ag_mean | ag_ci95_low | ag_ci95_high | ag_pct_mean | ag_pct_sd | p_value |
|---|---|---|---|---|---|---|---|---|---|
| stationary | ANFIS-standard | Adaptive ANFIS | 10 | 0,0002 | 0,0001 | 0,0003 | 3,2101 | 1,7795 | 0,0020 |
| stationary | GA-ANFIS-static | Adaptive GA-ANFIS | 10 | 0,0002 | 0,0001 | 0,0003 | 2,2724 | 1,9427 | 0,0020 |
| gradual_drift | ANFIS-standard | Adaptive ANFIS | 10 | 0,0278 | 0,0264 | 0,0291 | 67,0955 | 0,7001 | 0,0020 |
| gradual_drift | GA-ANFIS-static | Adaptive GA-ANFIS | 10 | 0,0277 | 0,0263 | 0,0290 | 67,2872 | 0,8036 | 0,0020 |
| sudden_shift | ANFIS-standard | Adaptive ANFIS | 10 | 0,0330 | 0,0322 | 0,0339 | 61,6301 | 0,9100 | 0,0020 |
| sudden_shift | GA-ANFIS-static | Adaptive GA-ANFIS | 10 | 0,0318 | 0,0308 | 0,0327 | 59,9469 | 1,1660 | 0,0020 |
| nonlinear_noise | ANFIS-standard | Adaptive ANFIS | 10 | 0,0054 | 0,0050 | 0,0058 | 16,4358 | 1,4253 | 0,0020 |
| nonlinear_noise | GA-ANFIS-static | Adaptive GA-ANFIS | 10 | 0,0053 | 0,0049 | 0,0058 | 17,5047 | 1,8510 | 0,0020 |

## T4_perbandingan_nrmse

| scenario | model | baseline | mean_difference | ci95_low | ci95_high | rel_diff_pct | wins | ties | losses | p_value | holm_p_value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stationary | Adaptive GA-ANFIS | ANFIS-standard | -0,0006 | -0,0007 | -0,0004 | -7,5968 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | Adaptive GA-ANFIS | Adaptive ANFIS | -0,0003 | -0,0004 | -0,0003 | -4,5199 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | Adaptive GA-ANFIS | GA-ANFIS-static | -0,0002 | -0,0003 | -0,0001 | -2,2840 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | -0,0024 | -0,0026 | -0,0021 | -25,5587 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | Adaptive GA-ANFIS | SAW | -0,0259 | -0,0263 | -0,0254 | -78,9966 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | Adaptive GA-ANFIS | WP | -0,1099 | -0,1136 | -0,1061 | -94,1075 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | Adaptive ANFIS | ANFIS-standard | -0,0002 | -0,0003 | -0,0001 | -3,2226 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | GA-ANFIS-static | ANFIS-standard | -0,0004 | -0,0005 | -0,0003 | -5,4371 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | Adaptive GA-ANFIS | ANFIS-standard | -0,0280 | -0,0293 | -0,0266 | -67,5591 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | Adaptive GA-ANFIS | Adaptive ANFIS | -0,0002 | -0,0003 | -0,0001 | -1,3318 | 9 | 0 | 1 | 0,0039 | 0,0156 |
| gradual_drift | Adaptive GA-ANFIS | GA-ANFIS-static | -0,0277 | -0,0290 | -0,0263 | -67,3112 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | -0,0080 | -0,0083 | -0,0076 | -37,1877 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | Adaptive GA-ANFIS | SAW | -0,0753 | -0,0777 | -0,0729 | -84,8676 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | Adaptive GA-ANFIS | WP | -0,1377 | -0,1415 | -0,1338 | -91,1124 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | Adaptive ANFIS | ANFIS-standard | -0,0278 | -0,0291 | -0,0264 | -67,1212 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | GA-ANFIS-static | ANFIS-standard | -0,0003 | -0,0006 | -0,0000 | -0,7584 | 9 | 0 | 1 | 0,0332 | 0,0332 |
| sudden_shift | Adaptive GA-ANFIS | ANFIS-standard | -0,0324 | -0,0333 | -0,0314 | -60,4002 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0007 | 0,0005 | 0,0009 | 3,1892 | 0 | 0 | 10 | 0,0020 | 0,0156 |
| sudden_shift | Adaptive GA-ANFIS | GA-ANFIS-static | -0,0318 | -0,0327 | -0,0308 | -59,9480 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | -0,0079 | -0,0082 | -0,0076 | -27,1610 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | Adaptive GA-ANFIS | SAW | -0,0712 | -0,0727 | -0,0696 | -77,0319 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | Adaptive GA-ANFIS | WP | -0,1321 | -0,1361 | -0,1281 | -86,1571 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | Adaptive ANFIS | ANFIS-standard | -0,0330 | -0,0339 | -0,0322 | -61,6241 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | GA-ANFIS-static | ANFIS-standard | -0,0006 | -0,0009 | -0,0003 | -1,1291 | 9 | 0 | 1 | 0,0039 | 0,0156 |
| nonlinear_noise | Adaptive GA-ANFIS | ANFIS-standard | -0,0075 | -0,0079 | -0,0071 | -23,0086 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | Adaptive GA-ANFIS | Adaptive ANFIS | -0,0021 | -0,0024 | -0,0019 | -7,8483 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | Adaptive GA-ANFIS | GA-ANFIS-static | -0,0053 | -0,0058 | -0,0049 | -17,5175 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | -0,0275 | -0,0279 | -0,0270 | -52,2491 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | Adaptive GA-ANFIS | SAW | -0,2185 | -0,2228 | -0,2141 | -89,6917 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | Adaptive GA-ANFIS | WP | -0,2762 | -0,2809 | -0,2714 | -91,6651 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | Adaptive ANFIS | ANFIS-standard | -0,0054 | -0,0058 | -0,0050 | -16,4515 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | GA-ANFIS-static | ANFIS-standard | -0,0022 | -0,0024 | -0,0020 | -6,6573 | 10 | 0 | 0 | 0,0020 | 0,0156 |

## T5_perbandingan_ranking

| scenario | metric | model | baseline | mean_difference | ci95_low | ci95_high | wins | ties | losses | p_value | holm_p_value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stationary | ndcg_at_k | Adaptive GA-ANFIS | ANFIS-standard | 0,0000 | -0,0000 | 0,0001 | 7 | 0 | 3 | 0,2461 | 0,9844 |
| stationary | ndcg_at_k | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0000 | -0,0000 | 0,0000 | 8 | 0 | 2 | 0,1699 | 0,8496 |
| stationary | ndcg_at_k | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0000 | -0,0000 | 0,0000 | 5 | 0 | 5 | 0,6602 | 1,0000 |
| stationary | ndcg_at_k | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | -0,0000 | -0,0001 | -0,0000 | 1 | 0 | 9 | 0,0156 | 0,1094 |
| stationary | ndcg_at_k | Adaptive GA-ANFIS | SAW | -0,0000 | -0,0001 | -0,0000 | 2 | 0 | 8 | 0,0176 | 0,1094 |
| stationary | ndcg_at_k | Adaptive GA-ANFIS | WP | 0,0038 | 0,0035 | 0,0041 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | ndcg_at_k | Adaptive ANFIS | ANFIS-standard | 0,0000 | -0,0000 | 0,0000 | 5 | 0 | 5 | 0,6738 | 1,0000 |
| stationary | ndcg_at_k | GA-ANFIS-static | ANFIS-standard | 0,0000 | -0,0000 | 0,0001 | 7 | 0 | 3 | 0,3867 | 1,0000 |
| stationary | spearman | Adaptive GA-ANFIS | ANFIS-standard | 0,0001 | 0,0001 | 0,0002 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | spearman | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0001 | 0,0001 | 0,0001 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | spearman | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0000 | 0,0000 | 0,0001 | 9 | 0 | 1 | 0,0039 | 0,0156 |
| stationary | spearman | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | -0,0000 | -0,0001 | -0,0000 | 0 | 0 | 10 | 0,0020 | 0,0156 |
| stationary | spearman | Adaptive GA-ANFIS | SAW | -0,0001 | -0,0001 | -0,0000 | 0 | 0 | 10 | 0,0020 | 0,0156 |
| stationary | spearman | Adaptive GA-ANFIS | WP | 0,0499 | 0,0475 | 0,0523 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | spearman | Adaptive ANFIS | ANFIS-standard | 0,0001 | 0,0000 | 0,0001 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| stationary | spearman | GA-ANFIS-static | ANFIS-standard | 0,0001 | 0,0001 | 0,0001 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | Adaptive GA-ANFIS | ANFIS-standard | 0,0048 | 0,0041 | 0,0056 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0001 | 0,0000 | 0,0002 | 8 | 0 | 2 | 0,0137 | 0,0273 |
| gradual_drift | ndcg_at_k | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0047 | 0,0040 | 0,0055 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | 0,0005 | 0,0004 | 0,0006 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | Adaptive GA-ANFIS | SAW | 0,0146 | 0,0130 | 0,0162 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | Adaptive GA-ANFIS | WP | 0,0170 | 0,0154 | 0,0185 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | Adaptive ANFIS | ANFIS-standard | 0,0047 | 0,0040 | 0,0055 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | ndcg_at_k | GA-ANFIS-static | ANFIS-standard | 0,0001 | -0,0004 | 0,0006 | 8 | 0 | 2 | 0,6895 | 0,6895 |
| gradual_drift | spearman | Adaptive GA-ANFIS | ANFIS-standard | 0,0276 | 0,0262 | 0,0291 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | spearman | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0001 | 0,0000 | 0,0001 | 8 | 0 | 2 | 0,0078 | 0,0156 |
| gradual_drift | spearman | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0275 | 0,0260 | 0,0290 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | spearman | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | 0,0025 | 0,0024 | 0,0026 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | spearman | Adaptive GA-ANFIS | SAW | 0,0471 | 0,0449 | 0,0492 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | spearman | Adaptive GA-ANFIS | WP | 0,0816 | 0,0785 | 0,0847 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | spearman | Adaptive ANFIS | ANFIS-standard | 0,0276 | 0,0261 | 0,0290 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| gradual_drift | spearman | GA-ANFIS-static | ANFIS-standard | 0,0001 | -0,0005 | 0,0007 | 7 | 0 | 3 | 0,6699 | 0,6699 |
| sudden_shift | ndcg_at_k | Adaptive GA-ANFIS | ANFIS-standard | 0,0089 | 0,0081 | 0,0097 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | ndcg_at_k | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0003 | 0,0000 | 0,0006 | 8 | 0 | 2 | 0,0488 | 0,0977 |
| sudden_shift | ndcg_at_k | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0091 | 0,0083 | 0,0100 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | ndcg_at_k | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | 0,0006 | 0,0004 | 0,0008 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | ndcg_at_k | Adaptive GA-ANFIS | SAW | 0,0128 | 0,0118 | 0,0139 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | ndcg_at_k | Adaptive GA-ANFIS | WP | 0,0159 | 0,0137 | 0,0181 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | ndcg_at_k | Adaptive ANFIS | ANFIS-standard | 0,0086 | 0,0077 | 0,0095 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | ndcg_at_k | GA-ANFIS-static | ANFIS-standard | -0,0002 | -0,0005 | 0,0001 | 3 | 0 | 7 | 0,1094 | 0,1094 |
| sudden_shift | spearman | Adaptive GA-ANFIS | ANFIS-standard | 0,0469 | 0,0455 | 0,0484 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | spearman | Adaptive GA-ANFIS | Adaptive ANFIS | -0,0004 | -0,0007 | -0,0002 | 1 | 0 | 9 | 0,0039 | 0,0156 |
| sudden_shift | spearman | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0465 | 0,0450 | 0,0480 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | spearman | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | 0,0025 | 0,0020 | 0,0029 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | spearman | Adaptive GA-ANFIS | SAW | 0,0476 | 0,0457 | 0,0495 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | spearman | Adaptive GA-ANFIS | WP | 0,0793 | 0,0740 | 0,0845 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | spearman | Adaptive ANFIS | ANFIS-standard | 0,0474 | 0,0459 | 0,0489 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| sudden_shift | spearman | GA-ANFIS-static | ANFIS-standard | 0,0004 | -0,0001 | 0,0009 | 8 | 0 | 2 | 0,0977 | 0,0977 |
| nonlinear_noise | ndcg_at_k | Adaptive GA-ANFIS | ANFIS-standard | 0,0015 | 0,0010 | 0,0019 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | ndcg_at_k | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0005 | 0,0003 | 0,0008 | 9 | 0 | 1 | 0,0039 | 0,0156 |
| nonlinear_noise | ndcg_at_k | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0006 | 0,0003 | 0,0009 | 8 | 0 | 2 | 0,0078 | 0,0156 |
| nonlinear_noise | ndcg_at_k | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | 0,0046 | 0,0039 | 0,0053 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | ndcg_at_k | Adaptive GA-ANFIS | SAW | 0,0322 | 0,0291 | 0,0352 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | ndcg_at_k | Adaptive GA-ANFIS | WP | 0,0337 | 0,0311 | 0,0363 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | ndcg_at_k | Adaptive ANFIS | ANFIS-standard | 0,0010 | 0,0006 | 0,0013 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | ndcg_at_k | GA-ANFIS-static | ANFIS-standard | 0,0009 | 0,0007 | 0,0011 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive GA-ANFIS | ANFIS-standard | 0,0062 | 0,0057 | 0,0067 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive GA-ANFIS | Adaptive ANFIS | 0,0014 | 0,0013 | 0,0015 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive GA-ANFIS | GA-ANFIS-static | 0,0046 | 0,0042 | 0,0050 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive GA-ANFIS | Ridge-Linear (adaptive) | 0,0217 | 0,0205 | 0,0229 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive GA-ANFIS | SAW | 0,1270 | 0,1220 | 0,1320 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive GA-ANFIS | WP | 0,1370 | 0,1307 | 0,1434 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | Adaptive ANFIS | ANFIS-standard | 0,0048 | 0,0044 | 0,0052 | 10 | 0 | 0 | 0,0020 | 0,0156 |
| nonlinear_noise | spearman | GA-ANFIS-static | ANFIS-standard | 0,0016 | 0,0015 | 0,0018 | 10 | 0 | 0 | 0,0020 | 0,0156 |

## T6_recovery

| scenario | model | n | n_degraded | n_recovered_of_degraded | recovery_median | pre_shift_nrmse | peak_post_nrmse |
|---|---|---|---|---|---|---|---|
| sudden_shift | ANFIS-standard | 10 | 10 | 0 | - | 0,0072 | 0,0940 |
| sudden_shift | Adaptive ANFIS | 10 | 10 | 10 | 5,5000 | 0,0068 | 0,0875 |
| sudden_shift | Adaptive GA-ANFIS | 10 | 10 | 0 | - | 0,0059 | 0,0874 |
| sudden_shift | GA-ANFIS-static | 10 | 10 | 0 | - | 0,0063 | 0,0936 |
| sudden_shift | Ridge-Linear (adaptive) | 10 | 10 | 10 | 5,0000 | 0,0185 | 0,0882 |
| sudden_shift | SAW | 10 | 4 | 3 | 3,0000 | 0,0883 | 0,1035 |
| sudden_shift | WP | 10 | 2 | 2 | 2,0000 | 0,1567 | 0,1697 |

## T7_biaya_komputasi

| Skenario | Model | Total waktu latih per replikasi (s) | Total waktu prediksi per replikasi (s) |
|---|---|---|---|
| gradual_drift | ANFIS-standard | 0,0266 | 0,0069 |
| gradual_drift | Adaptive ANFIS | 0,4664 | 0,0053 |
| gradual_drift | Adaptive GA-ANFIS | 18,9019 | 0,0051 |
| gradual_drift | GA-ANFIS-static | 18,6578 | 0,0057 |
| gradual_drift | Ridge-Linear (adaptive) | 0,0026 | 0,0005 |
| gradual_drift | SAW | 0,0000 | 0,0007 |
| gradual_drift | WP | 0,0000 | 0,0007 |
| nonlinear_noise | ANFIS-standard | 0,0311 | 0,0074 |
| nonlinear_noise | Adaptive ANFIS | 0,4564 | 0,0057 |
| nonlinear_noise | Adaptive GA-ANFIS | 27,0766 | 0,0055 |
| nonlinear_noise | GA-ANFIS-static | 20,7268 | 0,0062 |
| nonlinear_noise | Ridge-Linear (adaptive) | 0,0028 | 0,0005 |
| nonlinear_noise | SAW | 0,0000 | 0,0007 |
| nonlinear_noise | WP | 0,0000 | 0,0008 |
| stationary | ANFIS-standard | 0,0353 | 0,0067 |
| stationary | Adaptive ANFIS | 0,4618 | 0,0051 |
| stationary | Adaptive GA-ANFIS | 18,4266 | 0,0049 |
| stationary | GA-ANFIS-static | 18,1197 | 0,0055 |
| stationary | Ridge-Linear (adaptive) | 0,0026 | 0,0004 |
| stationary | SAW | 0,0000 | 0,0006 |
| stationary | WP | 0,0000 | 0,0007 |
| sudden_shift | ANFIS-standard | 0,0303 | 0,0069 |
| sudden_shift | Adaptive ANFIS | 0,4561 | 0,0053 |
| sudden_shift | Adaptive GA-ANFIS | 41,8159 | 0,0051 |
| sudden_shift | GA-ANFIS-static | 18,2158 | 0,0057 |
| sudden_shift | Ridge-Linear (adaptive) | 0,0026 | 0,0005 |
| sudden_shift | SAW | 0,0000 | 0,0007 |
| sudden_shift | WP | 0,0000 | 0,0007 |
