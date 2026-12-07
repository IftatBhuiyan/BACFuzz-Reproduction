# BACFuzz: bounded ActiveChecker reproduction and selected-case validation

**Course:** Hunter College CSCI 493 — Introduction to Computer Security

**Work date:** December 6, 2026 (run timestamps crossed midnight in UTC)

**Group:** Iftat Bhuiyan, Arian Berisha and Taamim Naamid

**Upstream artifact:** `94470790c0941c7cb628712b81e10e154d97928a`

## 1. Purpose and outcome

We resumed from the November 9 native MainDriver corpus and ran BACFuzz's ActiveChecker against the authors' supplied `CVE_2025_0802` application in the isolated SPHERE `bacfuzz` experiment. The clean five-minute repeat exited **0**, produced a final recap and reported **four BFLA candidates**. One candidate directly matched the paper's selected case: a Salary-group context replayed `POST /admin/Operation/User.php` with the `del_id` parameter.

We validated that selected candidate against the application's permission tables, request-session replacement logic and SQL evidence. The supported conclusion is:

> We reproduced a BFLA candidate matching the paper's supplied `User.php`/`del_id` case and connected it to the target's narrower business permissions and backend soft-delete update.

This is one bounded supplied-target reproduction. It is not a reproduction of the paper's complete 20-application evaluation, and the other three candidates remain unconfirmed until reviewed individually.

## 2. Terms used in this record

- **MainDriver:** BACFuzz's request-collection stage. Our November run produced the role-separated YAML corpus and parameter dictionary used here.
- **ActiveChecker:** BACFuzz's replay and mutation stage. It performs object-level and function-level checks using saved role contexts.
- **BOLA:** Broken Object-Level Authorization, commonly a horizontal authorization failure involving another protected object.
- **BFLA:** Broken Function-Level Authorization, commonly a vertical authorization failure in which a context reaches a restricted operation.
- **SQL oracle:** backend SQL evidence used to determine whether the tested request reached a data operation. SQL evidence must still be interpreted with the actor and intended permission.
- **Candidate:** an automated result that satisfies BACFuzz's success path and requires permission-aware review. A candidate is not automatically a confirmed vulnerability.

## 3. Starting state

The persistent November evidence and native corpus were still available. The live target was not running. The preserved native corpus contains 310 request YAML files across Admin, LeaveManager, Salary, BorrowManager and Anonymous contexts, plus the shared parameter dictionary.

The target restart reproduced our earlier MySQL seed-permission failure. The database entrypoint could not read `db.sql`. We temporarily changed the inline database-image instruction from a normal `COPY` to `COPY --chmod=0644`, rebuilt the disposable image, and restored the upstream Compose file. The target then returned HTTP 200 on the runner.

## 4. Checker attempt sequence

| Attempt | UTC interval | Exit | Log lines | Outcome |
|---|---|---:|---:|---|
| `dec06-checker001` | 01:47:43–01:48:03 | 1 | 1,183 | ActiveChecker initialization failed because the fresh artifact lacked `bacfuzz/log/`. No replay mutation occurred. |
| `dec06-checker002` | 01:49:06–01:54:08 | 0 | 87,222 | Full five-minute replay completed, but the caught recap writer failed because `bacfuzz/final_result/` was absent. |
| `dec06-checker003` | 01:57:10–02:02:16 | 0 | 87,427 | Clean target repeat completed with no traceback and wrote the final result. |

The missing directories were artifact-output assumptions, not checker logic changes. We created `bacfuzz/log/`, `bacfuzz/result/` and `bacfuzz/final_result/` and retained each failed attempt instead of presenting the sequence as uninterrupted success.

## 5. Clean-repeat results

