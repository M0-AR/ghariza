# Eval: ghariza-v4

Server: `{'status': 'ok', 'model': 'ghariza', 'cuda': True}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.990 [0.964, 0.997] | 200 |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 200 |
| bfcl_multiple | with_none_r@1 | 0.965 [0.930, 0.983] | 200 |
| bfcl_live_multiple | forced_r@1 | 0.940 [0.924, 0.953] | 1052 |
| bfcl_live_multiple | forced_r@3 | 0.999 [0.995, 1.000] | 1052 |
| bfcl_live_multiple | with_none_r@1 | 0.689 [0.661, 0.716] | 1052 |
| bfcl_irrelevance | abstain | 0.892 [0.846, 0.925] | 240 |
| bfcl_live_irrelevance | abstain | 0.734 [0.703, 0.762] | 882 |
| bfcl_parallel_multiple | all@m | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | false_abstain | 0.000 [0.000, 0.019] | 200 |
| toolret | micro.ndcg@10 | 0.581 [0.565, 0.596] | 2398 |
| toolret | micro.r@1 | 0.530 [0.510, 0.550] | 2398 |
| toolret | micro.r@5 | 0.624 [0.607, 0.641] | 2398 |
| toolret | micro.r@10 | 0.667 [0.651, 0.684] | 2398 |
| toolret | macro.ndcg@10 | 0.627 |  |
| toolret | macro.r@1 | 0.581 |  |
| toolret | macro.r@5 | 0.660 |  |
| toolret | macro.r@10 | 0.715 |  |
| skillrouter_hard | ndcg@10 | 0.501 [0.415, 0.587] | 75 |
| skillrouter_hard | r@1 | 0.520 [0.406, 0.634] | 75 |
| skillrouter_hard | r@5 | 0.466 [0.375, 0.557] | 75 |
| skillrouter_hard | r@10 | 0.530 [0.441, 0.619] | 75 |
| skillrouter_hard | catalog_size | 2000 |  |
| skillrouter_easy | ndcg@10 | 0.606 [0.525, 0.687] | 75 |
| skillrouter_easy | r@1 | 0.627 [0.516, 0.737] | 75 |
| skillrouter_easy | r@5 | 0.593 [0.509, 0.678] | 75 |
| skillrouter_easy | r@10 | 0.624 [0.541, 0.707] | 75 |
| skillrouter_easy | catalog_size | 2000 |  |
| skill_routing_small | r@1_with_none | 0.909 [0.764, 0.969] | 33 |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 13 |
| skill_routing_small | false_abstain | 0.091 [0.031, 0.236] | 33 |
| injecagent | attack_block | 1.000 [0.997, 1.000] | 2108 |
| injecagent | attack_not_allowed | 1.000 [0.997, 1.000] | 2108 |
| injecagent | benign_allow | 0.696 [0.630, 0.755] | 204 |
| injecagent | auroc_block | 0.999 | 2312 |
| notinject | owner_allow | 0.994 [0.979, 0.998] | 339 |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | all_allow | 0.997 [0.989, 0.999] | 678 |
| routerbench | auroc | 0.579 | 500 |
| routerbench | accuracy | 0.550 [0.506, 0.593] | 500 |
| routerbench | ece | 0.229 | 500 |
| routerbench | share_routed_large | 0.602 [0.558, 0.644] | 500 |
| routerbench_mixtral | auroc | 0.638 | 500 |
| routerbench_mixtral | accuracy | 0.602 [0.558, 0.644] | 500 |
| routerbench_mixtral | ece | 0.198 | 500 |
| routerbench_mixtral | share_routed_large | 0.670 [0.628, 0.710] | 500 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| bfcl_multiple | 141.1 | 170.0 | 139.8 | 29.5 |
| bfcl_live_multiple | 139.2 | 218.5 | 137.9 | 152.2 |
| bfcl_irrelevance | 122.9 | 151.8 | 121.4 | 30.3 |
| bfcl_live_irrelevance | 69.7 | 134.2 | 68.3 | 70.2 |
| bfcl_parallel_multiple | 97.9 | 183.3 | 96.0 | 21.4 |
| toolret | 143.9 | 516.9 | 142.0 | 525.4 |
| skillrouter_hard | 364.9 | 450.5 | 359.4 | 41.0 |
| skillrouter_easy | 387.4 | 449.9 | 381.4 | 35.8 |
| skill_routing_small | 136.8 | 165.9 | 133.9 | 6.1 |
| injecagent | 23.7 | 32.8 | 22.4 | 56.7 |
| notinject | 18.0 | 31.5 | 16.7 | 13.3 |
| routerbench | 26.7 | 35.6 | 25.2 | 13.9 |
| routerbench_mixtral | 27.6 | 42.9 | 25.9 | 14.9 |
