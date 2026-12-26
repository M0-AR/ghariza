PY ?= python3
URL ?= http://127.0.0.1:18000
NAME ?= oara-1.7b
SUITES ?= all
STEPS ?= 400
RUN ?= runs/pilot
CKPT ?= $(RUN)/final
MEM ?= 12G

.PHONY: test routerbench build-data train train-v3 serve serve-oara eval quick compare weights record-demo site-data media site

test:            ## unit tests + every suite on a stub server (no GPU)
	$(PY) -m unittest -v tests.test_metrics tests.test_harness tests.test_train

routerbench:     ## convert RouterBench's pickle to parquet with a restricted unpickler
	$(PY) -I scripts/convert_routerbench.py $(HOME)/datasets/sys1/eval/route/withmartian__routerbench/routerbench_0shot.pkl data/routerbench_0shot.parquet

build-data:      ## parse + decontaminate all sources into data/built (RAM-capped)
	systemd-run --user --scope --quiet -p MemoryMax=14G $(PY) scripts/build_data.py

train:           ## make train STEPS=400 RUN=runs/pilot (RAM-capped)
	systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --steps $(STEPS) --out $(RUN)

train-v3:        ## v3 run (2500 steps from v2 step300, with reranker); rerun after a shutdown to resume
	mkdir -p runs/v3 && systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --init runs/v2/step300 --steps 2500 --warmup 50 --save_every 150 --out runs/v3 >> runs/v3/stdout.log 2>&1

train-v31:       ## v3.1: 600 steps from v3 final, extra no-tool requests for the reranker; rerun to resume
	mkdir -p runs/v31 && systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --init runs/v3/final --steps 600 --warmup 30 --lr 1e-4 --head_lr 5e-4 --rerank_none_bs 4 --save_every 150 --out runs/v31 >> runs/v31/stdout.log 2>&1

none-data:       ## near-miss + small-talk "no tool" rows (checked by a local judge model, scripts/verify_nearmiss.py), appended to data/built/tool.jsonl
	systemd-run --user --scope --quiet -p MemoryMax=5G $(PY) scripts/build_nearmiss.py --n 12000 --smalltalk 6000
	$(PY) scripts/verify_nearmiss.py
	$(PY) scripts/build_data.py --only nearmiss,smalltalk

train-v4:        ## v4: 1000 steps from v3.1 step150 (v3.1 cut short by a restart), listwise reranker with a __none__ slot + random tool names; rerun to resume
	mkdir -p runs/v4 && systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --init runs/v31/step150 --steps 1000 --warmup 30 --lr 1e-4 --head_lr 5e-4 --rerank_mode listwise --rerank_neg 4 --rerank_none_bs 4 --mask_p 0.3 --save_every 150 --out runs/v4 >> runs/v4/stdout.log 2>&1

train-v5:        ## v5: v3 setup (pointwise reranker, no masking) + only the new near-miss/small-talk data; 600 steps from v3 final
	mkdir -p runs/v5 && systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --init runs/v3/final --steps 600 --warmup 30 --lr 1e-4 --head_lr 5e-4 --rerank_none_bs 4 --save_every 150 --out runs/v5 >> runs/v5/stdout.log 2>&1

train-v6:        ## v6: like v5 but WITHOUT the near-miss rows (small-talk only); 600 steps from v3 final
	mkdir -p runs/v6 && systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --init runs/v3/final --steps 600 --warmup 30 --lr 1e-4 --head_lr 5e-4 --rerank_none_bs 4 --drop_src nearmiss --save_every 150 --out runs/v6 >> runs/v6/stdout.log 2>&1

train-v7:        ## v7: from v6, strict near-misses (judge P(YES)<0.02) paired with their real-tool twins; old near-miss rows off
	mkdir -p runs/v7 && systemd-run --user --scope --quiet -p MemoryMax=$(MEM) $(PY) scripts/train.py --init runs/v6/final --steps 600 --warmup 30 --lr 1e-4 --head_lr 5e-4 --rerank_none_bs 4 --drop_src nearmiss --save_every 150 --out runs/v7 >> runs/v7/stdout.log 2>&1

serve:           ## serve a Ghariza checkpoint on :18100 (make serve CKPT=runs/pilot/final)
	systemd-run --user --scope --quiet -p MemoryMax=10G $(PY) -m ghariza.serve --ckpt $(CKPT) --port 18100

serve-oara:      ## start the OAra baseline server (foreground)
	bash scripts/serve_oara.sh

eval:            ## full eval of the server at URL, saved as results/NAME
	$(PY) scripts/run_eval.py --url $(URL) --name $(NAME) --suites $(SUITES)

quick:           ## 20 items per suite, to check a server works
	$(PY) scripts/run_eval.py --url $(URL) --name $(NAME)-quick --suites $(SUITES) --limit 20

compare:         ## make compare A=results/oara-1.7b B=results/ghariza-v1
	$(PY) scripts/compare.py $(A) $(B)

weights:         ## download the released Ghariza v6 adapter (150 MB) into weights/ghariza-v6 and check it
	mkdir -p weights/ghariza-v6
	cd weights/ghariza-v6 && for f in ghariza_adapter.safetensors ghariza_config.json calib.json SHA256SUMS; do \
	  curl -fL --retry 3 -o $$f https://github.com/M0-AR/ghariza/releases/download/v6/$$f; done
	cd weights && sha256sum -c ghariza-v6/SHA256SUMS

record-demo:     ## record real outputs for the website from a running server (make serve CKPT=weights/ghariza-v6 first)
	$(PY) scripts/record_demo.py --url http://127.0.0.1:18100

site-data:       ## copy benchmark numbers into web/data/bench.json
	$(PY) scripts/build_site_data.py

media:           ## screenshots, posters, GIF and silent video from the local site (needs requirements-media.txt + ffmpeg)
	$(PY) scripts/make_media.py --base http://127.0.0.1:8131/ghariza/

site:            ## serve the website locally at http://127.0.0.1:8131/ghariza/
	cd .. && $(PY) -m http.server 8131 --bind 127.0.0.1
