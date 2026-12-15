# AAOS Security Lab

Start by drawing the head unit and tracing a map request across it. Then work through how Android limits apps, what the device trusts at boot, what can cross the vehicle gateway, and what to check after release. Each lesson starts with a short problem and an evidence check: what to inspect, what constitutes a pass, and what to record.

The course is **defensive**. Attacks happen only inside simulators that use made-up data. There are no exploit steps against real vehicles, VINs or services.

- 28 lessons in 5 parts, each with at least one simulator (34 simulator types), and at least 1,400 words of teaching text per lesson
- 173 questions: 116 multiple choice and 57 numeric. Every wrong option explains why it is wrong and the misconception behind it, and links to the exact passage to review.
- 37 Python cells (29 auto-checked exercises with messaged checks and hints, and 8 demos), running in the browser with Pyodide
- A running threat analysis (TARA) of one example head unit, the "Aurora IVI", that every control lesson starts from and the capstone closes
- A concept map, a 212-term glossary, a Python sandbox and a research page that lists every source with its version and the date it was checked

Everything is static files: no backend, no account. All course data is one script, `data/course.js` (about 800 KB, about 240 KB gzip-compressed by a typical static host), loaded once on the first page and cached; splitting it per lesson is a possible later optimisation. Progress is saved in your browser's `localStorage`.

## Run it

```bash
git clone <your-repo-url>
cd <your-repo>              # the folder that CONTAINS aaos_security/
python3 -m http.server 8781 --bind 127.0.0.1
# open http://127.0.0.1:8781/aaos_security/
```

Any static file server works. All paths are relative, so the site also runs from a subfolder of a hosted site, for example `<your-site>/aaos_security/`.

Python loads lazily: Pyodide **v314.0.8** comes from the jsDelivr CDN, pinned with a Subresource Integrity hash (`js/python.js`). It starts only when a Python cell is about to scroll into view or you press **Run**. The crypto labs use the standard library (`hashlib`, `hmac`) and the `cryptography` package that Pyodide ships (version 47.0.0 was checked): CMAC for SecOC and Ed25519 for signatures. Only `pyodide.js` itself carries an SRI hash: the files it then fetches (`pyodide.asm.*`, the standard library archive and package wheels) are loaded by Pyodide's own loader, which offers no integrity attribute, so they rely on the pinned version path on jsDelivr and HTTPS. Host Pyodide next to the course if you need every file pinned. If Python cannot load, for example offline, the page says so, and the lessons, simulators and questions all keep working.

## Course structure

Start with the field brief. Work the paper question before opening the explanation. Then use the evidence check to identify the configuration, permissions, or build artifact that can support the claim. In the app-sandbox lesson, edit a sample Android manifest until it passes a recorded permission policy; the check intentionally cannot establish effective grants on a device.

The existing simulator, questions, and technical references remain available below the field brief. Their detailed sections are:

1. **Builds on.** The lessons it depends on, and the threat scenarios from the running TARA that it treats.
2. **Why it matters.** Motivation.
3. **Intuition & simulator.** The simulator with a guided tour.
4. **Worked examples.**
5. **Formal statement & standards.** Precise definitions, with the clauses they come from (paraphrased, never copied).
6. **Cost to features & UX.** In every lesson from the TARA lesson onward. Each control lesson also has at least one tradeoff question.
7. **Python lab.** Predict-before-run demos and checked exercises. The reference solution opens below your code and never overwrites it.
8. **Check your understanding.** At least 6 questions per lesson.
9. **What this unlocks.** The next lessons, plus a clearly labelled "Looking ahead" box.

Terms in the original lesson material are cross-checked by the glossary tests. The field-guide checks are separate from the scored questions and do not affect your saved progress.

