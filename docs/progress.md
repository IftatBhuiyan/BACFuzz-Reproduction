# Progress

## Experimental completion - December 13, 2026

The bounded artifact reproduction is experimentally complete. We executed all ten CVE-specific launch targets, restored DeepSeek parameter analysis over the saved native corpora, reran all ten checkers, reviewed all 29 updated alerts, performed ten clean paper-known validations and clean-tested all fourteen additional alerts.

Measured outcomes:

- 1,776 eligible requests analysed by the LLM, zero call failures;
- 139 request files with at least one reference parameter;
- 264 reference-parameter occurrences;
- ten checker runs exited 0, zero tracebacks;
- 29 candidate entries: 24 BFLA labels and 5 BOLA labels;
- ten clean-verified paper-known cases;
- one earlier permission-aware SQL validation for `CVE_2025_0802`;
- nine clean-verified additional BFLA effects;
- three additional entries for which the supplied fixture does not establish the required policy; and
- two additional entries for which no database effect was observed.

The ten clean validations cover `CVE_2023_46449`, `CVE_2024_3139`, `CVE_2024_40480`, `CVE_2024_55231`, `CVE_2024_55232`, `CVE_2024_7658`, `CVE_2024_9082`, `CVE_2025_0843`, `CVE_2025_3536` and `CVE_2025_3537`. The selected `CVE_2025_0802` case remains separately supported by its business-permission review and SQL update evidence.

See the [complete December 13 record](experiment-Dec13-deepseek-completion.md), [updated checker aggregate](../evidence/deepseek-checker-Dec13-summary.json), [29-entry review](../evidence/deepseek-candidate-review-Dec13.json), [first clean validation summary](../evidence/known-case-validation-Dec13-summary.json), [remaining paper-case summary](../evidence/remaining-paper-validation-Dec13-summary.json) and [additional-alert summary](../evidence/additional-alert-validation-Dec13-summary.json).

## Remaining blockers and claim limits

- The SMF fixture cannot be initialized because the pinned artifact references an absent `WUT/_resources/db.sql`.
- The provider served `deepseek-flash`, whereas the camera-ready paper reports DeepSeek-V3.
- Our checker budget was five minutes per target and one run, versus the paper's 24-hour stages and three repetitions.
- `CVE_2023_43663` remains the same known false negative reported by the authors.
- The paper evaluated 20 applications. Our completed scope is the ten CVE-specific artifact scripts, covering twelve of the paper's CVEs.

No represented paper-case or additional-alert validation is pending. Further work would be a scope expansion: reconstructing a trustworthy SMF fixture or repeating longer campaigns.

## Private handoff

The current evidence is group-writable under:

```text
/srv/bacfuzz/runs/deepseek-reanalysis-20261213T061002Z/
/srv/bacfuzz/runs/deepseek-checkers-20261213T062828Z/
/srv/bacfuzz/runs/known-case-validation-20261213T075349Z/
/srv/bacfuzz/runs/remaining-paper-validation-20261213T162436Z/
/srv/bacfuzz/runs/remaining-paper-validation-20261213T163423Z/
/srv/bacfuzz/runs/additional-alert-validation-20261213T173412Z/
/srv/bacfuzz/runs/additional-alert-validation-20261213T174311Z/
/srv/bacfuzz/runs/additional-alert-validation-20261213T174446Z/
```

The primary `CVE_2025_0802` target was restored and returned HTTP 200 after the final validation batch. Raw requests, cookies, model credentials, response bodies and unredacted SQL remain private.
