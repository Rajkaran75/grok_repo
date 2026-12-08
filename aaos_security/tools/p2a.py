from dsl import *
L = []
# ---------------------------------------------------------------- L7
L.append(lesson(
id='sandbox', part='p2', title='The application sandbox and permissions',
summary='Each app runs as its own Linux user, and permissions decide what it may ask the system for. Read a manifest the way a reviewer does.',
prereqs=['aaos-arch', 'tara'], tara=['TS03'], sources=['aosp-sandbox', 'android-perms', 'aosp-privapp', 'android12-exported', 'android-vpids', 'aosp-dd'],
widgets=['manifestAnalyzer'],
bridge=d('''<p>The TARA (lesson 6) rated TS03, a third-party app reading precise location and speed without a valid purpose, at risk 4: the highest in the table. Lesson 5 showed that Car Service checks a car permission before handing out vehicle data. This lesson explains what an app is to the operating system, where permissions come from, and how to review what an app asks for.</p>'''),
motivation=d('''
<p>A head unit with an app store runs code the manufacturer did not write. Some of it will be careless, a little of it malicious. The platform's first answer is isolation: an app cannot read another app's files or memory, and it gets access to sensitive data or functions only through permissions that are checked by the system. TS03 is not an exotic attack. It is an app doing exactly what it was allowed to do, because it asked for more than it needed and nobody objected. The cheapest control is a good review of what each app declares.</p>'''),
intuition=d('''
<p>Android gives every app its own Linux user ID, its <dfn data-term="UID">UID</dfn>, and the kernel keeps processes of different UIDs apart. That is the <dfn data-term="application sandbox">application sandbox</dfn>. It does not depend on the app behaving well, because the kernel enforces it.</p>
<p>Each app ships a <dfn data-term="manifest">manifest</dfn> (<code>AndroidManifest.xml</code>) that declares its components and the permissions it requests. Permissions come in levels:</p>
<ul><li>A <dfn data-term="normal permission">normal permission</dfn> covers low-risk access and is granted at install time.</li>
<li>A <dfn data-term="dangerous permission">dangerous (runtime) permission</dfn> covers private data, such as location or speed, and needs the user's approval while the app runs.</li>
<li>A <dfn data-term="signature permission">signature permission</dfn> is granted only to apps signed with the same certificate as the app that defined it. Platform signature permissions therefore go only to apps signed by the platform's key.</li>
<li>A <dfn data-term="privileged app">privileged app</dfn> is installed in a privileged folder of the system image. It can receive privileged permissions, but only those listed for it in an explicit allowlist.</li></ul>
<p>The design principle is <dfn data-term="least privilege">least privilege</dfn>: each component gets the access its job needs and nothing more. Reviewers read manifests for signs that an app breaks it: dangerous permissions no feature needs; <code>android:debuggable="true"</code> in a release build, which lets anyone with the <dfn data-term="ADB">Android Debug Bridge (ADB)</dfn> attach a debugger; plain unencrypted HTTP allowed; and components that other apps can call without any permission. (Apps start each other's components with an <dfn data-term="intent">intent</dfn>, a message saying "do this"; a component announces which intents it handles with an <dfn data-term="intent filter">intent filter</dfn>; and a component other apps may reach is an <dfn data-term="exported component">exported component</dfn>. Lesson 8 shows how these messages travel.) Paste or edit a manifest below and see what a reviewer would flag.</p>'''),
tour=['Read the findings for the sample parking-payment app. Which are rated high, and why?', 'Delete <code>android:debuggable="true"</code>. Which finding goes away?', 'Add <code>android:permission="com.example.permission.PAY"</code> to <code>.PaymentService</code>. Why does that finding disappear?', 'Look at the <code>.BootReceiver</code> finding: it has an intent filter but no <code>android:exported</code>. What does Android 12 do with such an app?', 'The app requests speed and precise location. Which feature of a parking-payment app could justify each?'],
selfcheck='A music app requests ACCESS_FINE_LOCATION. What question would you ask its developer?',
examples=[
 ('Routine: reviewing a charging-map app', d('''<p>Manifest requests: <code>INTERNET</code> (normal), <code>ACCESS_FINE_LOCATION</code> (dangerous), <code>android.car.permission.CAR_ENERGY</code> (dangerous, battery level). Feature: show chargers near the car and whether it can reach them. Every permission maps to that feature, so approve, and check that location is requested when the user opens the map, not at first launch. The app declares one exported activity, the launcher entry point, which other apps may start by design.</p>''')),
 ('Edge case: the exported service with no permission', d('''<p>A climate-preset app declares <code>&lt;service android:name=".PresetService" android:exported="true"&gt;</code> with no <code>android:permission</code>. Any app on the head unit can call it. The preset app itself holds a climate permission, so a malicious app can ask the preset app to change the climate for it: exactly TS04, which lesson 8 treats. The sandbox kept the two apps apart; the app's own design opened a door between them.</p>''')),
],
mistakes=d('''Requesting dangerous permissions "in case we need them later". Requesting runtime permissions while the vehicle is moving, which distracts the driver. Shipping release builds with <code>debuggable</code>. Leaving components exported by accident: since Android 12, any component with an intent filter must say <code>android:exported</code> explicitly, or the app cannot be installed.'''),
formal=d('''
<p><b>AOSP and Android developer documentation.</b> Each app is assigned a unique UID and runs in its own process; the kernel enforces isolation between apps. Permissions are install-time (normal, signature) or runtime (dangerous); signature permissions are granted only to apps signed with the same certificate as the defining app. Privileged permissions for privileged apps must be explicitly allowlisted. Apps targeting Android 12 or higher must declare <code>android:exported</code> for every component with an intent filter, or installation fails.</p>
<p><b>Car permissions</b> from the <code>VehiclePropertyIds</code> reference (lesson 5): reading speed needs <code>PERMISSION_SPEED</code> (dangerous); door and climate control need signature or privileged permissions.</p>
<p><b>Principle.</b> Grant(app, p) should hold only if some declared, reviewed feature of the app requires p.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Permissions are cheap at run time (a lookup) but they cost user attention. On a head unit, prompts should appear when the car is parked or at setup, not while driving, because apps on the move must follow the driver-distraction guidelines. Too many prompts teach drivers to tap Allow without reading. The fix is in the review, not more prompts: an app that requests only what its features need triggers few prompts. Store review also costs developer time; a clear, automated manifest check (like the analyzer above) keeps it to minutes.</p>'''),
cells=[
 ex('sandbox-ex', 'Find exported components nobody protects',
    '<p>Write <code>unprotected(xml)</code> that parses a manifest with <code>xml.etree.ElementTree</code> and returns a sorted list of the <code>android:name</code> values of every <code>activity</code>, <code>service</code>, <code>receiver</code> or <code>provider</code> that has <code>android:exported="true"</code> and no <code>android:permission</code>. Ignore the launcher activity (an activity whose intent filter has category <code>android.intent.category.LAUNCHER</code>): it is meant to be started by the home screen.</p>',
    '''
import xml.etree.ElementTree as ET
A = "{http://schemas.android.com/apk/res/android}"   # attribute prefix for android:...
def unprotected(xml):
    root = ET.fromstring(xml)
    ...
''',
    '''
import xml.etree.ElementTree as ET
A = "{http://schemas.android.com/apk/res/android}"
def unprotected(xml):
    root = ET.fromstring(xml)
    out = []
    for kind in ("activity", "service", "receiver", "provider"):
        for c in root.iter(kind):
            if c.get(A + "exported") != "true" or c.get(A + "permission"):
                continue
            cats = [x.get(A + "name") for x in c.iter("category")]
            if kind == "activity" and "android.intent.category.LAUNCHER" in cats:
                continue
            out.append(c.get(A + "name"))
    return sorted(out)
''',
    '''
M = """<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.example.presets">
<application>
  <activity android:name=".Main" android:exported="true"><intent-filter>
    <action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity>
  <service android:name=".PresetService" android:exported="true"/>
  <service android:name=".SyncService" android:exported="true" android:permission="com.example.permission.BIND_SYNC"/>
  <receiver android:name=".BootReceiver" android:exported="false"/>
  <provider android:name=".Data" android:authorities="com.example.data" android:exported="true"/>
</application></manifest>"""
expect('unprotected' in globals(), "Define unprotected(xml).")
r = unprotected(M)
expect(isinstance(r, list), f"Return a list, got {type(r).__name__}.")
expect(".Main" not in r, "The launcher activity is meant to be started by the home screen; do not flag it.")
expect(".SyncService" not in r, "A component with android:permission is protected; do not flag it.")
expect(".BootReceiver" not in r, "A component with exported=false cannot be called by other apps.")
expect(".Data" in r, "Content providers count too: .Data is exported without a permission.")
expect(r == [".Data", ".PresetService"], f"Expected ['.Data', '.PresetService'], got {r}.")
''',
    ['Loop over the four component tags with <code>root.iter(kind)</code>; read attributes with <code>c.get(A + "exported")</code>.', 'Skip a component if it is not exported, or if it has a permission attribute.', 'For activities, collect the category names inside the element and skip the launcher. Sort the result.'],
    ('sandbox', 'example', 'Edge case: the exported service with no permission'),
    ['''
import xml.etree.ElementTree as ET
A = "{http://schemas.android.com/apk/res/android}"
def unprotected(xml):
    root = ET.fromstring(xml)
    return sorted(c.get(A + "name") for k in ("activity", "service", "receiver", "provider") for c in root.iter(k) if c.get(A + "exported") == "true")
''', '''
import xml.etree.ElementTree as ET
A = "{http://schemas.android.com/apk/res/android}"
def unprotected(xml):
    root = ET.fromstring(xml)
    out = []
    for c in root.iter("service"):
        if c.get(A + "exported") == "true" and not c.get(A + "permission"):
            out.append(c.get(A + "name"))
    return sorted(out)
''', '''
import xml.etree.ElementTree as ET
A = "{http://schemas.android.com/apk/res/android}"
def unprotected(xml):
    root = ET.fromstring(xml)
    out = []
    for k in ("activity", "service", "receiver", "provider"):
        for c in root.iter(k):
            if c.get(A + "exported") == "true" and not c.get(A + "permission"):
                out.append(c.get(A + "name"))
    return sorted(out)
'''], success='This is the core of an automated store-review check.'),
],
questions=[
 mc('sandbox-q1', 'conceptual', 'What enforces the separation between two apps\' files and memory?',
    ('The kernel, because each app runs under its own UID', 'Isolation is a Linux user boundary enforced by the kernel, not a promise by the apps.'),
    [('The apps themselves, by agreeing not to read each other\'s files', 'A malicious app would simply not agree.', 'If true, one dishonest app could read everything.', ('sandbox', 'intuition', 'does not depend on the app behaving well')),
     ('The gateway, which filters traffic between apps', 'The gateway sits between vehicle network segments, not between apps.', 'If true, two apps on one head unit would talk through the vehicle network.', ('ee-arch', 'intuition', 'central gateway')),
     ('The Car API library linked into each app', 'That library runs inside the app\'s process.', 'If true, an app could remove its own sandbox.', ('aaos-arch', 'intuition', 'not a security boundary'))]),
 mc('sandbox-q2', 'conceptual', 'Which permission level can an ordinary store app never obtain for a platform permission, however the user responds?',
    ("Signature: it needs the platform's signing certificate", 'Signature permissions are granted only to apps signed with the same certificate as the defining app.'),
    [('Normal, because it needs a user prompt before it is granted', 'Normal permissions are granted at install time without a prompt.', 'If true, almost every app would show prompts at install.', ('sandbox', 'intuition', 'granted at install time')),
     ('Dangerous, because the user cannot approve it in a prompt', 'Dangerous permissions are exactly the ones the user approves.', 'If true, location apps could never work.', ('sandbox', 'intuition', 'needs the user\'s approval')),
     ('None; every permission can be granted by the user in Settings', 'User choice covers dangerous permissions only.', 'If true, a user could hand door control to any app.', ('aaos-arch', 'example', 'signature or privileged'))]),
 mc('sandbox-q3', 'tradeoff', 'A navigation app wants speed data. When should it ask for PERMISSION_SPEED on a head unit?',
    ('When the user opens the feature, while parked', 'Asking in context while parked respects driver-distraction rules and gets an informed answer.'),
    [('At every start, while driving, so that the user always confirms', 'Prompts while driving distract the driver, and repetition trains blind tapping.', 'If true, more prompts would always mean more security.', ('sandbox', 'cost', 'not while driving')),
     ('Never: it should read speed without any permission, because navigation matters', 'Speed is a dangerous permission; importance does not change the level.', 'If true, any app claiming to be important could skip permissions.', ('sandbox', 'formal', 'reading speed needs')),
     ('At install time, silently, in the same way as a normal permission', 'Dangerous permissions are not granted at install time.', 'If true, users would never learn that an app reads their speed.', ('sandbox', 'intuition', 'dangerous (runtime) permission'))]),
 mc('sandbox-q4', 'applied', 'A release build of a system app has <code>android:debuggable="true"</code>. Why is that flagged high?',
    ('Anyone with ADB can attach a debugger to the app', 'Debuggable lets a debugger into the app\'s process, bypassing its logic.'),
    [('It slows the app down slightly in every release build', 'Performance is not why it is rated high.', 'If true, the finding would be a performance warning.', ('sandbox', 'intuition', 'attach a debugger')),
     ('It makes the app request more permissions at install time', 'The flag does not change permissions.', 'If true, debuggable would appear in the permission list.', ('sandbox', 'intuition', 'permissions it requests')),
     ('It is harmless, because release builds ignore the flag', 'The flag takes effect in whatever build carries it.', 'If true, the analyzer would not flag it.', ('sandbox', 'example', 'Shipping release builds with'))]),
 num('sandbox-n1', 'computational', 'In the exercise manifest, how many components are exported without a permission, not counting the launcher activity?',
     2, 0, '.PresetService and .Data. The launcher activity is meant to be public, .SyncService has a permission, and .BootReceiver is not exported.',
     [(3, 'Did you count the launcher activity? It is meant to be started by the home screen.', ('sandbox', 'example', 'the launcher entry point')),
      (1, 'Content providers count too.', ('sandbox', 'intuition', 'components that other apps can call without any permission'))],
     ('Check each component for exported="true" and no android:permission.', ('sandbox', 'intuition', 'components that other apps can call without any permission')), unit='components'),
 num('sandbox-n2', 'recall', 'From which Android version must apps declare <code>android:exported</code> explicitly on components with intent filters?',
     12, 0, 'Android 12: apps targeting it or higher fail to install without the explicit declaration.',
     [(13, 'The rule arrived one version earlier.', ('sandbox', 'formal', 'Apps targeting Android 12')),
      (10, 'Too early; the rule is newer.', ('sandbox', 'formal', 'Apps targeting Android 12'))],
     ('See the formal section.', ('sandbox', 'formal', 'Apps targeting Android 12')), unit='(Android version)'),
],
unlocksText=d('''<p>The sandbox keeps apps apart, but apps and system services must still talk to each other. Lesson 8 shows the mechanism they use, and why the receiving side must check who is calling.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L8
L.append(lesson(
id='binder', part='p2', title='Binder and the confused deputy',
summary='How Android processes call each other, why the callee must check the caller\'s identity itself, and why a check in the caller\'s code is useless.',
prereqs=['sandbox'], tara=['TS04'], sources=['aosp-binder', 'android-binder-ref', 'android12-exported', 'android-perms'],
widgets=['binderSim'],
bridge=d('''<p>Lesson 7 ended with a climate-preset service that any app could call. TS04 in the TARA (risk 3) is the consequence: a malicious app gets a trusted app to change vehicle settings for it. This lesson explains how such calls travel and where the check has to sit.</p>'''),
motivation=d('''
<p>Built-in apps on a head unit often hold powerful permissions: a climate app can change the climate, a settings app can change much more. If such an app offers a service to other apps and forgets to check who is calling, every app on the unit inherits its power. The trusted app becomes a <dfn data-term="confused deputy">confused deputy</dfn>: a program with authority that is tricked into using it for someone who has none. This is one of the most common bugs found in Android system apps, and it is entirely a design problem: the platform gives the callee everything it needs to decide.</p>'''),
intuition=d('''
<p>Android processes talk through <dfn data-term="Binder">Binder</dfn>, its <dfn data-term="IPC">inter-process communication (IPC)</dfn> mechanism, which runs through the kernel. Apps start each other's components with an intent (a message saying "do this"; lesson 7), and a component announces which intents it handles with an intent filter. A component other apps may reach is an exported component.</p>
<p>The key property: when a Binder call arrives, the receiving service can ask who sent it. <code>Binder.getCallingUid()</code> returns the UID of the calling process, and that value comes from the kernel. The caller cannot choose it. So the service can look up the caller's permissions and refuse.</p>
<p>A check placed anywhere else does not work. If the check lives in a client library inside the calling app, a malicious app deletes it or calls the service without the library. If the service trusts a "caller" field in the request, the attacker writes whatever they like there. Compare the three placements in the simulator, with an honest app and with a patched one.</p>'''),
tour=['Place the check in the <b>client library</b>, with an honest app that lacks the permission. It is refused. Now switch to a <b>patched</b> app.', 'Move the check to the <b>service</b> using the kernel-supplied caller UID. Try the patched app again.', 'Choose <b>no check</b>. Which TARA threat is this?', 'With the service-side check, give the app the permission. Is the call allowed?'],
selfcheck='A service receives a request containing <code>{"uid": 1000, "action": "unlock"}</code>. Which UID should it use for its decision, and where does it get it?',
examples=[
 ('Routine: a service-side check', d('''<p>The climate-preset service defines <code>setPreset(id)</code>. Inside, before anything else: get the caller's UID from Binder, check that it holds <code>com.example.permission.USE_PRESETS</code> (a signature permission defined by the preset app), and refuse otherwise. Simpler still, protect the whole service with <code>android:permission</code> in the manifest, so the system refuses unauthorised binds before your code runs. Do both if individual methods need different rights.</p>''')),
 ('Edge case: the caller field', d('''<p>A supplier's service accepts a request object with a <code>callerPackage</code> field and checks that field against an allowlist. A malicious app sets <code>callerPackage</code> to the name of the allowlisted app. The check passes. The fix is to derive identity from <code>getCallingUid()</code>, then map that UID to package names with the package manager, never from data in the request.</p>''')),
],
mistakes=d('''Checking permissions in the calling app or in a client library. Trusting identity fields inside the request. Exporting a component "for testing" and shipping it. Checking at bind time only, then adding a more powerful method later that needs a stronger check. Holding a permission and offering the same power to callers without a permission of their own.'''),
formal=d('''
<p><b>Android reference.</b> <code>Binder.getCallingUid()</code> returns the Linux UID assigned to the process that sent the current transaction. Components with intent filters must declare <code>android:exported</code> from Android 12. A component's <code>android:permission</code> attribute makes the system require that permission from callers.</p>
<p><b>Principle (complete mediation).</b> Every access to a protected operation is checked, at the callee, using an identity the caller cannot forge. Formally: allow(op) ⇔ requiredPerm(op) ∈ perms(kernelUid(caller)). Anything the caller controls (its own code, request fields) can inform the request but never the decision.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> A service-side check is a table lookup: no measurable latency and no user prompt. Its real cost is design discipline: each service needs a permission model, and partners need the right signature permission to integrate. That cost is paid once per service. The cost of not paying it is TS04, a risk-3 threat, and possibly a recall-grade bug in a built-in app. Do not "fix" it by refusing all integration: a car platform lives on partner apps, so define a narrow permission per capability instead.</p>'''),
cells=[
 ex('binder-ex', 'Decide on the kernel-supplied caller, not on the request',
    '<p>Write <code>handle(calling_uid, request, perms)</code>. <code>perms</code> maps UIDs to sets of permissions. Return <code>"ok"</code> if the caller (identified by <code>calling_uid</code>, which comes from the kernel) holds <code>"USE_PRESETS"</code>, otherwise <code>"denied"</code>. The request may contain a field <code>"uid"</code> chosen by the caller; it must not affect the decision.</p>',
    '''
def handle(calling_uid, request, perms):
    ...
''',
    '''
def handle(calling_uid, request, perms):
    if "USE_PRESETS" in perms.get(calling_uid, set()):
        return "ok"
    return "denied"
''',
    '''
expect('handle' in globals(), "Define handle(calling_uid, request, perms).")
perms = {10001: {"USE_PRESETS"}, 10066: set()}
expect(handle(10001, {"preset": 2}, perms) == "ok", "A caller that holds USE_PRESETS must be allowed.")
expect(handle(10066, {"preset": 2}, perms) == "denied", "A caller without USE_PRESETS must be denied.")
expect(handle(10066, {"preset": 2, "uid": 10001}, perms) == "denied", "The attacker wrote uid 10001 into the request. Decide on calling_uid from the kernel, not on request fields.")
try:
    r = handle(99999, {}, perms)
except KeyError:
    r = "crashed with KeyError"
expect(r == "denied", f"Unknown UIDs hold no permissions: deny, do not crash (got {r!r}). Use perms.get(calling_uid, set()).")
''',
    ['The decision depends only on <code>calling_uid</code> and <code>perms</code>.', 'Use <code>perms.get(calling_uid, set())</code> so unknown callers get an empty set.', 'Never read <code>request["uid"]</code> for the decision.'],
    ('binder', 'example', 'Edge case: the caller field'),
    ['''
def handle(calling_uid, request, perms):
    uid = request.get("uid", calling_uid)
    return "ok" if "USE_PRESETS" in perms.get(uid, set()) else "denied"
''', '''
def handle(calling_uid, request, perms):
    return "ok"
''', '''
def handle(calling_uid, request, perms):
    return "ok" if "USE_PRESETS" in perms[calling_uid] else "denied"
'''], success='Identity from the kernel, decision at the callee: complete mediation.'),
],
questions=[
 mc('binder-q1', 'conceptual', 'Why does a permission check inside the calling app\'s client library not protect the service?',
    ('The attacker controls their own process and can skip the check', 'A check is only as strong as the process it runs in, and here that process is the attacker\'s.'),
    [("Client libraries cannot read the app's permissions at all", 'They can, which is why the mistake is tempting.', 'If true, nobody would ever write a client-side check.', ('binder', 'intuition', 'client library inside the calling app')),
     ('Binder encrypts calls, so the library cannot see them', 'Encryption has nothing to do with where the check runs.', 'If true, moving the check would not matter.', ('binder', 'intuition', 'runs through the kernel')),
     ('It does protect it, as long as the library is obfuscated well', 'Obfuscation slows analysis; it does not stop an attacker calling the service directly.', 'If true, hiding code would make it trustworthy.', ('binder', 'example', 'Checking permissions in the calling app'))]),
 mc('binder-q2', 'conceptual', 'What makes <code>Binder.getCallingUid()</code> trustworthy for access decisions?',
    ('The kernel supplies it, so the caller cannot choose it', 'Identity comes from the kernel\'s record of the calling process.'),
    [('The caller signs it with its private key', 'No signature is involved; the kernel knows which process sent the transaction.', 'If true, stealing an app\'s key would be needed to call as it.', ('binder', 'formal', 'Linux UID assigned to the process')),
     ('It is read from the request object, which Binder checks', 'Request fields are caller-controlled.', 'If true, the caller-field attack would fail on its own.', ('binder', 'example', 'Edge case: the caller field')),
     ('It is random per call, so it cannot be guessed', 'It is the caller\'s stable UID.', 'If true, the service could not map it to permissions.', ('sandbox', 'intuition', 'its own Linux user ID'))]),
 mc('binder-q3', 'tradeoff', 'A partner music app needs to start a playlist through a built-in media service. What is the best design?',
    ('A narrow permission for that capability, checked at the service', 'Integration stays possible, and only apps the platform vouches for get exactly that capability.'),
    [('Export the service with no permission so that integration is easy', 'That turns the service into a confused deputy for every app.', 'If true, any installed app could control media as the system.', ('binder', 'motivation', 'every app on the unit inherits its power')),
     ('Refuse all partner integration, whatever the business case', 'Security that blocks the product\'s features gets bypassed or removed.', 'If true, the safest platform would have no partners.', ('binder', 'cost', 'Do not "fix" it by refusing all integration')),
     ('Check the package name that the partner sends inside the request', 'A request field is attacker-controlled.', 'If true, typing another app\'s name would be impossible.', ('binder', 'example', 'callerPackage'))]),
 mc('binder-q4', 'applied', 'Which TARA scenario does an exported, unprotected service in a privileged climate app create?',
    ('TS04: a trusted built-in app is tricked into acting', 'This is the confused-deputy threat from the running TARA.'),
    [('TS09: a recorded door command is replayed on the bus', 'Replay is on the vehicle bus, not between apps.', 'If true, fixing the service would also fix bus replay.', ('tara', 'example', 'TS09')),
     ('TS16: a breakout from the Android VM into the cluster', 'Nothing leaves the Android VM here.', 'If true, an app bug would cross a hypervisor boundary.', ('tara', 'formal', 'Our matrix')),
     ('No TARA scenario; it is only a code-quality issue for review', 'It enables a rated threat with risk 3.', 'If true, the TARA would not list it.', ('binder', 'bridge', 'TS04'))]),
 num('binder-n1', 'computational', 'A head unit has 40 exported components across built-in apps. A review finds 6 without a permission, of which 2 are launcher activities. How many need fixing?',
     4, 0, 'Launcher activities are meant to be public; the other 4 unprotected components need a permission or must stop being exported.',
     [(6, 'Launcher activities are public by design.', ('sandbox', 'example', 'the launcher entry point')),
      (40, 'Only unprotected exported components are findings.', ('sandbox', 'intuition', 'components that other apps can call without any permission'))],
     ('Unprotected minus intended-public.', ('sandbox', 'example', 'the launcher entry point')), unit='components'),
 num('binder-n2', 'computational', 'An attacker app has UID 10066 and writes <code>"uid": 1000</code> into a request. A correct service consults <code>getCallingUid()</code>. Which UID does the service use?',
     10066, 0, 'The kernel-supplied UID of the calling process: 10066. The request field is ignored for the decision.',
     [(1000, 'That is the value the attacker typed into the request.', ('binder', 'example', 'Edge case: the caller field'))],
     ('Which value can the caller not choose?', ('binder', 'intuition', 'that value comes from the kernel')), unit='(UID)'),
],
unlocksText=d('''<p>The service that matters most on a head unit is Car Service, and the data it guards is the vehicle itself. Lesson 9 applies the same discipline to vehicle properties.</p>'''),
ahead=None,
))
