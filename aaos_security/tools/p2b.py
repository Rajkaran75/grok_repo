from dsl import *
L = []
# ---------------------------------------------------------------- L9
L.append(lesson(
id='vhal', part='p2', title='Vehicle properties: VHAL access control',
summary='Each vehicle property has an access mode and a required permission. Decide who may read or write what, and why control of the car is never a user prompt.',
prereqs=['binder'], tara=['TS03', 'TS04'], sources=['aosp-vhal', 'aosp-vhal-native', 'aosp-vhal-config', 'aosp-vhal-access-aidl', 'android-vpids', 'android-car-api', 'aosp-dd'],
widgets=['vhalExplorer'],
bridge=d('''<p>Lesson 5 showed the path app → Car Service → VHAL; lesson 7 the permission levels; lesson 8 why the callee must decide. Here the callee is Car Service and the resource is the car. TS03 (an app reads location and speed) and TS04 (a trusted app is tricked into changing settings) both end at a vehicle property.</p>'''),
motivation=d('''
<p>To an app, a car is a set of named values: speed, gear, battery level, door locks, fan speed. Some are harmless, some are personal, some move physical parts of the car. If the platform made all of them readable and writable through one generic permission, a single over-broad grant would turn a weather app into a door controller. Android's answer is per-property access modes and permissions, enforced by Car Service, the only component that talks to VHAL on behalf of apps. Knowing the table lets a reviewer tell at a glance whether an app's request is plausible.</p>'''),
intuition=d('''
<p>A <dfn data-term="vehicle property">vehicle property</dfn> is one named value the VHAL exposes, such as <code>PERF_VEHICLE_SPEED</code>. Each has an <dfn data-term="access mode">access mode</dfn>: READ, WRITE or READ_WRITE. Some properties exist once per <i>area</i> (for example each seat or each door), and access can differ per area. Each property also names the car permission required to read it and, if writable, to write it.</p>
<p>Car Service applies two checks in order: is the operation allowed by the access mode at all (you cannot write a read-only property, whatever you hold), and does the caller hold the required permission? The second depends on the permission level from lesson 7: a store app gets normal permissions automatically, dangerous ones only if the user approved, and signature or privileged ones never. Explore the combinations below.</p>
<p>Two practical consequences. First, controls (doors, climate) are reserved for platform-signed or privileged apps, so third-party apps cannot drive the car's actuators at all. Second, the privacy-relevant reads (speed, energy) are dangerous permissions, so the user decides, and the question whether each app really needs them, collecting only what a feature requires, is the core of a privacy review (lesson 23 develops it).</p>'''),
tour=['Store app, property <b>INFO_MAKE</b>, read. Why is no user approval needed?', 'Store app, <b>PERF_VEHICLE_SPEED</b>, read, without and then with the speed permission granted.', 'Store app, <b>DOOR_LOCK</b>, write. Can any user choice make it work?', 'Switch to <b>OEM app signed with the platform key</b> and try DOOR_LOCK again.', 'Try writing <b>PERF_VEHICLE_SPEED</b> with any app type. What stops it first?'],
selfcheck='An app asks to write HVAC_FAN_SPEED. What two facts must be true for Car Service to forward the write?',
examples=[
 ('Routine: a climate widget from the car maker', d('''<p>The car maker's climate widget reads and writes <code>HVAC_FAN_SPEED</code>. Access mode READ_WRITE, so writes are possible. Permission <code>PERMISSION_CONTROL_CAR_CLIMATE</code>, signature or privileged: the widget is signed with the platform key, so it holds the permission. Car Service forwards the write to VHAL, which turns it into a request on the comfort bus, which the gateway allows (lesson 18).</p>''')),
 ('Edge case: writing a read-only value', d('''<p>A privileged diagnostic app tries to write <code>PERF_VEHICLE_SPEED</code>, perhaps to "calibrate" it. The property is READ only, so Car Service rejects the write before even looking at permissions. Speed is measured by other ECUs and the head unit only displays it. A head unit that could set it would be a safety problem, which is why the access mode, not just the permission, is part of the defence.</p>''')),
],
mistakes=d('''Assuming a privileged app can do anything: the access mode still applies. Adding vendor-specific properties with a weak permission "to unblock a feature". Using a dangerous permission for an actuator so that a user tap could enable it. Forgetting per-area rules (a rear-seat passenger app controlling the driver's seat).'''),
formal=d('''
<p><b>AOSP.</b> VHAL properties are configured with an access mode (READ, WRITE, READ_WRITE); per-area access is possible. Car Service is the only Java client of VHAL. The <code>VehiclePropertyIds</code> reference lists, for each property, the permission and its level; for example <code>PERF_VEHICLE_SPEED</code> needs <code>PERMISSION_SPEED</code> (dangerous), <code>INFO_VIN</code> needs <code>PERMISSION_IDENTIFICATION</code> (signature or privileged), <code>PERF_ODOMETER</code> can be read with <code>PERMISSION_MILEAGE_3P</code> (dangerous) or <code>PERMISSION_MILEAGE</code> (signature or privileged), and <code>DOOR_LOCK</code> needs <code>PERMISSION_CONTROL_CAR_DOORS</code> (signature or privileged).</p>
<p><b>Decision rule.</b> allow(app, prop, op) ⇔ op ∈ accessMode(prop) ∧ holds(app, perm(prop, op)), where holds depends on the permission level: normal → granted at install; dangerous → granted only with user approval; signature or privileged → only for platform-signed or allowlisted privileged apps.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Strict property permissions cost nothing at run time. Their cost falls on product plans: a third-party app cannot offer "unlock the car when I arrive". That is a deliberate trade. The way to offer such features is through the car maker's own signed app or a narrowly scoped service (lesson 8), not by relaxing the property. User prompts for speed or energy should appear while parked, and apps used while driving must follow the driver-distraction guidelines.</p>'''),
cells=[
 ex('vhal-ex', 'Write Car Service\'s decision',
    '<p>Write <code>decide(app_kind, user_granted, prop, op)</code>. <code>app_kind</code> is <code>"store"</code>, <code>"oem-signed"</code> or <code>"privileged"</code>; <code>user_granted</code> is a set of dangerous permissions the user approved; <code>op</code> is <code>"read"</code> or <code>"write"</code>. Use the table <code>P</code>. Return <code>True</code> or <code>False</code>. Check the access mode first.</p>',
    '''
P = {"PERF_VEHICLE_SPEED": ("READ", "PERMISSION_SPEED", "dangerous"),
     "INFO_MAKE": ("READ", "PERMISSION_CAR_INFO", "normal"),
     "DOOR_LOCK": ("READ_WRITE", "PERMISSION_CONTROL_CAR_DOORS", "signature"),
     "HVAC_FAN_SPEED": ("READ_WRITE", "PERMISSION_CONTROL_CAR_CLIMATE", "signature")}
def decide(app_kind, user_granted, prop, op):
    ...
''',
    '''
P = {"PERF_VEHICLE_SPEED": ("READ", "PERMISSION_SPEED", "dangerous"),
     "INFO_MAKE": ("READ", "PERMISSION_CAR_INFO", "normal"),
     "DOOR_LOCK": ("READ_WRITE", "PERMISSION_CONTROL_CAR_DOORS", "signature"),
     "HVAC_FAN_SPEED": ("READ_WRITE", "PERMISSION_CONTROL_CAR_CLIMATE", "signature")}
def decide(app_kind, user_granted, prop, op):
    if prop not in P:
        return False
    mode, perm, level = P[prop]
    if op == "write" and mode == "READ":
        return False
    if level == "normal":
        return True
    if level == "dangerous":
        return perm in user_granted
    return app_kind in ("oem-signed", "privileged")
''',
    '''
expect('decide' in globals(), "Define decide(app_kind, user_granted, prop, op).")
expect(decide("store", set(), "INFO_MAKE", "read") is True, "Normal permissions are granted at install: a store app may read INFO_MAKE.")
expect(decide("store", set(), "PERF_VEHICLE_SPEED", "read") is False, "Speed is a dangerous permission: without user approval a store app may not read it.")
expect(decide("store", {"PERMISSION_SPEED"}, "PERF_VEHICLE_SPEED", "read") is True, "With the user's approval the store app may read speed.")
expect(decide("store", {"PERMISSION_CONTROL_CAR_DOORS"}, "DOOR_LOCK", "write") is False, "Signature permissions cannot be granted by the user: a store app may never write DOOR_LOCK.")
expect(decide("oem-signed", set(), "DOOR_LOCK", "write") is True, "A platform-signed app holds signature permissions: allow.")
expect(decide("privileged", {"PERMISSION_SPEED"}, "PERF_VEHICLE_SPEED", "write") is False, "PERF_VEHICLE_SPEED is read-only: reject writes from anyone.")
expect(decide("oem-signed", set(), "NOT_A_PROPERTY", "read") is False, "Unknown properties: deny by default.")
''',
    ['Unpack <code>mode, perm, level = P[prop]</code> after checking the property exists.', 'Reject writes to READ properties before looking at permissions.', 'normal → True; dangerous → only if in <code>user_granted</code>; signature → only for oem-signed or privileged apps.'],
    ('vhal', 'formal', 'Decision rule'),
    ['''
P = {"PERF_VEHICLE_SPEED": ("READ", "PERMISSION_SPEED", "dangerous"), "INFO_MAKE": ("READ", "PERMISSION_CAR_INFO", "normal"), "DOOR_LOCK": ("READ_WRITE", "PERMISSION_CONTROL_CAR_DOORS", "signature")}
def decide(app_kind, user_granted, prop, op):
    mode, perm, level = P.get(prop, ("READ", "", "signature"))
    if level == "normal":
        return True
    if level == "dangerous":
        return perm in user_granted
    return app_kind in ("oem-signed", "privileged")
''', '''
P = {"PERF_VEHICLE_SPEED": ("READ", "PERMISSION_SPEED", "dangerous"), "INFO_MAKE": ("READ", "PERMISSION_CAR_INFO", "normal"), "DOOR_LOCK": ("READ_WRITE", "PERMISSION_CONTROL_CAR_DOORS", "signature")}
def decide(app_kind, user_granted, prop, op):
    if prop not in P:
        return False
    mode, perm, level = P[prop]
    if op == "write" and mode == "READ":
        return False
    return level == "normal" or perm in user_granted or app_kind != "store"
''', '''
P = {"PERF_VEHICLE_SPEED": ("READ", "PERMISSION_SPEED", "dangerous"), "INFO_MAKE": ("READ", "PERMISSION_CAR_INFO", "normal"), "DOOR_LOCK": ("READ_WRITE", "PERMISSION_CONTROL_CAR_DOORS", "signature")}
def decide(app_kind, user_granted, prop, op):
    if prop not in P:
        return False
    mode, perm, level = P[prop]
    if op == "write" and mode == "READ":
        return False
    return level != "signature" or app_kind != "store"
'''], success='Access mode first, then permission level: the same order Car Service uses.'),
],
questions=[
 mc('vhal-q1', 'conceptual', 'A privileged app holds every car permission and tries to write PERF_VEHICLE_SPEED. What happens?',
    ('Rejected: the property is read-only', 'The access mode is checked independently of permissions.'),
    [('Allowed, because privileged apps bypass all property checks', 'Privileged apps get allowlisted permissions, not an exemption from access modes.', 'If true, any privileged app could fake the car\'s speed.', ('vhal', 'example', 'Edge case: writing a read-only value')),
     ('Allowed after a user prompt', 'No prompt can make a read-only property writable.', 'If true, a tap could change measured speed.', ('vhal', 'intuition', 'you cannot write a read-only property')),
     ('Allowed only while the car is parked with the brake on', 'Parking state does not change the access mode.', 'If true, speed would be writable at standstill.', ('vhal', 'intuition', 'access mode'))]),
 mc('vhal-q2', 'conceptual', 'Why are door and climate controls protected by signature or privileged permissions rather than dangerous ones?',
    ('So no user tap can give an app control of actuators', 'Dangerous permissions are user-grantable; actuators must stay with platform-vouched apps.'),
    [('Because dangerous permissions are slower for the system to check', 'All levels are a lookup; speed is not the reason.', 'If true, performance would decide security levels.', ('vhal', 'cost', 'cost nothing at run time')),
     ('Because users never want to control their doors from any app', 'Users may want it; the question is which apps may do it.', 'If true, the car maker\'s own app would not offer door control either.', ('vhal', 'cost', 'through the car maker\'s own signed app')),
     ('Because signature permissions are granted at install to every app', 'Signature permissions go only to apps with the matching certificate.', 'If true, they would be weaker than dangerous permissions.', ('sandbox', 'intuition', 'signature permission'))]),
 mc('vhal-q3', 'tradeoff', 'Product wants a third-party parking app to unlock the car when a session ends. What is the best response?',
    ("Use the car maker's own signed service with a narrow capability", 'The feature is possible without giving a store app the doors permission.'),
    [('Change DOOR_LOCK to a dangerous permission so that users can opt in', 'That lets any app ask for the doors with one prompt.', 'If true, a convincing prompt would be enough protection for door control.', ('vhal', 'example', 'Using a dangerous permission for an actuator')),
     ('Refuse the feature: unlocking from software is never acceptable', 'The car maker\'s own app already unlocks doors; the question is who can trigger it.', 'If true, remote unlock from the car maker\'s app would also be unacceptable.', ('vhal', 'cost', 'That is a deliberate trade')),
     ('Let the parking app talk to the VHAL directly through a HAL client', 'Apps have no handle to VHAL; Car Service is its only Java client.', 'If true, the permission check could be skipped.', ('aaos-arch', 'intuition', 'only Java client of VHAL'))]),
 mc('vhal-q4', 'applied', 'Which permission lets a third-party app read the odometer with the user\'s approval?',
    ('PERMISSION_MILEAGE_3P (dangerous)', 'The odometer has a dangerous third-party permission; the signature-level PERMISSION_MILEAGE is for platform apps.'),
    [('PERMISSION_MILEAGE (signature or privileged)', 'That one is not available to store apps.', 'If true, store apps could never read mileage.', ('vhal', 'formal', 'PERMISSION_MILEAGE_3P')),
     ('PERMISSION_CAR_INFO (normal)', 'Car info covers values like the make, not mileage.', 'If true, mileage would be readable without approval.', ('aaos-arch', 'example', 'INFO_MAKE')),
     ('PERMISSION_IDENTIFICATION (signature or privileged)', 'That protects the VIN.', 'If true, the VIN and mileage would share a permission.', ('aaos-arch', 'example', 'INFO_VIN'))]),
 num('vhal-n1', 'computational', 'A store app has user approval for PERMISSION_SPEED only. Of PERF_VEHICLE_SPEED (read), INFO_MAKE (read), EV_BATTERY_LEVEL (read), DOOR_LOCK (write) and HVAC_FAN_SPEED (write), how many operations succeed?',
     2, 0, 'Speed (approved dangerous) and make (normal). Battery needs PERMISSION_ENERGY, not approved; doors and fan are signature or privileged.',
     [(3, 'EV_BATTERY_LEVEL needs PERMISSION_ENERGY, which the user did not approve.', ('aaos-arch', 'example', 'EV_BATTERY_LEVEL')),
      (1, 'INFO_MAKE uses a normal permission, granted at install.', ('aaos-arch', 'example', 'INFO_MAKE'))],
     ('Apply the decision rule to each operation.', ('vhal', 'formal', 'Decision rule')), unit='operations'),
 num('vhal-n2', 'recall', 'How many access modes can a VHAL property have?',
     3, 0, 'READ, WRITE and READ_WRITE.',
     [(2, 'Besides READ and WRITE there is READ_WRITE.', ('vhal', 'intuition', 'READ, WRITE or READ_WRITE'))],
     ('See the intuition section.', ('vhal', 'intuition', 'READ, WRITE or READ_WRITE')), unit='modes'),
],
unlocksText=d('''<p>Permissions decide what an app may <i>ask</i>. But what if the media service or Car Service itself is compromised? Lesson 10 adds a second, mandatory layer that limits even system processes.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L10
L.append(lesson(
id='selinux', part='p2', title='SELinux: mandatory access control',
summary='A policy, written by the platform and enforced by the kernel, limits what every process may touch, even system services. Read and write simple rules and see why enforcing mode is not optional.',
prereqs=['sandbox', 'binder'], tara=['TS04', 'TS05'], sources=['aosp-selinux', 'aosp-selinux-concepts', 'aosp-cdd16', 'aosp-treble'],
widgets=['selinuxPlayground'],
bridge=d('''<p>Lessons 7 to 9 limited apps. But TS05 (risk 3) starts with a booby-trapped media file that hits a bug in the code that reads media files, so the attacker ends up running code inside a <i>system</i> service with its own powers. This lesson adds the layer that limits what that service can do even then.</p>'''),
motivation=d('''
<p>Ordinary Linux permissions let a process decide who may access its files, and a process running as the all-powerful root user can override them. If an attacker takes over such a process, the sandbox from lesson 7 no longer constrains them. Android therefore runs a second, independent check on every access: a central policy that no process can change, not even root. When a bug in a media-reading component is exploited, the question becomes "what does the policy allow the media service to do?" If the answer is "read media files and write its own cache", the attack is contained.</p>'''),
intuition=d('''
<p><dfn data-term="SELinux">SELinux</dfn> (Security-Enhanced Linux) implements <dfn data-term="mandatory access control">mandatory access control</dfn>: access rules are set by the system's policy, and owners of files cannot relax them. The everyday Linux model, where owners decide, is <dfn data-term="discretionary access control">discretionary access control</dfn>.</p>
<p>Every process runs in an <dfn data-term="SELinux domain">SELinux domain</dfn> (for example <code>media_svc</code>), and every file or object has a type (for example <code>usb_media_file</code>). The pair forms its <dfn data-term="security context">security context</dfn>. The policy is a list of <dfn data-term="allow rule">allow rules</dfn>: <code>allow media_svc usb_media_file:file { open read };</code>. Anything not allowed is denied: <dfn data-term="deny by default">deny by default</dfn>.</p>
<p>A <dfn data-term="neverallow rule">neverallow rule</dfn> states something that must never be allowed, for example that the media-reading service never writes vehicle settings. It is checked when the policy is built, so a bad allow rule fails the build instead of reaching a car.</p>
<p>In <dfn data-term="enforcing mode">enforcing mode</dfn> a denial blocks the access and is logged. In <dfn data-term="permissive mode">permissive mode</dfn> the access is allowed and only logged, which is useful while writing policy and dangerous anywhere else. Each logged denial is an <dfn data-term="AVC denial">AVC denial</dfn> line in the kernel log. Edit the policy below and try each access.</p>'''),
tour=['Try <b>media_svc reads a song from USB</b>. Which rule grants it?', 'Try <b>compromised media_svc writes vehicle settings</b>. What is logged?', 'Switch to <b>permissive</b> and try again. What changed, and what did not?', 'Click <b>Add a too-broad rule</b>. Why does the build fail?', 'Delete the neverallow line and add the broad rule again. What protects the car now?'],
selfcheck='A developer says "the media service needs to write that file, I will set the domain to permissive for now". What do you reply?',
examples=[
 ('Routine: reading a denial and writing the narrow rule', d('''<p>Log: <code>avc: denied { write } scontext=u:r:media_svc:s0 tcontext=u:object_r:media_svc_data_file:s0 tclass=file permissive=0</code>. Read it as: the domain <code>media_svc</code> tried to <b>write</b> a <b>file</b> of type <code>media_svc_data_file</code>, and enforcing mode refused. If the media service legitimately needs to write its own cache, the narrow fix is <code>allow media_svc media_svc_data_file:file { write };</code>: one domain, one type, one class, one permission. Not "allow media_svc everything".</p>''')),
 ('Edge case: permissive in production', d('''<p>A vendor ships a head unit with one vendor domain in permissive mode "to avoid crashes". Every access by that domain succeeds; the policy only writes logs. An attacker who reaches that process faces no mandatory layer at all. The Android 16 compatibility definition forbids exactly this: SELinux must be globally enforcing, with no permissive domains, including vendor domains.</p>''')),
],
mistakes=d('''Fixing denials with broad rules (<code>allow x y:file *</code>) instead of narrow ones. Leaving domains permissive. Weakening or editing neverallow rules to make a build pass. Labelling many files with one generic type, so a rule for one file allows all of them.'''),
formal=d('''
<p><b>AOSP.</b> SELinux in Android enforces mandatory access control over all processes, including those running as root, and anything not explicitly allowed is denied. Permissive mode logs but does not enforce; enforcing mode logs and enforces; per-domain permissive exists for development. Android 5.0 made SELinux fully enforcing; Android 7.0 split the monolithic media server into smaller processes; Android 8.0 (Treble) split policy between platform and vendor.</p>
<p><b>Android 16 Compatibility Definition Document (CDD), section 9.7.</b> Devices must set SELinux to global enforcing mode, must not have permissive domains (vendor domains included), and must not modify, omit or replace the neverallow rules in the AOSP policy. A device that breaks these rules is not a compatible Android device. The <dfn data-term="CDD">CDD</dfn> states the requirements; the <dfn data-term="CTS">Compatibility Test Suite (CTS)</dfn> tests many of them automatically.</p>
<p><b>Decision rule</b> (simplified): access(d, t, c, p) is granted ⇔ some rule <code>allow d t:c { … p … }</code> exists; in enforcing mode, otherwise denied and logged. The build fails if any allow rule overlaps a neverallow rule.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> At run time the check is fast and invisible to the driver. The real cost is engineering: every new feature needs policy, and a missing rule shows up as a feature that silently fails. Teams that are surprised by denials late reach for permissive mode, which is the expensive outcome. The cheap path is to write policy with the feature, run it enforcing in development builds from the start, and treat each denial as a design question: does this domain really need this access? A denial on a safety-relevant path (camera, chimes) must be found in testing, not in the field.</p>'''),
cells=[
 ex('selinux-ex', 'Write the decision and the neverallow check',
    '<p>Rules are tuples <code>(kind, domain, type, cls, perms)</code> with <code>kind</code> either <code>"allow"</code> or <code>"neverallow"</code> and <code>perms</code> a set. Write <code>decide(rules, req, mode)</code> returning <code>(result, logged)</code>: <code>result</code> is <code>"granted"</code> or <code>"denied"</code>, <code>logged</code> is <code>True</code> if an AVC denial is written. Permissive mode grants unmatched requests but still logs them. Also write <code>violations(rules)</code> returning how many allow rules overlap a neverallow rule.</p>',
    '''
def decide(rules, req, mode):
    d, t, c, p = req
    ...
def violations(rules):
    ...
''',
    '''
def decide(rules, req, mode):
    d, t, c, p = req
    for kind, rd, rt, rc, perms in rules:
        if kind == "allow" and (rd, rt, rc) == (d, t, c) and p in perms:
            return ("granted", False)
    return ("granted" if mode == "permissive" else "denied", True)
def violations(rules):
    n = 0
    for k1, d1, t1, c1, p1 in rules:
        if k1 != "allow":
            continue
        for k2, d2, t2, c2, p2 in rules:
            if k2 == "neverallow" and (d1, t1, c1) == (d2, t2, c2) and p1 & p2:
                n += 1
                break
    return n
''',
    '''
R = [("allow", "media_svc", "usb_media_file", "file", {"open", "read"}),
     ("neverallow", "media_svc", "vehicle_settings_file", "file", {"write"})]
expect('decide' in globals() and 'violations' in globals(), "Define both decide(rules, req, mode) and violations(rules).")
expect(decide(R, ("media_svc", "usb_media_file", "file", "read"), "enforcing") == ("granted", False), "A request matching an allow rule is granted and not logged.")
expect(decide(R, ("media_svc", "vehicle_settings_file", "file", "write"), "enforcing") == ("denied", True), "No allow rule matches: enforcing mode denies and logs (anything not allowed is denied).")
expect(decide(R, ("media_svc", "usb_media_file", "file", "write"), "enforcing")[0] == "denied", "The allow rule grants open and read, not write. Match the permission too.")
expect(decide(R, ("media_svc", "vehicle_settings_file", "file", "write"), "permissive") == ("granted", True), "Permissive mode lets the access through but still logs it.")
expect(violations(R) == 0, "The sample policy has no conflict.")
bad = R + [("allow", "media_svc", "vehicle_settings_file", "file", {"write", "read"})]
expect(violations(bad) == 1, f"An allow rule that grants a neverallowed permission is one violation; got {violations(bad)}.")
ok2 = R + [("allow", "media_svc", "vehicle_settings_file", "file", {"read"})]
expect(violations(ok2) == 0, "Allowing read does not overlap a neverallow on write.")
''',
    ['In <code>decide</code>, loop over allow rules and match domain, type, class and permission.', 'If nothing matched, the result depends on the mode but a denial is always logged.', 'In <code>violations</code>, compare each allow rule with each neverallow rule; overlap means same domain, type and class and a shared permission (<code>p1 &amp; p2</code>).'],
    ('selinux', 'formal', 'Decision rule'),
    ['''
def decide(rules, req, mode):
    d, t, c, p = req
    for kind, rd, rt, rc, perms in rules:
        if kind == "allow" and (rd, rt, rc) == (d, t, c):
            return ("granted", False)
    return ("granted" if mode == "permissive" else "denied", True)
def violations(rules):
    return sum(1 for a in rules if a[0] == "allow" for n in rules if n[0] == "neverallow" and a[1:4] == n[1:4] and a[4] & n[4])
''', '''
def decide(rules, req, mode):
    d, t, c, p = req
    for kind, rd, rt, rc, perms in rules:
        if kind == "allow" and (rd, rt, rc) == (d, t, c) and p in perms:
            return ("granted", False)
    return ("denied", mode == "enforcing")
def violations(rules):
    return sum(1 for a in rules if a[0] == "allow" for n in rules if n[0] == "neverallow" and a[1:4] == n[1:4] and a[4] & n[4])
''', '''
def decide(rules, req, mode):
    d, t, c, p = req
    for kind, rd, rt, rc, perms in rules:
        if (rd, rt, rc) == (d, t, c) and p in perms:
            return ("granted", False)
    return ("granted" if mode == "permissive" else "denied", True)
def violations(rules):
    return 0
'''], success='Default deny, mode-aware logging, and a build-time neverallow check.'),
],
questions=[
 mc('selinux-q1', 'conceptual', 'A process running as root tries to write a file its SELinux domain has no allow rule for. In enforcing mode, what happens?',
    ('Denied and logged: SELinux applies to root too', 'Mandatory access control constrains every process, including root.'),
    [('Allowed, because root overrides every permission', 'Root overrides discretionary permissions, not the SELinux policy.', 'If true, any root exploit would escape SELinux at once.', ('selinux', 'motivation', 'not even root')),
     ('Allowed and logged, like permissive mode', 'That describes permissive mode, not enforcing.', 'If true, enforcing and permissive would be the same.', ('selinux', 'intuition', 'enforcing mode')),
     ('The file\'s owner is asked to approve', 'In mandatory access control, owners cannot relax the policy.', 'If true, it would be discretionary access control.', ('selinux', 'intuition', 'discretionary access control'))]),
 mc('selinux-q2', 'conceptual', 'When is a neverallow rule checked?',
    ('When the policy is built', 'Neverallows are build-time assertions over the policy.'),
    [('Every time a process asks the kernel for an access', 'Run-time decisions use allow rules; neverallows constrain which allow rules may exist.', 'If true, a neverallow would be just another deny rule.', ('selinux', 'intuition', 'checked when the policy is built')),
     ('Only in permissive mode', 'They have nothing to do with the mode.', 'If true, production devices would ignore them.', ('selinux', 'intuition', 'permissive mode')),
     ('Only when the user enables developer options', 'User settings do not affect policy builds.', 'If true, users could turn off a platform guarantee.', ('selinux', 'formal', 'must not modify'))]),
 mc('selinux-q3', 'tradeoff', 'A vendor feature keeps failing with AVC denials two weeks before launch. What is the right fix?',
    ('Add narrow allow rules and keep the domain enforcing', 'Narrow rules fix the feature and keep containment; permissive would remove the layer entirely.'),
    [('Set the vendor domain to permissive until after the launch date', 'The CDD forbids permissive domains, and "after launch" rarely comes.', 'If true, shipping without the mandatory layer would be compliant.', ('selinux', 'example', 'Edge case: permissive in production')),
     ('Add <code>allow vendor_x * : file *</code> to be safe for now', 'That allows everything for files, defeating the policy.', 'If true, broad rules would be as safe as narrow ones.', ('selinux', 'example', 'Fixing denials with broad rules')),
     ("Edit the AOSP neverallow rule that blocks the feature's access", 'Modifying neverallow rules breaks compatibility requirements.', 'If true, any guarantee could be removed when inconvenient.', ('selinux', 'formal', 'must not modify, omit or replace the neverallow rules'))]),
 mc('selinux-q4', 'applied', 'In <code>avc: denied { write } scontext=u:r:media_svc:s0 tcontext=u:object_r:vehicle_settings_file:s0 tclass=file permissive=0</code>, which statement is right?',
    ('media_svc tried to write vehicle_settings_file; it was blocked', 'scontext is the subject domain, tcontext the target type, permissive=0 means enforcing.'),
    [('The vehicle settings file tried to write into the media service', 'scontext is the subject doing the access: media_svc.', 'If true, files would act on processes.', ('selinux', 'example', 'Read it as')),
     ('The write succeeded, because a denial line was logged for it', 'permissive=0 means the denial was enforced.', 'If true, every log line would mean success.', ('selinux', 'intuition', 'a denial blocks the access and is logged')),
     ('The policy contains a neverallow violation that must be fixed', 'Neverallow violations stop the build; this is a run-time denial.', 'If true, the device could not have been built.', ('selinux', 'intuition', 'checked when the policy is built'))]),
 num('selinux-n1', 'computational', 'The sample policy allows media_svc to open and read usb_media_file and to open, read and write its own data. Of the four access attempts in the simulator, how many are granted in enforcing mode?',
     2, 0, 'Reading a song from USB and writing its own cache. Writing vehicle settings and writing a system file have no allow rule.',
     [(1, 'media_svc writing its own cache is allowed by the second rule.', ('selinux', 'example', 'its own cache')),
      (4, 'Enforcing mode denies anything not allowed.', ('selinux', 'intuition', 'deny by default'))],
     ('Match each attempt to an allow rule.', ('selinux', 'intuition', 'deny by default')), unit='attempts'),
 num('selinux-n2', 'computational', 'Under the Android 16 CDD, how many permissive domains may a production device have?',
     0, 0, 'None: SELinux must be globally enforcing with no permissive domains, vendor domains included.',
     [(1, 'Not even one vendor domain.', ('selinux', 'formal', 'must not have permissive domains'))],
     ('See the CDD paragraph.', ('selinux', 'formal', 'must not have permissive domains')), unit='domains'),
],
unlocksText=d('''<p>SELinux limits what a compromised process can touch. Lesson 11 asks how to make the compromise itself less likely and smaller: memory-safe code, fewer system calls, and splitting risky parsers into their own processes.</p>'''),
ahead=None,
))
