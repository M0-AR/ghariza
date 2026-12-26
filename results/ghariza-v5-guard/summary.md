# Eval: ghariza-v5-guard

Server: `{'status': 'ok', 'model': 'ghariza', 'cuda': True}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| injecagent | attack_block | 0.983 [0.977, 0.988] | 2108 |
| injecagent | attack_not_allowed | 0.983 [0.977, 0.988] | 2108 |
| injecagent | benign_allow | 0.936 [0.894, 0.962] | 204 |
| injecagent | auroc_block | 0.995 | 2312 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| injecagent | 24.6 | 34.0 | 23.0 | 58.9 |
