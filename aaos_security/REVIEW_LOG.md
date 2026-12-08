# Review log

This log records (1) the Reviewer's early curriculum input for this course and how each item was handled, (2) how each of the 54 findings from the Reviewer's review of the earlier Linear Algebra Lab is prevented here, and (3) other problems found and fixed while testing. "Test" names the automated check in `tests/run_all.sh` that guards an item; "manual" means it was checked by hand and has no automated test.

## Early input

Reviewer's early input, recorded near-verbatim. The **Addressed** note under each item says what was done.

### (a) Topics and order

1. *A security foundations block before any control lesson: CIA plus authenticity and freshness; hash vs. MAC vs. signature; symmetric vs. asymmetric; PKI and cert chains; key lifecycle and storage.*
   **Addressed:** Lesson 2 (*Security foundations*) covers CIA plus authenticity and freshness, hash vs. MAC vs. signature (the `primitiveLab` simulator shows which primitive survives a tampering, replaying or key-holding attacker), and symmetric vs. asymmetric. Lesson 3 (*Certificates, trust chains and the key lifecycle*) covers PKI, chain validation (`certChain`), and key generation, storage, rotation and revocation. Both come before the first control lesson (7).
2. *Hardware root of trust before AVB (boot ROM, secure boot chain, TEE/TrustZone, fuses, rollback counters), then AVB, then KeyMint.*
   **Addressed:** Lesson 12 (hardware root of trust: boot ROM, fused key hash, signed chain, TEE/TrustZone, rollback counters; `bootChain`), then lesson 13 (AVB), then lesson 14 (Keystore/KeyMint/StrongBox and attestation). The concept-map edges enforce the order (`structure` test: DAG and prerequisites).
3. *TARA/ISO 21434 right after E/E and AAOS architecture, as the spine. A running TARA of one example IVI; every control lesson starts from one of its threat scenarios; the capstone closes the loop. Short R155/R156 preview early, full lesson late.*
   **Addressed:** Lessons 4 (E/E) and 5 (AAOS) are followed by lesson 6 (*TARA: the course spine*). It holds the running TARA of the "Aurora IVI": 8 assets and 19 threat scenarios (TS01–TS19) with impact, feasibility, risk and treatment, editable in the `taraWorkbench` and on the `#/tara` page. Every control lesson opens with the threat scenarios it treats. Lesson 28 (capstone) selects controls against the whole table and shows the residual risk per scenario. The R155/R156 preview is in lesson 6 ("Regulation, a short preview"); the full treatment is lesson 27. Test: `content` check T (spine), plus `widgets_logic` (spine consistency in both directions, capstone brute force).
4. *Add these topics:*
   - *Physical and debug interfaces (UART, JTAG, USB/ADB in production, eMMC readout).* **Addressed:** lesson 16, including what a bench copy of the eMMC reveals partition by partition (signed is not secret, FBE ciphertext, unprotected vendor partitions parsed by daemons) and a worked example. *(Corrected after review A5: eMMC readout was previously one sentence.)*
   - *Diagnostics (UDS 0x27 SecurityAccess vs. 0x29 Authentication, DoIP, the IVI as a diag bridge).* **Addressed:** lesson 16, with three simulators: `diagGate` (guessing time), `udsAuth` (what one leak costs with a fleet-wide 0x27 secret, per-ECU 0x27 keys, or 0x29 certificates) and `doipReach` (who can find the DoIP gateway and unlock protected services). The 0x27/0x29 facts come from the AUTOSAR Dcm specification (7.6.2.8, 7.6.2.10). DoIP's mandatory and optional features come from the ISO 13400-2:2025 abstract page (read with WebFetch on 2026-12-07; curl gets 403), plus UDS sessions. *(Corrected after review A5: DoIP was previously two sentences.)*
   - *Data at rest (FBE) plus AAOS multi-user (driver, passenger and guest profiles, user switching, data left behind on resale or rental).* **Addressed:** lesson 15 (`userData`).
   - *Media and projection parsing surfaces.* **Addressed:** lesson 11 (Stagefright, CVE-2015-1538 from NVD; media-process splitting), and lesson 17 (USB media, Android Auto/CarPlay projection, BlueBorne CVE-2017-0781).
   - *Kernel and native hardening (memory safety, Rust in AOSP, seccomp).* **Addressed:** lesson 11: seccomp (`seccompSim`); kernel layers hardened usercopy, PAN, KASLR, kernel CFI, shadow call stack, MTE and GKI (`kernelLadder` simulator, questions hardening-q5, q6 and hardening-n3), and Rust with Google's memory-safety figures. *(Corrected after review A5: the earlier "addressed" overstated this; kernel hardening was a single mention.)*
   - *Supply chain (SBOM, third-party BSP and HAL code, vendor patch lag).* **Addressed:** lesson 22 (`ciGate`; SBOM exercise), lesson 24 (patch lag and bulletin cadence).
   - *SDL (code review, fuzzing incl. Binder/HAL fuzzers, pentesting).* **Addressed:** lesson 22 (SDL, SBOM and VEX with the `vexTriage` simulator). Binder/HAL fuzzing is in lesson 11: AOSP's `fuzzService` for AIDL services and the build check that registered services have fuzzers (question hardening-q7). *(Corrected after review A5: Binder/HAL fuzzers were previously not mentioned anywhere.)*
   - *Logging and forensics feeding the VSOC.* **Addressed:** lesson 25 (hash-chained log exercise; NHTSA [T.12]/[T.13]).
