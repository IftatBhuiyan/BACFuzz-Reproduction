# Team handoff - updated December 13, 2026

## Pull the completed experimental record

The current reviewed work is on `final/post-midterm-reproduction-docs`.

From an existing checkout with no conflicting local changes:

```sh
git fetch origin
git switch final/post-midterm-reproduction-docs
git pull --ff-only
```

For a new checkout:

```sh
git clone --branch final/post-midterm-reproduction-docs \
  https://github.com/IftatBhuiyan/BACFuzz-Reproduction.git
```

If Git reports local changes or a conflict, preserve that work before switching. Do not reset or overwrite another member's changes.

## Current result

The bounded artifact reproduction is experimentally complete:

- all ten CVE-specific launch targets have corrected MainDriver corpora;
- all 1,776 DeepSeek-eligible saved requests were analysed with zero failures;
- all ten updated checker runs exited 0 with zero tracebacks;
- the recaps contain 29 reviewed alerts: 24 BFLA labels and 5 BOLA labels;
- every alert has a permission/effect disposition;
- ten paper-known cases have clean role or ownership evidence and an observed protected effect; and
- the selected `CVE_2025_0802` case retains its earlier permission-aware SQL validation;
- all fourteen additional alerts have been clean-tested: nine verified BFLA effects, three policy-undetermined entries and two no-effect entries.

Start with [the December 13 completion record](experiment-Dec13-deepseek-completion.md). The public evidence files are:

- [updated checker aggregate](../evidence/deepseek-checker-Dec13-summary.json);
- [candidate-by-candidate review](../evidence/deepseek-candidate-review-Dec13.json);
- [clean before/after summary](../evidence/known-case-validation-Dec13-summary.json);
- [remaining paper-case validation](../evidence/remaining-paper-validation-Dec13-summary.json); and
- [additional-alert validation](../evidence/additional-alert-validation-Dec13-summary.json).

## Access the shared runner

1. Open `https://dev-bacfuzz.xdc.sphere-testbed.net/jupyter`.
2. Select `vm: runner`.
3. Open `/srv/bacfuzz/BACFuzz-Project` for the current branch checkout.
4. Open `/srv/bacfuzz/runs` for private experiment bundles.

Current private evidence:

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

The checkout and run root are owned by the shared `bacfuzz` group. Iftat, Arian and Taamim should have read/write access. The primary `CVE_2025_0802` target was restored and returned HTTP 200 after the last run.

## What may be shared

Git contains reviewed documentation, scripts and sanitized evidence. Raw request YAML, cookies, login states, request values, model credentials, response bodies and unredacted SQL remain under `/srv/bacfuzz/runs` and must not be committed.

The camera-ready comparison is based on the author-supplied November 9 manuscript. It records the important differences from the paper: five-minute checker runs rather than 24 hours, one repetition rather than three, 4 cores/8 GB rather than 8 CPUs/32 GB, and provider-served `deepseek-flash` rather than DeepSeek-V3.

## Remaining blocker

The separate SMF target cannot be initialized from the pinned artifact because its Compose definition references the absent `WUT/_resources/db.sql`. Do not substitute an unverified database and describe the case as reproduced. This is the only artifact blocker carried into the final experimental record.

No represented paper-case or additional-alert validation is pending. Reconstruction of a trustworthy SMF fixture or longer repeated campaigns would be scope expansion rather than unfinished bounded execution.
