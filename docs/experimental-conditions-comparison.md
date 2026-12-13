# Experimental Conditions and Differences from the Camera-Ready Study

**Project:** BACFuzz reproduction  
**Comparison source:** Author-supplied camera-ready manuscript, Section 6.1 and Table 1  
**Reproduction artifact:** `websecfuzz/BACFuzz` at `94470790c0941c7cb628712b81e10e154d97928a`  
**Reproduction date:** December 13, 2026

## Purpose

This file records the conditions under which our results were produced and the ways those conditions differ from the authors' evaluation. These differences limit direct comparisons between detection counts, false-positive rates, coverage and time-to-detection measurements.

## Direct comparison

| Factor | Camera-ready study | Our reproduction | Why the difference matters |
|---|---|---|---|
| Application scope | 20 PHP applications | Ten CVE-specific launch targets from the public artifact | Our experiment covers the supplied CVE-script subset rather than the complete evaluation set. |
| Known cases represented | 17 known issues, consisting of 15 CVEs plus DVWA and XVWA | Twelve paper CVEs represented by the ten launch targets | Two supplied applications contain two paper CVEs each. DVWA, XVWA and three other paper CVEs were outside this campaign. |
| Known-case result | 16 of 17 detected | Eleven of twelve represented cases supported | `CVE-2023-43663` remained the same false negative reported by the authors. These fractions use different denominators and should not be compared as equivalent detection rates. |
| MainDriver time budget | Up to 24 hours per application | Five-minute bounded collection runs per target | Short collection can miss pages, operations, objects and role-specific requests reached by a longer crawl. |
| ActiveChecker time budget | 24 hours per application | Five-minute updated checker run per target, with an eight-minute outer watchdog | The checker had far fewer mutation and replay opportunities. A zero-alert result would not demonstrate absence of a vulnerability. |
| Repetitions | Three runs, with averages reported | One updated checker run per target | Our alert counts and timings do not average out random navigation, mutation or model behavior. |
| Compute | Virtual machine with 8 CPUs and 32 GB RAM | SPHERE runner with 4 cores and 8 GB RAM | Lower compute capacity can reduce browser, instrumentation and mutation throughput during a fixed time budget. |
| Final execution host | Operating-system release not specified in the paper | Replacement Debian 11 runner for the final multi-target and validation work | The requested Ubuntu 24.04 image repeatedly failed to materialize on the assigned SPHERE host. The initial setup and November collection had used Ubuntu 24.04.4. |
| LLM reported by provider | DeepSeek-V3 | Artifact requested `deepseek/deepseek-chat`; provider reported `deepseek-flash` | The served model can select different reference parameters and can behave differently under the same prompt. |
| LLM execution point | Parameter analysis was part of the authors' full experimental pipeline | Most corpora were first collected without a working key, then 1,776 eligible saved requests were reanalysed | The reanalysis repaired reference labels for checker mutation but did not extend the already completed browser crawl. |
| LLM repetitions | Included within three complete experimental repetitions | One saved-corpus reanalysis pass; a two-call component check was performed earlier | We measured zero call failures in the reanalysis, but did not measure variation across complete repeated campaigns. |
| Reference-analysis result | Per-target reference-selection counts were not reported | 139 request files contained 264 reference-parameter occurrences | These counts describe our saved corpus and should not be presented as a comparison with an author-reported baseline. |
| Request corpus | Produced by the authors' 24-hour MainDriver stages | 2,341 captured requests plus ten parameter dictionaries from bounded runs | Corpus size and reachable functionality differ because of crawl duration, environment state and browser interactions. |
| Automated validity repetition | Suspected BAC cases were repeatedly mutated and checked, up to the configured repetition limit | Updated recaps contained zero automated verification-proof markers | We did not treat the 29 checker alerts as confirmed vulnerabilities. |
| Verification method | Automated SQL rules plus repeated checking | Source and permission review, ten clean paper-known tests and clean targeted review of all fourteen additional alerts | Our confirmation count comes from focused before-and-after or protected-effect checks rather than the checker recap alone. |
| Selected `CVE_2025_0802` evidence | Detected as BFLA in the study | Permission-aware SQL validation from the earlier selected-case run | This case has strong supporting evidence but was not repeated in the later ten-case clean-validation batches. |
| Additional alert handling | Authors reported 18 other true positives and 4 false positives across the full study | Of fourteen additional alerts, nine produced clean unauthorized state changes, three lacked a supplied policy and two produced no effect; four separate entries appear incidental | These are alert-level review outcomes, not proof of nine unique vulnerabilities or reproduction of the authors' 18 new findings. |
| Unique-result counting | Unique cases counted using request URL, HTTP method and SQL query | All 29 recap entries were retained and reviewed individually | Our alert total should not be compared directly with the paper's unique-vulnerability totals. |
| Database state | Human tester prepared each application with users, roles and initial data | Supplied seed databases and fixture accounts were reset before each clean validation | Resetting made before-and-after effects reproducible, while the exact data state may differ from the authors' runs. |
| Network exposure | Not detailed in the paper | Isolated SPHERE environment with loopback-only application access and no public ingress | The isolation changes deployment and access paths, though it does not change the intended application permission rules. |
| SMF availability | SMF was evaluated for `CVE-2024-7437` and `CVE-2024-7438` | SMF initialization blocked because the pinned artifact lacks `WUT/_resources/db.sql` | We did not reconstruct an unverified database and do not claim either SMF case. |