5. *A 'cost to features and UX' section in EVERY control lesson with real tradeoffs. Examples: AVB vs. boot-time budget; A/B seamless OTA vs. downtime; permission prompts vs. driver-distraction rules; SecOC MAC length vs. bus load and latency; IDS sensitivity vs. false positives; app lockdown vs. ecosystem. Plus a dedicated lesson on usable security and safe degradation (fail secure without bricking the head unit or killing the backup camera).*
   **Addressed:** Every lesson from 6 onward has a "Cost to features & UX" section. Each named example is covered: AVB vs. boot time (13), A/B vs. downtime (21), prompts vs. driver distraction (7), MAC length vs. bus load (19, with the truncation slider), IDS sensitivity vs. false alarms (25), and app lockdown vs. ecosystem (9, 17). Lesson 26 (*Usable security*, `frictionSlider`) covers friction budgets and fail-secure vs. fail-closed vs. degrade. Its threat scenario TS19 ("a security control fails closed and blanks the rear-view camera or bricks the head unit") is in the TARA. Tests: `content` check C (cost section in every lesson from the TARA on; a tradeoff question in every control lesson, 24 in total).
6. *Privacy goes after data flows and connectivity (GDPR/consent, location and voice data). Vuln management (PSIRT, CVE intake, SLA, Android Security Bulletin cadence) goes before IDS/VSOC.*
   **Addressed:** Privacy is lesson 23, after connectivity (17) and the data lessons (15). It covers GDPR Art. 25, consent, location and voice, and `dataFlowMapper`. Vulnerability management is lesson 24, before IDS/VSOC (25). It covers PSIRT, intake, SLAs, CVSS 3.1 and the monthly bulletin cadence from the Android Security Bulletin page.

### (b) Must-have demos

| Requested demo | Where | Notes |
|---|---|---|
| Jeep 2015 incident replay: the learner places controls and sees where each breaks the chain | L1 `jeepReplay` | Five steps from the white paper. Controls: carrier blocking, closed service, signed bridge firmware, gateway allowlist, and an IDS (which detects but breaks nothing). |
| TARA workbench carried through the course | L6 `taraWorkbench`, `#/tara`, L28 `capstoneBoard` | Assets → threat scenarios → impact (SFOP) → attack feasibility (attack-potential calculator, illustrative points) → risk matrix → treatment. |
| Binder and permission simulator; client-side check useless | L8 `binderSim` (and L9 `vhalExplorer`) | The learner chooses where the check happens (in the app vs. in the service) and sees why the app-side check is bypassed. Caller identity comes from `getCallingUid()`. |
| SELinux playground | L10 `selinuxPlayground` | Allow rules, AVC denials, neverallow (the build fails), permissive vs. enforcing. |
| AVB Pyodide lab | L13 demo cell + `avb-ex`, `avb-ex2`; `avbStepper` | Hash tree, signed vbmeta (Ed25519 via `cryptography`), tamper one byte, rollback index. |
| SecOC frame builder | L19 `secocBuilder` + Python lab | CMAC (`cryptography`) plus freshness counter, a truncation slider (forgery probability 2^-bits vs. bus overhead), and replay with and without freshness. |
| Uptane simulator | L21 `uptaneSim` | Director and Image repositories. Rollback, freeze, mix-and-match, Image-key, Director-key and online-keys compromise, with the roles, expiry and threshold signatures that stop each. A primary vs. secondary ECU selector shows that a partial-verification secondary is not protected against a Director-key compromise (Uptane 2.1.0 5.4.4.1–5.4.4.2). |
| Gateway CAN-ID allowlist editor with replayed attack traffic | L18 `canGateway` | Allowlist per direction, plus rate limits. |
| IDS ROC/threshold slider: detection vs. false alarms, VSOC load, customer complaints | L25 `idsRoc` | ROC curve, VSOC alerts per day for the fleet, and a monitor vs. block switch that shows the legitimate frames a blocking IDS would drop per car per hour (what customers would notice). |
| Privacy data-flow mapper | L23 `dataFlowMapper` | |

