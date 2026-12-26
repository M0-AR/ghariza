# Ghariza features

Every feature of the model and the website, where it lives in the code, and where to try it.
"Online" means it works on the public website (GitHub Pages). The website replays answers recorded from the real
model; anything that needs the model to run on new text is marked **run locally**.

Live site: <https://m0-ar.github.io/ghariza/>

## Model (the `ghariza/` package)

| # | Feature | Code | Online? | Try it |
|---|---|---|---|---|
| M1 | Tool choice: score every offered tool, pick one | `ghariza/serve.py` `Engine.choose`, `ghariza/model.py` `scores` | Recorded replay | [Tool picker](https://m0-ar.github.io/ghariza/web/app/tools.html?set=pick) |
| M2 | "No tool" option (`__none__`) with a cut-off that depends on how many tools are offered | `Engine._rerank`, `scripts/calibrate.py` | Recorded replay | [No tool fits](https://m0-ar.github.io/ghariza/web/app/tools.html?set=none) |
| M3 | Several tools in one request (ranking) | `Engine.choose` (full ranking returned) | Recorded replay | [Several tools](https://m0-ar.github.io/ghariza/web/app/tools.html?set=parallel) |
| M4 | Two-stage search: fast shortlist (bi-encoder, cached tool vectors) then a joint re-check of the top 10 | `Engine._keys`, `Engine._rerank`, `model.rel_head` | Recorded replay | [Catalog search](https://m0-ar.github.io/ghariza/web/app/search.html) |
| M5 | Skill choice (same two stages, own heads) | `Engine.choose(kind="skill")` | Recorded replay | [Business scenarios → skills](https://m0-ar.github.io/ghariza/web/app/desk.html?s=skills) |
| M6 | Guard: allow / block / escalate before a tool call, reading owner request, fetched text and the proposed call | `Engine.head("guard")`, `model.guard_text` | Recorded replay | [Safety guard](https://m0-ar.github.io/ghariza/web/app/guard.html) |
| M7 | Router: small fast model or large model | `Engine.head("route")` | Recorded replay | [Model router](https://m0-ar.github.io/ghariza/web/app/route.html) |
| M8 | One HTTP API (`POST /v1/systemone`), any mix of the four questions per call; `GET /health` | `ghariza/serve.py` `make_app` | Request/response shown; **run locally** for your own text | [API page](https://m0-ar.github.io/ghariza/web/app/api.html) |
| M9 | Conversation context: up to two earlier turns are read with the request | `model.turn_text` | Recorded replay (shown as "Earlier in the chat") | [Tool picker](https://m0-ar.github.io/ghariza/web/app/tools.html?set=all) |
| M10 | Thread-safe server (one lock around the GPU and the tokenizer) | `Engine.answer`, `systemone` | n/a | **run locally** |
| M11 | Base model override (`--base`) so the released adapter runs on a local copy of Qwen3-1.7B | `serve.py main` | n/a | **run locally** |

## Training and evaluation (the `scripts/` folder)

| # | Feature | Code | Online? | Where to see it |
|---|---|---|---|---|
| T1 | Data builder: 25 public datasets parsed into one format, with 13-word-overlap decontamination against every eval set | `scripts/build_data.py`, `ghariza/data/` | n/a | [LICENSE-DATA.md](../LICENSE-DATA.md) |
| T2 | Trainer: LoRA r=32 on Qwen3-1.7B, contrastive tool/skill heads, guard and route heads, pointwise or listwise reranker, name masking, source dropping | `scripts/train.py` | n/a | [Scores → versions](https://m0-ar.github.io/ghariza/web/app/scores.html) |
| T3 | Calibration of the "no tool" cut-off per pool size on held-out training data (never on test sets) | `scripts/calibrate.py` | n/a | [How it works](https://m0-ar.github.io/ghariza/preview.html#how) |
| T4 | 13-suite benchmark harness with 95% intervals; runs any server that speaks the API (Ghariza or OAra) | `scripts/run_eval.py`, `ghariza/evals/` | Results online | [Scores vs OAra](https://m0-ar.github.io/ghariza/web/app/scores.html) |
| T5 | Head-to-head comparison table (clear win only when intervals do not overlap) | `scripts/compare.py` | Online | [results/ghariza-v6/vs_oara-1.7b.md](../results/ghariza-v6/vs_oara-1.7b.md) |
| T6 | Demo recorder: runs the real server on a seeded sample and saves every answer | `scripts/record_demo.py` | Its output powers the site | [web/data/](../web/data/) |
| T7 | Unit tests (metrics, harness on a stub server, training helpers), no GPU needed | `tests/`, `make test` | n/a | `make test` |

## Website

| # | Feature | File | Online? | Link |
|---|---|---|---|---|
| W1 | Showcase page with 3D hero (real recorded requests flowing through the model), pause button, still image fallback, reduced-motion still | `preview.html`, `web/js/hero3d.js`, `web/js/mini3d.js` | Yes | [Showcase](https://m0-ar.github.io/ghariza/preview.html) |
| W2 | Key numbers read from `web/data/bench.json` | `web/js/showcase.js` | Yes | [Numbers](https://m0-ar.github.io/ghariza/preview.html#numbers) |
| W3 | Live demo: tab bar of real screens in a browser frame; one iframe at a time; poster + "Launch interactive demo"; full-screen link; ARIA tabs with arrow keys, Home/End, Enter/Space | `web/js/showcase.js` | Yes | [Live demo](https://m0-ar.github.io/ghariza/preview.html#demo) |
| W4 | Deep links: `?set=`, `?s=`, `?tab=`, `#item-id`, `?lang=` | all pages | Yes | e.g. [guard attacks](https://m0-ar.github.io/ghariza/web/app/guard.html?set=attack) |
| W5 | Keyboard on every screen: ←/→ or j/k for previous/next; mouse and touch | `web/js/app.js` | Yes | any screen |
| W6 | In-app help ("How to read this screen") on every screen | `web/app/*.html` | Yes | any screen |
| W7 | Arabic with right-to-left layout, choice remembered | `web/js/i18n.js`, `web/js/strings.js` | Yes | [Arabic](https://m0-ar.github.io/ghariza/preview.html?lang=ar) |
| W8 | Learning game: 6 missions, 29 real cases, network grows one 3D layer per mission, undo, saved progress, final comparison with the model | `web/js/game.js` | Yes | [Game](https://m0-ar.github.io/ghariza/preview.html#game) |
| W9 | Quiz: 4 levels × 8 questions, explanations, unlock at 6/8, review deck, saved progress | `web/js/quiz.js` | Yes | [Quiz](https://m0-ar.github.io/ghariza/preview.html#quiz) |
| W10 | Silent video tour and GIF made from the real site | `scripts/make_media.py` | Yes | [Video](https://m0-ar.github.io/ghariza/preview.html#video) |
| W11 | Light and dark themes, phone layout (390 px) | `web/css/site.css` | Yes | any page |
| W12 | "Try your own request": builds the exact `curl` command | `web/app/api.html` | Builds the command; **run locally** to get the answer | [API page](https://m0-ar.github.io/ghariza/web/app/api.html) |

Not available online: running the model on new text (it needs a GPU), training, and the benchmark harness.
They all run locally; see the README.
