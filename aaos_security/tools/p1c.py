from dsl import *
L = []
# ---------------------------------------------------------------- L4
L.append(lesson(
id='ee-arch', part='p1', title='The car as a network: E/E architecture',
summary='Where the head unit sits among the car\'s computers and buses, what a gateway separates, and why the drawing of the network decides what an attacker can reach.',
prereqs=['why'], tara=['TS01', 'TS02'], sources=['iso11898', 'cia-glossary', 'nhtsa-bp', 'iso21434', 'aosp-auto-virt', 'checkoway2011'],
widgets=['eeExplorer'],
bridge=d('''<p>Lesson 1 introduced ECUs, the CAN bus and the gateway as words. Before we can model threats (lesson 6) we need the actual map: which computers exist, how they are wired, and which paths lead from the outside world to the functions that move the car.</p>'''),
motivation=d('''
<p>In the cars studied in 2010 and 2011, many ECUs shared buses with few barriers between them, so an attacker who controlled one ECU could talk to the others. The Jeep chain needed only one extra step, the bridge chip, to go from entertainment to steering. Whether a head unit compromise is an annoyance or a safety event depends far more on the network drawing than on any single line of code. The US regulator's guidance says the same thing in two lines: treat outside networks as untrusted, and segment wireless-connected ECUs from steering, braking and acceleration.</p>'''),
intuition=d('''
<p>The <dfn data-term="E/E architecture">electrical/electronic (E/E) architecture</dfn> is the layout of a vehicle's ECUs, sensors, buses and power. Older designs group ECUs into functional <i>domains</i> (powertrain, chassis, body, infotainment), each with its own bus segment. Newer zonal designs group ECUs by location and connect zones to a few powerful central computers over <dfn data-term="Automotive Ethernet">Automotive Ethernet</dfn>.</p>
<p>A CAN message is called a <dfn data-term="frame">frame</dfn>. A classic CAN frame carries at most 8 data bytes; CAN FD up to 64; CAN XL up to 2048. Short frames matter later, when we try to fit security data into them.</p>
<p>The <dfn data-term="central gateway">central gateway</dfn> connects the segments and decides what may cross between them. Next to the head unit usually sits a <dfn data-term="telematics unit">telematics unit (TCU)</dfn> holding the cellular modem; it is how the car reaches the manufacturer's servers and how <dfn data-term="OTA update">over-the-air (OTA) updates</dfn> arrive. The <dfn data-term="OBD-II port">OBD-II port</dfn> is the standard diagnostic connector under the dashboard; workshops plug tools in there.</p>
<p>Many new cars run the head unit and the instrument cluster on one powerful chip, separated by a <dfn data-term="hypervisor">hypervisor</dfn>: a thin layer of software that runs several operating systems side by side, each inside its own <dfn data-term="virtual machine">virtual machine (VM)</dfn>. Lesson 20 looks at that boundary closely.</p>
<p>Functions such as braking are <dfn data-term="safety-critical">safety-critical</dfn>: their failure can hurt people. The goal of the architecture is simple to state: <b>no path from an outside interface to a safety-critical function without passing a control that only allows what that function needs</b>. Try the three architectures below from each starting point.</p>'''),
tour=['Start from the <b>cellular network</b> with the <b>flat</b> architecture. Which safety-relevant ECUs are reachable?', 'Switch to a <b>gateway that forwards every message</b>. Did anything change? Why is a gateway that forwards everything no barrier at all?', 'Switch to the <b>allowlist gateway</b>. Which ECU can the head unit still reach, and why does it need to?', 'Start at the <b>OBD-II port</b>. Why does the gateway matter for physical attackers too?'],
selfcheck='A colleague says "we have a gateway, so we are segmented". What question do you ask?',
examples=[
 ('Routine: tracing reachability', d('''<p>Draw the edges for the allowlist design: cellular → TCU, TCU → head unit, head unit → gateway, gateway → body ECU (only climate and door requests). From the cellular network, follow edges: TCU, head unit, gateway, body ECU. That is <b>4</b> nodes. Brake and engine ECUs are not reachable, because the gateway has no edge from the head unit to them. This is the computation the simulator does: a breadth-first search over "may send to" edges.</p>''')),
 ('Edge case: the forwarding gateway', d('''<p>A gateway that forwards every frame between segments adds a box to the diagram but removes no path. From the head unit, the brake ECU is still reachable, just one hop further. Segmentation is a property of the rules in the gateway, not of its presence. The same applies to a hypervisor whose VMs share a device without checks: separation exists only where something enforces it.</p>''')),
],
mistakes=d('''Counting boxes instead of paths. Assuming the head unit needs to send anything to powertrain ECUs (it usually needs to <i>read</i> a few values, such as speed and gear, and to <i>request</i> comfort functions). Forgetting the physical entry points: the diagnostic port, and connectors on the circuit boards themselves (lesson 16).'''),
formal=d('''
<p><b>Bus facts.</b> ISO 11898-1:2024 specifies the CAN data link layer with classic, FD and XL formats; the CiA glossary gives the data-field limits (8, 64 and 2048 bytes).</p>
<p><b>Guidance.</b> NHTSA's 2022 best practices ([T.14], [T.15]) recommend treating external networks as untrusted and segmenting wireless-connected ECUs from safety control systems. AOSP's automotive virtualization support runs Android Automotive on hypervisors using standard virtual devices.</p>
<p><b>Safety and security.</b> Functional safety (protection against hazards caused by malfunction) has its own standard, ISO 26262. The cybersecurity engineering standard used in lesson 6 is designed to complement it. A security control that harms a safety function is a defect, a theme lesson 26 returns to.</p>
<p><b>Reachability, stated generally.</b> Model ECUs and interfaces as nodes and "can deliver a message to" as directed edges. The set an attacker can influence from entry e is every node reachable from e. A segmentation design is correct for function f if no outside entry reaches f except through edges whose rules permit only f's required messages.</p>'''),
cost=None,
cells=[
 ex('ee-ex', 'Who can the attacker reach?',
    '<p>Write <code>reachable(edges, start)</code>: <code>edges</code> maps each node to a list of nodes it can send to. Return the <b>set</b> of nodes reachable from <code>start</code>, not including <code>start</code> itself. Follow paths of any length.</p>',
    '''
def reachable(edges, start):
    seen = set()
    todo = [start]
    ...
''',
    '''
def reachable(edges, start):
    seen = {start}
    todo = [start]
    while todo:
        n = todo.pop()
        for m in edges.get(n, []):
            if m not in seen:
                seen.add(m)
                todo.append(m)
    seen.discard(start)
    return seen
''',
    '''
expect('reachable' in globals(), "Define reachable(edges, start).")
allow = {"Cellular": ["TCU"], "TCU": ["IVI", "Cellular"], "IVI": ["TCU", "Gateway"], "Gateway": ["Body"]}
r = reachable(allow, "Cellular")
expect(isinstance(r, set), f"Return a set, got {type(r).__name__}.")
expect("Cellular" not in r, "Do not include the starting node in the result.")
expect(r != {"TCU"}, "You only followed one hop. An attacker can keep going: follow paths of any length.")
expect(r == {"TCU", "IVI", "Gateway", "Body"}, f"From Cellular in the allowlist design the reachable set is TCU, IVI, Gateway, Body; got {sorted(r)}.")
loop = {"A": ["B"], "B": ["A", "C"], "C": []}
expect(reachable(loop, "A") == {"B", "C"}, "Handle cycles: remember which nodes you have already visited.")
expect(reachable({}, "X") == set(), "A node with no outgoing edges reaches nothing.")
''',
    ['Keep a to-do list of nodes to expand and a set of nodes already seen.', 'Pop a node, and for each neighbour you have not seen, mark it seen and add it to the to-do list.', 'Start with <code>seen = {start}</code> so cycles back to the start stop, and remove <code>start</code> at the end.'],
    ('ee-arch', 'example', 'breadth-first search'),
    ['''
def reachable(edges, start):
    return set(edges.get(start, []))
''', '''
def reachable(edges, start):
    seen = {start}
    todo = [start]
    while todo:
        n = todo.pop()
        for m in edges.get(n, []):
            if m not in seen:
                seen.add(m)
                todo.append(m)
    return seen
'''], success='This is exactly how the simulator decides which ECUs light up.'),
],
questions=[
 mc('ee-q1', 'conceptual', 'A design adds a gateway that forwards every frame between the infotainment and powertrain segments. Has segmentation improved?',
    ('No: every path still exists, one hop longer', 'Segmentation comes from the gateway\'s rules, not from its presence.'),
    [('Yes: any gateway between segments isolates them', 'A gateway without restrictive rules is just a longer wire.', 'If true, the "forwards every message" setting in the simulator would hide the brake ECU, but it does not.', ('ee-arch', 'example', 'Edge case: the forwarding gateway')),
     ('Yes, because frames passing a gateway are encrypted', 'Gateways route frames; they do not encrypt them by default.', 'If true, the gateway would add confidentiality, which routing does not provide.', ('ee-arch', 'intuition', 'decides what may cross')),
     ('No, because gateways always make attacks easier', 'A well-configured gateway is one of the strongest controls in the car.', 'If true, NHTSA would not recommend segmentation.', ('ee-arch', 'formal', 'segmenting wireless-connected ECUs'))]),
 mc('ee-q2', 'conceptual', 'Which component in a typical design holds the cellular modem and receives OTA updates from the manufacturer?',
    ('The TCU', 'The TCU is the car\'s link to the manufacturer\'s servers.'),
    [('The brake ECU', 'Safety-critical ECUs should have no outside connection.', 'If true, the most safety-critical ECU would also be the most exposed.', ('ee-arch', 'intuition', 'safety-critical')),
     ('The OBD-II port', 'That is a physical diagnostic connector, not a radio.', 'If true, workshops would plug into the cellular network.', ('ee-arch', 'intuition', 'standard diagnostic connector')),
     ('The hypervisor', 'The hypervisor separates VMs on one chip; it is software, not a modem.', 'If true, separating operating systems would require a radio.', ('ee-arch', 'intuition', 'thin layer of software'))]),
 mc('ee-q3', 'applied', 'The head unit must show vehicle speed and let the driver change cabin temperature. What should the gateway allow from the head unit towards other segments?',
    ('Only the climate requests it needs; speed only flows to it', 'Least access: the head unit receives what it displays and sends only the requests its features need.'),
    [('Everything, because the head unit is a trusted manufacturer component', 'It is the most exposed computer in the car; trust must match exposure.', 'If true, compromising the head unit would safely leave everything else intact.', ('ee-arch', 'motivation', 'depends far more on the network drawing')),
     ('Nothing at all, so that the head unit is fully isolated', 'Then climate control from the screen breaks; security that removes needed features gets switched off.', 'If true, the safest car would have no working touchscreen controls.', ('ee-arch', 'intuition', 'only allows what that function needs')),
     ('All powertrain frames, but only while the car is parked', 'The head unit has no need to send powertrain frames at any speed.', 'If true, parked cars would need engine commands from the radio.', ('ee-arch', 'example', 'only climate and door requests'))]),
 mc('ee-q4', 'applied', 'An attacker plugs a device into the OBD-II port. In the allowlist architecture, what limits them?',
    ('The same gateway, which the port connects through', 'Routing the diagnostic port through the gateway lets the same rules apply to physical attackers.'),
    [('Nothing; physical attackers are out of scope for the gateway', 'Physical access is a real entry point (mechanics\' tools in the 2011 study).', 'If true, threat models could ignore every workshop and car park.', ('why', 'motivation', 'mechanics\' tools')),
     ("The TCU's cellular firewall, which filters all inbound traffic", 'The OBD-II port is not reached over cellular.', 'If true, a radio firewall would protect a wired connector.', ('ee-arch', 'intuition', 'standard diagnostic connector')),
     ('The hypervisor, which owns the OBD-II port', 'The hypervisor separates VMs on the central chip; the port is wired to the gateway.', 'If true, plugging into the port would mean plugging into a VM.', ('ee-arch', 'intuition', 'hypervisor'))]),
 num('ee-n1', 'computational', 'How many data bytes can a single CAN FD frame carry at most?',
     64, 0, 'CAN FD extends the data field to 64 bytes; classic CAN allows 8.',
     [(8, 'That is classic CAN. CAN FD allows more.', ('ee-arch', 'intuition', 'CAN FD up to 64')),
      (2048, 'That is CAN XL.', ('ee-arch', 'intuition', 'CAN XL up to 2048'))],
     ('See the frame sizes in the intuition section.', ('ee-arch', 'intuition', 'CAN FD up to 64')), unit='bytes'),
 num('ee-n2', 'computational', 'In the allowlist design, but starting from the head unit, how many nodes can the attacker reach? Edges: head unit → TCU, head unit → gateway, TCU → cellular network, TCU → head unit, gateway → body ECU.',
     4, 0, 'TCU, cellular network, gateway and body ECU: 4 nodes (the start is not counted).',
     [(2, 'That counts only direct neighbours. Keep following edges.', ('ee-arch', 'example', 'Routine: tracing reachability')),
      (5, 'Do not count the head unit itself.', ('ee-arch', 'example', 'Routine: tracing reachability'))],
     ('Follow every edge from the head unit until nothing new appears.', ('ee-arch', 'example', 'Routine: tracing reachability')), unit='nodes'),
],
unlocksText=d('''<p>You have the outside view of the car. Lesson 5 opens the head unit itself and follows one request from an app through Android Automotive down to the vehicle network.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L5
L.append(lesson(
id='aaos-arch', part='p1', title='Inside the head unit: AAOS architecture',
summary='How Android Automotive is layered, how an app reads vehicle data through Car Service and VHAL, and where the trust boundaries are.',
prereqs=['ee-arch'], tara=['TS03', 'TS04'], sources=['aosp-what', 'aosp-vhal', 'aosp-vhal-native', 'android-car-api', 'android-vpids', 'aosp-treble', 'aosp-dd'],
widgets=['stackTracer'],
bridge=d('''<p>Lesson 4 placed the head unit in the vehicle network. Now we open it. Every platform control later in the course (permissions, inter-process calls, mandatory policy, hardening) protects one of the boundaries you meet in this lesson.</p>'''),
motivation=d('''
<p>A head unit runs apps from the manufacturer and, increasingly, from third parties: navigation, music, charging maps. Those apps want vehicle data. Some data is harmless (the car's make). Some is personal (precise speed over time, which says how someone drives). Some controls the car (door locks, climate). Two threats in our running example start right here: an app reading location and speed without a valid purpose, and an app tricking a trusted built-in app into changing vehicle settings. To judge them we need to know who sits between an app and the car.</p>'''),
intuition=d('''
<p><b>AAOS is Android</b> running directly on the head unit: the same codebase, not a fork. Do not confuse it with <dfn data-term="Android Auto">Android Auto</dfn>, which runs on the phone and projects its interface onto the car's screen. Showing a phone's interface on the car's display is <dfn data-term="phone projection">phone projection</dfn>. Google's own apps for cars (Maps, Assistant, Play Store) are an optional licensed bundle, not part of AAOS itself.</p>
<p>An installed Android app is an <dfn data-term="APK">APK</dfn> file. Apps that ship with the car live on the read-only <dfn data-term="system partition">system partition</dfn>; the chip maker's and car maker's hardware-specific code lives on the <dfn data-term="vendor partition">vendor partition</dfn>. Android's <dfn data-term="Treble">Treble</dfn> architecture keeps the two apart behind defined interfaces.</p>
<p>The layers for vehicle data:</p>
<ol>
<li>The app calls the <dfn data-term="Car API">Car API</dfn>, for example <dfn data-term="CarPropertyManager">CarPropertyManager</dfn>. This library runs inside the app's own process, so it is not a security boundary.</li>
<li><dfn data-term="Car Service">Car Service</dfn>, a system service in a separate process, receives the request and checks that the app holds the required <dfn data-term="car permission">car permission</dfn> for that property.</li>
<li>Car Service talks to the <dfn data-term="VHAL">Vehicle Hardware Abstraction Layer (VHAL)</dfn>, a vendor process that translates properties into vehicle network messages. A <dfn data-term="HAL">hardware abstraction layer (HAL)</dfn> is Android's standard interface between the platform and hardware-specific code. From Android 13 the VHAL interface is defined in <dfn data-term="AIDL">AIDL</dfn> (Android Interface Definition Language); in Android 12 and lower it was defined in HIDL, the older HAL interface language.</li>
<li>The VHAL reaches the vehicle networks, through the gateway.</li>
</ol>
<p>The key fact: <b>Car Service is the only Java client of VHAL</b>. Apps use the Car API; they do not get a handle to VHAL. So the permission check in Car Service is the gate, and it cannot be skipped by calling lower. Try both paths below.</p>'''),
tour=['Choose <b>read the vehicle speed through CarPropertyManager</b>. Where is the permission checked?', 'Choose <b>open the VHAL itself</b>. Why is there no path?', 'Find the layer that runs inside the app\'s own process. Why can a check there never protect anything?'],
selfcheck='Which layer would you modify to add a new rule such as "no app may read precise speed while a guest is using the car"? Why not the Car API library?',
examples=[
 ('Routine: which permission does an app need?', d('''<p>From the Android <code>VehiclePropertyIds</code> reference:</p><table class="tbl"><tr><th>Property</th><th>Access</th><th>Permission</th><th>Level</th></tr>
<tr><td>INFO_MAKE</td><td>read</td><td>PERMISSION_CAR_INFO</td><td>normal</td></tr>
<tr><td>GEAR_SELECTION</td><td>read</td><td>PERMISSION_POWERTRAIN</td><td>normal</td></tr>
<tr><td>PARKING_BRAKE_ON</td><td>read</td><td>PERMISSION_POWERTRAIN</td><td>normal</td></tr>
<tr><td>PERF_VEHICLE_SPEED</td><td>read</td><td>PERMISSION_SPEED</td><td>dangerous</td></tr>
<tr><td>EV_BATTERY_LEVEL</td><td>read</td><td>PERMISSION_ENERGY</td><td>dangerous</td></tr>
<tr><td>INFO_VIN</td><td>read</td><td>PERMISSION_IDENTIFICATION</td><td>signature or privileged</td></tr>
<tr><td>DOOR_LOCK</td><td>read and write</td><td>PERMISSION_CONTROL_CAR_DOORS</td><td>signature or privileged</td></tr>
<tr><td>HVAC_FAN_SPEED</td><td>read and write</td><td>PERMISSION_CONTROL_CAR_CLIMATE</td><td>signature or privileged</td></tr></table>
<p>"Normal" permissions are granted when the app is installed; "dangerous" ones need the user's approval; "signature or privileged" ones only go to apps signed by the platform's key or installed as privileged system apps. Each level is just a rule for who may receive the permission: anyone, anyone the user approves, or only the platform's own apps. Lesson 7 turns these rules into a review method. For now, notice that controlling the car is never open to an ordinary third-party app.</p>''')),
 ('Edge case: the check in the wrong process', d('''<p>A supplier adds a check inside their own app: "if the user is a guest, do not request the door lock". A malicious app simply does not include that check. Any rule that must hold against a misbehaving app has to live in a process the app does not control: Car Service, or the VHAL below it. A trusted built-in app that offers its own services to other apps must also check its callers, otherwise it becomes a way around Car Service (lesson 8).</p>''')),
],
mistakes=d('''Confusing Android Auto (phone projection) with AAOS (the car's own OS) in a threat model; they have different attack surfaces. Treating the Car API library as an enforcement point. Assuming vendor code is safe because it is not an app: VHAL and other vendor processes are part of the attack surface too.'''),
formal=d('''
<p><b>From AOSP documentation</b> (paraphrased). Android Automotive is the base Android platform running on the head unit, with pre-installed infotainment apps and optional second- and third-party apps; it is not a fork. VHAL: defined in AIDL from Android 13 and in HIDL in Android 12 and lower. VHAL native client page: Car Service is the only Java client of VHAL; car apps use Car APIs such as CarPropertyManager. Treble separates the framework from vendor implementations through HAL interfaces.</p>
<p><b>Trust boundary rule.</b> An authorisation decision protects resource R from caller C only if it is computed in a process C cannot modify, from facts C cannot forge (lesson 8 shows what those facts are).</p>'''),
cost=None,
cells=[
 ex('aaos-ex', 'Can this app read that property?',
    '<p>The dict <code>PERM</code> maps property names to <code>(permission, level)</code> as in the worked example. Write <code>can_read(prop, granted)</code> that returns <code>True</code> only if the app has been granted the property\'s permission. <code>granted</code> is a set of permission names. Unknown properties must return <code>False</code> (unknown means no access).</p>',
    '''
PERM = {
    "INFO_MAKE": ("PERMISSION_CAR_INFO", "normal"),
    "GEAR_SELECTION": ("PERMISSION_POWERTRAIN", "normal"),
    "PERF_VEHICLE_SPEED": ("PERMISSION_SPEED", "dangerous"),
    "INFO_VIN": ("PERMISSION_IDENTIFICATION", "signature|privileged"),
    "DOOR_LOCK": ("PERMISSION_CONTROL_CAR_DOORS", "signature|privileged"),
}
def can_read(prop, granted):
    ...
''',
    '''
PERM = {
    "INFO_MAKE": ("PERMISSION_CAR_INFO", "normal"),
    "GEAR_SELECTION": ("PERMISSION_POWERTRAIN", "normal"),
    "PERF_VEHICLE_SPEED": ("PERMISSION_SPEED", "dangerous"),
    "INFO_VIN": ("PERMISSION_IDENTIFICATION", "signature|privileged"),
    "DOOR_LOCK": ("PERMISSION_CONTROL_CAR_DOORS", "signature|privileged"),
}
def can_read(prop, granted):
    if prop not in PERM:
        return False
    return PERM[prop][0] in granted
''',
    '''
expect('can_read' in globals(), "Define can_read(prop, granted).")
expect(can_read("INFO_MAKE", {"PERMISSION_CAR_INFO"}) is True, "An app granted PERMISSION_CAR_INFO may read INFO_MAKE.")
expect(can_read("PERF_VEHICLE_SPEED", {"PERMISSION_CAR_INFO"}) is False, "Reading speed needs PERMISSION_SPEED; holding a different permission is not enough.")
expect(can_read("PERF_VEHICLE_SPEED", set()) is False, "With no permissions granted, nothing may be read.")
expect(can_read("INFO_MAKE", set()) is False, "Even install-time permissions are granted only to apps that request them: with an empty set, INFO_MAKE is not readable.")
expect(can_read("SECRET_THING", {"PERMISSION_CAR_INFO"}) is False, "Unknown properties must be denied, not allowed and not an error: deny by default.")
expect(can_read("DOOR_LOCK", {"PERMISSION_CONTROL_CAR_DOORS"}) is True, "An app that holds the doors permission may read DOOR_LOCK.")
''',
    ['Look the property up in <code>PERM</code>; the permission name is the first element of the tuple.', 'If the property is not in <code>PERM</code>, return <code>False</code> before anything else.', '<code>return PERM[prop][0] in granted</code>'],
    ('aaos-arch', 'example', 'Routine: which permission does an app need?'),
    ['''
PERM = {"INFO_MAKE": ("PERMISSION_CAR_INFO", "normal"), "PERF_VEHICLE_SPEED": ("PERMISSION_SPEED", "dangerous"), "DOOR_LOCK": ("PERMISSION_CONTROL_CAR_DOORS", "signature|privileged")}
def can_read(prop, granted):
    if prop not in PERM:
        return True
    return PERM[prop][0] in granted
''', '''
PERM = {"INFO_MAKE": ("PERMISSION_CAR_INFO", "normal"), "PERF_VEHICLE_SPEED": ("PERMISSION_SPEED", "dangerous"), "DOOR_LOCK": ("PERMISSION_CONTROL_CAR_DOORS", "signature|privileged")}
def can_read(prop, granted):
    return len(granted) > 0
''', '''
PERM = {"INFO_MAKE": ("PERMISSION_CAR_INFO", "normal"), "PERF_VEHICLE_SPEED": ("PERMISSION_SPEED", "dangerous"), "DOOR_LOCK": ("PERMISSION_CONTROL_CAR_DOORS", "signature|privileged")}
def can_read(prop, granted):
    return PERM.get(prop, ("", ""))[1] == "normal" or PERM.get(prop, ("", ""))[0] in granted
'''], success='This is the shape of the check Car Service performs, in a process the app cannot touch.'),
],
questions=[
 mc('aaos-q1', 'conceptual', 'Where is the permission for reading a car value such as speed enforced?',
    ('In Car Service, a separate system process', 'Car Service checks the caller\'s car permission before it talks to VHAL.'),
    [('In the CarPropertyManager library inside the app', 'That library runs in the app\'s own process, so the app could skip any check there.', 'If true, a malicious app could remove the check by not calling the library.', ('aaos-arch', 'intuition', 'not a security boundary')),
     ('In the gateway, which knows which app sent the request', 'The gateway sees vehicle frames, not Android apps.', 'If true, the gateway would need to understand Android apps.', ('aaos-arch', 'example', 'Edge case: the check in the wrong process')),
     ('Nowhere; any app can read any property', 'Each property has a required permission, listed in the Android reference.', 'If true, the permission table in the worked example would be meaningless.', ('aaos-arch', 'example', 'Routine: which permission does an app need?'))]),
 mc('aaos-q2', 'conceptual', 'What is the difference between Android Auto and Android Automotive OS?',
    ('Android Auto projects from the phone; AAOS runs on the head unit', 'They have different attack surfaces: one is a phone connection, the other is the car\'s own operating system.'),
    [('They are two names for the same software, used in different markets', 'They are different products with different deployment.', 'If true, unplugging the phone would turn off the car\'s operating system.', ('aaos-arch', 'intuition', 'Do not confuse it with')),
     ('AAOS is a fork of Android maintained separately by each car maker', 'AAOS is Android itself, the same codebase.', 'If true, Android security fixes would not apply to it directly.', ('aaos-arch', 'intuition', 'not a fork')),
     ('Android Auto is the licensed Google app bundle that ships inside AAOS', 'The optional Google bundle and Android Auto are different things.', 'If true, cars without Google apps could not have AAOS.', ('aaos-arch', 'intuition', 'optional licensed bundle'))]),
 mc('aaos-q3', 'applied', 'A third-party parking app asks for PERMISSION_CONTROL_CAR_DOORS so it can unlock the car when a parking session ends. What happens on a standard AAOS build?',
    ('It cannot: the permission is signature or privileged', 'Ordinary third-party apps cannot obtain signature or privileged permissions.'),
    [('It gets it after the user taps Allow once in the prompt', 'Approval by the user applies to a different, lower-risk class of permission, not to signature or privileged ones (lesson 7).', 'If true, any app could unlock the doors after one tap.', ('aaos-arch', 'example', 'signature or privileged')),
     ('It gets it at install time, just like INFO_MAKE', 'Install-time granting applies only to low-risk permissions such as INFO_MAKE\'s.', 'If true, installing an app would hand it the doors.', ('aaos-arch', 'example', 'granted when the app is installed')),
     ('It can bypass the permission by calling the VHAL directly', 'Car Service is the only Java client of VHAL; apps have no handle to it.', 'If true, the permission check would be optional.', ('aaos-arch', 'intuition', 'only Java client of VHAL'))]),
 mc('aaos-q4', 'applied', 'A supplier\'s navigation app contains the rule "do not show the VIN to guests". Why is this not a security control against malicious apps?',
    ("It runs in the app's process; a malicious app omits it", 'Rules that must hold against a misbehaving app must be enforced in a process that app cannot modify.'),
    [('Because VINs are public data and need no protection at all', 'The VIN needs a signature or privileged permission, so the platform does treat it as sensitive.', 'If true, the platform would offer the VIN with a low-risk permission.', ('aaos-arch', 'example', 'INFO_VIN')),
     ('Because rules about guests can only be written in AIDL', 'The language of the rule does not matter; where it runs does.', 'If true, rewriting the same check in another language would make it secure.', ('aaos-arch', 'formal', 'Trust boundary rule')),
     ('It is a security control, as long as the app is from a trusted supplier', 'Trusting the app with the rule says nothing about other apps.', 'If true, one honest app could protect data from every other app.', ('aaos-arch', 'example', 'Edge case: the check in the wrong process'))]),
 num('aaos-n1', 'recall', 'From which Android version is the VHAL interface defined in AIDL?',
     13, 0, 'Android 13 and higher use the AIDL VHAL; Android 12 and lower use HIDL.',
     [(12, 'Android 12 and lower use the older HIDL interface.', ('aaos-arch', 'intuition', 'From Android 13')),
      (8, 'Android 8 introduced Treble, long before the AIDL VHAL.', ('aaos-arch', 'intuition', 'From Android 13'))],
     ('See the VHAL description in the intuition section.', ('aaos-arch', 'intuition', 'From Android 13')), unit='(Android version)'),
 num('aaos-n2', 'computational', 'Of these five properties, how many can an app read using only normal (install-time) permissions: INFO_MAKE, GEAR_SELECTION, PARKING_BRAKE_ON, PERF_VEHICLE_SPEED, INFO_VIN?',
     3, 0, 'INFO_MAKE, GEAR_SELECTION and PARKING_BRAKE_ON have level normal (granted at install time). Speed is dangerous; the VIN is signature or privileged.',
     [(4, 'PERF_VEHICLE_SPEED needs PERMISSION_SPEED, which is dangerous (user approval).', ('aaos-arch', 'example', 'PERF_VEHICLE_SPEED')),
      (2, 'PARKING_BRAKE_ON uses PERMISSION_POWERTRAIN, which is normal.', ('aaos-arch', 'example', 'PARKING_BRAKE_ON'))],
     ('Count the rows marked "normal" in the worked-example table.', ('aaos-arch', 'example', 'Routine: which permission does an app need?')), unit='properties'),
],
unlocksText=d('''<p>You can now name every place an attacker might start and every layer between an app and the car. Lesson 6 turns that into the course's spine: a structured threat analysis of one example head unit, which every later control lesson draws from.</p>'''),
ahead=None,
))
