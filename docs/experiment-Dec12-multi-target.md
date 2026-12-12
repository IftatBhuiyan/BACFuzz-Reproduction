# BACFuzz: additional supplied-target campaigns

**Course:** Hunter College CSCI 493 — Introduction to Computer Security

**Work date:** December 12, 2026

**Group:** Iftat Bhuiyan, Arian Berisha and Taamim Naamid

**Upstream artifact:** `94470790c0941c7cb628712b81e10e154d97928a`

## 1. Purpose and outcome

After restoring the shared SPHERE runner, we extended the reproduction beyond the original `CVE_2025_0802` target. We ran new bounded MainDriver collections and clean ActiveChecker replays against three more applications supplied in the authors' artifact:

- `CVE_2025_0843`
- `CVE_2024_9082`
- `CVE_2025_3537`

All three target builds succeeded, all three corrected MainDriver runs exited 0, and all three five-minute ActiveChecker runs exited 0 without a traceback. The runs produced seven BFLA candidates with backend SQL evidence. These are automated candidates, not seven confirmed vulnerabilities. None of the new recap entries contained BACFuzz's repeated verification-proof marker, and the application-specific permission rules still need to be reviewed.

The original `CVE_2025_0802` target was restored after the new campaigns and returned HTTP 200.

## 2. Experimental controls

Each target used its own timestamped directory under `/srv/bacfuzz/runs/`. We ran the targets sequentially so Docker ports, target databases, browser state and `/shared-tmpfs` evidence could not overlap. The procedure for each runnable target was:

1. Build and start the authors' supplied Docker target.
2. Confirm its expected HTTP status.
3. Run MainDriver with the roles and URL from the target's artifact script.
4. Record the role-separated native corpus and parameter dictionary.
5. Recreate the containers from the supplied database seed.
6. Run ActiveChecker with a five-minute campaign budget and an eight-minute outer watchdog.
7. Copy the new private recap into the target's run directory and generate an allowlist-based sanitized summary.
8. Retain raw logs and recaps only on the shared runner because they may contain cookies, request bodies, parameter values and SQL values.

The replacement SPHERE runner uses Debian 11 because the requested Ubuntu 24.04 image failed to materialize on the assigned facility. The supplied PHP/MySQL containers, pinned Python 3.11 environment and upstream BACFuzz revision remained the same.

## 3. MainDriver collections

| Target | Admin | Second authenticated role | Anonymous | Dictionary | Total files | Exit |
|---|---:|---:|---:|---:|---:|---:|
| `CVE_2025_0843` | 9 | User: 20 | 20 | 1 | 50 | 0 |
| `CVE_2024_9082` | 79 | Staff: 69 | 24 | 1 | 173 | 0 |
| `CVE_2025_3537` | 79 | Employee: 10 | 4 | 1 | 94 | 0 |

The first `CVE_2025_0843` attempt used `127.0.0.1` while the supplied auto-login fixture redirected Admin to `localhost`. BACFuzz therefore treated the Admin dashboard as outside the crawl domain. We preserved that partial attempt, reset the target, and reran with the artifact's exact `localhost` URL. The corrected corpus above contains all three roles.

## 4. ActiveChecker results

| Target | Log lines | Tracebacks | Candidates | Candidate roles | Methods | SQL evidence | Proof markers |
|---|---:|---:|---:|---|---|---|---:|
| `CVE_2025_0843` | 87,806 | 0 | 2 | User: 1; Anonymous: 1 | GET: 1; POST: 1 | Present for both | 0 |
| `CVE_2024_9082` | 69,149 | 0 | 2 | Staff: 1; Anonymous: 1 | POST: 2 | Present for both | 0 |
| `CVE_2025_3537` | 38,243 | 0 | 3 | Employee: 2; Anonymous: 1 | GET: 1; POST: 2 | Present for all three | 0 |

All seven entries were classified by BACFuzz as BFLA candidates. SQL evidence establishes that a replay reached a recorded database operation; it does not by itself establish that the operation violated the tested role's intended permission. We therefore report the entries as candidates pending permission-aware review.

## 5. LLM limitation and its effect

The shared runner did not have a `DEEPSEEK_API_KEY`. MainDriver caught ten, 150 and 63 provider authentication errors for `CVE_2025_0843`, `CVE_2024_9082` and `CVE_2025_3537`, respectively, and completed the browser collections with exit 0. The parameter dictionary was written, but the LLM identified zero reference parameters.

This limitation matters differently for the two BACFuzz test classes:

- BFLA replay can still compare requests collected under different role contexts, so the checker produced the candidates summarized above.
- BOLA mutation depends on reference-parameter selection. These runs do not provide complete BOLA coverage and must not be presented as negative BOLA results.

A zero-finding BOLA statement would be unsupported for these campaigns.

## 6. SMF artifact blocker

We attempted to start the supplied `app_smf` target associated with the previously researched SMF case. Its Compose build references `WUT/_resources/db.sql`, but that file is absent from the pinned public artifact. A Git tree and history check found resource databases for other applications but no tracked `WUT/_resources/db.sql`. The target therefore could not be initialized from the public files as supplied.

This is an artifact-completeness blocker, not a BACFuzz detection result. We saved the failed build output in the private SMF run directory and did not substitute an unverified database dump.

## 7. Evidence locations

Private run directories on the shared runner:

```text
/srv/bacfuzz/runs/CVE_2025_0843-20261212T204620Z/
/srv/bacfuzz/runs/CVE_2024_9082-20261212T205900Z/
/srv/bacfuzz/runs/CVE_2025_3537-20261212T211049Z/
/srv/bacfuzz/runs/smf-20261212T204339Z/
```

The three successful directories contain build metadata, driver and checker timestamps, exit statuses, private logs, the private recap and a sanitized `summary.json`. They are group-owned by `bacfuzz` and group-writable so all three project members can continue the review.

The public aggregate is `evidence/multi-target-Dec12-summary.json`. It contains counts only and excludes URLs, parameter names, request data, cookies and SQL content.

## 8. Supported claims and remaining work

Supported:

- We completed native collection and bounded checking on three additional author-supplied applications.
- The three corrected collections contain 317 native files in total, including three parameter dictionaries.
- The three checker runs completed without tracebacks and reported seven BFLA candidates with SQL evidence.
- The SMF target is incomplete in the pinned public artifact because its referenced database seed is absent.

Not yet supported:

- The seven new candidates are confirmed vulnerabilities.
- The new campaigns reproduced the paper's per-CVE findings.
- The runs tested BOLA completely.
- The group reproduced the paper's complete 20-application evaluation.

Next, review each candidate against the target's operation-specific permission rules, then perform focused clean before/after replays only for candidates that remain plausible. The already validated `CVE_2025_0802` `User.php`/`del_id` case remains the strongest confirmed project result.
