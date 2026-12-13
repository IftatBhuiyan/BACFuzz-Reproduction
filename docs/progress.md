# Progress

## Experimental completion - December 13, 2026

The bounded artifact reproduction is experimentally complete. We executed all ten CVE-specific launch targets, restored DeepSeek parameter analysis over the saved native corpora, reran all ten checkers, reviewed all 29 updated alerts and performed four clean database before/after validations.

Measured outcomes:

- 1,776 eligible requests analysed by the LLM, zero call failures;
- 139 request files with at least one reference parameter;
- 264 reference-parameter occurrences;
- ten checker runs exited 0, zero tracebacks;
- 29 candidate entries: 24 BFLA labels and 5 BOLA labels;
- four newly clean-verified paper-known BFLA cases; and
- one earlier permission-aware SQL validation for `CVE_2025_0802`.

The four clean replays are `CVE_2025_0843`, `CVE_2025_3537`, `CVE_2024_3139` and `CVE_2024_40480`. Each used an unauthorized request and a database query before and after the request. The selected `CVE_2025_0802` case remains separately supported by its business-permission review and SQL update evidence.

See the [complete December 13 record](experiment-Dec13-deepseek-completion.md), [updated checker aggregate](../evidence/deepseek-checker-Dec13-summary.json), [29-entry review](../evidence/deepseek-candidate-review-Dec13.json) and [clean validation summary](../evidence/known-case-validation-Dec13-summary.json).

## Remaining blockers and claim limits

- The SMF fixture cannot be initialized because the pinned artifact references an absent `WUT/_resources/db.sql`.
- The provider served `deepseek-flash`, whereas the camera-ready paper reports DeepSeek-V3.
- Our checker budget was five minutes per target and one run, versus the paper's 24-hour stages and three repetitions.
- Several known endpoints were differently classified or lacked ownership/effect evidence. They remain candidates.
- The paper evaluated 20 applications. Our completed scope is the ten CVE-specific artifact scripts, covering twelve of the paper's CVEs.

No additional CVE-script execution is pending. Further work would be a scope expansion: ownership-specific replay for the remaining BOLA cases, reconstructing a trustworthy SMF fixture, or repeating longer campaigns.

## Private handoff

The current evidence is group-writable under:

```text
/srv/bacfuzz/runs/deepseek-reanalysis-20261213T061002Z/
/srv/bacfuzz/runs/deepseek-checkers-20261213T062828Z/
/srv/bacfuzz/runs/known-case-validation-20261213T075349Z/
```

The primary `CVE_2025_0802` target was restored and returned HTTP 200 after the final validation batch. Raw requests, cookies, model credentials, response bodies and unredacted SQL remain private.
