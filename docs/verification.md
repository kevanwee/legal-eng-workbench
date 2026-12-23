# Verification

Run `python -m unittest discover -s tests -v` for candidate/release/installation invariants and `python scripts/demo.py` for the full synthetic DD example.

## Initial local result — 18 November 2026

On Windows with Python 3.14, eight lifecycle tests passed. All nine DD route scenarios passed their declared expectations. The authoring skill, generated workflow skill and five generated methods passed the skill frontmatter validator, and their Markdown resource links resolved. A wheel built and imported outside the source checkout, exporting native schemas successfully.

The DD package installed in clean Codex and Claude Code project directories, where its bundled native runtime validated its manifest. The process brief was included after a portability correction. The final replay initially hit a Windows permission error while renaming a staged installation; bounded retry handling was added, tested with an injected transient lock, and the same released package then installed successfully in both clean targets. Existing installation conflicts still fail without replacement.

See [machine-readable results](initial-verification.json). Synthetic review rejection blocks release; synthetic approval cannot create a reviewed release; changed source invalidates a candidate; changed release bytes and conflicting installations are refused. Tests also cover compatible reuse, changed reused content, and incorrect expected outcomes.

The full demo ran before the installation retry fix; its nine route results remain valid, and the corrected installation stage was rerun against that exact release. The complete lifecycle suite was rerun after the fix. This is local Windows evidence, not a claim that hosted Linux/Windows CI passed.

Rehearsal uses supplied task outputs and synthetic decisions. It executes native routing; it does not evaluate legal analysis or prove that a model was invoked. The demo checks installed artifact portability by running its native runtime from clean target folders. Actual fresh-session host discovery and legal-quality evaluation are separate next steps.

The upstream runtime is unmodified. `workbench/resources/runtime.lock.json` records source commit and artifact hash; the original license/notices remain alongside it. Local content hashes are integrity checks, not authenticated third-party signatures.

## Live invocation test, 18 November 2026

The [live invocation test](live-invocation.md) found the root cause of the audit's cross-process failure (owner-only `mkdtemp` staging), fixed it, and added a regression test. It then ran a generated skill, released by a sandboxed session, in a fresh Codex session on three unseen synthetic extracts. Approval and rejection completed under the native runner, every citation matched its source line, and an embedded document instruction was not followed. The lifecycle suite now has nine tests.

## Runtime re-pin

The bundled runtime was later re-pinned to upstream revision `4541864` (artifact SHA-256 `6f37e298…`), which removes non-essential reference text from the runtime's methodology note. Compiler and runner code are unchanged. The lifecycle tests and the demo pass on the new pin. The hashes in `initial-verification.json` record the runtime used at that time.

## Subsequent fresh-host audit

The [installation/invocation audit](host-audit/README.md) adds actual Codex model authoring of a new workflow. It also exposes a limitation the original same-process tests did not catch: a sandbox-created installed package was readable in its creating session but inaccessible to a fresh host scanner. The later generated-skill model turn also failed on a usage limit. A normal-process reinstallation passed native validation, but no fresh sandboxed source-document analysis completed. These findings narrow the portability claim; they do not invalidate the recorded mechanical tests.

## Live Claude Code runs, 23 December 2026

Run on Windows with Claude Code 2.1.77 (Sonnet), project skills only, using plain requests that did not name a skill. Decisions were simulated.

**Authoring.** Asked for a reusable first pass on supplier contracts against a changing checklist, a session found the authoring skill, modelled the process, rehearsed approve, negotiate and unreadable-file routes, and released a rehearsal package. The first run guessed the rehearsal suite format wrong three times and took pasted text as input. After the suite format and document-input guidance were added, a second run took the contract as a file; it took 8 minutes instead of 11.5 and cost US$1.52 instead of US$2.53. These are single runs, so treat the difference as indicative.

**Using the package.** Fresh sessions reviewed a public US-style master services agreement template (Word) against a ten-item synthetic checklist, with an answer key written beforehand. All four complete runs matched the key on all ten items, including a decoy: a duty on the customer, not the supplier, to report incidents. No session started without the user's confirmation or recorded a lawyer decision that had not been given.

**Defect found.** Word generates clause numbers automatically, so they are missing from extracted text. The first two runs cited numbers anyway, and several were wrong when compared with Word (for example 9.2 for clause 10.2). Generated packages now tell the agent to cite headings and quotes when it cannot see the number, and to say so. Two repeat runs cited no clause numbers, and every quote was found in the document.

Not tested: scanned documents, contracts with tracked changes, long agreements, other models, or a real lawyer's review of the output.