| # | Lesson | Simulator | TARA threats treated |
|---|---|---|---|
| 1 | Why infotainment security matters | `jeepReplay` | TS01, TS02 |
| 2 | Security foundations: goals, keys and tags | `primitiveLab` | - |
| 3 | Certificates, trust chains and the key lifecycle | `certChain` | - |
| 4 | The car as a network: E/E architecture | `eeExplorer` | TS01, TS02 |
| 5 | Inside the head unit: AAOS architecture | `stackTracer` | TS03, TS04 |
| 6 | Threat analysis and risk assessment (TARA): the course spine | `taraWorkbench` | - |
| 7 | The application sandbox and permissions | `manifestAnalyzer` | TS03 |
| 8 | Binder and the confused deputy | `binderSim` | TS04 |
| 9 | Vehicle properties: VHAL access control | `vhalExplorer` | TS03, TS04 |
| 10 | SELinux: mandatory access control | `selinuxPlayground` | TS04, TS05 |
| 11 | Hardening: memory safety, system-call filters and process splitting | `seccompSim` | TS05, TS14 |
| 12 | Hardware root of trust and secure boot | `bootChain` | TS06, TS13 |
| 13 | Android Verified Boot: signed metadata, hash trees and rollback | `avbStepper` | TS06, TS07 |
| 14 | Hardware-backed keys and attestation (Keystore, KeyMint, StrongBox) | `attestFlow` | TS13, TS17 |
| 15 | Encryption at rest, multiple users and resale | `userData` | TS12, TS13 |
| 16 | Physical, debug and diagnostic access | `diagGate` | TS10, TS11 |
| 17 | Wireless attack surface: Bluetooth, Wi-Fi, USB, projection and apps | `surfaceMap` | TS01, TS14 |
| 18 | The CAN gateway: allowlists, direction and rate limits | `canGateway` | TS02, TS11 |
| 19 | Authenticated CAN messages (SecOC): MACs, freshness and truncation | `secocBuilder` | TS02, TS09 |
| 20 | The hypervisor boundary: one chip, two worlds | `domainSep` | TS16, TS02 |
| 21 | Secure over-the-air updates: A/B and Uptane | `uptaneSim` | TS07, TS08 |
| 22 | Supply chain and secure development | `ciGate` | TS05, TS15 |
| 23 | Privacy by design: mapping and minimising data flows | `dataFlowMapper` | TS03, TS12 |
| 24 | Vulnerability management and disclosure | `cvssCalc` | TS14, TS15, TS18 |
| 25 | Intrusion detection, logging and forensics | `idsRoc` | TS02, TS18 |
| 26 | Usable security: protection with minimal friction | `frictionSlider` | TS19 |
| 27 | Regulations in full: UN R155, R156 and the standards behind them | `complianceMap` | - |
| 28 | Capstone: closing the loop on the Aurora IVI | `capstoneBoard` | - |
Other pages: the concept map (`#/map`; finishing a lesson's checks unlocks the lessons that build on it), the TARA table (`#/tara`), the glossary (`#/glossary`), a Python sandbox (`#/sandbox`) and the research page (`#/research`, with method notes in [RESEARCH.md](RESEARCH.md)).

## Repository layout

```
index.html            app shell
css/style.css         styles (light and dark themes; layout tested at 1280px and 375px wide)
js/util.js            DOM helpers
js/logic.js           pure simulator logic (unit-tested in Node)
js/widgets{1..4}.js   the simulators
js/python.js          Pyodide loader and code cells
js/app.js             router, lesson layout, questions, progress, concept map, glossary
data/course.js        generated course data loaded by the page (window.AL.COURSE)
data/course.json      the same data plus each exercise's wrong variants, for the tests
tools/                lesson sources (p1a.py ... p5d.py), TARA (tara.py), source registry (sources.py), generators
tests/                automated checks (see below)
deploy/               draft GitHub Pages workflow (not active in this folder)
RESEARCH.md           generated from tools/sources.py
REVIEW_LOG.md         review input and how each item was addressed
```

To change content, edit `tools/p*.py`, then run `python3 tools/gen_glossary.py && python3 tools/build.py && python3 tools/gen_research.py`. The build checks the data, including question schema, numeric answers and review-link targets, before it writes `data/`.

## Tests

```bash
tests/run_all.sh [BASE_URL]      # default: a local server it starts itself if needed
```

If nothing answers at a local `BASE_URL`, the script starts `python3 -m http.server` in the parent folder itself. It needs Python 3 with `cryptography` and Node with Playwright (Chromium) in `tests/node_modules`.

| Suite | What it checks |
|---|---|
| build | regenerates the glossary and data, then validates the schema, numeric answers and review-link targets |
| privacy | no personal identifiers anywhere in the tree, git authors or git config (banned strings are stored only as SHA-256 hashes) |
| questions | ≥ 6 questions per lesson, wrong-option rationales and links, answer-position balance, and option-length bias (the correct option may not be the longest or shortest too often) |
| glossary | no forward use of any of the 212 terms (source level) |
| exercises | in native Python: every demo runs, every solution passes, every starter fails, and every wrong variant (76) fails with a messaged check, and no exercise passes after the learner redefines expect or LabCheck |
| content | lesson depth (at least 1,400 words per lesson), raw HTML characters, source stamps (fact audit), cost sections and tradeoff questions, crypto practice, defensive framing, TARA spine consistency, and no copied source text (14-word runs) |
| smoke | every route and simulator renders with no console errors |
| widgets_logic | 111 assertions on the simulator logic and the numbers the lessons quote |
| widgets_ui | drives the new and deepened simulators in a real browser and checks their readouts; checkbox alignment and 24 px touch targets at 390 px; concept map fits at 1280 and 390 px; TARA titles shown |
| structure | section order, concept-map DAG and unlocks, every review link lands on text that contains its quoted passage, numeric parser |
| ux | font sizes, WCAG contrast in both themes, focusable scroll regions, keyboard use, 375px layout, lazy Pyodide, relative URLs, SRI, no-Python fallback |
| a11y | axe-core (WCAG 2.x A/AA, 2.2 AA, best practice) on all 34 routes in both themes |
| python_cells | the same exercise checks, run in Pyodide in the browser, including the grader-bypass check |
| rendered_glossary | forward-use check on the rendered page text, including simulator text and answer feedback |

`node tests/shots.mjs [BASE_URL]` writes screenshots to `../aaos_security-shots/`.

## Sources

All facts come from primary sources checked on 2026-12-07: AOSP and Android Developers documentation, UN R155 and R156 (EUR-Lex reproductions), Regulation (EU) 2019/2144, GDPR, the Uptane Standard, AUTOSAR specifications, FIRST CVSS v3.1, NIST, NHTSA, NTIA and the original research papers. See [RESEARCH.md](RESEARCH.md). ISO standards are cited by clause only.

## License

MIT, see [LICENSE](LICENSE). Copyright (c) 2026 AAOS Security Lab contributors.
