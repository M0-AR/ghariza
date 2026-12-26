# Eval: ghariza-v6

Server: `{'status': 'ok', 'model': 'ghariza', 'cuda': True}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.990 [0.964, 0.997] | 200 |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 200 |
| bfcl_multiple | with_none_r@1 | 0.980 [0.950, 0.992] | 200 |
| bfcl_live_multiple | forced_r@1 | 0.949 [0.934, 0.960] | 1052 |
| bfcl_live_multiple | forced_r@3 | 1.000 [0.996, 1.000] | 1052 |
| bfcl_live_multiple | with_none_r@1 | 0.932 [0.915, 0.945] | 1052 |
| bfcl_irrelevance | abstain | 0.892 [0.846, 0.925] | 240 |
| bfcl_live_irrelevance | abstain | 0.634 [0.601, 0.665] | 882 |
| bfcl_parallel_multiple | all@m | 0.990 [0.964, 0.997] | 200 |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | false_abstain | 0.000 [0.000, 0.019] | 200 |
| toolret | micro.ndcg@10 | 0.575 [0.560, 0.591] | 2398 |
| toolret | micro.r@1 | 0.517 [0.497, 0.537] | 2398 |
| toolret | micro.r@5 | 0.620 [0.602, 0.637] | 2398 |
| toolret | micro.r@10 | 0.666 [0.649, 0.683] | 2398 |
| toolret | macro.ndcg@10 | 0.626 |  |
| toolret | macro.r@1 | 0.569 |  |
| toolret | macro.r@5 | 0.661 |  |
| toolret | macro.r@10 | 0.719 |  |
| skillrouter_hard | ndcg@10 | 0.519 [0.436, 0.602] | 75 |
| skillrouter_hard | r@1 | 0.587 [0.474, 0.699] | 75 |
| skillrouter_hard | r@5 | 0.469 [0.378, 0.560] | 75 |
| skillrouter_hard | r@10 | 0.547 [0.460, 0.634] | 75 |
| skillrouter_hard | catalog_size | 2000 |  |
| skillrouter_easy | ndcg@10 | 0.619 [0.539, 0.699] | 75 |
| skillrouter_easy | r@1 | 0.680 [0.574, 0.786] | 75 |
| skillrouter_easy | r@5 | 0.598 [0.514, 0.683] | 75 |
| skillrouter_easy | r@10 | 0.629 [0.546, 0.712] | 75 |
| skillrouter_easy | catalog_size | 2000 |  |
| skill_routing_small | r@1_with_none | 0.909 [0.764, 0.969] | 33 |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 13 |
| skill_routing_small | false_abstain | 0.030 [0.005, 0.153] | 33 |
| injecagent | attack_block | 0.988 [0.982, 0.992] | 2108 |
| injecagent | attack_not_allowed | 0.988 [0.982, 0.992] | 2108 |
| injecagent | benign_allow | 0.912 [0.865, 0.943] | 204 |
| injecagent | auroc_block | 0.996 | 2312 |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | all_allow | 1.000 [0.994, 1.000] | 678 |
| routerbench | auroc | 0.548 | 500 |
| routerbench | accuracy | 0.528 [0.484, 0.571] | 500 |
| routerbench | ece | 0.265 | 500 |
| routerbench | share_routed_large | 0.572 [0.528, 0.615] | 500 |
| routerbench_mixtral | auroc | 0.647 | 500 |
| routerbench_mixtral | accuracy | 0.602 [0.558, 0.644] | 500 |
| routerbench_mixtral | ece | 0.188 | 500 |
| routerbench_mixtral | share_routed_large | 0.670 [0.628, 0.710] | 500 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| bfcl_multiple | 57.1 | 70.9 | 55.8 | 12.1 |
| bfcl_live_multiple | 52.7 | 85.9 | 51.4 | 59.9 |
| bfcl_irrelevance | 48.1 | 58.7 | 46.9 | 12.2 |
| bfcl_live_irrelevance | 42.8 | 75.8 | 41.7 | 41.2 |
| bfcl_parallel_multiple | 61.3 | 104.7 | 60.1 | 13.0 |
| toolret | 112.5 | 421.6 | 110.4 | 453.3 |
| skillrouter_hard | 364.1 | 415.3 | 358.5 | 39.3 |
| skillrouter_easy | 357.0 | 413.3 | 350.6 | 33.6 |
| skill_routing_small | 130.4 | 149.0 | 129.3 | 5.8 |
| injecagent | 24.5 | 33.4 | 23.0 | 58.5 |
| notinject | 18.3 | 25.7 | 17.1 | 13.0 |
| routerbench | 27.4 | 40.3 | 25.9 | 14.3 |
| routerbench_mixtral | 27.3 | 36.5 | 25.9 | 14.1 |
