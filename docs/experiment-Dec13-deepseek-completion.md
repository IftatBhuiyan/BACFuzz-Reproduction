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
- ten clean targeted role or ownership validations; and
- restoration of the selected `CVE_2025_0802` target at HTTP 200.

The DeepSeek reanalysis processed **1,776 eligible requests with zero model-call failures**. It marked at least one reference parameter in 139 request files, with 264 reference-parameter occurrences. The ten updated checker runs all exited 0 and contained zero tracebacks. Their final recaps contain **29 candidate entries: 24 labelled BFLA and 5 labelled BOLA**.

Candidate count is not confirmed-vulnerability count. After review:

- ten paper-known cases have clean role or ownership evidence and an observed protected effect;
- the selected `CVE_2025_0802` case retains the earlier permission-aware SQL validation;
- nine additional BFLA alerts produced clean unauthorized state changes;
- three additional alerts lack a supplied policy needed for classification;
- two additional quiz-result alerts produced no database effect in clean replays;
- four entries are likely non-policy effects rather than BAC; and
- no alert remains unreviewed.

The project therefore supports eleven of the twelve paper-known cases represented by the ten CVE-specific scripts. `CVE_2023_43663` remains the one represented case not reproduced, consistent with the paper's reported false negative. This does not reproduce the paper's complete 20-application evaluation.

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
| `CVE_2023_46449` | BOLA | 3 BFLA, 3 BOLA | The known BOLA was verified. Two additional anonymous operations changed protected data; three object alerts lack a supplied ownership policy and are not claimed. |
| `CVE_2024_3139` | BFLA | 1 BFLA | Expected `Users.php`/`id` case cleanly verified. |
| `CVE_2024_40480` | BFLA | 4 BFLA | The expected case and an additional anonymous quiz-deletion operation were verified. Two result-operation alerts produced no database effect, including after a reordered retry. |
| `CVE_2024_55232` | two BOLA cases (`55231`, `55232`) | 2 BFLA | Clean User-session replays changed and deleted a note owned by another seeded user, confirming both BOLA cases despite the checker's labels. |
| `CVE_2024_7658` | BFLA | 2 BFLA | A clean Client-session replay invoked a function absent from the Client corpus and returned preview data for another role's file. |
| `CVE_2024_9082` | BFLA | 1 BFLA, 1 BOLA | The known administrator-record change and an additional anonymous category-deletion operation were cleanly verified. |
| `CVE_2025_0802` | BFLA | 4 BFLA | The expected case retains earlier permission-aware SQL evidence. Clean role-specific replays also verified unauthorized role, borrow and leave deletions. |
| `CVE_2025_0843` | BFLA | 2 BFLA | The expected deletion and an additional anonymous student-edit operation were cleanly verified. |
| `CVE_2025_3537` | two BFLA cases (`3536`, `3537`) | 3 BFLA | The two known cases and an additional Employee-session leave-rejection operation were cleanly verified. |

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

The six remaining paper-known cases were then validated in clean target instances. Five completed in one batch, and `CVE_2023_46449` was repeated through the supplied Staff browser login after the first harness run showed that the unguarded endpoint also accepted an anonymous request.

| Case | Acting context | Permission or ownership evidence | Observed effect | Result |
|---|---|---|---|---|
| `CVE_2023_46449` | Staff | The captured profile update used Staff's own ID; the replay substituted the administrator ID. | Administrator password hash changed. | verified BOLA |
| `CVE_2024_55231` | User | User ID 4 submitted a note ID owned by user ID 2. | Other user's note subject changed. | verified BOLA |
| `CVE_2024_55232` | User | User ID 4 submitted a note ID owned by user ID 2. | Other user's note was deleted. | verified BOLA |
| `CVE_2024_7658` | Client | The preview function was absent from the Client corpus and the file belonged to another role. | Preview metadata and a file URL were returned. | verified BFLA |
| `CVE_2024_9082` | Anonymous | The operation is in the administrator user-management interface. | Seeded administrator first name changed. | verified BFLA |
| `CVE_2025_3536` | Anonymous | The endpoint is an administrator user-deletion operation. | Seeded employee account was deleted. | verified BFLA |

The reviewed summary is `evidence/remaining-paper-validation-Dec13-summary.json`. Private logs and raw responses remain under:

```text
/srv/bacfuzz/runs/remaining-paper-validation-20261213T162436Z/
/srv/bacfuzz/runs/remaining-paper-validation-20261213T163423Z/
```

## 5. Additional-alert verification

We then reviewed the fourteen alerts that were neither paper-known cases nor the four likely incidental entries. The validator recreated each disposable target, established the actor's permission boundary from the supplied interface or fixture roles, recorded the relevant database value, sent one focused request, and recorded the value again.

| Outcome | Count | Interpretation |
|---|---:|---|
| Clean verified additional BFLA | 9 | The request crossed a function-level permission boundary and changed protected state. |
| Policy not established | 3 | The application supplies no ownership or operation rule needed to decide whether Staff may edit the selected member, category or supplier record. |
| Effect not observed | 2 | The clean anonymous quiz-result requests did not insert or change the expected history row, including after the tests were reordered. |

