from dsl import *
L = []
L.append(lesson(
id='ota-uptane', part='p4', title='Secure over-the-air updates: A/B and Uptane',
summary='Install updates without bricking the car, and make the update system survive a stolen key or a compromised server: two repositories, separated roles, thresholds, expiring metadata and version checks.',
prereqs=['avb', 'pki'], tara=['TS07', 'TS08'], sources=['aosp-ab', 'uptane-std', 'uptane-home', 'uptane-history', 'tuf', 'iso24089', 'unr156'],
widgets=['uptaneSim'],
bridge=d('''<p>Lesson 13 refused old images at boot; lesson 3 split keys by role. The update system is where both meet. TS07 (risk 3: an older, genuinely signed but vulnerable version is installed again) and TS08 (risk 3: a compromised update server or signing key pushes tampered updates or freezes updates) are about the path that delivers every fix in this course.</p>'''),
motivation=d('''
<p>Over-the-air updates are how vulnerabilities get fixed in cars on the road. They are also the most powerful attack path there is: whoever controls the update system controls every car at once. Attackers do not need to break the cryptography. They can steal one online signing key; make a server keep offering yesterday's metadata so cars never learn of today's fix (a freeze); offer an old genuine image that reintroduces a hole (a rollback); or combine individually genuine images that were never tested together (mix and match). Meanwhile the update must not leave a car unable to start if power fails halfway.</p>'''),
intuition=d('''
<p><b>Installing safely: <dfn data-term="A/B updates">A/B updates</dfn>.</b> The device keeps two copies (slots) of the system. The update is written to the inactive slot while the car is in use; the only downtime is the reboot into it. If the new slot fails to boot, the device falls back to the old one, which is why the stored rollback index rises only after success (lesson 13).</p>
<p><b>Deciding what to install: <dfn data-term="Uptane">Uptane</dfn>.</b> Uptane is a security framework for vehicle software updates, built on <dfn data-term="TUF">The Update Framework (TUF)</dfn>. It uses two repositories:</p>
<ul><li>The <dfn data-term="Image repository">Image repository</dfn> holds every released image and signed metadata about it. It is controlled mainly by people and changes rarely.</li>
<li>The <dfn data-term="Director repository">Director repository</dfn> tells each vehicle which images to install, signing metadata per vehicle. It is mostly automated and online.</li></ul>
<p>An ECU installs an image only if both repositories agree. Each repository has four roles with their own keys: <b>Root</b> (lists the keys and signature thresholds for all roles), <b>Targets</b> (describes images), <b>Snapshot</b> (the consistent set of current metadata) and <b>Timestamp</b> (short-lived, says "this is the latest"). Metadata expires, version numbers may only increase, and important roles can require several signatures (a threshold).</p>
<p>In a vehicle, a <dfn data-term="primary ECU">primary ECU</dfn> (often the TCU or head unit) downloads and checks metadata for the whole car; <dfn data-term="secondary ECU">secondary ECUs</dfn> receive images from it and check what they can themselves. The standard names two levels: <b>full verification</b>, comparing the Director's metadata with the Image repository's (required on the primary, recommended on secondaries), and <b>partial verification</b>, checking only the Director's Targets metadata, the minimum for a small secondary. Only full verification survives a compromised Director key; the simulator's ECU selector shows the difference. Try each attack against different designs below.</p>'''),
tour=['Switch off every design feature. Which attacks succeed?', 'Turn on <b>ECUs reject versions lower than installed</b>. Which attack stops?', 'Turn on <b>short-lived Timestamp metadata</b>. Why does that stop a freeze?', 'Give the attacker the Director keys. Which feature still protects the car, and why?', 'Give the attacker everything kept on online servers. What is left that they cannot do?'],
selfcheck='Why does Uptane keep two repositories instead of one well-protected server?',
examples=[
 ('Routine: one update cycle', d('''<p>The head unit (primary ECU) sends the Director a signed report of the versions installed on each ECU. The Director answers with metadata for this vehicle: "ECU 7 should install brake-fw 4.2, hash H". The primary downloads Image repository metadata too: Root, Timestamp, Snapshot, Targets, checking signatures against the trusted Root, checking expiry against a secure time source, checking that versions never decrease. It checks that the Director's image matches what the Image repository's Targets metadata lists, downloads the image, checks its hash and passes it to ECU 7, which checks again and installs into its inactive slot.</p>''')),
 ('Edge case: the stolen Director key', d('''<p>An attacker breaks into the Director's online server and can sign any per-vehicle instruction. They tell a vehicle to install a malicious image. The ECU looks up the image in the Image repository's Targets metadata: it is not there, so it is refused. They tell the vehicle to install an older genuine image: the version check refuses it. They can still withhold updates or pick among current genuine images. That is the design goal: one compromised component is not enough.</p>''')),
],
mistakes=d('''One repository with one online key. No expiry on metadata, so freezes go unnoticed. No secure time source on the vehicle. Secondary ECUs that trust the primary blindly. Raising rollback counters before the new image is confirmed. Treating updates as an IT project without the safety review required for each release.'''),
formal=d('''
<p><b>AOSP A/B.</b> A/B updates keep a workable booting system on the disk during an over-the-air update; updates install while the system runs; the only downtime is the reboot. (AOSP's A/B page notes that Virtual A/B, a variant that saves storage, has replaced the legacy scheme.)</p>
<p><b>Uptane Standard 2.1.0.</b> Names attacks including rollback, freeze, mix-and-match, endless data and partial bundle installation. Requires an Image repository and a Director repository. Defines Root, Targets, Snapshot and Timestamp roles; Root metadata lists public keys and the signature threshold for each role. The Image repository is designed to be controlled primarily by human actors and updated infrequently; the Director repository is mostly controlled by automated, online processes. Uptane's first standard was released in 2019 by IEEE-ISTO (as IEEE-ISTO 6100.1.0.0); the project then joined the Linux Foundation's Joint Development Foundation, which publishes the later versions. TUF aims to protect update systems even when repositories or signing keys are compromised.</p>
<p><b>Standards and regulation.</b> ISO 24089:2023 specifies requirements for software update engineering at organisation and project level without prescribing technologies. UN Regulation No. 156 requires a software update management system for vehicle types that permit updates (lesson 27).</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> A/B costs storage (two system copies, less with Virtual A/B) but gives the best UX available: updates install while driving and the car is unavailable only for one reboot. Uptane costs server infrastructure, key ceremonies with several people, and metadata bandwidth (small compared with images). Expiring metadata needs a reliable time source in the vehicle and a plan for cars that sit unused for months. Their first update after a long stop must recover, not fail with "metadata expired" forever.</p>'''),
cells=[
 ex('uptane-ex', 'An ECU\'s install decision',
    '<p>Write <code>decide(director, image_repo, installed_version, now)</code>. <code>director</code> and <code>image_repo</code> map image names to dicts with <code>version</code> and <code>hash</code>; <code>image_repo</code> also has an <code>"_expires"</code> time for its Timestamp metadata. Return a list of the images the ECU will install: each image named by the Director must be listed by the Image repository with the same hash and version, must have a version not lower than <code>installed_version[name]</code> (use 0 if unknown), and nothing is installed at all if the Timestamp metadata has expired (<code>now &gt; image_repo["_expires"]</code>).</p>',
    '''
def decide(director, image_repo, installed_version, now):
    ...
''',
    '''
def decide(director, image_repo, installed_version, now):
    if now > image_repo["_expires"]:
        return []
    ok = []
    for name, d in director.items():
        i = image_repo.get(name)
        if not i or i["hash"] != d["hash"] or i["version"] != d["version"]:
            continue
        if d["version"] < installed_version.get(name, 0):
            continue
        ok.append(name)
    return ok
''',
    '''
IMG = {"_expires": 100, "brake-fw": {"version": 42, "hash": "h42"}, "ivi-os": {"version": 9, "hash": "h9"}}
expect('decide' in globals(), "Define decide(director, image_repo, installed_version, now).")
expect(decide({"brake-fw": {"version": 42, "hash": "h42"}}, IMG, {"brake-fw": 41}, 50) == ["brake-fw"], "Director and Image repository agree, version is newer: install.")
expect(decide({"brake-fw": {"version": 42, "hash": "evil"}}, IMG, {}, 50) == [], "A hash that the Image repository does not list (stolen Director key) must be refused.")
expect(decide({"brake-fw": {"version": 42, "hash": "h42"}}, IMG, {"brake-fw": 43}, 50) == [], "Version 42 is lower than installed 43: rollback, refuse.")
expect(decide({"brake-fw": {"version": 42, "hash": "h42"}}, IMG, {"brake-fw": 41}, 150) == [], "Timestamp metadata expired at 100: possible freeze, install nothing.")
expect(decide({"radio-fw": {"version": 1, "hash": "x"}}, IMG, {}, 50) == [], "An image the Image repository does not know must be refused.")
expect(sorted(decide({"brake-fw": {"version": 42, "hash": "h42"}, "ivi-os": {"version": 9, "hash": "h9"}}, IMG, {}, 50)) == ["brake-fw", "ivi-os"], "Several valid images are all installed.")
''',
    ['Check expiry first and return an empty list if expired.', 'For each Director entry, the Image repository must list the same name, hash and version.', 'Skip it if its version is below <code>installed_version.get(name, 0)</code>.'],
    ('ota-uptane', 'example', 'Edge case: the stolen Director key'),
    ['''
def decide(director, image_repo, installed_version, now):
    return list(director)
''', '''
def decide(director, image_repo, installed_version, now):
    if now > image_repo["_expires"]:
        return []
    return [n for n, d in director.items() if n in image_repo and image_repo[n]["hash"] == d["hash"]]
''', '''
def decide(director, image_repo, installed_version, now):
    return [n for n, d in director.items() if n in image_repo and image_repo[n]["hash"] == d["hash"] and d["version"] >= installed_version.get(n, 0)]
'''], success='Both repositories must agree, versions only go up, and stale metadata installs nothing.'),
],
questions=[
 mc('uptane-q1', 'conceptual', 'An attacker controls the Director repository\'s online keys. Why can they not install a malicious image?',
    ('The Image repository must also list it', 'Two repositories mean one compromise is not enough.'),
    [('Because the Director cannot sign any metadata at all', 'The Director signs per-vehicle metadata; that is its job.', 'If true, the Director would be useless.', ('ota-uptane', 'intuition', 'signing metadata per vehicle')),
     ('The TCU scans for malware', 'Uptane does not rely on content scanning.', 'If true, unknown malware would pass.', ('ota-uptane', 'example', 'it is not there, so it is refused')),
     ('They can; Uptane assumes the Director is never compromised', 'Uptane is designed for compromise resilience.', 'If true, one server break-in would own every car.', ('ota-uptane', 'formal', 'even when repositories or signing keys are compromised'))]),
 mc('uptane-q2', 'conceptual', 'What does short-lived Timestamp metadata defend against?',
    ('A freeze: old metadata keeps being offered', 'Expired metadata is rejected, so staleness becomes visible.'),
    [('Mix-and-match of images from different releases', 'That is handled by the Director signing the exact set per vehicle.', 'If true, expiry would decide which images go together.', ('ota-uptane', 'example', 'Edge case: the stolen Director key')),
     ('Bit-flips in the image during download', 'Image hashes handle integrity.', 'If true, hashes would be unnecessary.', ('ota-uptane', 'example', 'checks its hash')),
     ('Power loss during the installation', 'A/B handles that.', 'If true, metadata could protect against power failure.', ('ota-uptane', 'intuition', 'falls back to the old one'))]),
 mc('uptane-q3', 'tradeoff', 'A car stood unused for six months; its first update attempt fails because metadata expired. What is the right design?',
    ('Fetch fresh metadata and recover; keep the expiry check', 'Expiry stays; the update client must handle long stops gracefully.'),
    [('Disable expiry checks for cars that have been parked a long time', 'An attacker would park the car or fake the parking.', 'If true, freezes would be harmless after a pause.', ('ota-uptane', 'cost', 'must recover')),
     ('Ask the owner to visit a dealer for every expired update', 'That creates friction for a routine case.', 'If true, long parking would always need a workshop.', ('ota-uptane', 'cost', 'a plan for cars that sit unused')),
     ('Make the metadata never expire, so this cannot happen', 'Then freezes go unnoticed.', 'If true, short-lived metadata would serve no purpose.', ('ota-uptane', 'example', 'No expiry on metadata'))]),
 mc('uptane-q4', 'applied', 'What is the main UX benefit of A/B updates for a car?',
    ('It installs while the car is used; one reboot, with fallback', 'Seamless installation and a safe fallback.'),
    [('Updates no longer need signatures, since the slot is checked', 'Signatures and A/B are independent.', 'If true, A/B would replace verified boot.', ('avb', 'intuition', 'vbmeta')),
     ('The car never needs to reboot to switch to the new version', 'One reboot is still needed.', 'If true, the new kernel would load without restarting.', ('ota-uptane', 'intuition', 'the only downtime is the reboot')),
     ('It halves the storage needed compared with a single slot', 'It needs a second copy, so more storage.', 'If true, A/B would be free.', ('ota-uptane', 'cost', 'A/B costs storage'))]),
 num('uptane-n1', 'computational', 'How many metadata roles does each Uptane repository use?',
     4, 0, 'Root, Targets, Snapshot and Timestamp.',
     [(2, 'Two is the number of repositories, not roles.', ('ota-uptane', 'intuition', 'two repositories')),
      (3, 'Do not forget Root, which lists the keys for the others.', ('ota-uptane', 'intuition', 'four roles'))],
     ('See the role list in the intuition section.', ('ota-uptane', 'intuition', 'four roles')), unit='roles'),
 num('uptane-n2', 'computational', 'Root metadata sets a threshold of 3 signatures out of 5 keys for the Targets role. An attacker holds 2 of the 5 keys. How many more keys do they need?',
     1, 0, 'They need 3 signatures; with 2 keys they need 1 more.',
     [(3, 'They already hold 2.', ('pki', 'formal', 'a threshold of required signatures')),
      (0, '2 is below the threshold of 3.', ('pki', 'formal', 'a threshold of required signatures'))],
     ('Threshold minus keys held.', ('ota-uptane', 'intuition', 'a threshold')), unit='keys'),
],
unlocksText=d('''<p>Part 4 is complete. Part 5 is about the organisation behind the car: lesson 22 looks at where the software comes from, and how it is built and tested before it ever reaches the update server.</p>'''),
ahead=None,
))