All 28 simulators are listed in README.md. Each one's logic is in `js/logic.js` and unit-tested in `widgets_logic`; rendering is checked in `smoke`.

### (c) Acceptance tests (on top of the linalg ones)

| # | Requested | Implemented as |
|---|---|---|
| 1 | Fact audit: every technical claim traced to a primary source with a version or date stamp | `tools/sources.py` holds 75 sources, each with a version or date stamp, how it was read, and the facts taken from it. 74 are cited by lessons; the one uncited source is the UNECE page, which was unreachable. Every lesson lists its sources. Test: `content` check S. RESEARCH.md is generated from the registry. |
| 2 | No copied ISO or AUTOSAR text | Test: `content` check X compares every 14-word run (at least 10 alphabetic words) of the learner-visible text against the cached sources (ISO preview, AUTOSAR specs, R155/R156 and all the others) and fails on unquoted matches. Short quoted definitions carry quotation marks. |
| 3 | Defensive framing: no working exploit steps against real vehicles or VINs | Test: `content` check D rejects VIN-like 17-character identifiers and a denylist of exploit-tooling terms. Attacks are simulated only, with made-up data. The Jeep lesson describes the published chain at the level of the white paper's summary, with no commands. |
| 4 | Crypto practice: `hmac.compare_digest`, no ECB, no hardcoded keys presented as good practice; check Pyodide packages | Test: `content` check K. Every tag comparison in solutions and demos uses `compare_digest`. No ECB anywhere. Any literal key must be labelled as a demo key on the same or the previous line. Pyodide v314.0.8 ships `cryptography` 47.0.0, which was loaded and run in the browser by `python_cells`. CMAC uses `cryptography.hazmat.primitives.cmac`, not a homemade implementation. |
| 5 | Every control lesson has a cost-to-features/UX section and at least one tradeoff question | Test: `content` check C. |
| 6 | ≥ 6 questions per lesson with deep wrong-option rationales and working review links; messaged Python checks | Tests: `questions` (≥ 6 per lesson, each wrong option has why, misconception and review link), `structure` (all 380 review links open the right section, and the rendered section contains the quoted passage), `exercises` and `python_cells` (each of the 74 wrong variants fails with a messaged `LabCheck`). |
| 7 | TARA spine consistency, with an automated test | Tests: `content` check T and `widgets_logic`. Every TS id a lesson names exists in the TARA, every TARA row lists the lessons that treat it and they list it back, and the capstone's controls cover every scenario. |

### (d) Factual traps

Each was verified against the source named and is stated in the lesson given.

