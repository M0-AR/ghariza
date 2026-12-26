# Contributing to Ghariza

Thank you for helping. Small, focused pull requests are easiest to review.

## Ways to help

- **Report a bug** with the [bug form](https://github.com/M0-AR/ghariza/issues/new?template=bug.yml).
- **Share results** on your own tools or traffic (scores, not private data).
- **Improve the website or docs**: typos, translations (Arabic is the second language), accessibility.
- **Improve the model**: new training sources with clear licences, better calibration, new benchmark suites.

## Set up

```bash
git clone https://github.com/M0-AR/ghariza && cd ghariza
pip install -r requirements.txt
make test          # unit tests, no GPU needed
```

The website is plain HTML, CSS and JavaScript with no build step: `make site`, then open
<http://127.0.0.1:8131/ghariza/preview.html>. The repository folder must be named `ghariza` for that URL to work.

## Rules for changes

1. **Every number must come from a file.** Scores on the site and in the README are read from `results/` or
   `web/data/`. If you change the model, re-run the benchmarks (`make eval`), `make site-data` and `make record-demo`.
2. **Never tune on test sets.** Choose thresholds and checkpoints on held-out training data only.
3. **Licences first.** New training or demo data must have a licence that allows it; add it to `LICENSE-DATA.md`.
4. **Keep it honest.** Show failures as well as wins. Do not hand-edit recorded outputs in `web/data/`.
5. **No sound** in the website, game or videos, and no prize-style rewards in the game or quiz.
6. Run `make test` before opening a pull request, and describe how you checked your change.

## Commit messages

Short imperative subject line (`Add skill catalog filter`), then a blank line and the why, if useful.

## Code of conduct

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