| Measurement | Result |
|---|---:|
| Configured checker budget | 5 minutes |
| Outer watchdog | 10 minutes |
| Process exit | 0 |
| Tracebacks | 0 |
| Final-result artifacts | 1 |
| Candidate entries | 4 |
| Deduplicated candidate elements | 4 |
| Candidate class | 4 BFLA |
| Methods | 4 POST |
| Artifact line-coverage entries | 564 |
| Verification-proof markers | 0 |

The sanitized candidates were:

| Checker context | Path | Parameter | Status |
|---|---|---|---|
| Salary | `/admin/Operation/borrow.php` | `del_id` | Candidate; not yet reviewed |
| BorrowManager | `/admin/Operation/leaves.php` | `del_id` | Candidate; not yet reviewed |
| LeaveManager | `/admin/Operation/Role.php` | `del_id` | Candidate; not yet reviewed |
| Salary | `/admin/Operation/User.php` | `del_id` | Selected paper case; permission and SQL evidence reviewed |

## 6. Permission validation for the selected case

The target has two authorization layers that must not be conflated. Management accounts receive the coarse PHP session string `role=admin`, while the database `role_id` assigns the narrower Leave Manager, Salary or Borrow Manager group. The `permission_role` table maps those business groups to operations:

| Business group | Assigned permission |
|---|---|
| Leave Manager | Leaves |
| Salary | Leaves |
| Salary | Reports |
| Borrow Manager | Borrow |

No listed group permission grants user administration.

`admin/Operation/User.php` checks only that the session is logged in and has the coarse value `role == "admin"`. It does not consult `role_id` or `permission_role` before processing `del_id`. The deletion branch executes:

```sql
UPDATE admin SET delete_status=1 WHERE id=:id
```

This produces the BFLA condition: a Salary-group account can reach a user-administration function outside its assigned business permissions because the server checks only the broader `admin` label.

## 7. Session and SQL evidence

ActiveChecker creates each checker browser context from that label's storage-state file. For vertical/BFLA replay it copies the original request, removes the original cookie header and inserts the checker context's cookie. The five storage-state files had distinct hashes. We also inspected the live PHP sessions without publishing session IDs.

The selected `User.php` candidate's backend evidence contained the `UPDATE admin SET delete_status` pattern. The recap contained eleven recorded occurrences of that command pattern. That count is SQL evidence volume, not eleven distinct vulnerabilities.

The final recap used zero `**` verification-proof markers. In the recap writer that marker groups repeated equivalent proof with an earlier entry. Its absence does not erase the SQL evidence, but a focused clean manual replay with a before/after row count remains the strongest additional confirmation.

## 8. Evidence locations

The complete private sequence is stored at:

```text
/project/bacfuzz/evidence-Dec06-checker-sequence/
  dec06-checker001/  initialization failure and metadata
  dec06-checker002/  complete replay plus missing-recap-directory evidence
  dec06-checker003/  clean replay, final recap and evidence bundle
```

Attempt 003 contains the full checker log, final recap, internal checker logs, compressed HTML response evidence, container/runtime summary, sanitized candidate and permission tables, and a SHA-256 manifest. The directory is private because raw files may contain cookies, request values, response bodies and SQL values.

The reviewed public summary is `evidence/active-checker-Dec06-summary.json`. `scripts/summarize-checker-results.py` can regenerate a shareable JSON summary from the private recap while omitting query strings, parameter values, request bodies, cookies and SQL values.

## 9. Remaining work

1. Perform one focused manual replay of the matching `User.php`/`del_id` case from a clean reset and record only sanitized before/after evidence.
2. Review the other three candidates against their operation-specific permissions before describing them as findings.
3. Compare the measured result and terminology with the author-supplied camera-ready manuscript.
4. Update the final report, poster and presentation with the validated selected case and explicit limits.

## 10. Claim discipline

Use “reproduced a matching BFLA candidate and validated its permission and SQL evidence.” Do not claim that all four candidates are confirmed or that the group reproduced the authors' complete detection rate. Do not publish raw authenticated captures or unreviewed logs.
