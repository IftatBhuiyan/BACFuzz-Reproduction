# BACFuzz semester reproduction
Hunter College CSCI 493 · Presentation October 28, 2026

We reproduce selected experiments from [websecfuzz/BACFuzz](https://github.com/websecfuzz/BACFuzz), “BACFuzz: Exposing the Silence on Broken Access Control Vulnerabilities in Web Applications.” This repository contains our setup, configuration, and evidence; upstream authors retain credit for their artifact. By December 13 we had completed bounded MainDriver collection for every CVE-specific launch target, restored DeepSeek reference analysis across the saved corpora, rerun every checker, reviewed all 29 alerts, completed ten clean paper-known validations and clean-tested all fourteen additional alerts. This is complete execution of the ten supplied CVE-specific scripts, not a repetition of the paper's complete 20-application evaluation.

**Team handoff:** the current experimental completion record is on `final/post-midterm-reproduction-docs`. See [the December 13 completion record](docs/experiment-Dec13-deepseek-completion.md) and [what to pull and use](docs/team-handoff-Nov09.md). Raw evidence remains on the shared SPHERE runner.

- [Setup and versions](docs/setup.md)
- [MainDriver collection and handoff](docs/main-driver.md), including offline capture inventory
- [Completed work and blockers](docs/progress.md)
- [First real browser baseline and deployment changes](docs/browser-baseline.md)
- [November 9 restoration and first native MainDriver experiment](docs/experiment-Nov09-main-driver.md)
- [December 6 bounded ActiveChecker experiment and selected-case validation](docs/experiment-Dec06-active-checker.md)
- [December 12 multi-target campaigns, results and limits](docs/experiment-Dec12-multi-target.md)
- [December 12 complete CVE-artifact campaign](docs/experiment-Dec12-complete-cve-artifact.md)
- [December 13 DeepSeek completion, clean verification and paper comparison](docs/experiment-Dec13-deepseek-completion.md)
- [Experimental conditions compared with the camera-ready study](docs/experimental-conditions-comparison.md)
- [Poster-ready research figures](deliverables/BACFuzz-Figures.html)
- [Run a fresh bounded checker experiment on SPHERE](docs/run-fresh-checker.md)
- [Post-midterm reproducibility notebook](notebooks/BACFuzz-post-midterm-reproduction.ipynb)
- `configs/driver-smoke.yaml`: five-minute configuration executed November 9
- `scripts/summarize-checker-results.py`: produce a shareable summary from a private final-result file
- `scripts/run-remaining-artifact-targets.sh`: sequential bounded runner for the six remaining supplied CVE targets
- `scripts/reanalyze-saved-corpora.py`: back up and rerun the authors' DeepSeek reference-parameter prompt on saved native corpora
- `scripts/run-checker-only-targets.sh`: checker-only replay of all ten targets after reference-parameter reanalysis
- `scripts/aggregate-deepseek-results.py`: aggregate the latest sanitized DeepSeek checker summaries
- `scripts/validate-known-cases.sh`: clean before/after validation for four paper-known cases
- `scripts/validate-remaining-paper-cases.py`: clean role and ownership validation for the six remaining paper-known cases
- `scripts/validate-additional-alerts.py`: clean targeted validation for all fourteen additional alerts
- `evidence/active-checker-Dec06-summary.json`: reviewed non-sensitive checker summary
- `evidence/multi-target-Dec12-summary.json`: reviewed aggregate results for the three December 12 targets
- `evidence/complete-cve-artifact-Dec12-summary.json`: reviewed aggregate for all ten CVE-specific artifact targets
- `evidence/deepseek-checker-Dec13-summary.json`: 29 sanitized entries from the updated checker runs
- `evidence/deepseek-candidate-review-Dec13.json`: permission/effect disposition for every updated entry
- `evidence/known-case-validation-Dec13-summary.json`: four clean before/after results
- `evidence/remaining-paper-validation-Dec13-summary.json`: six clean role or ownership validations
- `evidence/additional-alert-validation-Dec13-summary.json`: reviewed outcomes for the fourteen additional alerts
- `evidence/`: reviewed, non-sensitive checks; `.local/`: ignored raw run evidence

Start with `bash scripts/fetch-upstream.sh`, then `bash scripts/setup-python.sh` using Python 3.11. The setup helper installs the recovered exact-version dependencies and saves private logs. Use `.local/venv/bin/python scripts/check-runtime.py` for package/config/import checks, or add `--browser` after installing Chromium. See setup notes for Linux browser libraries and isolation.

`python3 scripts/preflight.py` is an offline host inventory. It does not start applications or contact an API. On November 9, the restored Linux runtime passed all four checks, the isolated target was deployed, and our first native MainDriver-only campaign exited 0. Its structural inventory accepted 310 captures across five roles and found the shared parameter dictionary. On December 13, the DeepSeek reanalysis completed 1,776 eligible requests with zero failures, and ten updated checker runs exited 0 with zero tracebacks. Their recaps contain 29 alerts: 24 labelled BFLA and 5 labelled BOLA. Ten paper-known cases now have clean role or ownership evidence and an observed protected effect; the selected `CVE_2025_0802` case retains its earlier permission-aware SQL validation. Of the fourteen additional alerts, nine produced clean unauthorized state changes, three lacked a supplied policy needed for classification, and two produced no database effect. Four other recap entries remain classified as likely non-policy effects.

Iftat owns shared setup, MainDriver collection, configuration and logs. Arian owns ActiveChecker, DeepSeek and mutation. Taamim owns the isolated Docker target, accounts and SQL validation. One owner runs each target instance at a time.

Do not commit raw HTTP requests, login states, cookies, authorization headers, API keys, database dumps or unreviewed logs. Keep raw evidence in `.local/` or the ignored upstream checkout and share privately. Gitignore is a safeguard, not a secret scanner. Do not use `git add -f` for these paths.
