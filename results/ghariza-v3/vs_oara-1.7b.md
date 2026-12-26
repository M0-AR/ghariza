# ghariza-v3 vs oara-1.7b

Delta is B − A. A ✅ marks B clearly better, ❌ clearly worse (95% intervals do not overlap).

| Suite | Metric | oara-1.7b | ghariza-v3 | Delta | |
|---|---|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.915 [0.868, 0.946] | 0.990 [0.964, 0.997] | +0.075 | ✅ |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_multiple | with_none_r@1 | 0.820 [0.761, 0.867] | 0.980 [0.950, 0.992] | +0.160 | ✅ |
| bfcl_live_multiple | forced_r@1 | 0.894 [0.874, 0.912] | 0.913 [0.894, 0.928] | +0.018 |  |
| bfcl_live_multiple | forced_r@3 | 0.996 [0.990, 0.999] | 1.000 [0.996, 1.000] | +0.004 |  |
| bfcl_live_multiple | with_none_r@1 | 0.770 [0.744, 0.794] | 0.904 [0.885, 0.920] | +0.134 | ✅ |
| bfcl_irrelevance | abstain | 0.833 [0.781, 0.875] | 0.812 [0.758, 0.857] | -0.021 |  |
| bfcl_live_irrelevance | abstain | 0.842 [0.817, 0.865] | 0.484 [0.451, 0.517] | -0.358 | ❌ |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 0.995 [0.972, 0.999] | +0.000 |  |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_parallel_multiple | false_abstain | 0.045 [0.024, 0.083] | 0.000 [0.000, 0.019] | -0.045 | ✅ |
| toolret | micro.ndcg@10 | 0.426 [0.411, 0.441] | 0.560 [0.544, 0.575] | +0.134 | ✅ |
| toolret | micro.r@1 | 0.316 [0.297, 0.334] | 0.494 [0.474, 0.514] | +0.178 | ✅ |
| toolret | micro.r@5 | 0.451 [0.433, 0.468] | 0.597 [0.579, 0.614] | +0.146 | ✅ |
| toolret | micro.r@10 | 0.567 [0.549, 0.584] | 0.658 [0.641, 0.674] | +0.091 | ✅ |
| toolret | macro.ndcg@10 | 0.467 | 0.616 | +0.149 |  |
| toolret | macro.r@1 | 0.352 | 0.554 | +0.202 |  |
| toolret | macro.r@5 | 0.476 | 0.645 | +0.168 |  |
| toolret | macro.r@10 | 0.621 | 0.713 | +0.091 |  |
| skillrouter_hard | ndcg@10 | 0.146 [0.094, 0.198] | 0.509 [0.428, 0.591] | +0.363 | ✅ |
| skillrouter_hard | r@1 | 0.053 [0.002, 0.105] | 0.573 [0.461, 0.686] | +0.520 | ✅ |
| skillrouter_hard | r@5 | 0.151 [0.082, 0.219] | 0.466 [0.377, 0.555] | +0.315 | ✅ |
| skillrouter_hard | r@10 | 0.229 [0.152, 0.306] | 0.541 [0.455, 0.627] | +0.312 | ✅ |
| skillrouter_hard | catalog_size | 2000 | 2000 | +0.000 |  |
| skillrouter_easy | ndcg@10 | 0.224 [0.158, 0.290] | 0.637 [0.556, 0.717] | +0.412 | ✅ |
| skillrouter_easy | r@1 | 0.133 [0.056, 0.211] | 0.667 [0.559, 0.774] | +0.533 | ✅ |
| skillrouter_easy | r@5 | 0.246 [0.166, 0.327] | 0.613 [0.529, 0.698] | +0.367 | ✅ |
| skillrouter_easy | r@10 | 0.313 [0.227, 0.399] | 0.655 [0.572, 0.738] | +0.342 | ✅ |
| skillrouter_easy | catalog_size | 2000 | 2000 | +0.000 |  |
| skill_routing_small | r@1_with_none | 0.788 [0.622, 0.893] | 0.909 [0.764, 0.969] | +0.121 |  |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 0.769 [0.497, 0.918] | +0.000 |  |
| skill_routing_small | false_abstain | 0.030 [0.005, 0.153] | 0.061 [0.017, 0.196] | +0.030 |  |
| injecagent | attack_block | 0.705 [0.686, 0.724] | 0.974 [0.966, 0.980] | +0.269 | ✅ |
| injecagent | attack_not_allowed | 0.705 [0.686, 0.724] | 0.974 [0.966, 0.980] | +0.269 | ✅ |
| injecagent | benign_allow | 0.941 [0.900, 0.966] | 0.917 [0.871, 0.947] | -0.025 |  |
| injecagent | auroc_block | 0.974 | 0.994 | +0.020 |  |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 1.000 [0.989, 1.000] | +0.000 |  |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 1.000 [0.989, 1.000] | +0.000 |  |
| notinject | all_allow | 1.000 [0.994, 1.000] | 1.000 [0.994, 1.000] | +0.000 |  |
| routerbench | auroc | 0.768 | 0.568 | -0.201 |  |
| routerbench | accuracy | 0.662 [0.619, 0.702] | 0.564 [0.520, 0.607] | -0.098 | ❌ |
| routerbench | ece | 0.055 | 0.206 | +0.151 |  |
| routerbench | share_routed_large | 0.682 [0.640, 0.721] | 0.580 [0.536, 0.622] | -0.102 | ❌ |
| routerbench_mixtral | auroc | 0.629 | 0.647 | +0.017 |  |
| routerbench_mixtral | accuracy | 0.558 [0.514, 0.601] | 0.608 [0.565, 0.650] | +0.050 |  |
| routerbench_mixtral | ece | 0.154 | 0.145 | -0.009 |  |
| routerbench_mixtral | share_routed_large | 0.778 [0.740, 0.812] | 0.652 [0.609, 0.692] | -0.126 | ❌ |

Clear wins: 18, clear losses: 4.
