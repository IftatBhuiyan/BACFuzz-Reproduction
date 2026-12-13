# BACFuzz semester reproduction
Hunter College CSCI 493 · Presentation October 28, 2026

We reproduce selected experiments from [websecfuzz/BACFuzz](https://github.com/websecfuzz/BACFuzz), “BACFuzz: Exposing the Silence on Broken Access Control Vulnerabilities in Web Applications.” This repository contains our setup, configuration, and evidence; upstream authors retain credit for their artifact. On December 6 we completed a bounded ActiveChecker campaign and reproduced a BFLA candidate matching the paper's supplied `User.php`/`del_id` case. On December 12 we completed bounded MainDriver and ActiveChecker campaigns for all ten CVE-specific targets exposed by the authors' artifact scripts. This is complete coverage of those ten supplied CVE targets, not a repetition of the paper's complete 20-application evaluation.

**Team handoff:** use `main` for the latest shared collection work. See [what to pull and use next](docs/team-handoff-Nov09.md); [PR #2](https://github.com/IftatBhuiyan/BACFuzz-Project/pull/2) records the integration history.

- [Setup and versions](docs/setup.md)
- [MainDriver collection and handoff](docs/main-driver.md), including offline capture inventory
- [Completed work and blockers](docs/progress.md)
- [First real browser baseline and deployment changes](docs/browser-baseline.md)
- [November 9 restoration and first native MainDriver experiment](docs/experiment-Nov09-main-driver.md)
- [December 6 bounded ActiveChecker experiment and selected-case validation](docs/experiment-Dec06-active-checker.md)
- [December 12 multi-target campaigns, results and limits](docs/experiment-Dec12-multi-target.md)
- [December 12 complete CVE-artifact campaign](docs/experiment-Dec12-complete-cve-artifact.md)
- [Run a fresh bounded checker experiment on SPHERE](docs/run-fresh-checker.md)
- [Post-midterm reproducibility notebook](notebooks/BACFuzz-post-midterm-reproduction.ipynb)
- `configs/driver-smoke.yaml`: five-minute configuration executed November 9
- `scripts/summarize-checker-results.py`: produce a shareable summary from a private final-result file
- `scripts/run-remaining-artifact-targets.sh`: sequential bounded runner for the six remaining supplied CVE targets
- `scripts/reanalyze-saved-corpora.py`: back up and rerun the authors' DeepSeek reference-parameter prompt on saved native corpora
- `scripts/run-checker-only-targets.sh`: checker-only replay of all ten targets after reference-parameter reanalysis
- `evidence/active-checker-Dec06-summary.json`: reviewed non-sensitive checker summary
- `evidence/multi-target-Dec12-summary.json`: reviewed aggregate results for the three December 12 targets
- `evidence/complete-cve-artifact-Dec12-summary.json`: reviewed aggregate for all ten CVE-specific artifact targets
- `evidence/`: reviewed, non-sensitive checks; `.local/`: ignored raw run evidence

Start with `bash scripts/fetch-upstream.sh`, then `bash scripts/setup-python.sh` using Python 3.11. The setup helper installs the recovered exact-version dependencies and saves private logs. Use `.local/venv/bin/python scripts/check-runtime.py` for package/config/import checks, or add `--browser` after installing Chromium. See setup notes for Linux browser libraries and isolation.

`python3 scripts/preflight.py` is an offline host inventory. It does not start applications or contact an API. On November 9, the restored Linux runtime passed all four checks, the isolated target was deployed, and our first native MainDriver-only campaign exited 0. Its structural inventory accepted 310 captures across five roles and found the shared parameter dictionary. On December 6, a clean five-minute checker-only repeat exited 0, wrote a final recap and produced four BFLA candidates. We validated the selected Salary-to-`User.php` candidate against the target's business-permission matrix and backend update. By December 12, all ten CVE-specific artifact targets had completed bounded collection and checking. The ten checker runs reported 29 BFLA candidates with SQL evidence; only the selected `CVE_2025_0802` case is permission-validated, so the other 28 remain candidates rather than confirmed findings.

Iftat owns shared setup, MainDriver collection, configuration and logs. Arian owns ActiveChecker, DeepSeek and mutation. Taamim owns the isolated Docker target, accounts and SQL validation. One owner runs each target instance at a time.

Do not commit raw HTTP requests, login states, cookies, authorization headers, API keys, database dumps or unreviewed logs. Keep raw evidence in `.local/` or the ignored upstream checkout and share privately. Gitignore is a safeguard, not a secret scanner. Do not use `git add -f` for these paths.
