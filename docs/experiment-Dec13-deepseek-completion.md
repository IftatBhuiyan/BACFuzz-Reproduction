# BACFuzz experimental completion record

**Course:** Hunter College CSCI 493 - Introduction to Computer Security  
**Work date:** December 13, 2026  
**Upstream artifact:** `94470790c0941c7cb628712b81e10e154d97928a`  
**Shared branch:** `final/post-midterm-reproduction-docs`

## 1. Defensible outcome

We completed the bounded experimental scope available through the pinned public artifact's ten CVE-specific launch targets. This work includes:

- corrected MainDriver collections for all ten target scripts;
- DeepSeek reference-parameter analysis on every eligible saved request;
- new checker-only runs against all ten targets after that analysis;
- candidate-by-candidate permission and effect review;
- four clean unauthorized before/after database replays; and
- restoration of the selected `CVE_2025_0802` target at HTTP 200.

The DeepSeek reanalysis processed **1,776 eligible requests with zero model-call failures**. It marked at least one reference parameter in 139 request files, with 264 reference-parameter occurrences. The ten updated checker runs all exited 0 and contained zero tracebacks. Their final recaps contain **29 candidate entries: 24 labelled BFLA and 5 labelled BOLA**.

Candidate count is not confirmed-vulnerability count. After review:

- four paper-known BFLA cases have new clean before/after proof;
- the selected `CVE_2025_0802` case retains the earlier permission-aware SQL validation;
- six other paper-known cases were surfaced but remain incompletely verified or differently classified;
- four entries are likely non-policy effects rather than BAC; and
- fourteen additional entries remain unconfirmed.

The project therefore supports a scoped reproduction of multiple supplied cases. It does not reproduce the paper's complete 20-application evaluation.

## 2. DeepSeek restoration and reanalysis

The replacement key was entered directly into a private runner file, not Git or chat. The private file is mode 0600. A minimal LiteLLM request succeeded. The artifact requested `deepseek/deepseek-chat`, but the provider response identified the served model as `deepseek-flash`.

This differs from the camera-ready paper's DeepSeek-V3 setup. The distinction is experimental metadata, not a cosmetic naming difference.

The saved-corpus reanalysis:

- backed up every source YAML before modification;
- loaded the artifact's original parameter-filtering prompt;
- analysed only requests eligible for the authors' LLM step;
- saved a per-target and aggregate summary; and
- retained the full private log under `/srv/bacfuzz/runs/deepseek-reanalysis-20261213T061002Z/`.

| Target | Eligible files with references |
|---|---:|
| `CVE_2023_43663` | 64 |
| `CVE_2023_46449` | 2 |
| `CVE_2024_3139` | 5 |
| `CVE_2024_40480` | 3 |
| `CVE_2024_55232` | 9 |
| `CVE_2024_7658` | 30 |
| `CVE_2024_9082` | 12 |
| `CVE_2025_0802` | 6 |
| `CVE_2025_0843` | 8 |
| `CVE_2025_3537` | 0 |
| **Total files with references** | **139** |

`CVE_2025_3537` still produced BFLA candidates because cross-role function replay does not require a reference parameter. A zero reference count only limits BOLA mutation coverage.

## 3. Updated checker outcomes

The checker batch is preserved under `/srv/bacfuzz/runs/deepseek-checkers-20261213T062828Z/`. Each target has its own build log, start/end time, exit status, checker log, private final recap and sanitized summary.

The camera-ready paper's appendix lists 15 CVEs. The ten CVE-named artifact scripts cover twelve of them because the `CVE_2025_3537` application also contains the `CVE_2025_3536` endpoint, and the `CVE_2024_55232` application also contains the `CVE_2024_55231` endpoint.

| Artifact target | Paper-known case(s) | Updated recap | Expected endpoint/effect review |
|---|---|---|---|
| `CVE_2023_43663` | BFLA | 2 BFLA, 1 BOLA | Known module-disable case not observed. The three entries affect session/analytics state rather than the protected operation. |
| `CVE_2023_46449` | BOLA | 3 BFLA, 3 BOLA | `edit_update.php`/`user_id` observed, but labelled BFLA. Object ownership was not cleanly checked. |
| `CVE_2024_3139` | BFLA | 1 BFLA | Expected `Users.php`/`id` case cleanly verified. |
| `CVE_2024_40480` | BFLA | 4 BFLA | Expected `admin/update.php`/`uemail` case cleanly verified; three additional admin-operation candidates remain unconfirmed. |
| `CVE_2024_55232` | two BOLA cases (`55231`, `55232`) | 2 BFLA | Both expected note endpoints observed but labelled BFLA; ownership was not cleanly checked. |
| `CVE_2024_7658` | BFLA | 2 BFLA | Expected path and `file_id` observed, but SQL only proves an action-log insert, not protected file access. |
| `CVE_2024_9082` | BFLA | 1 BFLA, 1 BOLA | Expected `Users.php`/`id` entry was labelled BOLA and had no parsed SQL effect. |
| `CVE_2025_0802` | BFLA | 4 BFLA | Expected `User.php`/`del_id` case retains the earlier permission-aware SQL validation. |
| `CVE_2025_0843` | BFLA | 2 BFLA | Expected `del.php`/`del` case cleanly verified; one additional edit candidate remains unconfirmed. |
| `CVE_2025_3537` | two BFLA cases (`3536`, `3537`) | 3 BFLA | `update-user.php`/`user_id` cleanly verified. `delete-user.php`/`id` is source-supported but was not in the clean batch. |

