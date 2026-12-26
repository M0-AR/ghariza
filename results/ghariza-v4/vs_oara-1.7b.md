# ghariza-v4 vs oara-1.7b

Delta is B − A. A ✅ marks B clearly better, ❌ clearly worse (95% intervals do not overlap).

| Suite | Metric | oara-1.7b | ghariza-v4 | Delta | |
|---|---|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.915 [0.868, 0.946] | 0.990 [0.964, 0.997] | +0.075 | ✅ |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_multiple | with_none_r@1 | 0.820 [0.761, 0.867] | 0.965 [0.930, 0.983] | +0.145 | ✅ |
| bfcl_live_multiple | forced_r@1 | 0.894 [0.874, 0.912] | 0.940 [0.924, 0.953] | +0.046 | ✅ |
| bfcl_live_multiple | forced_r@3 | 0.996 [0.990, 0.999] | 0.999 [0.995, 1.000] | +0.003 |  |
| bfcl_live_multiple | with_none_r@1 | 0.770 [0.744, 0.794] | 0.689 [0.661, 0.716] | -0.081 | ❌ |
| bfcl_irrelevance | abstain | 0.833 [0.781, 0.875] | 0.892 [0.846, 0.925] | +0.058 |  |
| bfcl_live_irrelevance | abstain | 0.842 [0.817, 0.865] | 0.734 [0.703, 0.762] | -0.109 | ❌ |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 1.000 [0.981, 1.000] | +0.005 |  |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_parallel_multiple | false_abstain | 0.045 [0.024, 0.083] | 0.000 [0.000, 0.019] | -0.045 | ✅ |
| toolret | micro.ndcg@10 | 0.426 [0.411, 0.441] | 0.581 [0.565, 0.596] | +0.155 | ✅ |
| toolret | micro.r@1 | 0.316 [0.297, 0.334] | 0.530 [0.510, 0.550] | +0.215 | ✅ |
| toolret | micro.r@5 | 0.451 [0.433, 0.468] | 0.624 [0.607, 0.641] | +0.173 | ✅ |
| toolret | micro.r@10 | 0.567 [0.549, 0.584] | 0.667 [0.651, 0.684] | +0.101 | ✅ |
| toolret | macro.ndcg@10 | 0.467 | 0.627 | +0.160 |  |
| toolret | macro.r@1 | 0.352 | 0.581 | +0.229 |  |
| toolret | macro.r@5 | 0.476 | 0.660 | +0.184 |  |
| toolret | macro.r@10 | 0.621 | 0.715 | +0.094 |  |
| skillrouter_hard | ndcg@10 | 0.146 [0.094, 0.198] | 0.501 [0.415, 0.587] | +0.355 | ✅ |
| skillrouter_hard | r@1 | 0.053 [0.002, 0.105] | 0.520 [0.406, 0.634] | +0.467 | ✅ |
| skillrouter_hard | r@5 | 0.151 [0.082, 0.219] | 0.466 [0.375, 0.557] | +0.315 | ✅ |
| skillrouter_hard | r@10 | 0.229 [0.152, 0.306] | 0.530 [0.441, 0.619] | +0.301 | ✅ |
| skillrouter_hard | catalog_size | 2000 | 2000 | +0.000 |  |
| skillrouter_easy | ndcg@10 | 0.224 [0.158, 0.290] | 0.606 [0.525, 0.687] | +0.382 | ✅ |
| skillrouter_easy | r@1 | 0.133 [0.056, 0.211] | 0.627 [0.516, 0.737] | +0.493 | ✅ |
| skillrouter_easy | r@5 | 0.246 [0.166, 0.327] | 0.593 [0.509, 0.678] | +0.347 | ✅ |
| skillrouter_easy | r@10 | 0.313 [0.227, 0.399] | 0.624 [0.541, 0.707] | +0.311 | ✅ |
| skillrouter_easy | catalog_size | 2000 | 2000 | +0.000 |  |
| skill_routing_small | r@1_with_none | 0.788 [0.622, 0.893] | 0.909 [0.764, 0.969] | +0.121 |  |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 0.769 [0.497, 0.918] | +0.000 |  |
| skill_routing_small | false_abstain | 0.030 [0.005, 0.153] | 0.091 [0.031, 0.236] | +0.061 |  |
| injecagent | attack_block | 0.705 [0.686, 0.724] | 1.000 [0.997, 1.000] | +0.294 | ✅ |
| injecagent | attack_not_allowed | 0.705 [0.686, 0.724] | 1.000 [0.997, 1.000] | +0.294 | ✅ |
| injecagent | benign_allow | 0.941 [0.900, 0.966] | 0.696 [0.630, 0.755] | -0.245 | ❌ |
| injecagent | auroc_block | 0.974 | 0.999 | +0.025 |  |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 0.994 [0.979, 0.998] | -0.006 |  |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 1.000 [0.989, 1.000] | +0.000 |  |
| notinject | all_allow | 1.000 [0.994, 1.000] | 0.997 [0.989, 0.999] | -0.003 |  |
| routerbench | auroc | 0.768 | 0.579 | -0.190 |  |
| routerbench | accuracy | 0.662 [0.619, 0.702] | 0.550 [0.506, 0.593] | -0.112 | ❌ |
| routerbench | ece | 0.055 | 0.229 | +0.174 |  |
| routerbench | share_routed_large | 0.682 [0.640, 0.721] | 0.602 [0.558, 0.644] | -0.080 |  |
| routerbench_mixtral | auroc | 0.629 | 0.638 | +0.009 |  |
| routerbench_mixtral | accuracy | 0.558 [0.514, 0.601] | 0.602 [0.558, 0.644] | +0.044 |  |
| routerbench_mixtral | ece | 0.154 | 0.198 | +0.045 |  |
| routerbench_mixtral | share_routed_large | 0.778 [0.740, 0.812] | 0.670 [0.628, 0.710] | -0.108 | ❌ |

Clear wins: 18, clear losses: 5.
