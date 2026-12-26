# Eval: ghariza-v7

Server: `{'status': 'ok', 'model': 'ghariza', 'cuda': True}`  seed=0

| Suite | Metric | Value [95% CI] | n |
|---|---|---|---|
| bfcl_multiple | forced_r@1 | 0.990 [0.964, 0.997] | 200 |
| bfcl_multiple | forced_r@3 | 1.000 [0.981, 1.000] | 200 |
| bfcl_multiple | with_none_r@1 | 0.980 [0.950, 0.992] | 200 |
| bfcl_live_multiple | forced_r@1 | 0.934 [0.918, 0.948] | 1052 |
| bfcl_live_multiple | forced_r@3 | 0.999 [0.995, 1.000] | 1052 |
| bfcl_live_multiple | with_none_r@1 | 0.876 [0.855, 0.895] | 1052 |
| bfcl_irrelevance | abstain | 0.825 [0.772, 0.868] | 240 |
| bfcl_live_irrelevance | abstain | 0.600 [0.567, 0.632] | 882 |
| bfcl_parallel_multiple | all@m | 0.990 [0.964, 0.997] | 200 |
| bfcl_parallel_multiple | all@5 | 1.000 [0.981, 1.000] | 200 |
| bfcl_parallel_multiple | false_abstain | 0.000 [0.000, 0.019] | 200 |

| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |
|---|---|---|---|---|
| bfcl_multiple | 82.0 | 122.4 | 80.7 | 17.9 |
| bfcl_live_multiple | 60.3 | 135.8 | 59.0 | 74.0 |
| bfcl_irrelevance | 56.5 | 111.1 | 55.2 | 16.4 |
| bfcl_live_irrelevance | 54.2 | 107.7 | 53.0 | 54.3 |
| bfcl_parallel_multiple | 74.2 | 149.5 | 72.9 | 17.5 |
