from dsl import *
L = []
L.append(lesson(
id='tara', part='p1', title='Threat analysis and risk assessment (TARA): the course spine',
summary='Build a structured threat model of the example head unit, rate each threat\'s impact and feasibility, and decide which risks to reduce. Every later lesson starts from a row of this table.',
prereqs=['ee-arch', 'aaos-arch', 'foundations'], tara=[],
sources=['iso21434', 'iso21434-preview', 'iso-cert', 'stride', 'unr155', 'unr156', 'eu-gsr', 'nhtsa-bp'],
widgets=['taraWorkbench'],
bridge=d('''<p>Lessons 4 and 5 gave you the map of the car and of the head unit; lesson 2 gave you the security goals. A threat analysis combines them: for each thing worth protecting, how could each goal be broken, how bad would that be, and how hard would it be? This lesson builds that analysis once, for one example head unit, and the rest of the course treats it row by row.</p>'''),
motivation=d('''
<p>Without a structured analysis, security work drifts to whatever is fashionable or easy to demonstrate, and the costly controls land in the wrong places. With one, every control can answer "which threat does this reduce, and by how much?", and every remaining risk has a written reason. Regulators now expect exactly that. In the EU, new vehicle types have been refused type approval since 6 July 2022 unless they meet UN Regulation No. 155 on cyber security, and since 7 July 2024 new vehicles that do not meet it cannot be registered. That regulation requires a risk assessment of the vehicle type and a management system behind it.</p>
<p>Our running example is <b>Aurora IVI</b>, a fictional AAOS head unit described at the top of the workbench below. Its threat list is the course's spine.</p>'''),
intuition=d('''
<p><dfn data-term="TARA">Threat analysis and risk assessment (TARA)</dfn> is the method defined in clause 15 of <dfn data-term="ISO/SAE 21434">ISO/SAE 21434</dfn>, the road-vehicle cybersecurity engineering standard. The steps, in our words:</p>
<ol>
<li><b>Assets.</b> An <dfn data-term="asset">asset</dfn> is something with a security property worth protecting: vehicle control messages (integrity), <dfn data-term="personal data">personal data</dfn>, information about an identifiable person such as a driver's trips (confidentiality), update packages (authenticity). For each, write a <dfn data-term="damage scenario">damage scenario</dfn>: the harm to the road user if the property is lost.</li>
<li><b>Threats.</b> A <dfn data-term="threat scenario">threat scenario</dfn> is a way the property could be lost. <dfn data-term="STRIDE">STRIDE</dfn> is a checklist that helps you not miss any: Spoofing, Tampering, Repudiation (denying having done something), Information disclosure, Denial of service, Elevation of privilege.</li>
<li><b>Impact rating</b> of each damage scenario in four categories: safety, financial, operational and privacy, each from negligible to severe.</li>
<li><b>Attack paths and <dfn data-term="attack feasibility">attack feasibility</dfn></b>: how hard each path is, rated from very low to high. One common way is <dfn data-term="attack potential">attack potential</dfn>: points for elapsed time, expertise, knowledge of the item, window of opportunity and equipment. More points means harder, so lower feasibility.</li>
<li><b><dfn data-term="risk value">Risk value</dfn></b> from impact and feasibility, using a matrix your organisation chooses.</li>
<li><b><dfn data-term="risk treatment">Risk treatment</dfn></b>: reduce (add controls), avoid (remove the feature), share (for example by contract or insurance) or retain (accept, with a reason). Reducing a risk produces a <dfn data-term="cybersecurity goal">cybersecurity goal</dfn>, and what is left afterwards is the <dfn data-term="residual risk">residual risk</dfn>.</li>
</ol>
<p>In the workbench, the rows are Aurora's threat scenarios. Change an impact or feasibility and watch the risk and treatment follow. The attack-potential calculator above the table shows how a feasibility rating can be derived. The point values are illustrative: every organisation calibrates its own table.</p>'''),
tour=['Find TS03 (an app reads location and speed). Why is its feasibility High?', 'Use the calculator: a week of work, a proficient attacker, public information, easy window, standard equipment. What feasibility results?', 'Change TS02\'s feasibility from Low to Medium. What happens to its risk value?', 'Find the three threats with risk 2. What does the treatment column ask you to write?', 'Look at the "Treated in" column on the TARA page (top bar). Every later lesson appears there.'],
selfcheck='Pick one threat scenario. Which asset, which security property, which damage, and which lesson will reduce it?',
examples=[
 ('Routine: rating TS09 (a recorded door-unlock command is replayed)', d('''<p><b>Asset</b>: vehicle control messages on CAN (authenticity). <b>Damage</b>: vehicle unlocked; theft (financial impact <b>Major</b>). <b>Attack path</b>: get access to a bus (for example behind a trim panel), record the frame, replay it later. <b>Attack potential</b> (illustrative points): up to a week (1) + proficient (3) + public knowledge (0) + moderate window (4) + specialised equipment (4) = <b>12 points</b>, which our table maps to <b>High</b>. But reaching the bus needs physical work on a parked car, so the team argues the window is <b>difficult</b> (10) instead of moderate, giving 18 points: <b>Medium</b>. That is our rating. Matrix: Major × Medium = <b>3</b> → <b>reduce</b>. Lesson 19 adds freshness to fix it.</p><p>The disagreement is the point: feasibility ratings are arguments, and the TARA records the argument.</p>''')),
 ('Edge case: rating everything High', d('''<p>A team, worried about audits, rates every feasibility High. Every risk becomes 3 to 5, every threat demands reduction, and the control budget is spread so thin that the real top risks (TS03, TS10, TS19 in our table) get no more attention than a nuisance. Over-rating is not "safe": it destroys the ordering that the TARA exists to produce, and it pushes friction into features that did not need it (lesson 26).</p>''')),
],
mistakes=d('''Listing controls before threats. Mixing up impact (how bad) with feasibility (how hard). Copying ratings from another project without re-arguing them. Forgetting the privacy category. Treating a TARA as a one-off document: it must be updated when the design, the threat landscape or field data change.'''),
formal=d('''
<p><b>ISO/SAE 21434:2021</b> is a process standard for cybersecurity risk management over the whole vehicle lifecycle. It does not prescribe specific technologies, it replaced SAE J3061, and it complements ISO 26262. Its clause 15 describes TARA methods: asset identification (15.3), threat scenario identification (15.4), impact rating (15.5), attack path analysis (15.6), attack feasibility rating (15.7), risk value determination (15.8) and risk treatment decision (15.9). Informative annexes give guidance on assurance levels (Annex E), impact and feasibility rating (Annexes F and G) and a worked example (Annex H). The course paraphrases; it does not reproduce the standard's text, which is copyrighted. ISO does not certify anyone; certification is done by independent bodies.</p>
<p><b>Assurance levels.</b> An organisation can assign a <dfn data-term="CAL">cybersecurity assurance level (CAL)</dfn> to a component, which sets how much rigour its development needs. The annex describing CALs is informative (guidance, not a requirement).</p>
<p><b>Regulation, a short preview</b> (lesson 27 covers it fully). <dfn data-term="UN R155">UN Regulation No. 155</dfn> requires the manufacturer to run a <dfn data-term="CSMS">cyber security management system (CSMS)</dfn> covering development, production and post-production, and to assess and treat the risks of each vehicle type, considering the threats listed in its <dfn data-term="Annex 5">Annex 5</dfn> (a list of threats and the measures against them). It applies to vehicles of categories L, M, N and O that are fitted with at least one ECU. A companion regulation, <dfn data-term="UN R156">UN Regulation No. 156</dfn>, covers software updates. <dfn data-term="type approval">Type approval</dfn> is the authority's confirmation that a vehicle type meets the rules before it may be sold. In the EU, R155 became mandatory through Regulation (EU) 2019/2144: refusal of type approval from 6 July 2022 and refusal of registration from 7 July 2024.</p>
<p><b>Our matrix</b> (impact rows, feasibility columns, illustrative): Negligible 1 1 1 1; Moderate 1 2 2 3; Major 1 2 3 4; Severe 2 3 4 5. Treatment rule used in this course: risk ≥ 3 → reduce; risk 2 → reduce, or retain with a written rationale; risk 1 → retain.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> From here on, every control lesson ends with this section, about <dfn data-term="friction">friction</dfn>: any cost a control imposes on the people using the car, such as added boot time, added latency, extra prompts or lost features. A TARA costs engineering time, not driver time, but it decides where every later cost lands. Two ways it goes wrong for the customer:</p>
<ul><li><b>Over-rating</b> pushes controls onto features that did not need them: extra prompts, slower boot, blocked apps. Drivers then switch features off or work around them.</li>
<li><b>Ignoring safety-relevant availability</b>: a control that fails closed can itself become a threat (our TS19: a security failure blanks the rear-view camera). The TARA must rate the controls' failure modes too.</li></ul>
<p>The aim is the smallest set of controls that brings every risk to an acceptable level, which the capstone asks you to find.</p>'''),
cells=[
 demo('The running TARA as data', '''
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
FEAS = ["Very low", "Low", "Medium", "High"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def risk(impact, feas):
    return MATRIX[IMPACT.index(impact)][FEAS.index(feas)]
examples = {"TS03 app reads location and speed": ("Major", "High"),
            "TS09 replayed door unlock": ("Major", "Medium"),
            "TS16 VM breakout": ("Severe", "Very low")}
for name, (i, f) in examples.items():
    print(f"{name:36} impact={i:8} feasibility={f:8} risk={risk(i, f)}")
''', predict='Which of the three has the highest risk value?'),
 ex('tara-ex', 'From attack potential to treatment',
    '<p>Write <code>assess(impact, points)</code>. Convert the attack-potential <code>points</code> to a feasibility with the course\'s table (≤ 13 High, ≤ 19 Medium, ≤ 24 Low, otherwise Very low), look up the risk in <code>MATRIX</code>, and return a tuple <code>(feasibility, risk, treatment)</code> where treatment is <code>"reduce"</code> for risk ≥ 3, <code>"reduce or retain with rationale"</code> for 2, and <code>"retain"</code> for 1.</p>',
    '''
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
FEAS = ["Very low", "Low", "Medium", "High"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def assess(impact, points):
    ...
''',
    '''
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
FEAS = ["Very low", "Low", "Medium", "High"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def assess(impact, points):
    if points <= 13:
        feas = "High"
    elif points <= 19:
        feas = "Medium"
    elif points <= 24:
        feas = "Low"
    else:
        feas = "Very low"
    r = MATRIX[IMPACT.index(impact)][FEAS.index(feas)]
    t = "reduce" if r >= 3 else ("reduce or retain with rationale" if r == 2 else "retain")
    return feas, r, t
''',
    '''
expect('assess' in globals(), "Define assess(impact, points).")
expect(assess("Major", 18) == ("Medium", 3, "reduce"), f"TS09 from the worked example: Major with 18 points should be ('Medium', 3, 'reduce'); got {assess('Major', 18)!r}.")
expect(assess("Major", 13)[0] == "High", "13 points is still High: the boundary is 'at most 13'.")
expect(assess("Major", 14)[0] == "Medium", "14 points is Medium.")
expect(assess("Severe", 25) == ("Very low", 2, "reduce or retain with rationale"), f"Severe with 25 points: Very low feasibility, risk 2; got {assess('Severe', 25)!r}.")
expect(assess("Moderate", 22) == ("Low", 2, "reduce or retain with rationale"), f"Moderate with 22 points: Low, risk 2; got {assess('Moderate', 22)!r}. Rows are impact, columns are feasibility.")
expect(assess("Negligible", 0) == ("High", 1, "retain"), "Negligible impact is risk 1 whatever the feasibility: retain.")
expect(assess("Severe", 5) == ("High", 5, "reduce"), "Severe and High is the worst cell: 5, reduce.")
''',
    ['First map points to feasibility with an if/elif chain; check the boundaries are inclusive (≤).', 'Look up <code>MATRIX[row][col]</code> with row = impact index and column = feasibility index.', 'Then the treatment: ≥ 3 reduce, 2 reduce or retain with rationale, else retain.'],
    ('tara', 'formal', 'Treatment rule used in this course'),
    ['''
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
FEAS = ["Very low", "Low", "Medium", "High"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def assess(impact, points):
    feas = "High" if points < 13 else "Medium" if points < 19 else "Low" if points < 24 else "Very low"
    r = MATRIX[IMPACT.index(impact)][FEAS.index(feas)]
    return feas, r, ("reduce" if r >= 3 else "reduce or retain with rationale" if r == 2 else "retain")
''', '''
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
FEAS = ["Very low", "Low", "Medium", "High"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def assess(impact, points):
    feas = "High" if points <= 13 else "Medium" if points <= 19 else "Low" if points <= 24 else "Very low"
    r = MATRIX[FEAS.index(feas)][IMPACT.index(impact)]
    return feas, r, ("reduce" if r >= 3 else "reduce or retain with rationale" if r == 2 else "retain")
''', '''
IMPACT = ["Negligible", "Moderate", "Major", "Severe"]
FEAS = ["Very low", "Low", "Medium", "High"]
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def assess(impact, points):
    feas = "Very low" if points <= 13 else "Low" if points <= 19 else "Medium" if points <= 24 else "High"
    r = MATRIX[IMPACT.index(impact)][FEAS.index(feas)]
    return feas, r, ("reduce" if r >= 3 else "reduce or retain with rationale" if r == 2 else "retain")
'''], success='You can now re-derive every rating on the TARA page.'),
],
questions=[
 mc('tara-q1', 'conceptual', 'In a TARA, what is the difference between impact and feasibility?',
    ('Impact is how bad the damage is; feasibility how hard the path is', 'They are rated separately and combined in the risk matrix.'),
    [('Impact is the probability of an attack; feasibility is the cost of the fix', 'Neither is about the fix; both describe the threat before treatment.', 'If true, the risk value would depend on the control budget.', ('tara', 'intuition', 'how hard each path is')),
     ('They are two names for the same rating, used by different teams', 'They are separate axes of the matrix.', 'If true, the matrix would need only one axis.', ('tara', 'formal', 'impact rows, feasibility columns')),
     ('Impact applies to safety only; feasibility applies to privacy only', 'Impact has four categories; feasibility applies to every threat.', 'If true, privacy threats could never have an impact rating.', ('tara', 'intuition', 'safety, financial, operational and privacy'))]),
 mc('tara-q2', 'conceptual', 'Which STRIDE category is "a malicious app tricks a trusted built-in app into changing vehicle settings"?',
    ('Elevation of privilege', 'The app gains an ability (changing vehicle settings) it was never granted.'),
    [('Repudiation of actions', 'Repudiation is denying having done something, for example when nothing is logged.', 'If true, missing logs would be what lets the app change the settings.', ('tara', 'intuition', 'Repudiation (denying having done something)')),
     ('Denial of service', 'Nothing is made unavailable; something is done without permission.', 'If true, the damage would be that the settings stop working.', ('tara', 'intuition', 'Denial of service')),
     ('Information disclosure', 'No data is leaked; a privileged action is performed.', 'If true, the damage would be someone learning a secret.', ('tara', 'intuition', 'Information disclosure'))]),
 mc('tara-q3', 'tradeoff', 'To be "safe for the audit", a team rates every threat\'s feasibility High. What is the main problem?',
    ('The ranking is lost, so effort and friction spread everywhere', 'A TARA exists to order risks. Uniform worst-case ratings remove the ordering and push controls into features that do not need them.'),
    [('None: higher ratings always make the design more secure', 'They are not more secure, only less informative, and they cost features.', 'If true, the best TARA would skip analysis and mark everything maximal.', ('tara', 'example', 'Edge case: rating everything High')),
     ('Auditors reject any TARA that contains a High rating', 'High ratings are normal where justified.', 'If true, honest TARAs of exposed interfaces would be rejected.', ('tara', 'example', 'Edge case: rating everything High')),
     ('It lowers the impact ratings automatically to compensate', 'Impact and feasibility are independent.', 'If true, the two axes of the matrix would be linked.', ('tara', 'intuition', 'Impact rating'))]),
 mc('tara-q4', 'applied', 'Which statement about ISO/SAE 21434 is accurate?',
    ('It defines processes, including TARA, not specific technologies', 'It is a process and risk-management standard; it leaves the choice of controls to the organisation\'s analysis.'),
    [('It requires one specific message-authentication protocol on every CAN bus', 'It names no specific technology.', 'If true, cars without a particular protocol could never comply.', ('tara', 'formal', 'does not prescribe specific technologies')),
     ('ISO certifies the vehicles that follow it, which replaces type approval', 'ISO does not perform certification.', 'If true, ISO itself would issue certificates.', ('tara', 'formal', 'ISO does not certify anyone')),
     ('Its Annex E makes CAL assignment mandatory for every component', 'The annex on assurance levels is informative.', 'If true, the annex would be normative.', ('tara', 'formal', 'is informative'))]),
 mc('tara-q5', 'tradeoff', 'TS16 (a breakout from the Android VM into the cluster VM) has Severe impact and Very low feasibility: risk 2. What does the course\'s treatment rule require?',
    ('Reduce it, or retain it with a written rationale', 'Risk 2 allows retention, but only with a recorded argument that the residual risk is acceptable.'),
    [('Nothing; a risk of 2 is accepted automatically by the method', 'Only risk 1 is retained without a rationale in this course\'s rule.', 'If true, severe safety threats could be ignored silently.', ('tara', 'formal', 'Treatment rule used in this course')),
     ('Remove the hypervisor and use two separate chips instead', 'That is "avoid", one option, but not required by the rule.', 'If true, every risk 2 would force a hardware redesign.', ('tara', 'intuition', 'avoid (remove the feature)')),
     ('Raise its feasibility rating', 'Ratings follow evidence, not the desired outcome.', 'If true, ratings would be chosen to produce a treatment.', ('tara', 'example', 'feasibility ratings are arguments'))]),
 num('tara-n1', 'computational', 'Using the illustrative attack-potential table: up to a month (4), expert (6), restricted knowledge (3), easy window (1), specialised equipment (4). What is the total?',
     18, 0, '4 + 6 + 3 + 1 + 4 = 18 points, which maps to Medium feasibility (14 to 19).',
     [(17, 'Recheck the sum: 4 + 6 + 3 + 1 + 4.', ('tara', 'example', 'Attack potential')),
      (14, 'You may have left out one of the five factors.', ('tara', 'intuition', 'elapsed time, expertise, knowledge of the item, window of opportunity and equipment'))],
     ('Add the five factor points.', ('tara', 'intuition', 'elapsed time, expertise, knowledge of the item, window of opportunity and equipment')), unit='points'),
 num('tara-n2', 'computational', 'In the Aurora TARA (19 threat scenarios), three have risk 2 and none has risk 1. How many require "reduce" under the course\'s rule?',
     16, 0, 'Risk ≥ 3 means reduce: 19 − 3 = 16.',
     [(19, 'The three risk-2 threats may be retained with a rationale.', ('tara', 'formal', 'risk 2 → reduce, or retain with a written rationale')),
      (3, 'That is the number with risk 2, the ones that may be retained.', ('tara', 'formal', 'risk ≥ 3 → reduce'))],
     ('Subtract the threats that may be retained.', ('tara', 'formal', 'Treatment rule used in this course')), unit='threats'),
],
unlocksText=d('''<p>Part 2 treats the first threats on the platform itself. TS03 and TS04 (apps reading data or abusing a trusted app) start in lesson 7 with the application sandbox and permissions.</p>'''),
ahead=None,
))