The detailed 29-entry disposition is `evidence/deepseek-candidate-review-Dec13.json`. It records a reason for every entry and deliberately leaves unsupported findings unconfirmed.

## 4. Clean before/after verification

The validator resets only the named disposable target, records a database value or row count, sends one request without an authenticated application session, records the database again, then moves to the next target. Its private run is:

```text
/srv/bacfuzz/runs/known-case-validation-20261213T075349Z/
```

| Case | Unauthorized request | Before | After | HTTP | Result |
|---|---|---|---|---:|---|
| `CVE_2025_0843` | `GET /del.php?del=<student_id>` | selected student count 1 | count 0 | 302 | verified |
| `CVE_2025_3537` | `POST /admin/update-user.php user_id=<user_id>` | seeded user name | replay marker | 302 | verified |
| `CVE_2024_3139` | `POST /lms/classes/Users.php?f=save id=<id>` | seeded first name | replay marker | 200 | verified |
| `CVE_2024_40480` | `GET /admin/update.php?uemail=<email>` | selected user count 1 | count 0 | 302 | verified |

Why these are authorization failures rather than ordinary successful requests:

- the paths are admin/user-management operations in the supplied UI and paper;
- the requests were sent without an authenticated application session;
- the handlers either lack an authorization guard or issue a redirect without terminating execution; and
- the protected database state changed after the unauthorized request.

The shareable summary is `evidence/known-case-validation-Dec13-summary.json`. Response bodies and runtime logs remain private.

## 5. Comparison with the camera-ready paper

We compared against the author-supplied camera-ready PDF dated November 9, 2026, not the arXiv draft.

| Experimental factor | Camera-ready paper | This project |
|---|---|---|
| Application scope | 20 applications; 17 known issues including DVWA/XVWA | ten CVE-specific scripts covering twelve paper CVEs |
| Collection/checking budget | up to 24 hours MainDriver plus 24 hours ActiveChecker | preserved bounded corpora plus one five-minute updated checker run per target |
| Repetitions | three, averaged | one updated run per target |
| Compute | 8 CPUs, 32 GB RAM | SPHERE runner allocated 4 cores, 8 GB RAM |
| LLM | DeepSeek-V3 | requested `deepseek-chat`; provider served `deepseek-flash` |
| Paper result | 16/17 known; 18 other TP; 4 FP | 29 alerts reviewed; four new clean verifications plus one earlier permission-aware validation |

The paper also missed `CVE_2023_43663` because the submitted module name is translated to a different database key before SQL checking. Our bounded run likewise did not surface the paper-known module-disable operation. Our three alerts for that target concerned unrelated session or analytics tables, so they do not turn the known miss into a success.

The paper classifies `CVE_2023_46449` and the two note cases as BOLA. Our run surfaced the corresponding endpoints but labelled them BFLA. The correct scientific conclusion is a classification difference requiring ownership-specific replay, not an exact reproduction.

## 6. Blocked and out-of-scope work

The separate SMF target remains blocked. Its Compose definition references `WUT/_resources/db.sql`, but that file is absent from the pinned artifact. We inspected the pinned tree and attempted initialization; without the referenced fixture database, a clean SMF state cannot be constructed from the authors' available artifact. We did not invent or import an unverified replacement database.

The paper's WordPress/WCFM, DVWA, XVWA, OpenCart, ZenCart and phpBB evaluations are not part of the ten CVE-specific launch-script campaign completed here. The project must not claim the paper's entire 20-application result.

## 7. Reproduction and evidence map

Reviewed public artifacts:

- `evidence/deepseek-checker-Dec13-summary.json` - all 29 sanitized entries;
- `evidence/deepseek-candidate-review-Dec13.json` - permission/effect disposition for every entry;
- `evidence/known-case-validation-Dec13-summary.json` - four clean before/after results;
- `scripts/reanalyze-saved-corpora.py` - backup and LLM reanalysis;
- `scripts/run-checker-only-targets.sh` - sequential updated checker campaign;
- `scripts/aggregate-deepseek-results.py` - sanitized aggregation; and
- `scripts/validate-known-cases.sh` - clean direct replay validator.

Private SPHERE evidence:

```text
/srv/bacfuzz/runs/deepseek-reanalysis-20261213T061002Z/
/srv/bacfuzz/runs/deepseek-checkers-20261213T062828Z/
/srv/bacfuzz/runs/known-case-validation-20261213T075349Z/
```

Raw requests, cookies, login state, parameter values, model credentials, response bodies and unredacted SQL remain private and group-writable on the shared runner.

## 8. Safe claim language

Supported:

> Using the authors' pinned public artifact, we completed bounded collection and updated checking for all ten CVE-specific launch targets. DeepSeek analysis succeeded for all 1,776 eligible saved requests, and the ten updated checker runs exited cleanly. We cleanly reproduced four paper-known BFLA cases with unauthorized database before/after evidence and separately retained permission-aware SQL validation for the selected `CVE_2025_0802` case.

Also supported:

> Eleven of the twelve paper-known endpoint/parameter families represented by those ten target scripts appeared among the updated alerts. Several were differently classified or lacked sufficient effect/ownership evidence, so endpoint matching is not counted as verification.

Not supported:

- all 29 alerts are vulnerabilities;
- all twelve represented paper CVEs were verified;
- the project reproduced 16 of 17 known issues;
- the project reproduced the authors' 18 new findings; or
- the project repeated the complete 20-application evaluation.