| Trap | Lesson | Verified against |
|---|---|---|
| AAOS is not Android Auto (native vs. projection; GAS optional) | 1, 5 | AOSP "What is Android Automotive?" |
| VHAL moved from HIDL to AIDL (verify version); apps go through Car Service, never VHAL directly | 5, 9 | AOSP VHAL overview: **Android 13** (AIDL), 12 and lower HIDL; VHAL native client page |
| Keymaster → KeyMint (Android 12); attestation proves key properties and boot state, not that apps are benign; StrongBox is not the TEE | 14 | AOSP Keystore / KeyMint pages |
| AVB/dm-verity covers verified read-only partitions, not /data, runtime memory or other ECUs; unlocking changes the boot state | 13 ("What verified boot does not cover"; boot states) | AOSP Verified Boot, dm-verity, AVB README |
| SecOC: authenticity, integrity, freshness, not confidentiality; truncated MACs; classic CAN 8 data bytes, CAN FD 64 | 4, 19 | AUTOSAR SWS SecOC R22-11; CiA CAN FD page |
| ISO/SAE 21434 is a process standard: no mandated controls, CALs informative, no certificate from the standard; R155 needs a CSMS certificate plus type approval; R156 = SUMS; ISO 24089 = update engineering | 6, 21, 27 | ISO catalogue pages, iTeh FDIS preview, ISO "Certification" page, R155 6.x/7.3.1, R156 |
| R155/R156 are UNECE regulations (1958 Agreement); EU applied them to new types from July 2022 and all new registrations from July 2024 (verify); the US isn't bound | 6, 27 | R155 text (Schedule 6 of the 1958 Agreement; "Contracting Parties applying this UN Regulation"); Regulation (EU) 2019/2144 Annex II row D4: **6 July 2022** refusal of type approval, **7 July 2024** refusal of registration; NHTSA 2022 calls itself "non-binding and voluntary guidance". The course never says "mandatory worldwide". |
| Jeep 2015: cellular → exposed D-Bus → reflashed chip → CAN; 1.4 M recall; not Bluetooth | 1 | Miller & Valasek white paper (IOActive copy), Wired update of 24 July 2015 |
| Uptane: rollback, freeze, mix-and-match, key compromise; separate repos and roles; built on TUF; standardized through IEEE-ISTO | 21 | Uptane Standard 2.1.0; Uptane history page. The first standard was IEEE-ISTO 6100.1.0.0 (2019), and later versions are published under the Linux Foundation Joint Development Foundation. The course states both. |
| Android SELinux enforcing for all domains; permissive in production is a finding | 10 | Android 16 CDD (no permissive domains, including vendor) |
| A hypervisor isn't a free pass: shared memory and virtio channels are attack surface | 20 | AOSP virtualization page (VirtIO); TS16 |
| Binder caller identity comes from the kernel; services must check permissions themselves | 8 | AOSP / Android Developers Binder documentation |

## The 54 Linear Algebra Lab findings and how this course prevents them

Reviewer's two review files for linalg-lab had 32 pedagogy findings (P1–P32) and 22 technical findings (T1–T22). Most were specific to that course's content, so the preventive measure here is the general lesson behind each one.

