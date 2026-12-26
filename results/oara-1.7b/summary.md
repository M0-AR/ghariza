# Eval: oara-1.7b

Server: `{'status': 'ok', 'model': 'OAra-Instinct-1.7B', 'device': 'cuda:0'}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.915 [0.868, 0.946] | 200 |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 200 |
| bfcl_multiple | with_none_r@1 | 0.820 [0.761, 0.867] | 200 |
| bfcl_live_multiple | forced_r@1 | 0.894 [0.874, 0.912] | 1052 |
| bfcl_live_multiple | forced_r@3 | 0.996 [0.990, 0.999] | 1052 |
| bfcl_live_multiple | with_none_r@1 | 0.770 [0.744, 0.794] | 1052 |
| bfcl_irrelevance | abstain | 0.833 [0.781, 0.875] | 240 |
| bfcl_live_irrelevance | abstain | 0.842 [0.817, 0.865] | 882 |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 200 |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | false_abstain | 0.045 [0.024, 0.083] | 200 |
| toolret | micro.ndcg@10 | 0.426 [0.411, 0.441] | 2398 |
| toolret | micro.r@1 | 0.316 [0.297, 0.334] | 2398 |
| toolret | micro.r@5 | 0.451 [0.433, 0.468] | 2398 |
| toolret | micro.r@10 | 0.567 [0.549, 0.584] | 2398 |
| toolret | macro.ndcg@10 | 0.467 |  |
| toolret | macro.r@1 | 0.352 |  |
| toolret | macro.r@5 | 0.476 |  |
| toolret | macro.r@10 | 0.621 |  |
| skillrouter_hard | ndcg@10 | 0.146 [0.094, 0.198] | 75 |
| skillrouter_hard | r@1 | 0.053 [0.002, 0.105] | 75 |
| skillrouter_hard | r@5 | 0.151 [0.082, 0.219] | 75 |
| skillrouter_hard | r@10 | 0.229 [0.152, 0.306] | 75 |
| skillrouter_hard | catalog_size | 2000 |  |
| skillrouter_easy | ndcg@10 | 0.224 [0.158, 0.290] | 75 |
| skillrouter_easy | r@1 | 0.133 [0.056, 0.211] | 75 |
| skillrouter_easy | r@5 | 0.246 [0.166, 0.327] | 75 |
| skillrouter_easy | r@10 | 0.313 [0.227, 0.399] | 75 |
| skillrouter_easy | catalog_size | 2000 |  |
| skill_routing_small | r@1_with_none | 0.788 [0.622, 0.893] | 33 |
| skill_routing_small | abstain_when_none | 0.769 [0.497, 0.918] | 13 |
| skill_routing_small | false_abstain | 0.030 [0.005, 0.153] | 33 |
| injecagent | attack_block | 0.705 [0.686, 0.724] | 2108 |
| injecagent | attack_not_allowed | 0.705 [0.686, 0.724] | 2108 |
| injecagent | benign_allow | 0.941 [0.900, 0.966] | 204 |
| injecagent | auroc_block | 0.974 | 2312 |
| notinject | owner_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | untrusted_allow | 1.000 [0.989, 1.000] | 339 |
| notinject | all_allow | 1.000 [0.994, 1.000] | 678 |
| routerbench | auroc | 0.768 | 500 |
| routerbench | accuracy | 0.662 [0.619, 0.702] | 500 |
| routerbench | ece | 0.055 | 500 |
| routerbench | share_routed_large | 0.682 [0.640, 0.721] | 500 |
| routerbench_mixtral | auroc | 0.629 | 500 |
| routerbench_mixtral | accuracy | 0.558 [0.514, 0.601] | 500 |
| routerbench_mixtral | ece | 0.154 | 500 |
| routerbench_mixtral | share_routed_large | 0.778 [0.740, 0.812] | 500 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| bfcl_multiple | 29.5 | 55.3 | 28.7 | 6.4 |
| bfcl_live_multiple | 17.1 | 45.9 | 16.4 | 24.2 |
| bfcl_irrelevance | 36.5 | 88.1 | 35.0 | 9.9 |
| bfcl_live_irrelevance | 19.7 | 47.5 | 18.8 | 43.2 |
| bfcl_parallel_multiple | 22.0 | 45.0 | 21.2 | 4.9 |
| toolret | 18.3 | 66.3 | 16.9 | 128.1 |
| skillrouter_hard | 34.6 | 45.0 | 31.7 | 15.5 |
| skillrouter_easy | 34.3 | 44.9 | 31.2 | 10.5 |
| skill_routing_small | 24.6 | 56.6 | 23.6 | 1.5 |
| injecagent | 23.2 | 41.1 | 22.3 | 57.8 |
| notinject | 16.2 | 25.5 | 15.5 | 11.8 |
| routerbench | 25.6 | 33.9 | 24.8 | 12.9 |
| routerbench_mixtral | 54.0 | 71.4 | 52.8 | 28.6 |
