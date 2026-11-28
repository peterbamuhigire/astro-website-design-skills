# Validation record

Run date 2026-11-28. Baseline and updated checks use the documented commands in [Contributing](../../../CONTRIBUTING.md). Normal-path and failure-path tests for the new release check use synthetic approvals only.

| Check | Unchanged baseline | Updated observation |
|---|---|---|
| Registry | 1, missing category-count block in the router | 0 after restoring the block. Design-route scan passed. |
| Checkout, skill contracts, search doctrine, source registers, portable references, source ingestion, vendored detector and slop pack | Each 0 | Each 0 |
| Routing with fixture lint | 0, 41/44 top-ranked, 44/44 top-three | 0, 42/45 top-ranked, 45/45 top-three, 24/24 owned negatives |
| Canonical per-skill validators and engine scanner | Each 0. Scanner 62/62 compliant. | Each 0, scanner 62/62 compliant. |
| pytest | 1. 248 passed, 23 failed, 9 skipped. Two failures were in the registry. The other 21 came from the five-page worked example and were specific to command or path handling on Windows. | Full rerun exit 1, 262 passed, 21 failed, 9 skipped. The registry failures are gone. Worked-example tests still select the Windows WSL executable for bare `bash` subprocesses or lose separators while splitting unquoted Windows paths. Focused tests on the final change exit 0, 34 passed, including the metadata soft-hyphen case added after the full run began. |
| Hook tests, standalone agent contract and accessibility-context test | Each 0. | Each 0 on the native path. The destructive Bash hook suite returns 61/61 there. With Git Bash first in PATH the same suite returns exit 1 and 60/61 pass because the `--no-force-with-lease` fixture is blocked by that invocation. |
| Documentation drift | Captured through the documented pytest coverage. | 0, 637 Markdown files, with explicit as-of 2026-11-28. |
| Plugin manifest generator check | Manifest already covered 62 active skills | 0, 62 skills. |

Read-only safety review covered copy instructions, both new references, the release script, fixture and CI changes. The script reads local build HTML and the manifest, writes diagnostics to output and performs no network, process, credential or publication action. The CI step applies to the existing build artifact. Reviewer identities and actual matching of the manifest inventory to customer-visible strings still require release review.

Rendered target-site link flows, metadata length, consent behaviour, form recovery, assistive use and search outcome are `NOT_ASSESSED` without a consuming build and market evidence.

## Rendered artifact follow-up

Two targeted tests failed on the previous validator as expected. It accepted modified French HTML with unchanged review evidence and accepted a Luganda review record with no rendered digest. The corrected gate hashes the exact HTML bytes and compares them with the digest included in the reviewed record. The changed-page test also verifies that updating the HTML digest without new review evidence fails.

The focused suite passed 36 tests, including English-only builds and the French, Kiswahili and Luganda approval fixtures. Skill contracts, routing with fixture lint, portable references, checkout size, the canonical i18n quick validator, source ingestion and the diff check each exited 0. The full pytest rerun at product revision `327c5af` exited 1 with 265 passed, 21 failed and 9 skipped in 331.82 seconds. The remaining failures are the Windows worked-example failures described above. Content loaded from separate assets still requires release review.

## Reading budget

Counts use `o200k_base` from tiktoken 0.14.0 with LF-normalised content. Counts estimate prompt size and do not measure billed tokens.

| File | Before | After |
|---|---:|---:|
| AGENTS.md | 6,680 | 6,603 |
| CLAUDE.md | 172 | 172 |
| README.md | 8,939 | 8,939 |
| MEMORY.md | 5,331 | 5,331 |
| .skills-engine/AGENTS-INTEGRATION.md | 137 | 137 |
| .codex/model-policy.md | 520 | 520 |
| rules/common/core.md | 458 | 458 |
| i18n | 1,294 | 1,432 |
| French Native Copy | 1,768 | 1,861 |
| Swahili Native Copy | 1,774 | 1,846 |
| Language Standards | 1,953 | 2,185 |
| Website Builder | 3,553 | 3,622 |
| Multilingual consistency reference | 1,008 | 977 |
| Shared translation procedure | 0 | 541 |
| Luganda draft route | 0 | 601 |
| Release evidence reference | 0 | 583 |

The English startup router is 77 tokens smaller and remains within 32 KiB. The README exceeds 8,000 tokens if loaded in full; use its section routing. On-demand locale reading increased, so the changed skills did not meet a zero-growth token target.
