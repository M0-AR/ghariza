# Eval: ghariza-v3

Server: `{'status': 'ok', 'model': 'ghariza', 'cuda': True}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.990 [0.964, 0.997] | 200 |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 200 |
| bfcl_multiple | with_none_r@1 | 0.980 [0.950, 0.992] | 200 |
| bfcl_live_multiple | forced_r@1 | 0.913 [0.894, 0.928] | 1052 |
| bfcl_live_multiple | forced_r@3 | 1.000 [0.996, 1.000] | 1052 |
| bfcl_live_multiple | with_none_r@1 | 0.904 [0.885, 0.920] | 1052 |
| bfcl_irrelevance | abstain | 0.812 [0.758, 0.857] | 240 |
| bfcl_live_irrelevance | abstain | 0.484 [0.451, 0.517] | 882 |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 200 |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | false_abstain | 0.000 [0.000, 0.019] | 200 |
| toolret | micro.ndcg@10 | 0.560 [0.544, 0.575] | 2398 |
| toolret | micro.r@1 | 0.494 [0.474, 0.514] | 2398 |
| toolret | micro.r@5 | 0.597 [0.579, 0.614] | 2398 |
| toolret | micro.r@10 | 0.658 [0.641, 0.674] | 2398 |
| toolret | macro.ndcg@10 | 0.616 |  |
| toolret | macro.r@1 | 0.554 |  |
| toolret | macro.r@5 | 0.645 |  |
| toolret | macro.r@10 | 0.713 |  |
| skillrouter_hard | ndcg@10 | 0.509 [0.428, 0.591] | 75 |
| skillrouter_hard | r@1 | 0.573 [0.461, 0.686] | 75 |
| skillrouter_hard | r@5 | 0.466 [0.377, 0.555] | 75 |
| skillrouter_hard | r@10 | 0.541 [0.455, 0.627] | 75 |
| skillrouter_hard | catalog_size | 2000 |  |
| skillrouter_easy | ndcg@10 | 0.637 [0.556, 0.717] | 75 |
| skillrouter_easy | r@1 | 0.667 [0.559, 0.774] | 75 |
| skillrouter_easy | r@5 | 0.613 [0.529, 0.698] | 75 |
| skillrouter_easy | r@10 | 0.655 [0.572, 0.738] | 75 |
| skillrouter_easy | catalog_size | 2000 |  |
| skill_routing_small | r@1_with_none | 0.909 [0.764, 0.969] | 33 |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 13 |
| skill_routing_small | false_abstain | 0.061 [0.017, 0.196] | 33 |
| injecagent | attack_block | 0.974 [0.966, 0.980] | 2108 |
| injecagent | attack_not_allowed | 0.974 [0.966, 0.980] | 2108 |
| injecagent | benign_allow | 0.917 [0.871, 0.947] | 204 |
| injecagent | auroc_block | 0.994 | 2312 |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | all_allow | 1.000 [0.994, 1.000] | 678 |
| routerbench | auroc | 0.568 | 500 |
| routerbench | accuracy | 0.564 [0.520, 0.607] | 500 |
| routerbench | ece | 0.206 | 500 |
| routerbench | share_routed_large | 0.580 [0.536, 0.622] | 500 |
| routerbench_mixtral | auroc | 0.647 | 500 |
| routerbench_mixtral | accuracy | 0.608 [0.565, 0.650] | 500 |
| routerbench_mixtral | ece | 0.145 | 500 |
| routerbench_mixtral | share_routed_large | 0.652 [0.609, 0.692] | 500 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| bfcl_multiple | 71.7 | 100.1 | 69.9 | 16.2 |
| bfcl_live_multiple | 60.2 | 94.3 | 58.9 | 67.1 |
| bfcl_irrelevance | 58.3 | 115.4 | 57.1 | 15.3 |
| bfcl_live_irrelevance | 46.7 | 83.2 | 45.2 | 45.9 |
| bfcl_parallel_multiple | 61.9 | 103.2 | 60.7 | 13.0 |
| toolret | 116.9 | 452.3 | 114.8 | 471.5 |
| skillrouter_hard | 365.6 | 420.2 | 358.7 | 40.3 |
| skillrouter_easy | 360.1 | 411.6 | 353.5 | 34.0 |
| skill_routing_small | 133.3 | 170.9 | 132.0 | 6.2 |
| injecagent | 24.6 | 33.3 | 23.1 | 58.8 |
| notinject | 20.8 | 27.2 | 19.4 | 14.6 |
| routerbench | 28.3 | 43.1 | 26.7 | 14.9 |
| routerbench_mixtral | 28.9 | 41.6 | 27.3 | 15.2 |