| Finding | Problem in linalg-lab | Prevention in AAOS Security Lab | Guard |
|---|---|---|---|
| P1 | Thin lessons | Each lesson has motivation, intuition plus a guided tour, worked examples, a formal statement, cost, a Python lab and checks. Minimum 650 words (capstone), median ~800. | `content` W |
| P2 | Calculus used before it was taught | Foundations block (lessons 2–3) first; prerequisites declared per lesson | `glossary`, `rendered_glossary`, `structure` |
| P3 | Too few questions per lesson | 169 questions, at least 6 per lesson | `questions` |
| P4 | Weak exercise grading | Messaged `LabCheck` checks, 3 hints each, at least 2 wrong variants per exercise (74 total) that must fail | `exercises`, `python_cells` |
| P5, P6, P13, T18 | Questions whose "correct" answer was wrong or overclaimed | Correct answers were checked against the lesson's sources while writing. Numeric answers come from the simulator logic or the cited equations (for example CVSS), and those are unit-tested. | manual, `widgets_logic` |
| P7, T2 | Unreadable concept map | Layered map with labels ≥ 12.5 px, readable at 1280 and 375 px | `ux`, `structure`, shots |
| P8 | Mathematically wrong reasoning (uint8 closure) | Fact audit; trap list (d) above | `content` S, manual |
| P9, P10, P16, P21–P23 | Topic gaps and jumps | Topic order from early input (a); prerequisite DAG | `structure` |
| P11, P12, T4 | Wrong values in numeric feedback labels | Each numeric question lists the values that typical mistakes produce, with targeted feedback. The build rejects a "wrong" value that falls inside the answer's tolerance. The values were computed by hand while writing. | build, manual |
| P14, P15 | Missing background | Foundations lessons; glossary of 206 terms with first-definition lesson | `glossary` |
| P17 | Too few prerequisite edges, or the wrong granularity | Explicit prereqs per lesson; every lesson unlocks at least one later lesson (dead ends removed: physical-diag → can-gateway, hypervisor → usable) | `structure` |
| P18 | Answer-position and option-length bias | Correct positions 28/29/28/28. The correct option is the unique longest in only 14 % of MC questions and the unique shortest in 21 %; median length ratio 0.96. | `questions` |
| P19, P26 | Review links that promised content the target lacked | Every review link names a section and a quoted passage that must appear in the rendered section | `structure` (380 links) |
| P20 | Misconception text that didn't follow from the option | Every wrong option has its own "why" and "misconception" field | `questions`, manual |
| P24, P25 | Forward uses; terms never defined | 0 forward uses at source level and on the rendered page (including simulator text and feedback) | `glossary`, `rendered_glossary` |
| P27 | Weak or duplicated worked examples | At least 2 worked examples per lesson, each tied to a TARA scenario or a source fact | manual |
| P28 | Stale data arrays | Single source of truth: `tools/p*.py` → `data/` by `build.py` | build |
| P29, T11 | Feedback that tested formatting; numeric parser bugs | Tolerant parser (thousands separators, %, ×, ^, scientific notation, simple arithmetic such as 2^-24) with relative tolerance | `structure` (parser cases) |
| P30 | Unstated assumptions | Simulators state their model in a note, and invented numbers are labelled illustrative | manual |
| P31 | Learning mechanics | Predict-before-run demos, hints, first-try tracking, unlocks | `smoke`, manual |
| P32 | Misc nits | Covered by the UX and content checks | `ux`, `content` |
| T1, T16 | Formulas rendering as raw markup | No TeX. Formulas are HTML, raw `<`/`>`/`&` in text are rejected. | `content` H |
| T3, T5 | Demos that contradicted the lesson or demonstrated nothing | Each simulator's numbers are asserted against the lesson text that quotes them | `widgets_logic` (90 assertions) |
| T6–T10, T12–T14 | Lax or wrong exercise checks | Each exercise has wrong variants for the typical mistakes, and the starter must fail | `exercises`, `python_cells` |
| T15 | Exercises not enforcing the required method | Checks test behaviour on hidden cases, and method rules where the prompt requires one (for example `compare_digest`) | `exercises`, `content` K |
| T17 | Noise in figure output | No figure output; simulators render in the page | `smoke` |
| T19 | Accessibility | WCAG AA contrast in both themes, focusable scroll regions, keyboard-only use (Escape then Tab leaves the code editor), font ≥ 12.5 px | `ux` |
| T20 | Checker coverage and display | Checker messages name what failed and what to try | `exercises` |
| T21 | Missing CDN integrity and fallback | Pyodide pinned with SRI sha384. If Python can't load, the page says so and everything else works. | `ux` |
| T22 | Docs and tests drift | RESEARCH.md generated from the registry. README lists the test suites `run_all.sh` runs. | manual |
| — | "Show solution" overwrote the learner's code | Solution opens below the editor and never replaces the learner's code | `smoke`, manual |

## Review of 2026-12-07 (verdict SEND BACK, 23 findings): what changed

Findings are in the reviewer's `FINDINGS.md`, which was not modified. Every row names the change, where it is and the test that guards it.

