"""Generates RESEARCH.md from tools/sources.py (the single source registry) and data/course.json.
Usage: python3 tools/gen_research.py   (run after tools/build.py)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sources as SRC
ROOT = os.path.dirname(HERE)
C = json.load(open(os.path.join(ROOT, 'data', 'course.json')))
num = {l['id']: i + 1 for i, l in enumerate(C['lessons'])}
cited = {}
for l in C['lessons']:
    for s in l['sources']: cited.setdefault(s, []).append(num[l['id']])
md = lambda x: str(x).replace('|', '\\|')
out = ['# Research and fact audit', '',
 f'All sources were opened on **{SRC.CHECKED}** (America/Los_Angeles). The registry lives in `tools/sources.py`; this file is generated from it by `tools/gen_research.py`. Every lesson lists the source ids it relies on, and `tests/check_content.py` fails if a lesson cites an unknown id or a source lacks a version or date stamp.', '',
 '## Method', '',
 '- **Primary sources first**: AOSP and Android Developers documentation, the AVB README in AOSP git, the UN R155/R156 texts, EU regulations on EUR-Lex, the Uptane Standard, the AUTOSAR SecOC and Dcm specifications, FIRST CVSS v3.1, NIST publications, NHTSA guidance and the original research papers.',
 '- **How each page was read** is recorded per source (`how`): WF = the WebFetch tool; CURL = `curl` plus text search of the downloaded page or PDF (used where WebFetch was slow or blocked); API = an official JSON API; WebSearch = only a search-engine extract was available (used for titles and edition data only).',
 '- **Paraphrase, never copy**: facts are restated in the course\'s own words, with clause numbers. ISO and AUTOSAR text is not reproduced. Short definitions that are quoted (NTIA SBOM, R156 terms) carry quotation marks and the source. `tests/check_content.py` (check X) compares every 14-word run of the course against the cached source texts and fails on any unquoted match.',
 '- **No invented numbers or CVEs**: the course names only two real CVEs, CVE-2015-1538 (Stagefright) and CVE-2017-0781 (BlueBorne on Android). Both were checked against their NIST NVD records through the NVD API. CVSS vectors in the vulnerability lesson are illustrative and are scored with the FIRST v3.1 equations (Appendix A rounding). `tests/widgets_logic.mjs` checks the simulator against hand-computed scores (9.8, 8.8, 6.5, 6.8, 9.6), and the lesson\'s exercise has learners implement the same equations in Python. Simulator numbers that are not from a source (friction points, CI minutes, IDS score distributions) are labelled illustrative in the UI.',
 '- **Downloaded copies** are kept in `research-cache/` for the copy check. That folder is ignored by git and not shipped, because the texts are third-party copyright.', '',
 '## Access notes and limits', '',
 '- **UNECE site**: unece.org timed out or returned 403 from this network. R155 and R156 were read in the EUR-Lex reproductions of the UNECE texts in the Official Journal of the EU (R155 consolidated up to Supplement 3, OJ L 2025/5). The UNECE page is listed below as attempted, and no lesson cites it.',
 '- **ISO standards** are paywalled. Only the iso.org catalogue pages (title, edition, status, abstract) and the public iTeh preview of the ISO/SAE 21434 FDIS (table of contents, scope, definitions) were read. Clause numbers are cited, and no clause text is copied. ISO 13400-2 (DoIP) came from a WebSearch extract of its iso.org page only (WebFetch and curl got 403), so the course uses it only for the title and the optional TLS and firewall features.',
 '- **Miller & Valasek (2015)**: the illmatics.com mirror returned HTTP 500, so the IOActive copy of the same white paper was used.',
 '- **EDPB Guidelines 01/2020 on connected vehicles**: only the landing page was read, so the course cites only the guideline\'s existence and title, not its content.',
 '- **NHTSA 2022 best practices** were read through WebFetch (curl got 403). The 1.4 million-vehicle recall figure comes from the IOActive white paper (its closing note) and Wired\'s 24 July 2015 update.',
 '- **Uptane and IEEE-ISTO**: the Uptane history page and the GitHub release notes say that IEEE-ISTO published version 1.0.0 (IEEE-ISTO 6100.1.0.0) in 2019, and that the project then moved to the Linux Foundation Joint Development Foundation. The course states both.',
 '- **Pyodide packages**: the Pyodide v314.0.8 package list was checked, and `cryptography` 47.0.0 was loaded and run in the browser by `tests/python_cells.mjs` (it provides CMAC and Ed25519). `hashlib` and `hmac` are standard library.',
 '- Reviewer marked two facts "verify". (1) The VHAL move to AIDL is from Android 13, per the AOSP VHAL page. (2) The EU dates are 6 July 2022 for new types and 7 July 2024 for all new registrations, per Regulation (EU) 2019/2144, Annex II row D4 (date code B), on EUR-Lex.', '',
 f'## Sources ({len(SRC.S)})', '',
 '| id | Source | Publisher | Version / date | How read | Lessons | Facts used |', '|---|---|---|---|---|---|---|']
for k, v in SRC.S.items():
    les = ', '.join(map(str, sorted(set(cited.get(k, []))))) or '(not cited)'
    out.append(f"| `{k}` | [{md(v['t'])}]({v['url']}) | {md(v['pub'])} | {md(v['ver'])} | {md(v['how'])} | {les} | {md('; '.join(v.get('facts', [])))} |")
from emit import emit
emit(os.path.join(ROOT, 'RESEARCH.md'), '\n'.join(out) + '\n')
print('wrote RESEARCH.md:', len(SRC.S), 'sources,', sum(1 for k in SRC.S if k in cited), 'cited by lessons')
