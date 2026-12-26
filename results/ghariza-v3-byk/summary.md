# Eval: ghariza-v3-byk

Server: `{'status': 'ok', 'model': 'ghariza', 'cuda': True}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.990 [0.964, 0.997] | 200 |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 200 |
| bfcl_multiple | with_none_r@1 | 0.980 [0.950, 0.992] | 200 |
| bfcl_live_multiple | forced_r@1 | 0.913 [0.894, 0.928] | 1052 |
| bfcl_live_multiple | forced_r@3 | 1.000 [0.996, 1.000] | 1052 |
| bfcl_live_multiple | with_none_r@1 | 0.901 [0.882, 0.918] | 1052 |
| bfcl_irrelevance | abstain | 0.879 [0.832, 0.915] | 240 |
| bfcl_live_irrelevance | abstain | 0.588 [0.556, 0.620] | 882 |
| bfcl_parallel_multiple | all@m | 0.995 [0.972, 0.999] | 200 |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | false_abstain | 0.000 [0.000, 0.019] | 200 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| bfcl_multiple | 56.0 | 67.7 | 54.9 | 12.4 |
| bfcl_live_multiple | 50.8 | 82.2 | 49.7 | 58.0 |
| bfcl_irrelevance | 46.1 | 54.4 | 45.0 | 11.4 |
| bfcl_live_irrelevance | 43.3 | 75.9 | 42.0 | 41.3 |
| bfcl_parallel_multiple | 60.4 | 104.3 | 59.4 | 12.9 |