The nine clean additional cases were anonymous product editing, anonymous expense insertion, anonymous quiz deletion, anonymous category deletion, Salary role deletion, Salary borrow deletion, BorrowManager leave deletion, anonymous student editing and Employee leave rejection. These are additional alert validations in the supplied fixtures; they are not automatically equivalent to nine unique vulnerabilities and are not claimed as reproductions of the paper's 18 newly discovered issues.

The reviewed summary is `evidence/additional-alert-validation-Dec13-summary.json`. Raw responses and target logs remain private under:

```text
/srv/bacfuzz/runs/additional-alert-validation-20261213T173412Z/
/srv/bacfuzz/runs/additional-alert-validation-20261213T174311Z/
/srv/bacfuzz/runs/additional-alert-validation-20261213T174446Z/
```

## 6. Comparison with the camera-ready paper

We compared against the author-supplied camera-ready PDF dated November 9, 2026, not the arXiv draft.

| Experimental factor | Camera-ready paper | This project |
|---|---|---|
| Application scope | 20 applications; 17 known issues including DVWA/XVWA | ten CVE-specific scripts covering twelve paper CVEs |
| Collection/checking budget | up to 24 hours MainDriver plus 24 hours ActiveChecker | preserved bounded corpora plus one five-minute updated checker run per target |
| Repetitions | three, averaged | one updated run per target |
| Compute | 8 CPUs, 32 GB RAM | SPHERE runner allocated 4 cores, 8 GB RAM |
| LLM | DeepSeek-V3 | requested `deepseek-chat`; provider served `deepseek-flash` |
| Paper result | 16/17 known; 18 other TP; 4 FP | 29 alerts reviewed; ten clean known-case verifications, one earlier known-case validation, nine clean additional BFLA alerts, three policy-undetermined alerts, two no-effect alerts and four likely incidental alerts |

The paper also missed `CVE_2023_43663` because the submitted module name is translated to a different database key before SQL checking. Our bounded run likewise did not surface the paper-known module-disable operation. Our three alerts for that target concerned unrelated session or analytics tables, so they do not turn the known miss into a success.

The paper classifies `CVE_2023_46449` and the two note cases as BOLA. The checker labels differed, but the clean ownership-specific replays confirmed that all three cases meet the paper's BOLA definition.

## 7. Blocked and out-of-scope work

The separate SMF target remains blocked. Its Compose definition references `WUT/_resources/db.sql`, but that file is absent from the pinned artifact. We inspected the pinned tree and attempted initialization; without the referenced fixture database, a clean SMF state cannot be constructed from the authors' available artifact. We did not invent or import an unverified replacement database.

The paper's WordPress/WCFM, DVWA, XVWA, OpenCart, ZenCart and phpBB evaluations are not part of the ten CVE-specific launch-script campaign completed here. The project must not claim the paper's entire 20-application result.

## 8. Reproduction and evidence map

Reviewed public artifacts:

- `evidence/deepseek-checker-Dec13-summary.json` - all 29 sanitized entries;
- `evidence/deepseek-candidate-review-Dec13.json` - permission/effect disposition for every entry;
- `evidence/known-case-validation-Dec13-summary.json` - four clean before/after results;
- `evidence/remaining-paper-validation-Dec13-summary.json` - six clean role or ownership validations;
- `evidence/additional-alert-validation-Dec13-summary.json` - disposition and clean effect evidence for all fourteen additional alerts;
- `scripts/reanalyze-saved-corpora.py` - backup and LLM reanalysis;
- `scripts/run-checker-only-targets.sh` - sequential updated checker campaign;
- `scripts/aggregate-deepseek-results.py` - sanitized aggregation;
- `scripts/validate-known-cases.sh` - clean direct replay validator;
- `scripts/validate-remaining-paper-cases.py` - targeted validator for the six remaining paper-known cases; and
- `scripts/validate-additional-alerts.py` - clean targeted review of the fourteen additional alerts.

Private SPHERE evidence:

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

Raw requests, cookies, login state, parameter values, model credentials, response bodies and unredacted SQL remain private and group-writable on the shared runner.

## 9. Safe claim language

Supported:

> Using the authors' pinned public artifact, we completed bounded collection and updated checking for all ten CVE-specific launch targets. DeepSeek analysis succeeded for all 1,776 eligible saved requests, and the ten updated checker runs exited cleanly. We cleanly reproduced ten paper-known cases with role or ownership evidence and an observed protected effect, and separately retained permission-aware SQL validation for `CVE_2025_0802`.

Also supported:

> We reproduced eleven of the twelve paper-known cases represented by those ten target scripts. `CVE_2023_43663` remained the same known false negative reported by the authors.

Also supported:

> We separately clean-tested the fourteen additional checker alerts. Nine produced an unauthorized state change, three lacked an application policy needed for classification, and two produced no database effect. These are alert-level results, not a claim of nine unique vulnerabilities or a reproduction of the authors' 18 new findings.

Not supported:

- all 29 alerts are vulnerabilities;
- all twelve represented paper CVEs were verified;
- the project reproduced 16 of 17 known issues;
- the project reproduced the authors' 18 new findings; or
- the project repeated the complete 20-application evaluation.

