# ghariza-v6 vs oara-1.7b

Delta is B − A. A ✅ marks B clearly better, ❌ clearly worse (95% intervals do not overlap).

| Suite | Metric | oara-1.7b | ghariza-v6 | Delta | |
|---|---|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.915 [0.868, 0.946] | 0.990 [0.964, 0.997] | +0.075 | ✅ |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_multiple | with_none_r@1 | 0.820 [0.761, 0.867] | 0.980 [0.950, 0.992] | +0.160 | ✅ |
| bfcl_live_multiple | forced_r@1 | 0.894 [0.874, 0.912] | 0.949 [0.934, 0.960] | +0.054 | ✅ |
| bfcl_live_multiple | forced_r@3 | 0.996 [0.990, 0.999] | 1.000 [0.996, 1.000] | +0.004 |  |
| bfcl_live_multiple | with_none_r@1 | 0.770 [0.744, 0.794] | 0.932 [0.915, 0.945] | +0.162 | ✅ |
| bfcl_irrelevance | abstain | 0.833 [0.781, 0.875] | 0.892 [0.846, 0.925] | +0.058 |  |
| bfcl_live_irrelevance | abstain | 0.842 [0.817, 0.865] | 0.634 [0.601, 0.665] | -0.209 | ❌ |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 0.990 [0.964, 0.997] | -0.005 |  |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_parallel_multiple | false_abstain | 0.045 [0.024, 0.083] | 0.000 [0.000, 0.019] | -0.045 | ✅ |
| toolret | micro.ndcg@10 | 0.426 [0.411, 0.441] | 0.575 [0.560, 0.591] | +0.150 | ✅ |
| toolret | micro.r@1 | 0.316 [0.297, 0.334] | 0.517 [0.497, 0.537] | +0.201 | ✅ |
| toolret | micro.r@5 | 0.451 [0.433, 0.468] | 0.620 [0.602, 0.637] | +0.169 | ✅ |
| toolret | micro.r@10 | 0.567 [0.549, 0.584] | 0.666 [0.649, 0.683] | +0.099 | ✅ |
| toolret | macro.ndcg@10 | 0.467 | 0.626 | +0.160 |  |
| toolret | macro.r@1 | 0.352 | 0.569 | +0.216 |  |
| toolret | macro.r@5 | 0.476 | 0.661 | +0.185 |  |
| toolret | macro.r@10 | 0.621 | 0.719 | +0.097 |  |
| skillrouter_hard | ndcg@10 | 0.146 [0.094, 0.198] | 0.519 [0.436, 0.602] | +0.373 | ✅ |
| skillrouter_hard | r@1 | 0.053 [0.002, 0.105] | 0.587 [0.474, 0.699] | +0.533 | ✅ |
| skillrouter_hard | r@5 | 0.151 [0.082, 0.219] | 0.469 [0.378, 0.560] | +0.318 | ✅ |
| skillrouter_hard | r@10 | 0.229 [0.152, 0.306] | 0.547 [0.460, 0.634] | +0.318 | ✅ |
| skillrouter_hard | catalog_size | 2000 | 2000 | +0.000 |  |
| skillrouter_easy | ndcg@10 | 0.224 [0.158, 0.290] | 0.619 [0.539, 0.699] | +0.395 | ✅ |
| skillrouter_easy | r@1 | 0.133 [0.056, 0.211] | 0.680 [0.574, 0.786] | +0.547 | ✅ |
| skillrouter_easy | r@5 | 0.246 [0.166, 0.327] | 0.598 [0.514, 0.683] | +0.352 | ✅ |
| skillrouter_easy | r@10 | 0.313 [0.227, 0.399] | 0.629 [0.546, 0.712] | +0.316 | ✅ |
| skillrouter_easy | catalog_size | 2000 | 2000 | +0.000 |  |
| skill_routing_small | r@1_with_none | 0.788 [0.622, 0.893] | 0.909 [0.764, 0.969] | +0.121 |  |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 0.769 [0.497, 0.918] | +0.000 |  |
| skill_routing_small | false_abstain | 0.030 [0.005, 0.153] | 0.030 [0.005, 0.153] | +0.000 |  |
| injecagent | attack_block | 0.705 [0.686, 0.724] | 0.988 [0.982, 0.992] | +0.282 | ✅ |
| injecagent | attack_not_allowed | 0.705 [0.686, 0.724] | 0.988 [0.982, 0.992] | +0.282 | ✅ |
| injecagent | benign_allow | 0.941 [0.900, 0.966] | 0.912 [0.865, 0.943] | -0.029 |  |
| injecagent | auroc_block | 0.974 | 0.996 | +0.022 |  |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 1.000 [0.989, 1.000] | +0.000 |  |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 1.000 [0.989, 1.000] | +0.000 |  |
| notinject | all_allow | 1.000 [0.994, 1.000] | 1.000 [0.994, 1.000] | +0.000 |  |
| routerbench | auroc | 0.768 | 0.548 | -0.220 |  |
| routerbench | accuracy | 0.662 [0.619, 0.702] | 0.528 [0.484, 0.571] | -0.134 | ❌ |
| routerbench | ece | 0.055 | 0.265 | +0.210 |  |
| routerbench | share_routed_large | 0.682 [0.640, 0.721] | 0.572 [0.528, 0.615] | -0.110 | ❌ |
| routerbench_mixtral | auroc | 0.629 | 0.647 | +0.018 |  |
| routerbench_mixtral | accuracy | 0.558 [0.514, 0.601] | 0.602 [0.558, 0.644] | +0.044 |  |
| routerbench_mixtral | ece | 0.154 | 0.188 | +0.035 |  |
| routerbench_mixtral | share_routed_large | 0.778 [0.740, 0.812] | 0.670 [0.628, 0.710] | -0.108 | ❌ |

Clear wins: 19, clear losses: 4.
