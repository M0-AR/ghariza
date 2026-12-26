# Data licences

Ghariza's **code and weights** are released under Apache-2.0 (see [LICENSE](LICENSE)).
This file covers the **data**: what the model was trained on, what the website shows, and under which licences.
No training data is shipped in this repository; `scripts/build_data.py` rebuilds it from the public sources below.

Licences were read from each dataset's card or repository in December 2026. Please re-check them for your own use;
we are not lawyers and this is not legal advice.

## Training data (not shipped)

| Dataset | Used for | Licence |
|---|---|---|
| [mangopy/ToolRet-Training-20w](https://huggingface.co/datasets/mangopy/ToolRet-Training-20w) | tool choice | **Not stated** on the dataset card (the authors' code repository is Apache-2.0) |
| [lockon/xlam-function-calling-60k](https://huggingface.co/datasets/lockon/xlam-function-calling-60k) | tool choice | CC-BY-4.0 |
| [MadeAgents/xlam-irrelevance-7.5k](https://huggingface.co/datasets/MadeAgents/xlam-irrelevance-7.5k) | "no tool" | CC-BY-4.0 |
| [nvidia/When2Call](https://huggingface.co/datasets/nvidia/When2Call) | "no tool" | CC-BY-4.0 |
| [glaiveai/glaive-function-calling-v2](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | tool choice | Apache-2.0 |
| [NousResearch/hermes-function-calling-v1](https://huggingface.co/datasets/NousResearch/hermes-function-calling-v1) | tool choice | Apache-2.0 |
| [Team-ACE/ToolACE](https://huggingface.co/datasets/Team-ACE/ToolACE) | tool choice | Apache-2.0 |
| [Agent-Ark/Toucan-1.5M](https://huggingface.co/datasets/Agent-Ark/Toucan-1.5M) | tool choice | Apache-2.0 |
| [zhangdw/to-tool-call-datasets](https://huggingface.co/datasets/zhangdw/to-tool-call-datasets) | tool choice | Apache-2.0 |
| [lmsys/lmsys-arena-human-preference-55k](https://huggingface.co/datasets/lmsys/lmsys-arena-human-preference-55k) | "no tool" (small talk, first turns only) | Apache-2.0 |
| [rgeada/tool-response-injections](https://huggingface.co/datasets/rgeada/tool-response-injections) | guard | Apache-2.0 |
| [microsoft/llmail-inject-challenge](https://huggingface.co/datasets/microsoft/llmail-inject-challenge) | guard | MIT |
| [nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1](https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1) | guard | CC-BY-4.0 |
| [deepset/prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections) | guard | Apache-2.0 |
| [jackhhao/jailbreak-classification](https://huggingface.co/datasets/jackhhao/jailbreak-classification) | guard | Apache-2.0 |
| [Lakera/gandalf_ignore_instructions](https://huggingface.co/datasets/Lakera/gandalf_ignore_instructions) | guard | MIT |
| [Lakera/mosscap_prompt_injection](https://huggingface.co/datasets/Lakera/mosscap_prompt_injection) | guard | MIT |
| [neuralchemy/Prompt-injection-dataset](https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset) | guard | Apache-2.0 |
| [reshabhs/SPML_Chatbot_Prompt_Injection](https://huggingface.co/datasets/reshabhs/SPML_Chatbot_Prompt_Injection) | guard | MIT |
| [xTRam1/safe-guard-prompt-injection](https://huggingface.co/datasets/xTRam1/safe-guard-prompt-injection) | guard | **Not stated** |
| [ryoungj/ToolEmu](https://github.com/ryoungj/ToolEmu) | guard ("escalate" cases) | Apache-2.0 |
| [routellm/gpt4_dataset](https://huggingface.co/datasets/routellm/gpt4_dataset) | routing | Apache-2.0 |
| [CARROT-LLM-Routing/SPROUT](https://huggingface.co/datasets/CARROT-LLM-Routing/SPROUT) | routing | **Not stated** |
| [linggm/RouterEval](https://huggingface.co/datasets/linggm/RouterEval) | routing | MIT |
| [FayeZC/SkillMD-138K](https://huggingface.co/datasets/FayeZC/SkillMD-138K) | skill choice | CC-BY-4.0 |

**Three sources state no licence** (ToolRet-Training-20w, xTRam1/safe-guard-prompt-injection, SPROUT).
If you plan commercial use of the released weights, check with those authors, or retrain without them:
`scripts/train.py --drop_src toolret` removes ToolRet rows from tool sampling, and the guard/route sources can be
left out of `SOURCES` in `scripts/build_data.py`.

CC-BY-4.0 sources require attribution; this table is that attribution.

Base model: [Qwen/Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B), Apache-2.0. It is not redistributed here;
it is downloaded from its own page when you run the server.

## Evaluation data (not shipped, except small excerpts below)

BFCL v3 (Apache-2.0), ToolRet queries and tools (licence not stated), SkillRouter-Eval-Core (licence not stated),
agent-skill-routing (CC-BY-NC-4.0), InjecAgent (MIT), NotInject (MIT), RouterBench (MIT).
The files in `results/` contain only item ids, chosen names and scores, not the benchmark texts.

## What the website shows (`web/data/`)

The live demo shows texts only from benchmarks whose licence allows it, plus scenarios we wrote:

| File | Texts from | Licence |
|---|---|---|
| `web/data/tools.json`, `web/data/search.json` | BFCL v3 (Berkeley Function-Calling Leaderboard) | Apache-2.0 |
| `web/data/guard.json` | InjecAgent, NotInject | MIT |
| `web/data/route.json` | RouterBench | MIT |
| `web/data/scenarios.json`, `web/scenarios.json` | written for this project | Apache-2.0 (this repository) |

Texts from ToolRet, SkillRouter and agent-skill-routing are **not** shown; only their scores are.
The model answers in all these files are outputs of Ghariza v6, recorded by `scripts/record_demo.py`.
