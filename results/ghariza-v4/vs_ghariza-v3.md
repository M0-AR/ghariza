# ghariza-v4 vs ghariza-v3

Delta is B − A. A ✅ marks B clearly better, ❌ clearly worse (95% intervals do not overlap).

| Suite | Metric | ghariza-v3 | ghariza-v4 | Delta | |
|---|---|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.990 [0.964, 0.997] | 0.990 [0.964, 0.997] | +0.000 |  |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_multiple | with_none_r@1 | 0.980 [0.950, 0.992] | 0.965 [0.930, 0.983] | -0.015 |  |
| bfcl_live_multiple | forced_r@1 | 0.913 [0.894, 0.928] | 0.940 [0.924, 0.953] | +0.028 |  |
| bfcl_live_multiple | forced_r@3 | 1.000 [0.996, 1.000] | 0.999 [0.995, 1.000] | -0.001 |  |
| bfcl_live_multiple | with_none_r@1 | 0.904 [0.885, 0.920] | 0.689 [0.661, 0.716] | -0.215 | ❌ |
| bfcl_irrelevance | abstain | 0.812 [0.758, 0.857] | 0.892 [0.846, 0.925] | +0.079 |  |
| bfcl_live_irrelevance | abstain | 0.484 [0.451, 0.517] | 0.734 [0.703, 0.762] | +0.249 | ✅ |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 1.000 [0.981, 1.000] | +0.005 |  |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 1.000 [0.981, 1.000] | +0.000 |  |
| bfcl_parallel_multiple | false_abstain | 0.000 [0.000, 0.019] | 0.000 [0.000, 0.019] | +0.000 |  |
| toolret | micro.ndcg@10 | 0.560 [0.544, 0.575] | 0.581 [0.565, 0.596] | +0.021 |  |
| toolret | micro.r@1 | 0.494 [0.474, 0.514] | 0.530 [0.510, 0.550] | +0.036 |  |
| toolret | micro.r@5 | 0.597 [0.579, 0.614] | 0.624 [0.607, 0.641] | +0.027 |  |
| toolret | micro.r@10 | 0.658 [0.641, 0.674] | 0.667 [0.651, 0.684] | +0.010 |  |
| toolret | macro.ndcg@10 | 0.616 | 0.627 | +0.010 |  |
| toolret | macro.r@1 | 0.554 | 0.581 | +0.027 |  |
| toolret | macro.r@5 | 0.645 | 0.660 | +0.015 |  |
| toolret | macro.r@10 | 0.713 | 0.715 | +0.003 |  |
| skillrouter_hard | ndcg@10 | 0.509 [0.428, 0.591] | 0.501 [0.415, 0.587] | -0.008 |  |
| skillrouter_hard | r@1 | 0.573 [0.461, 0.686] | 0.520 [0.406, 0.634] | -0.053 |  |
| skillrouter_hard | r@5 | 0.466 [0.377, 0.555] | 0.466 [0.375, 0.557] | +0.000 |  |
| skillrouter_hard | r@10 | 0.541 [0.455, 0.627] | 0.530 [0.441, 0.619] | -0.011 |  |
| skillrouter_hard | catalog_size | 2000 | 2000 | +0.000 |  |
| skillrouter_easy | ndcg@10 | 0.637 [0.556, 0.717] | 0.606 [0.525, 0.687] | -0.030 |  |
| skillrouter_easy | r@1 | 0.667 [0.559, 0.774] | 0.627 [0.516, 0.737] | -0.040 |  |
| skillrouter_easy | r@5 | 0.613 [0.529, 0.698] | 0.593 [0.509, 0.678] | -0.020 |  |
| skillrouter_easy | r@10 | 0.655 [0.572, 0.738] | 0.624 [0.541, 0.707] | -0.031 |  |
| skillrouter_easy | catalog_size | 2000 | 2000 | +0.000 |  |
| skill_routing_small | r@1_with_none | 0.909 [0.764, 0.969] | 0.909 [0.764, 0.969] | +0.000 |  |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 0.769 [0.497, 0.918] | +0.000 |  |
| skill_routing_small | false_abstain | 0.061 [0.017, 0.196] | 0.091 [0.031, 0.236] | +0.030 |  |
| injecagent | attack_block | 0.974 [0.966, 0.980] | 1.000 [0.997, 1.000] | +0.026 | ✅ |
| injecagent | attack_not_allowed | 0.974 [0.966, 0.980] | 1.000 [0.997, 1.000] | +0.026 | ✅ |
| injecagent | benign_allow | 0.917 [0.871, 0.947] | 0.696 [0.630, 0.755] | -0.221 | ❌ |
| injecagent | auroc_block | 0.994 | 0.999 | +0.005 |  |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 0.994 [0.979, 0.998] | -0.006 |  |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 1.000 [0.989, 1.000] | +0.000 |  |
| notinject | all_allow | 1.000 [0.994, 1.000] | 0.997 [0.989, 0.999] | -0.003 |  |
| routerbench | auroc | 0.568 | 0.579 | +0.011 |  |
| routerbench | accuracy | 0.564 [0.520, 0.607] | 0.550 [0.506, 0.593] | -0.014 |  |
| routerbench | ece | 0.206 | 0.229 | +0.024 |  |
| routerbench | share_routed_large | 0.580 [0.536, 0.622] | 0.602 [0.558, 0.644] | +0.022 |  |
| routerbench_mixtral | auroc | 0.647 | 0.638 | -0.009 |  |
| routerbench_mixtral | accuracy | 0.608 [0.565, 0.650] | 0.602 [0.558, 0.644] | -0.006 |  |
| routerbench_mixtral | ece | 0.145 | 0.198 | +0.054 |  |
| routerbench_mixtral | share_routed_large | 0.652 [0.609, 0.692] | 0.670 [0.628, 0.710] | +0.018 |  |

Clear wins: 3, clear losses: 2.