## Recorded software and runtime conditions

The paper explains the architecture and core instrumentation, but does not report every package and runtime version. We recorded the following versions so another group can distinguish environment drift from a BACFuzz result.

| Component | Our recorded condition | Comparison note |
|---|---|---|
| Python | 3.11.17 on the prepared runner; 3.11.18 recorded by the final targeted validator | The paper does not specify a Python patch version. |
| Playwright | 1.45.1 | The paper does not report its Playwright version. |
| Chromium | 127.0.6533.17 | Browser version can affect navigation and request collection. |
| LiteLLM | Version 1.44.4 recovered from official commit `3f96a8c6674ccab8f10a254d7b959e8adbed055d` | The historical PyPI distribution was unavailable, so this is an official source-install recovery rather than proof of a byte-identical wheel. |
| PHP target runtime | PHP 8.3.6 | The public target recipe did not pin every installed extension step to an immutable digest. |
| MySQL | 8.4.0 supplied target image | Clean validations recreated the seeded target database before each case. |
| UOPZ | 7.1.1 | Used by the supplied SQL instrumentation. |
| Xdebug | 3.5.3 | Observed in the supplied target runtime. |
| PCOV | 1.0.12 | Used by the supplied coverage instrumentation. |
| Upstream BACFuzz | Commit `94470790c0941c7cb628712b81e10e154d97928a` | The exact public artifact revision is fixed for our reproduction. |

## Conditions retained from the authors' design

The following aspects were kept aligned with the public artifact and paper wherever the available package allowed it.

- PHP/MySQL web applications supplied by the authors.
- Role-specific MainDriver corpora and fixture accounts.
- The authors' parameter-filtering prompt and artifact configuration, including temperature 0.2.
- Hierarchical role comparison for BFLA and reference mutation for BOLA.
- UOPZ-based SQL observation and the supplied checker implementation.
- The authors' definitions of BFLA and BOLA when classifying the final clean tests.

## Interpretation and claim limits

Our experiment can support the following statement:

> We executed every CVE-specific launch target in the pinned public artifact, completed DeepSeek analysis for 1,776 eligible saved requests, and cleanly verified ten paper-known cases using role or ownership evidence and an observed protected effect. The earlier selected-case work separately supports `CVE_2025_0802`. Of the twelve paper CVEs represented by those ten targets, only the authors' known `CVE-2023-43663` false negative was not reproduced.

Our experiment does not support the following claims:

- Reproduction of the authors' complete 20-application evaluation.
- An equivalent 16-of-17 detection rate.
- Reproduction of the authors' 18 newly discovered vulnerabilities.
- A false-positive rate comparable to the paper's reported rate.
- Equivalent line coverage, request throughput or time-to-detection results.
- Absence of BOLA when a short run produced no BOLA alert.

## Evidence locations

- `docs/experiment-Dec13-deepseek-completion.md`
- `evidence/deepseek-checker-Dec13-summary.json`
- `evidence/deepseek-candidate-review-Dec13.json`
- `evidence/known-case-validation-Dec13-summary.json`
- `evidence/remaining-paper-validation-Dec13-summary.json`
- `evidence/additional-alert-validation-Dec13-summary.json`
- Private run logs under `/srv/bacfuzz/runs/` on the shared runner
