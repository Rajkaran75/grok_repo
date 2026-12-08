from dsl import *
L = []
CAP = '''
FEAS = ["Very low", "Low", "Medium", "High"]
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
ROWS = [  # a slice of the Aurora IVI TARA
    dict(id="TS02", impact="Severe", feas="Low"),
    dict(id="TS03", impact="Major", feas="High"),
    dict(id="TS05", impact="Major", feas="Medium"),
    dict(id="TS10", impact="Major", feas="High"),
]
CONTROLS = {
    "gw":        dict(ts=["TS02"], steps=1, cost=1, needs=[]),
    "secoc":     dict(ts=["TS02"], steps=1, cost=1, needs=[]),
    "canfilter": dict(ts=["TS02"], steps=1, cost=0, needs=["avb"]),  # a CAN send filter inside the head unit
    "perm":      dict(ts=["TS03"], steps=1, cost=0, needs=["avb"]),
    "privacy":   dict(ts=["TS03"], steps=1, cost=1, needs=[]),
    "selinux":   dict(ts=["TS05"], steps=1, cost=0, needs=["avb"]),
    "hardening": dict(ts=["TS05"], steps=1, cost=1, needs=["avb"]),
    "debug":     dict(ts=["TS10"], steps=2, cost=0, needs=[]),
    "avb":       dict(ts=[], steps=0, cost=1, needs=["rot"]),
    "rot":       dict(ts=[], steps=0, cost=1, needs=[]),
}
DEPTH = {"TS02": dict(min=2, boundary="gw"), "TS05": dict(min=2, boundary=None)}
'''
L.append(lesson(
id='capstone', part='p5', title='Capstone: closing the loop on the Aurora IVI',
summary='Choose controls for every threat in the running TARA, respect what each control depends on, build defence in depth where one failure would be dangerous, and stay inside a friction budget.',
prereqs=['tara', 'usable', 'regulations'], tara=[], sources=['iso21434', 'unr155', 'unr156', 'nhtsa-bp', 'miller-valasek'],
widgets=['capstoneBoard'],
bridge=d('''<p>Lesson 6 built the Aurora IVI TARA with nineteen threat scenarios, TS01 to TS19. Every control lesson since then started from some of them, and each one taught a control on its own. This capstone puts all nineteen and all the controls on one board. You pick a set of controls and read each scenario's residual risk. The goal is one a real programme might set: every scenario at risk 2 or lower, every control actually able to work, defence in depth wherever a single failure would reach a safety function, and total friction 10 or less.</p>'''),
motivation=d('''
<p>Individually, each lesson's control made sense. Together, they must answer the questions an engineering lead, a product owner and an auditor will ask. Is every threat treated? Which control treats which threat? What risk is left, and who accepted it? What does all of it cost the driver? This is the risk treatment step of the TARA (lesson 6), and it is the evidence for R155 7.2.2.2 (c) and (d) (lesson 27).</p>
<p>It is also where two opposite mistakes show. The first is over-engineering: controls that treat nothing in the TARA are cost without benefit, and every unit of friction spent on them is friction not available for features. The second is more dangerous. A spreadsheet that only adds up risk reductions finds the <em>cheapest cover</em>, a plan in which each scenario is ticked off by exactly one control. Such a plan looks efficient, but it is brittle: if the one control fails, the scenario is back at its original risk. Worse, the cheapest cover tends to drop the controls that everything else stands on, because those foundations treat few scenarios directly.</p>
<p>The 2015 Jeep chain (lesson 1) shows why that matters. Nothing on the head unit was meant to be reachable from the cellular network, but one exposed service was, and once the attacker was on the head unit, nothing between it and the vehicle networks stopped forged messages. A design whose only defence against forged CAN is a MAC on some messages would have repeated that history: one bug in the head unit, and the last barrier is gone. The capstone model therefore scores a plan the way a security architect does, not the way a shopping list does.</p>'''),
intuition=d('''
<p>Each control lowers the attack feasibility of the scenarios it treats by one or two levels. Risk is read from the same impact-by-feasibility matrix as in lesson 6. On top of that arithmetic, three rules turn the board into a model of a real architecture.</p>
<p><b>Rule 1: controls depend on other controls.</b> SELinux policy, permission checks, hardened parsers, the firewall configuration and the guest-user reset all live in the Android system and vendor partitions. An attacker who can rewrite those partitions can simply remove them. Verified boot (lesson 13) is what keeps those partitions genuine, so in the model a head-unit software control only counts when verified boot is in the plan. Verified boot in turn is only as trustworthy as the key it starts from, which the hardware root of trust protects (lesson 12). The hypervisor and the TEE-bound keys also start from that root. If a dependency is missing, the board shows the control as "not working", and it treats nothing.</p>
<p><b>Rule 2: some scenarios need depth.</b> Remote code execution on the head unit (TS01), booby-trapped media (TS05) and Bluetooth bugs (TS14) are about bugs, and bugs keep appearing. For these, one control that makes the bug harder to reach is not enough: the plan also needs one that contains or quickly removes whatever still gets through. In the model, these scenarios need at least two working controls.</p>
<p><b>Rule 3: safety scenarios need a barrier at the boundary.</b> Forged CAN to engine or brake ECUs (TS02), diagnostics routed through the head unit (TS11), a breakout into the instrument-cluster VM (TS16) and a compromised update source (TS08) end in a safety function. For these, the model asks for two controls and requires one of them at the boundary of the safety domain: the gateway where the head unit meets the vehicle networks (lesson 18), the hypervisor between the Android VM and the cluster VM (lesson 20), and the update verifier (lesson 21). The boundary control is the one that still works when the head unit is fully compromised, which is exactly the situation these scenarios describe.</p>
<p><b>Severe impact sets a floor.</b> Lowering feasibility to "Very low" still leaves a Severe scenario at risk 2. Going lower would need reducing the impact itself, for example by making sure the head unit cannot reach braking ECUs at all.</p>
<p>With the three rules, the cheapest plan that meets the goal costs friction 10, and turning everything on costs 11. Every plan that meets the goal, cheapest or not, contains the gateway, verified boot, the hardware root of trust, hardening and the hypervisor boundary. The tests behind this course check that claim by trying all 2<sup>19</sup> combinations. The minimum is not the design goal in itself: it tells you which controls are load-bearing, and what the one remaining optional control buys.</p>
<p>Whatever remains is <b>residual risk</b>: write it down with the reason it is acceptable and who accepted it. Then plan to revisit it, because new vulnerabilities change feasibility (lesson 24).</p>'''),
tour=['With no controls, read the highest risk and the scenarios at 4.', 'Turn on SELinux and least-privilege permissions only. Why does the board say they are not working, and what do they need?', 'Turn on SecOC and the IDS but not the gateway. TS02 drops to risk 2: why does the depth rule still fail?', 'Build a plan that meets the goal at friction 10. Then remove the hypervisor boundary, verified boot or the gateway in turn: which rule fails each time?', 'Which control is still optional in your friction-10 plan, and what would adding it buy?'],
selfcheck='Pick any scenario that depends on a single working control in your plan. What happens to the whole plan if that control fails, and which rule of the model would have caught it?',
examples=[
 ('Routine: treating TS10', d('''<p>TS10 (a test or debug connector left active on production units) is Major impact, High feasibility: risk 4. Fusing debug ports off and turning ADB off in production lower feasibility by two levels to Low, and Major with Low gives risk 2. The friction is 0: technicians use authenticated diagnostics instead (lesson 16). TS10 is not in a depth rule, because debug access is a configuration that can be verified at the end of the production line rather than a stream of new bugs.</p>''')),
 ('Edge case: the cheapest cover is not a design', d('''<p>Suppose a plan treats TS02 (forged CAN to brake ECUs, Severe, Low feasibility, risk 3) with SecOC alone. Arithmetically it works: one step lowers feasibility to Very low, and Severe with Very low is risk 2. But think about TS02's own story: the attacker already controls the head unit. If the head unit holds SecOC keys for the messages it is allowed to send, the attacker can use them; if a bug lets the attacker send a message without SecOC, nothing else stops it. The gateway allowlist sits outside the head unit and still filters what a compromised head unit can send. The model's depth rule rejects SecOC alone for TS02 and asks for the gateway as the boundary control.</p>''')),
 ('Edge case: the control that cannot work', d('''<p>A plan turns on SELinux, least-privilege permissions, hardened parsers and the firewall, all friction 0 or 1, but leaves out verified boot to save boot time. On the board, all four controls show "not working". The reasoning is TS06: an attacker with full administrator control can change operating-system files so a backdoor survives reboots. Without verified boot nothing notices, and the modified files can include the SELinux policy and the permission configuration. Adding verified boot, and the root of trust it depends on, costs friction 2 and turns four controls back on. That is a good trade, and the model makes it visible.</p>''')),
 ('Edge case: the control that treats nothing', d('''<p>A team proposes a second, separate firewall on the head unit "for extra safety" at friction 1. Look for its scenarios in the TARA: those it would treat (TS01) are already at risk 2 and meet the depth rule after closing ports and SELinux. In this plan it adds cost without lowering any residual risk or adding a missing layer, so it is rejected, or kept only if a new scenario justifies it. The TARA makes this argument possible.</p>''')),
],
mistakes=d('''Optimising friction alone and calling the cheapest cover a design. Counting a control whose foundation (verified boot, the root of trust) is missing. Treating a Severe safety scenario with one control on the head unit itself. Turning everything on without linking controls to scenarios. Forgetting that one control often carries several scenarios, so its failure raises several risks at once. Writing "accepted" without a reason, an owner or a review date.'''),
formal=d('''
<p><b>Capstone model.</b> For a plan P, the working controls are W(P) = {c ∈ P : every control in needs(c) is in W(P)}. For scenario t with feasibility index f(t) and impact i(t): f'(t) = max(0, f(t) − Σ<sub>c∈W(P), t∈ts(c)</sub> steps(c)), and the residual risk is r'(t) = MATRIX[i(t)][f'(t)]. The cost is cost(P) = Σ<sub>c∈P</sub> cost(c): a control that does not work still costs friction.</p>
<p><b>Goal.</b> (1) r'(t) ≤ 2 for every t. (2) For every t with a depth rule, at least min(t) working controls treat t, and if the rule names a boundary control b(t), then b(t) ∈ W(P). (3) cost(P) ≤ 10. In the full simulator, turning on every control costs 11, and the cheapest plan that meets the goal costs friction 10. Every plan that meets the goal includes the gateway, verified boot, the hardware root of trust, hardening and the hypervisor boundary.</p>
<p><b>Grounding.</b> The rules restate what earlier lessons taught: verified boot protects the partitions where the platform's software controls live (lesson 13), anchored in hardware (lesson 12); the gateway breaks the Jeep chain's last step and limits a compromised head unit (lessons 1 and 18); NHTSA's 2022 best practices ask for wireless-connected ECUs to be segmented from safety control systems. The numbers (steps, friction) are illustrative; real feasibility ratings come from the attack potential method in lesson 6, and real cost from measurements (lesson 26).</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> The capstone makes friction a first-class number, but not the only one. A plan at friction 10 that meets the risk and depth rules beats a cheaper plan that fails them, because the cheaper plan's savings come from removing the foundations other controls stand on. Once the rules are met, friction decides between equivalent plans, and the leftover budget can be spent on features or kept in reserve for the next vulnerability that needs a temporary mitigation (lesson 24).</p>'''),
cells=[
 ex('cap-ex', 'Compute the residual risk of a plan, with dependencies and depth',
    '<p>Write <code>residual(rows, controls, plan, depth)</code> returning <code>(highest residual risk, total cost, failed)</code>. Only <em>working</em> controls lower feasibility: a control works when every id in its <code>needs</code> is also working. <code>failed</code> is the sorted list of scenario ids whose depth rule is not met (fewer than <code>min</code> working controls treat it, or its <code>boundary</code> control is not working). The cost counts every chosen control, working or not.</p>',
    CAP + '''
def residual(rows, controls, plan, depth):
    ...
''',
    CAP + '''
def working(controls, plan):
    def ok(c, seen=()):
        if c not in plan or c in seen:
            return False
        return all(ok(n, seen + (c,)) for n in controls[c]["needs"])
    return {c for c in plan if ok(c)}

def residual(rows, controls, plan, depth):
    w = working(controls, plan)
    worst, failed = 0, []
    for t in rows:
        f = FEAS.index(t["feas"])
        by = [c for c in w if t["id"] in controls[c]["ts"]]
        for c in by:
            f -= controls[c]["steps"]
        worst = max(worst, MATRIX[IMPACT.index(t["impact"])][max(0, f)])
        rule = depth.get(t["id"])
        if rule and (len(by) < rule["min"] or (rule["boundary"] and rule["boundary"] not in by)):
            failed.append(t["id"])
    return worst, sum(controls[c]["cost"] for c in plan), sorted(failed)
''',
    '''
expect('residual' in globals(), "Define residual(rows, controls, plan, depth).")
r0 = residual(ROWS, CONTROLS, set(), DEPTH)
expect(r0 == (4, 0, ["TS02", "TS05"]), f"With no controls: highest risk 4, cost 0, both depth rules failing; got {r0}.")
r1 = residual(ROWS, CONTROLS, {"perm", "selinux", "debug"}, DEPTH)
expect(r1[0] == 4 and r1[2] == ["TS02", "TS05"], f"perm and selinux need avb, so they must not count yet (TS03 stays at 4); got {r1}.")
r2 = residual(ROWS, CONTROLS, {"perm", "selinux", "debug", "avb"}, DEPTH)
expect(r2[0] == 4, f"avb itself needs rot: without rot, avb, perm and selinux are all not working; got {r2}.")
r3 = residual(ROWS, CONTROLS, {"secoc", "privacy", "perm", "selinux", "hardening", "debug", "avb", "rot"}, DEPTH)
expect(r3[0] == 2 and r3[2] == ["TS02"], f"Risk 2 everywhere, but TS02 rests on SecOC alone: its depth rule (boundary gw) must fail; got {r3}.")
r4 = residual(ROWS, CONTROLS, {"gw", "secoc", "privacy", "perm", "selinux", "hardening", "debug", "avb", "rot"}, DEPTH)
expect(r4 == (2, 6, []), f"With the gateway added the plan meets every rule at cost 6; got {r4}.")
r6 = residual(ROWS, CONTROLS, {"secoc", "canfilter", "privacy", "perm", "selinux", "hardening", "debug", "avb", "rot"}, DEPTH)
expect(r6[2] == ["TS02"], f"Two working controls on TS02 (SecOC and the head unit's own CAN filter) are not enough: the rule also names the gateway as the boundary control; got {r6}.")
r5 = residual(ROWS[:1], CONTROLS, {"gw", "secoc"}, DEPTH)
expect(r5[0] == 2, "Severe TS02 cannot go below 2: feasibility stops at Very low (clamp at 0).")
''',
    ['A control works only if every id in <code>needs</code> works too: write a small recursive helper and remember that <code>avb</code> needs <code>rot</code>.', 'For each row, collect the working controls that list it, subtract their steps from <code>FEAS.index(t["feas"])</code> and clamp at 0.', 'A depth rule fails if fewer than <code>min</code> working controls treat the row, or if its <code>boundary</code> is set and not among them. The cost sums every chosen control.'],
    ('capstone', 'formal', 'the working controls are'),
    [CAP + '''
def residual(rows, controls, plan, depth):
    worst, failed = 0, []
    for t in rows:
        f = FEAS.index(t["feas"])
        by = [c for c in plan if t["id"] in controls[c]["ts"]]
        for c in by:
            f -= controls[c]["steps"]
        worst = max(worst, MATRIX[IMPACT.index(t["impact"])][max(0, f)])
        rule = depth.get(t["id"])
        if rule and (len(by) < rule["min"] or (rule["boundary"] and rule["boundary"] not in by)):
            failed.append(t["id"])
    return worst, sum(controls[c]["cost"] for c in plan), sorted(failed)
''', CAP + '''
def working(controls, plan):
    return {c for c in plan if all(n in plan for n in controls[c]["needs"])}

def residual(rows, controls, plan, depth):
    w = working(controls, plan)
    worst, failed = 0, []
    for t in rows:
        f = FEAS.index(t["feas"])
        by = [c for c in w if t["id"] in controls[c]["ts"]]
        for c in by:
            f -= controls[c]["steps"]
        worst = max(worst, MATRIX[IMPACT.index(t["impact"])][max(0, f)])
        rule = depth.get(t["id"])
        if rule and len(by) < rule["min"]:
            failed.append(t["id"])
    return worst, sum(controls[c]["cost"] for c in w), sorted(failed)
''', CAP + '''
def working(controls, plan):
    def ok(c, seen=()):
        if c not in plan or c in seen:
            return False
        return all(ok(n, seen + (c,)) for n in controls[c]["needs"])
    return {c for c in plan if ok(c)}

def residual(rows, controls, plan, depth):
    w = working(controls, plan)
    worst, failed = 0, []
    for t in rows:
        f = FEAS.index(t["feas"])
        by = [c for c in w if t["id"] in controls[c]["ts"]]
        for c in by:
            f -= controls[c]["steps"]
        worst = max(worst, MATRIX[IMPACT.index(t["impact"])][max(0, f)])
        rule = depth.get(t["id"])
        if rule and len(by) < rule["min"]:
            failed.append(t["id"])
    return worst, sum(controls[c]["cost"] for c in plan), sorted(failed)
'''], success='Your function is the core of the capstone board: a control counts only if what it stands on is in place, and a safety scenario needs a barrier the compromised head unit cannot remove.'),
],
questions=[
 mc('cap-q1', 'conceptual', 'Why can the Severe scenarios not go below risk 2 in the capstone model?',
    ('Severe at Very low feasibility is still 2 in the matrix', 'The matrix row for Severe never drops below 2, so going lower would need reducing the impact itself, for example by removing the head unit\'s path to braking ECUs.'),
    [('Because the simulator has a bug in its risk calculation',
      'The simulator reads risk from exactly the matrix taught in lesson 6: the Severe row at Very low feasibility holds 2. Reproducing the number by hand from the matrix gives the same value, so nothing is miscalculated; the floor is a property of the matrix, which treats severe consequences as never negligible.',
      'Treating an unexpected but correct result as a tool error, instead of tracing it back to the rule (the risk matrix) that produces it.',
      ('capstone', 'intuition', 'Severe impact sets a floor')),
     ('Because no control treats any of the Severe scenarios',
      'Several controls treat them: the gateway and SecOC both list TS02, the gateway and UDS certificate authentication list TS11, and the hypervisor channels and hardening list TS16. Their feasibility does go down, to Very low, and the residual risk stops at 2 only because the Severe row of the matrix ends there.',
      'Assuming that a risk which stops falling must be untreated, rather than checking which controls list the scenario and what the matrix allows.',
      ('capstone', 'formal', 'the residual risk is')),
     ('Because regulation forbids a risk value of 1',
      'UN R155 asks for risks to be assessed and treated proportionately, but it does not prescribe risk values or a matrix; each organisation defines its own method, and ISO/SAE 21434 only gives an example scheme. The floor of 2 comes from this course\'s matrix, where the Severe row starts at 2 even for Very low feasibility.',
      'Believing that regulations set numeric risk levels, when they require a method and evidence and leave the scale to the manufacturer.',
      ('capstone', 'intuition', 'Severe impact sets a floor'))]),
 mc('cap-q2', 'conceptual', 'What must be recorded for a residual risk that is accepted?',
    ('The reason, the owner and a review date', 'Acceptance is a decision with an owner and a reason, and it expires: new vulnerabilities change feasibility, so the decision needs a date to be revisited.'),
    [('Nothing; accepted means it can be forgotten',
      'Feasibility ratings change whenever new vulnerabilities or attack tools appear, which is why lesson 24 monitors vulnerability sources and the TARA is kept current. An accepted risk with no record cannot be revisited, and an auditor asking for R155 7.2.2.2 (f) evidence would find nothing to show.',
      'Seeing risk acceptance as closing a ticket for good, instead of as a dated decision that must be re-checked when the threat landscape changes.',
      ('capstone', 'intuition', 'plan to revisit it')),
     ('Only the CVSS score',
      'A CVSS base score rates one vulnerability generically, without knowing this vehicle, its architecture or its impact categories. The accepted item here is a TARA scenario with impact and feasibility specific to the Aurora IVI. Recording only a generic score loses the reasoning and the person who accepted it.',
      'Confusing a vulnerability severity score with a risk decision about a threat scenario in a specific product.',
      ('vuln-mgmt', 'intuition', 'The base score is generic')),
     ('The name of the attacker it is expected to come from',
      'Threat scenarios describe what could happen and how feasible it is, not a named adversary. Attribution belongs to incident investigation, which is a different activity. An accepted risk needs the reason it is tolerable, the owner who decided and when to look again, none of which an attacker name provides.',
      'Mixing up threat modelling, which reasons about capabilities and paths, with forensics, which tries to identify who did something.',
      ('capstone', 'example', 'Writing "accepted" without a reason'))]),
 mc('cap-q3', 'tradeoff', 'A plan meets every rule of the capstone at friction 10. Someone proposes removing verified boot and the root of trust "to save 2 friction and boot time", keeping SELinux, permissions and hardening. What is the best response?',
    ('Refuse: without verified boot those software controls can be removed by an OS-level attacker', 'They stop counting, so several scenarios lose treatment and depth at once.'),
    [('Accept: SELinux and permissions still enforce the policy without verified boot',
      'They enforce the policy only as long as the policy files are genuine. TS06 describes an attacker with full administrator control who changes operating-system files so a backdoor survives reboots; without verified boot nothing detects that change, and the changed files can include the SELinux policy. That is why the model marks those controls as not working.',
      'Treating each control as independent, when software controls rest on the integrity of the partitions they are stored in.',
      ('capstone', 'example', 'the control that cannot work')),
     ('Accept, and add the IDS to compensate for the missing verified boot',
      'The IDS cannot compensate here. It treats TS18 by detecting fleet-wide campaigns; it does not stop an attacker from rewriting the system partition, and it does not make SELinux trustworthy again. The removed foundation is a preventive integrity control, and a detective control on another layer cannot replace what the other controls depend on.',
      'Believing that any control can offset any other, instead of asking which dependency the removed control provided.',
      ('capstone', 'intuition', 'controls depend on other controls')),
     ('Accept, because verified boot treats only TS06 and TS07 directly',
      'Counting direct treatments undervalues foundations. Verified boot lists few scenarios itself, but SELinux, permissions, hardening, the firewall and the guest reset all depend on it; removing it deactivates those controls and breaks the depth rules for TS01, TS05 and TS14. Its value is mostly in what it enables.',
      'Measuring a control only by the scenarios it lists directly, which is exactly how a cheapest-cover optimiser drops the foundations of a design.',
      ('capstone', 'motivation', 'the cheapest cover tends to drop the controls'))]),
 mc('cap-q4', 'applied', 'Least-privilege permissions lower TS03 (Major, High) by one level. What is its risk then, and what else is needed?',
    ('Risk 3; minimised data flows lower it to 2', 'One level from High is Medium, and Major with Medium is 3; minimised flows add the second step to Low, which gives 2.'),
    [('Risk 2; nothing else is needed after permissions',
      'The risk does not reach 2 with permissions alone. One step moves feasibility from High to Medium, not to Low. In the Major row of the matrix, Medium gives 3, which is still above the goal of 2. Reaching 2 needs a second step from another control, here minimised data flows, which is also defence in depth for a privacy scenario.',
      'Counting a single feasibility step as two, which happens when the matrix is read by intuition instead of by column.',
      ('capstone', 'intuition', 'Risk is read from the same impact-by-feasibility matrix')),
     ('Risk 4; permissions do not help with this scenario',
      'Least-privilege permissions do list TS03: an app without the location and speed permissions cannot read them. One step lowers feasibility from High to Medium, so the risk falls from 4 to 3. The scenario is treated but not yet at the goal, which is different from untreated.',
      'Equating "not yet good enough" with "no effect", and so overlooking a control that does real work in the plan.',
      ('capstone', 'formal', 'the residual risk is')),
     ('Risk 1; nothing more',
      'Risk 1 in the Major row needs Very low feasibility, three steps below High. One permission step reaches only Medium, giving 3. Believing one control can take a High-feasibility privacy threat to the bottom of the scale is exactly the overconfidence that the depth idea guards against.',
      'Overestimating what a single control achieves, and so skipping the second layer that the arithmetic shows is needed.',
      ('capstone', 'intuition', 'Risk is read from the same impact-by-feasibility matrix'))]),
 num('cap-n1', 'computational', 'In the full capstone simulator, what is the lowest total friction of a plan that meets the goal (risk 2 or lower everywhere, every chosen control working, and the depth rules met)?',
     10, 0, 'All the friction-0 controls, plus the gateway, SecOC, hardening, verified boot, the root of trust, minimised data flows, the hypervisor boundary, Uptane, the SBOM process and the IDS: friction 10. Only the guest-user reset is left optional.',
     [(11, 'That plan turns on every control. One costly control is not needed to meet the rules, because file-based encryption already treats TS12 and TS13 at friction 0. Find it by removing controls one at a time and watching which rules still hold.', ('capstone', 'formal', 'turning on every control costs 11'),
       'Assuming that the safest plan must be the most expensive one, instead of checking which controls the rules actually require.'),
      (5, 'Friction 5 was enough only when the model ignored dependencies and depth. That cheapest cover leaves out the gateway, verified boot, the root of trust, hardening and the hypervisor, so SELinux and permissions stop working and TS02 rests on SecOC alone. Apply the three rules and count again.', ('capstone', 'intuition', 'Rule 1: controls depend on other controls'),
       'Optimising friction by covering each scenario once, without asking what each control depends on or whether one failure reaches a safety function.'),
      (8, 'Friction 8 is not reachable with all three rules. The depth rules force the gateway, hardening and the hypervisor; the dependency rule forces verified boot and the root of trust; the remaining scenarios each need their own control. Count the controls that the rules force before adding optional ones.', ('capstone', 'intuition', 'Rule 3: safety scenarios need a barrier at the boundary'),
       'Treating the friction budget as a target to fill or undercut, rather than deriving the minimum from the rules.')],
     ('Start from what the rules force (the gateway, the hypervisor, hardening, verified boot and the root of trust), add the friction-0 controls, then add the cheapest control for each scenario still above 2 or short of depth.', ('capstone', 'intuition', 'Rule 2: some scenarios need depth'),
      'Building the plan scenario by scenario without first accounting for the controls that the dependency and depth rules make mandatory.'), unit='friction'),
 num('cap-n2', 'computational', 'TS10 is Major impact, High feasibility. After a control that lowers feasibility by two levels, what is its risk?',
     2, 0, 'High → Low; Major and Low gives 2.',
     [(3, 'Two levels below High is Low, not Medium. Medium is one level down, and Major with Medium gives 3. Count the columns: High, Medium, Low, so two steps land on Low.', ('capstone', 'example', 'Routine: treating TS10'),
       'Applying only one of the two steps, which happens when a two-step control is read as one step.'),
      (4, 'That is the risk before the control: Major with High feasibility. The control lowers feasibility, so the risk must be read from a column further left in the Major row.', ('capstone', 'example', 'Routine: treating TS10'),
       'Reading the starting risk from the TARA row and forgetting to apply the control at all.')],
     ('Move two columns left in the Major row of the matrix and read the value there.', ('capstone', 'example', 'Routine: treating TS10'),
      'Reading the wrong row (impact) or moving feasibility in the wrong direction.'), unit=''),
],
unlocksText=d('''<p>This is the end of the course. The same loop (threat scenario, control, dependencies, depth, cost, residual risk, monitoring) applies to every new feature you add to a head unit. Revisit the TARA page whenever a lesson\\'s facts change.</p>'''),
ahead=None,
))