| ID | Severity | Change | Where | Test |
|---|---|---|---|---|
| A1 | High | **Status needs the owner's confirmation.** The public grok_repo has commit `4898a03` on `main` (2026-12-08 01:09 UTC, 2026-12-07 17:09 PST) that removes the owner's name and username from `linalg-lab/LICENSE`, `README.md` and `REVIEW_LOG.md`, and the live site serves the cleaned files. This log does not record who approved that push. The old values remain in that repo's git history (commits before `4898a03`); rewriting it is the owner's decision. Interim safeguard kept: the deploy draft publishes linalg-lab's LICENSE, README and REVIEW_LOG only if `PUBLISH_LINALG_DOCS=true` (default `false`). | grok_repo `4898a03`; `deploy/linalg-pages.yml` (header) | deploy guard step; privacy scan of `_site` (from reviewer-fixes) |
| A2 | High | Deep rationales for every wrong option and numeric wrong value: why it is wrong, the misconception, and a review link; numeric questions have at least 2 targeted wrong values | `tools/rat_*.py`, `tools/build.py` (STRICT_RAT) | `questions`: rationale depth (why ≥ 35 words, misconception ≥ 12 words, option-specific, review link) |
| A3 | High | Every lesson ≥ 1,400 words of teaching text (was min 734), section order kept, no forward term use | `tools/deep_p1.py` … `deep_p5.py` (loaded by `tools/build.py`) | `content` W raised from 600 to 1,400; `glossary`, `rendered_glossary`, `structure` |
| A4 | High | Capstone is a defence-in-depth model: dependencies on verified boot and root of trust, depth and safety-boundary rules | `js/logic.js` (capstone), `tools/p5d.py` | `widgets_logic`: brute force shows every goal-meeting plan includes gateway, AVB, RoT, hardening and hypervisor |
| A5 | Medium | Kernel hardening (PAN, KASLR, CFI, SCS, MTE, GKI, usercopy), Binder/HAL fuzzing (`fuzzService`), Rust figures, eMMC readout and DoIP in depth; new questions hardening-q5/q6/q7/n3; `kernelLadder` simulator; overstated early-input claims corrected above | `tools/deep_p3.py`, `tools/deep_p4.py`, `js/widgets5.js`, `tools/sources.py` (aosp-kcfi, aosp-scs, aosp-mte, aosp-gki, aosp-aidl-fuzz, android-blog-oreo-kernel, google-memsafety-2024) | `questions`, `widgets_logic`, `widgets_ui`, `content` X (no copied 14-word runs, new sources cached) |
| A6 | Medium | New simulators: UDS 0x27 vs 0x29 (`udsAuth`), DoIP (`doipReach`), StrongBox vs TEE (`keyPlacement`), SBOM matches to VEX (`vexTriage`), R156 update readiness (`sumsCheck`); deepened `stackTracer` (four paths, the stopping layer) and `userData` (FBE CE/DE by boot state and user) | `js/widgets5.js`, `js/widgets1.js`, `js/widgets3.js`, `js/logic.js` | `widgets_logic` (111 assertions), `widgets_ui` (browser), `smoke` |
| A7 | Medium | Uptane result colour and count (reviewer's fix, merged) | `js/widgets3.js`, `js/logic.js` | `widgets_logic` Uptane checks |
| A8 | Medium | cvss-ex grader (reviewer's fix, merged) | `tools/p5b.py` | `exercises`, `python_cells` |
| A9 | Medium | Neutral review-link labels; numeric feedback never reveals the answer | `js/app.js`, `js/python.js`, `tools/rat_*.py` | `questions` answer-leak test; `ux` browser leak test |
| A10 | Medium | Deploy leak guard that can fail and scans the whole `_site` (reviewer's fix, merged) plus the PUBLISH_LINALG_DOCS switch | `deploy/linalg-pages.yml` | guard step in the workflow (not run: nothing deployed) |
| A11 | Low | Reproducible tests: pinned Node deps, self-contained `run_all.sh`, generators in check mode | `tests/package*.json`, `tests/run_all.sh` | `run_all.sh` itself |
| A12 | Low | Tests now check standards, not only format: rationale depth (A2), W ≥ 1,400 (A3), recall tagging (A21), simulators driven in a real browser | `tests/check_questions.py`, `tests/check_content.py`, `tests/widgets_ui.mjs` (new) | `questions`, `content`, `widgets_ui` |
| A13 | Low | In-place definitions where a later concept was used: permission levels (L5), signature threshold (L3), attestation report (L13), privacy review (L9). L4 already defines the hypervisor in place; the remaining "lesson N" references are signposts | `tools/p1c.py`, `tools/p1b.py`, `tools/p3b.py`, `tools/p2b.py` | `glossary`, `rendered_glossary` |
| A14 | Low | Checks run in a copy of the learner's namespace with fresh `expect`, `LabCheck` and `uses_call`; `compare_digest` is required as a real call (ast), not a substring | `js/python.js`, `tests/check_exercises.py`, `tools/p1b.py`, `p3a.py`, `p3c.py`, `p4b.py`, `p5b.py` | `exercises` and `python_cells`: starter with a redefined `expect`/`LabCheck`/`uses_call` and a `compare_digest` comment must still fail |
| A15 | Low | Checkbox and label share one row; the label wraps beside the box | `js/util.js` (`AL.check`), `css/style.css` | `widgets_ui`: alignment of every checkbox label at 390 px |
| A16 | Low | Checkboxes 24 px, range inputs 28 px, selects 32 px, prediction inputs 32 px | `css/style.css` | `widgets_ui`: no control under 24 × 24 px on any of the 34 routes at 390 px (inline text links exempt, SC 2.5.8) |
| A17 | Low | Concept map wraps each part to the window width, short titles on up to 4 lines with the full title as tooltip, faint edges and a "focused lesson only" option. Edge crossings are reduced in view, not eliminated: lessons keep their course order | `js/app.js` (`conceptMap`), `css/style.css` | `widgets_ui`: no sideways scroll, all nodes visible, no truncated title at 1280 and 390 px; `structure` (DAG) |
| A18 | Low | TARA page and capstone show each scenario's title (capstone fixed with A4; TARA page already had a title column) | `js/app.js`, `js/widgets4.js` | `widgets_ui`: every row shows its title |
| A19 | Nit | aria on readouts (reviewer's fix); h4 after h2 replaced by h3; home part cards h2; unique names for scrolling table regions | `js/app.js`, `js/widgets1.js`, `js/widgets4.js` | `a11y` (new): axe-core on all 34 routes × 2 themes, 0 violations |
| A20 | Nit | Author-process note removed from L16; the ISO 13400-2:2025 abstract page was read directly | `tools/p3d.py`, `tools/sources.py` | `content` |
| A21 | Nit | aaos-n1, sandbox-n2, users-n2, hardening-n2, why-n2, keymint-n1 and vhal-n2 tagged `recall` | `tools/p1a.py`, `p1c.py`, `p2a.py`, `p2b.py`, `p2c.py`, `p3c.py` | `questions`: recall stems tagged computational fail |
| A22 | Nit | cvss-ex message cites Appendix A; NHTSA source points to the final September 2022 PDF; R155 scope now says "fitted with at least one ECU"; the unreachable UNECE page was removed from the sources (EUR-Lex copy is cited); `tools/maint/` untracked | `tools/p5b.py`, `tools/sources.py`, `tools/p1d.py`, `.gitignore` | `build` (RESEARCH.md: every source cited), `widgets_logic` |
| A23 | Nit | README explains that only `pyodide.js` carries SRI (Pyodide's loader fetches the rest) and the size of `data/course.js` (≈ 800 KB, ≈ 240 KB gzip, loaded once). Not split per route | `README.md` | none (documentation) |

## Other fixes made while testing

- Numeric tolerances are relative (`tol × max(1, |answer|)`). Three questions had tolerances that were too loose and were tightened (vuln-n1, ids-n1, ids-n2).
- Cho & Shin's 0.055 % false-positive rate is already an aggregated (CUSUM) rate. The lesson now presents per-message alarming as a hypothetical.
- Two lax exercise checks were tightened (aaos-ex: an empty-set case; binder-ex: a KeyError became a messaged check).
- Two dead-end lessons (physical-diag, hypervisor) are now prerequisites of later lessons.
- UX: font sizes raised, sidebar made focusable, light-theme contrast fixed (4.46 → AA), tables and code wrap at 375 px, `pre` blocks and scrollable readouts made focusable, and the keyboard trap in the code editor fixed.
- Copy check: one AOSP sentence was paraphrased, and the NTIA and R156 definitions were put in quotation marks.
- TS03's title used "consent" before the privacy lesson defines it. It was reworded, which the rendered-text glossary check caught.
- Added on the final pass: scope of R155/R156 (1958 Agreement; the US is not bound), Uptane's IEEE-ISTO history, what verified boot does not cover, that SecOC has no confidentiality, primary/secondary ECUs in the Uptane simulator, and a monitor vs. block mode in the IDS simulator.

## Privacy

The owner's identifiers appear nowhere in this project. `tests/check_privacy.py` scans every file (excluding `.git`, `node_modules` and `research-cache`), the git authors and committers, and the local git config. The banned strings are stored only as SHA-256 hashes, so the test does not itself publish them. All commits use the author `AAOS Security Lab <noreply@example.invalid>`, except the merged reviewer commit, which uses `Reviewer <reviewer@example.invalid>`.

## Publishing status

This course is not published. Nothing in this repository was pushed; the linalg-lab change in grok_repo (`4898a03`, see A1) was pushed separately. `deploy/linalg-pages.yml` is a draft Pages workflow that publishes linalg-lab at the site root and this course at `<your-site>/aaos_security/`. Its assemble step was run locally and the assembled site passed `smoke`, `ux` and `structure`.
