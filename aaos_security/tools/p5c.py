from dsl import *
L = []
FR = '''
CONTROLS = {  # illustrative numbers, as in the simulator
    "avb":      dict(benefit=5, boot=150, latency=0, prompts=0),
    "fbe":      dict(benefit=4, boot=50,  latency=0, prompts=0),
    "secoc":    dict(benefit=4, boot=0,   latency=2, prompts=0),
    "pinapps":  dict(benefit=1, boot=0,   latency=0, prompts=3),
    "btprompt": dict(benefit=1, boot=0,   latency=0, prompts=4),
    "gw":       dict(benefit=5, boot=0,   latency=1, prompts=0),
    "ids":      dict(benefit=3, boot=20,  latency=0, prompts=0),
}
'''
# ---------------------------------------------------------------- L26
L.append(lesson(
id='usable', part='p5', title='Usable security: protection with minimal friction',
summary='Spend a friction budget where it buys the most protection, prefer invisible controls to prompts, and design failures that degrade safely instead of blanking the screen.',
prereqs=['avb', 'secoc', 'can-gateway', 'hypervisor', 'ids-vsoc'], tara=['TS19'], sources=['unr156', 'aosp-dd', 'aosp-ab', 'aosp-fbe', 'aosp-vboot', 'nhtsa-bp'],
widgets=['frictionSlider'],
bridge=d('''<p>Every control lesson so far had a cost section. This lesson adds those costs up. It also treats a threat created by security itself: TS19 (risk 4, one of the three highest in the table: a security control fails closed and blanks the rear-view camera or bricks the head unit).</p>'''),
motivation=d('''
<p>A control the driver hates gets switched off, worked around, or blamed for every glitch. A control that stops the car's safety functions when it fails is a safety problem, not a security win. The goal of this course has been strong protection with minimal friction; this lesson makes that precise. The good news, visible across the earlier lessons, is that the strongest controls are mostly invisible: verified boot, file-based encryption, SELinux, the gateway allowlist and SecOC cost milliseconds, not attention.</p>'''),
intuition=d('''
<p>Friction (lesson 6) is any cost a control imposes on the people using the car: added boot time, added latency on a command, extra prompts, lost features. Treat it as a budget agreed with the UX and product teams: for example, at most 250 ms added to boot, 5 ms to command latency, and 2 extra prompts a week.</p>
<p><b>Prefer invisible controls.</b> Each prompt has a cost beyond its seconds: people shown too many security prompts start approving them without reading, a pattern called <dfn data-term="security fatigue">security fatigue</dfn>. A prompt should be rare, in context, and only while parked (the AOSP driver distraction guidelines restrict what may be shown while driving). <dfn data-term="secure default">Secure defaults</dfn> do the rest: the safe setting is the one the driver gets without doing anything.</p>
<p><b>Design the failure.</b> Every check can fail, through attack or through a bug. A <dfn data-term="fail-secure">fail-secure</dfn> (fail-closed) design stops when a check fails; a <dfn data-term="fail-open">fail-open</dfn> design carries on as if it passed. Neither is right for a whole head unit. <dfn data-term="safe degradation">Safe degradation</dfn> isolates the failing part, keeps safety functions that do not depend on it, records the event, and tells the driver in plain words. For this to work, the safety path (for example the rear-view camera) must not depend on the component that failed: architecture decides whether degradation is possible.</p>
<p>Spend the budget below. Then change the failure behaviour and see what happens to the camera.</p>'''),
tour=['Turn on verified boot, FBE, SecOC, gateway and IDS. Are you within the default budget? What is the benefit?', 'Add "PIN before every app install". Which budget breaks, and is the benefit worth it?', 'Lower the boot budget to 150 ms. Which combination now gives the most benefit?', 'Switch the failure behaviour between the three options. Which keeps the camera and still isolates the fault?'],
selfcheck='Name two controls from this course that cost the driver nothing noticeable, and one that would cost attention.',
examples=[
 ('Routine: choosing within a budget', d('''<p>Budget: 250 ms boot, 5 ms latency, 2 prompts a week. Verified boot (150 ms), FBE (50 ms), IDS (20 ms) add 220 ms of boot; SecOC (2 ms) and gateway (1 ms) add 3 ms of latency; no prompts. Benefit 21 (illustrative units), within budget. Adding "confirm every Bluetooth reconnect" (4 prompts a week) breaks the prompt budget for a benefit of 1: reject it, and keep Bluetooth safe with pairing done well (lesson 17) instead.</p>''')),
 ('Edge case: the verified-boot failure at night', d('''<p>The media partition of the infotainment VM fails verification after a storage fault. Fail-secure for the whole unit: the screen stays black, including the rear-view camera feed. Safe degradation: the camera runs in its own path (lesson 20's domain separation), the infotainment VM falls back to the other A/B slot or a recovery screen, the event is logged and reported, and the driver sees a short message. Security is the same in both cases: the unverified code never runs.</p>''')),
],
mistakes=d('''Adding prompts because they are easy to implement. Asking for confirmation while driving. Failing the whole unit closed when one part fails. Failing open "to avoid complaints". Measuring security benefit but never friction, so nobody can say what a control costs. Coupling the camera path to components that run security checks.'''),
formal=d('''
<p><b>Budget model (the simulator).</b> A plan P is a set of controls; benefit(P) = Σ benefit(c); each cost dimension (boot, latency, prompts) is summed and must not exceed its budget. Choose P with maximum benefit within the budget. With a handful of controls this is a small search; the numbers are illustrative.</p>
<p><b>Safe state.</b> UN R156 2.7 defines a safe state as “an operating mode in case of a failure of an item without an unreasonable level of risk”, and 7.2.2.1.1 requires that after a failed or interrupted update the vehicle can restore the previous version or be placed into a safe state. AOSP's A/B updates and verified boot give the mechanisms: fall back to the other slot, or show the boot-state warning instead of running unverified code.</p>'''),
cost=d('''
<p><b>Cost of this lesson's practices.</b> Measuring friction costs test time: boot-time and latency measurements on every release, and UX studies for any new prompt. Safe degradation costs architecture work, mostly separating the safety path early in the design, which is cheap at the start and very expensive later. The return is controls that stay switched on.</p>'''),
cells=[
 ex('usable-ex', 'Find the best plan within a friction budget',
    '<p>Write <code>best_plan(controls, budget)</code> that tries every subset of <code>controls</code> and returns <code>(benefit, sorted list of ids)</code> for the highest-benefit subset whose summed <code>boot</code>, <code>latency</code> and <code>prompts</code> are each within <code>budget</code> (a dict with the same keys).</p>',
    'from itertools import combinations' + FR + '''
def best_plan(controls, budget):
    ...
''',
    'from itertools import combinations' + FR + '''
def best_plan(controls, budget):
    ids = sorted(controls)
    best = (0, [])
    for r in range(len(ids) + 1):
        for combo in combinations(ids, r):
            ok = all(sum(controls[c][k] for c in combo) <= budget[k] for k in ("boot", "latency", "prompts"))
            if ok:
                b = sum(controls[c]["benefit"] for c in combo)
                if b > best[0]:
                    best = (b, sorted(combo))
    return best
''',
    '''
expect('best_plan' in globals(), "Define best_plan(controls, budget).")
r = best_plan(CONTROLS, dict(boot=250, latency=5, prompts=2))
expect(r[0] == 21, f"With the default budget the best benefit is 21; got {r[0]}.")
expect(r[1] == ["avb", "fbe", "gw", "ids", "secoc"], f"Best plan should be avb, fbe, gw, ids, secoc; got {r[1]}.")
r2 = best_plan(CONTROLS, dict(boot=150, latency=5, prompts=2))
expect(r2[0] == 16 and "avb" not in r2[1], f"At 150 ms boot, fbe + ids + secoc + gw (16) beats verified boot plus the rest; got {r2}.")
r3 = best_plan(CONTROLS, dict(boot=0, latency=0, prompts=0))
expect(r3 == (0, []), "With no budget at all, the best plan is empty.")
r4 = best_plan(CONTROLS, dict(boot=500, latency=5, prompts=3))
expect(r4[0] == 22 and "pinapps" in r4[1], "With a 3-prompt budget, the PIN prompt fits and adds 1.")
''',
    ['Use <code>combinations(ids, r)</code> for every size r from 0 to len(ids).', 'A subset is allowed only if all three summed costs are within budget.', 'Keep the subset with the highest benefit; start from <code>(0, [])</code>.'],
    ('usable', 'formal', 'Budget model'),
    ['from itertools import combinations' + FR + '''
def best_plan(controls, budget):
    chosen = sorted(controls, key=lambda c: -controls[c]["benefit"])
    plan = [c for c in chosen if controls[c]["boot"] <= budget["boot"]]
    return (sum(controls[c]["benefit"] for c in plan), sorted(plan))
''', 'from itertools import combinations' + FR + '''
def best_plan(controls, budget):
    ids = sorted(controls); best = (0, [])
    for r in range(len(ids) + 1):
        for combo in combinations(ids, r):
            if sum(controls[c]["boot"] for c in combo) <= budget["boot"]:
                b = sum(controls[c]["benefit"] for c in combo)
                if b > best[0]: best = (b, sorted(combo))
    return best
'''], success='You checked every cost dimension, not just the one that is easiest to measure.'),
],
questions=[
 mc('usable-q1', 'conceptual', 'What is security fatigue?',
    ('Approving prompts without reading, after too many', 'Frequent prompts train people to click through.'),
    [('Hardware wearing out from too much encryption', 'Encryption does not wear out hardware in this sense.', 'If true, FBE would shorten the life of the head unit.', ('usable', 'intuition', 'Prefer invisible controls')),
     ('Security teams getting tired of audits', 'The term is about users and prompts here.', 'If true, it would not affect drivers.', ('usable', 'intuition', 'security fatigue')),
     ('A slowdown after many failed logins', 'That is a rate limit or lockout.', 'If true, prompts would not matter.', ('usable', 'intuition', 'approving them without reading'))]),
 mc('usable-q2', 'conceptual', 'A security check on the infotainment VM fails. What does safe degradation do?',
    ('Isolates the fault and keeps independent safety functions', 'Security holds, and safety functions survive.'),
    [('Stops the whole head unit, including the camera feed', 'That is fail-secure for the whole unit, which loses a safety function.', 'If true, the safest result would be a black screen.', ('usable', 'example', 'Fail-secure for the whole unit')),
     ('Ignores the failure and keeps running the unverified code', 'That is fail-open; the control protects nothing.', 'If true, failing checks would be harmless.', ('usable', 'intuition', 'fail-open')),
     ('Asks the driver whether to continue, with a warning dialog', 'A security decision prompt while driving is distraction and fatigue.', 'If true, drivers would be the right judges of verification failures.', ('usable', 'example', 'Asking for confirmation while driving'))]),
 mc('usable-q3', 'tradeoff', 'Product wants a PIN before every app install "for security". Within the default budget, what do you recommend?',
    ('Reject it: it breaks the prompt budget for a benefit of 1', 'Invisible controls already cover most of the risk.'),
    [('Accept it; any added security is worth any amount of friction', 'Friction has a cost; this one buys very little.', 'If true, budgets would be pointless.', ('usable', 'intuition', 'Treat it as a budget')),
     ('Accept it and drop verified boot to make room in the budget', 'Verified boot costs boot time, not prompts, and is worth far more.', 'If true, budget dimensions would be interchangeable.', ('usable', 'example', 'Routine: choosing within a budget')),
     ('Show the PIN only while driving, when the screen is less busy', 'Prompts belong while parked.', 'If true, driving would be a good time for prompts.', ('usable', 'intuition', 'only while parked'))]),
 mc('usable-q4', 'applied', 'Why must the rear-view camera path be designed independently of the infotainment VM?',
    ('So that safe degradation is possible', 'Architecture decides whether a failure can be contained.'),
    [('Because cameras are not allowed to use Android', 'The sources here do not say that.', 'If true, AAOS could never show a camera.', ('usable', 'intuition', 'architecture decides whether degradation is possible')),
     ('To save boot time', 'Independence is about failure containment.', 'If true, any fast design would be safe.', ('usable', 'intuition', 'must not depend on the component that failed')),
     ('So the camera can skip verified boot at start-up', 'The camera path should be verified too.', 'If true, independence would mean less security.', ('usable', 'example', 'the unverified code never runs'))]),
 num('usable-n1', 'computational', 'With the boot budget lowered to 150 ms (latency 5 ms, 2 prompts), what is the highest total benefit in the simulator?',
     16, 0, 'FBE (50 ms) + IDS (20 ms) + SecOC + gateway = 4 + 3 + 4 + 5 = 16. Verified boot alone takes the whole 150 ms, giving 5 + 4 + 5 = 14.',
     [(14, 'That plan includes verified boot, which uses the whole boot budget; FBE + IDS fit together and give more.', ('usable', 'formal', 'Budget model')),
      (21, 'That is the default 250 ms budget.', ('usable', 'example', 'Routine: choosing within a budget'))],
     ('Try the combinations that fit 150 ms.', ('usable', 'formal', 'Budget model')), unit='benefit'),
 num('usable-n2', 'computational', 'With verified boot, FBE and IDS enabled, how many milliseconds are added to boot in the simulator?',
     220, 0, '150 + 50 + 20 = 220 ms.',
     [(200, 'Include the IDS (20 ms).', ('usable', 'example', 'Routine: choosing within a budget')),
      (150, 'Add FBE and IDS to verified boot.', ('usable', 'example', 'Routine: choosing within a budget'))],
     ('Sum the boot costs.', ('usable', 'example', 'Routine: choosing within a budget')), unit='ms'),
],
unlocksText=d('''<p>Lesson 27 reads the regulations behind the whole course in full: what UN R155 and R156 ask a manufacturer to demonstrate, and where each requirement was taught.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L27
L.append(lesson(
id='regulations', part='p5', title='Regulations in full: UN R155, R156 and the standards behind them',
summary='What R155 and R156 require a manufacturer to demonstrate, how the EU made them mandatory, and how the course\'s work becomes evidence.',
prereqs=['tara', 'ota-uptane', 'vuln-mgmt', 'ids-vsoc'], tara=[], sources=['unr155', 'unr156', 'eu-gsr', 'iso21434', 'iso24089', 'iso-cert', 'nhtsa-bp'],
widgets=['complianceMap'],
bridge=d('''<p>Lesson 6 previewed UN R155 and R156. You now know the engineering they refer to, so the requirements read as a checklist of things you have done: the TARA, the controls, the update system, vulnerability management and monitoring.</p>'''),
motivation=d('''
<p>Regulation is where security work becomes a condition of sale. A vehicle type that cannot show a valid CSMS certificate and a risk assessment does not get type approval in the markets that apply R155. Engineers meet the regulation as evidence requests: "show the process", "show the risk assessment for this vehicle type", "show how updates are protected". Knowing the paragraphs saves months, and also shows what the regulation does not require: it sets outcomes and processes, not specific technologies.</p>'''),
intuition=d('''
<p><b>UN R155</b> has two layers. The organisation needs a CSMS, certified by an approval authority; the certificate is valid for at most three years (6.7). Each vehicle type then needs its own approval, which requires a valid CSMS certificate (7.3.1), management of supplier-related risks (7.3.2), an exhaustive risk assessment considering the threats in Annex 5 (its list of threats and mitigations) (7.3.3), and proportionate mitigations (7.3.4).</p>
<p>The CSMS must cover development, production and post-production (7.2.2.1) and include processes (7.2.2.2) for: (a) managing cybersecurity in the organisation; (b) identifying risks; (c) assessing, categorising and treating them; (d) verifying they are managed; (e) testing; (f) keeping the assessment current; (g) monitoring, detecting and responding; (h) providing data to analyse attacks. Responses must come within a reasonable timeframe (7.2.2.3), monitoring must be continual and respect privacy (7.2.2.4), and supplier dependencies must be managed (7.2.2.5).</p>
<p><b>UN R156</b> does the same for software updates. The organisation needs a <dfn data-term="SUMS">software update management system (SUMS)</dfn>. Vehicle types may carry an <dfn data-term="RXSWIN">RX software identification number (RXSWIN)</dfn>, a manufacturer-defined identifier for the type-approval-relevant software of a system, which must be trackable before and after each update. Over-the-air updates must be recoverable or end in a safe state, need enough power, inform the user before and after, and be safe to execute (7.2.2).</p>
<p><b>Where they apply.</b> R155 and R156 are UN Regulations under the UNECE 1958 Agreement: the R155 text settles disputes under Schedule 6 of that Agreement, reports to the World Forum for Harmonization of Vehicle Regulations (WP.29) and speaks of "the Contracting Parties applying this UN Regulation". They bind the markets that apply them, such as the EU through Regulation (EU) 2019/2144. They are not mandatory worldwide: in the United States, for example, NHTSA's 2022 cybersecurity best practices call themselves non-binding and voluntary guidance.</p>
<p><b>Standards.</b> ISO/SAE 21434 describes cybersecurity engineering processes and ISO 24089 software update engineering; both can supply evidence. R155 itself mentions ISO/SAE 21434 only as an example in a footnote. Tick the rows below for which your organisation could show evidence today.</p>'''),
tour=['Read the eight 7.2.2.2 rows. Which lessons does row (g) point to?', 'Which row has the fewest lessons behind it? What evidence would it need?', 'Tick the rows your current project could evidence. What is missing?', 'Which row did lesson 25 add evidence for that a pure prevention design could not?'],
selfcheck='An auditor asks for evidence of 7.2.2.2 (f). What artefact from lesson 6 and lesson 24 do you show?',
examples=[
 ('Routine: turning course work into evidence', d('''<p>The Aurora IVI TARA (lesson 6) is evidence for 7.2.2.2 (b) and (c) and for 7.3.3. The capstone plan with residual risks (lesson 28) supports (d). The CI gate and pen-test reports (lesson 22) support (e). The bulletin monitoring and CVSS-plus-TARA triage (lesson 24) support (f) and (g); the hash-chained logs and VSOC procedures (lesson 25) support (g) and (h). The Uptane design and A/B fallback (lesson 21) support R156 7.2.2.1.1.</p>''')),
 ('Edge case: the paper CSMS', d('''<p>A supplier offers "an R155-compliant head unit". R155 approves the manufacturer\'s CSMS and the vehicle type, not a component. The supplier can supply evidence (its own TARA, test reports, SBOM, patch commitments) that the car maker uses under 7.2.2.5 and 7.3.2, but no component is "R155 certified" on its own.</p>''')),
],
mistakes=d('''Treating R155 as a one-time certificate instead of a lifecycle obligation. Believing a standard certificate equals type approval. Buying "R155-certified" components. Ignoring post-production obligations such as monitoring and response. Copying Annex 5 into a TARA without analysing the actual vehicle.'''),
formal=d('''
<p><b>Paraphrased sources.</b> UN R155 (EUR-Lex consolidated text up to Supplement 3): scope 1.1 (categories L, M, N and O with at least one ECU), 6.7, 7.2.2.1–7.2.2.5, 7.3.1–7.3.4. UN R156 (EUR-Lex): scope (categories M, N, O, R, S and T that permit software updates), 2.2 (RXSWIN), 2.7 (safe state), 7.1.1 (SUMS processes), 7.2.2 (OTA requirements). Regulation (EU) 2019/2144, Annex II: R155 with refusal of EU type approval from 6 July 2022 and prohibition of registration from 7 July 2024. ISO/SAE 21434:2021 and ISO 24089:2023 are not quoted; their text is copyrighted, so this course only describes their scope.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Compliance costs documentation, audits and process time, not driver-visible friction, as long as it is built from engineering artefacts the team produces anyway (TARA, SBOM, test reports, logs). R156 adds user information before and after updates; keep it short and schedule updates while parked. A compliance process built separately from engineering doubles the cost and drifts out of date.</p>'''),
cells=[
 ex('reg-ex', 'Find the evidence gaps',
    '<p><code>evidence</code> maps R155 7.2.2.2 rows <code>"a"</code>–<code>"h"</code> to a list of artefact names (possibly empty). Write <code>gaps(evidence)</code> returning the sorted list of rows with no artefact, including rows missing from the dict.</p>',
    '''
ROWS = "abcdefgh"
def gaps(evidence):
    ...
''',
    '''
ROWS = "abcdefgh"
def gaps(evidence):
    return sorted(r for r in ROWS if not evidence.get(r))
''',
    '''
expect('gaps' in globals(), "Define gaps(evidence).")
E = {"a": ["CSMS manual"], "b": ["TARA"], "c": ["TARA"], "d": [], "e": ["pen-test report"], "f": ["TARA review log"], "g": ["VSOC runbook"]}
r = gaps(E)
expect("d" in r, "Row d has an empty list: that is a gap.")
expect("h" in r, "Row h is missing from the dict: that is a gap too.")
expect(r == ["d", "h"], f"Expected ['d', 'h']; got {r}.")
expect(gaps({k: ["x"] for k in "abcdefgh"}) == [], "Full evidence means no gaps.")
''',
    ['Loop over the eight rows, not over the dict.', '<code>evidence.get(r)</code> is <code>None</code> or an empty list for a gap.', 'Return the rows sorted.'],
    ('regulations', 'intuition', 'include processes'),
    ['''
ROWS = "abcdefgh"
def gaps(evidence):
    return sorted(r for r, v in evidence.items() if not v)
''', '''
ROWS = "abcdefgh"
def gaps(evidence):
    return sorted(r for r in ROWS if r not in evidence)
'''], success='Gaps include both empty evidence and rows nobody thought about.'),
],
questions=[
 mc('reg-q1', 'conceptual', 'For how long is an R155 Certificate of Compliance for CSMS valid?',
    ('At most three years (6.7)', 'It must then be renewed or extended after reassessment.'),
    [('For the lifetime of the vehicle type', 'It expires and must be renewed.', 'If true, a CSMS could decay without reassessment.', ('regulations', 'intuition', 'valid for at most three years')),
     ('One year', 'The text says a maximum of three years.', 'If true, audits would be annual by law.', ('regulations', 'intuition', 'valid for at most three years')),
     ('Ten years from the first type approval', 'Ten years is not the CSMS validity.', 'If true, renewals would be rare.', ('regulations', 'formal', '6.7'))]),
 mc('reg-q2', 'conceptual', 'What is an RXSWIN?',
    ('A manufacturer-defined ID for type-approval-relevant software', 'R156 2.2 and 7.1.1.3.'),
    [('A VIN for radios and other infotainment components', 'It identifies software, not a vehicle.', 'If true, it would be stamped on the chassis.', ('regulations', 'intuition', 'RX software identification number')),
     ('A key used to sign software updates for one vehicle type', 'It is an identifier, not a key.', 'If true, publishing it would be a security risk.', ('regulations', 'intuition', 'manufacturer-defined identifier')),
     ('A number assigned by ISO to each ECU at manufacture', 'The manufacturer defines it.', 'If true, ISO would track every car\'s software.', ('regulations', 'intuition', 'manufacturer-defined identifier'))]),
 mc('reg-q3', 'tradeoff', 'The compliance team wants a separate documentation project to produce R155 evidence. What is the better approach?',
    ('Generate evidence from existing engineering artefacts', 'Evidence stays current and costs little extra.'),
    [('A separate documentation project, written after development', 'It doubles cost and drifts out of date.', 'If true, documents would track the code by themselves.', ('regulations', 'cost', 'built separately from engineering')),
     ('No evidence; approval is automatic with ISO/SAE 21434 certification', 'A standard certificate is not type approval.', 'If true, regulators would delegate approval to ISO.', ('regulations', 'intuition', 'mentions ISO/SAE 21434 only as an example')),
     ('Buy R155-certified components instead of building evidence', 'R155 approves the CSMS and vehicle type, not components.', 'If true, suppliers could carry the obligation alone.', ('regulations', 'example', 'Edge case: the paper CSMS'))]),
 mc('reg-q4', 'applied', 'What must happen after a failed or interrupted OTA update under R156?',
    ('Restore the previous version or reach a safe state', 'A/B fallback and safe states meet this.'),
    [('The vehicle retries until the update succeeds, even while driving', 'Updates must be safe to execute, and recovery comes first.', 'If true, failed updates could repeat indefinitely.', ('regulations', 'intuition', 'recoverable or end in a safe state')),
     ('Nothing is required by R156 after a failed update', 'R156 requires recovery or a safe state.', 'If true, a failed update could brick a car legally.', ('usable', 'formal', 'Safe state')),
     ('The driver must reinstall the software at a dealer', 'Recovery must be built into the vehicle.', 'If true, OTA failures would always need a workshop.', ('regulations', 'intuition', 'recoverable or end in a safe state'))]),
 num('reg-n1', 'computational', 'In the EU, how many years after the refusal of type approval for non-compliant new types (6 July 2022) did the prohibition of registration of non-compliant vehicles start (7 July 2024)? Round to whole years.',
     2, 0, 'From July 2022 to July 2024: two years.',
     [(3, 'Count from 2022 to 2024.', ('regulations', 'formal', 'from 6 July 2022')),
      (1, 'Count from 2022 to 2024.', ('regulations', 'formal', 'from 7 July 2024'))],
     ('2024 − 2022.', ('regulations', 'formal', 'from 6 July 2022')), unit='years'),
 num('reg-n2', 'computational', 'How many lettered process rows does R155 paragraph 7.2.2.2 list?',
     8, 0, 'Rows (a) to (h).',
     [(7, 'Do not forget (h), data to support analysis of attacks.', ('regulations', 'intuition', 'providing data to analyse attacks')),
      (5, 'Count (a) to (h).', ('regulations', 'intuition', 'include processes'))],
     ('Count the letters.', ('regulations', 'intuition', 'include processes')), unit='rows'),
],
unlocksText=d('''<p>Lesson 28, the capstone, closes the loop: you choose controls for the whole Aurora IVI TARA and show every threat ends at an acceptable risk within a friction budget.</p>'''),
ahead=None,
))
