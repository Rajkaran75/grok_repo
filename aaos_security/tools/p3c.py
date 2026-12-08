from dsl import *
L = []
# ---------------------------------------------------------------- L14
L.append(lesson(
id='keymint', part='p3', title='Hardware-backed keys and attestation (Keystore, KeyMint, StrongBox)',
summary='Keys that never leave protected hardware, and a signed statement from that hardware about the key and the device\'s boot state that a server can check.',
prereqs=['hw-rot', 'avb'], tara=['TS13', 'TS17'], sources=['aosp-keystore', 'android-keystore-dev', 'aosp-attest', 'aosp-trusty'],
widgets=['attestFlow'],
bridge=d('''<p>Lesson 12 introduced the TEE; lesson 13 the boot state. This lesson connects them for the outside world. TS13 (risk 3: keys read out of the storage chip) needs keys that never exist in readable form. TS17 (risk 2: a cloned or modified head unit pretends to be a genuine vehicle) needs the car maker's servers to tell a genuine, unmodified unit from a copy.</p>'''),
motivation=d('''
<p>A connected car authenticates to its maker's servers for remote unlock, location services and payments. If the credential is a key stored as a file, anyone who copies the file can be that car: a cloned head unit on a bench can call the same services, and the real owner's data goes with it. And even a key that cannot be copied proves nothing about the software using it: a unit with an unlocked bootloader and modified system can still use its genuine key. The server needs two facts: this key cannot be extracted, and the device using it booted genuine software.</p>'''),
intuition=d('''
<p>Android's <dfn data-term="Keystore">Keystore</dfn> lets apps create and use keys without the key material entering the app's memory. Behind it, a <dfn data-term="KeyMint">KeyMint</dfn> implementation in the TEE does the cryptography. KeyMint replaced the older Keymaster interface in Android 12. Optionally, a <dfn data-term="StrongBox">StrongBox</dfn> implementation runs in a separate secure element, a dedicated tamper-resistant chip, which resists physical attacks better than a TEE on the main processor. A key held this way is a <dfn data-term="hardware-backed key">hardware-backed key</dfn>.</p>
<p><dfn data-term="key attestation">Key attestation</dfn> answers the server's two questions. When a key is created, the hardware can produce a certificate chain for its public key. The first certificate carries a record, signed inside the hardware, that says where the key lives (TEE, StrongBox or software), what it may be used for, and the device's root of trust: its verified boot state (Verified, SelfSigned, Unverified, Failed) and whether the bootloader is locked. The rest of the chain leads back to a known attestation root.</p>
<p>To stop someone replaying an old, good attestation from a different moment, the server sends a fresh random <dfn data-term="attestation challenge">attestation challenge</dfn> (a nonce) and the device includes it in the signed record. Try the server's decision with different records below.</p>'''),
tour=['Default record: TEE key, Verified, locked, fresh challenge, good chain. Accept.', 'Set the key to <b>software only</b>. Why should a server that protects remote unlock refuse?', 'Set the boot state to <b>Unverified</b> and untick <b>deviceLocked</b>. What does this tell the server about TS17?', 'Untick <b>fresh challenge</b>. What attack does the challenge stop?', 'Tick <b>require StrongBox</b>. When is that worth the extra hardware?'],
selfcheck='A server checks that the attestation chain verifies, but not the boot state. Which threat is still open?',
examples=[
 ('Routine: enrolling a head unit for remote services', d('''<p>At first connection the server sends a 32-byte random challenge. The vehicle app creates a signing key in Keystore with attestation, including that challenge. It sends the certificate chain. The server checks: the chain verifies up to the expected root; the challenge matches the one just sent; the security level is TEE or StrongBox; the verified boot state is Verified and the device is locked. Only then does it bind the public key to this vehicle account. Later requests are signed with that key, which never leaves the hardware.</p>''')),
 ('Edge case: reused challenge', d('''<p>A server uses a fixed challenge, "AURORA", for every enrolment to save a database lookup. An attacker records one genuine unit's attestation and replays it from a cloned unit. Every other check passes, because the record really was signed by genuine hardware once. The AOSP guidance is explicit: the challenge should be at least 16 bytes and a nonce, because a reused challenge exposes the service to replays of older attestation certificates.</p>''')),
],
mistakes=d('''Accepting software-backed keys for high-value functions. Checking the chain but not the boot state or lock state. Using a fixed or predictable challenge. Pinning the decision to one device model's details instead of to the record's fields. Treating attestation as a one-time event: re-attest after updates that change the boot state.'''),
formal=d('''
<p><b>AOSP and Android developer documentation.</b> Android 12 introduced the KeyMint HAL, replacing Keymaster. StrongBox KeyMint is an implementation backed by a secure element, separate from the TEE. Key attestation (from Android 7.0) shows whether a key pair is hardware-backed, its properties and usage constraints; the attestation record includes a RootOfTrust with the verified boot state and deviceLocked, and includes the caller's challenge. VerifiedBootState values Verified, SelfSigned, Unverified and Failed correspond to GREEN, YELLOW, ORANGE and RED. The challenge should be at least 16 bytes and a nonce.</p>
<p><b>Server decision.</b> accept ⇔ chain verifies to the expected root ∧ challenge = fresh nonce ∧ securityLevel ∈ allowed ∧ verifiedBootState = Verified ∧ deviceLocked.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Hardware-backed keys are slower than keys in memory (milliseconds per operation in a TEE, more in a secure element), so use them for authentication and key wrapping, not for bulk data. StrongBox adds a chip and cost per vehicle; require it where physical attacks matter (keys that unlock or start the car). Attestation adds one round trip at enrolment. The UX risk is false refusals: a strict policy refuses developer and workshop units, so plan a separate, logged path for them instead of weakening the production policy.</p>'''),
cells=[
 ex('keymint-ex', 'The server\'s attestation policy',
    '<p>Write <code>accept(rec, sent_challenge, need_strongbox)</code>. <code>rec</code> is a dict with <code>chain_ok</code>, <code>challenge</code> (bytes), <code>level</code> (<code>"Software"</code>, <code>"TrustedEnvironment"</code> or <code>"StrongBox"</code>), <code>boot_state</code> and <code>locked</code>. Return a list of reasons for refusal; an empty list means accept. Compare challenges with <code>hmac.compare_digest</code>.</p>',
    '''
import hmac
def accept(rec, sent_challenge, need_strongbox):
    reasons = []
    ...
    return reasons
''',
    '''
import hmac
def accept(rec, sent_challenge, need_strongbox):
    reasons = []
    if not rec["chain_ok"]:
        reasons.append("chain")
    if not hmac.compare_digest(rec["challenge"], sent_challenge):
        reasons.append("challenge")
    if rec["level"] == "Software":
        reasons.append("software key")
    if need_strongbox and rec["level"] != "StrongBox":
        reasons.append("needs StrongBox")
    if rec["boot_state"] != "Verified":
        reasons.append("boot state")
    if not rec["locked"]:
        reasons.append("unlocked")
    return reasons
''',
    '''
import os
c = os.urandom(32)
good = dict(chain_ok=True, challenge=c, level="TrustedEnvironment", boot_state="Verified", locked=True)
expect('accept' in globals(), "Define accept(rec, sent_challenge, need_strongbox).")
expect(accept(good, c, False) == [], f"A good TEE record must be accepted (empty list); got {accept(good, c, False)}.")
expect(accept(dict(good, challenge=b"AURORA-AURORA-AURORA"), c, False) != [], "A record with an old or different challenge is a possible replay: refuse.")
expect(accept(dict(good, level="Software"), c, False) != [], "Software-backed keys must be refused.")
expect(accept(dict(good, boot_state="Unverified", locked=False), c, False) != [], "Unverified boot state and unlocked bootloader must be refused.")
expect(accept(dict(good, boot_state="SelfSigned"), c, False) != [], "SelfSigned (YELLOW) is not the manufacturer's root of trust: refuse for this service.")
expect(accept(dict(good, locked=False), c, False) != [], "An unlocked bootloader must be refused even if the state says Verified.")
expect(accept(dict(good, chain_ok=False), c, False) != [], "A chain that does not reach the expected root must be refused.")
expect(accept(good, c, True) != [] and accept(dict(good, level="StrongBox"), c, True) == [], "With need_strongbox, a TEE key is refused and a StrongBox key accepted.")
expect(uses_call('compare_digest', _src), "Compare the challenge with hmac.compare_digest.")
''',
    ['One <code>if</code> per condition, each appending a reason.', 'Challenge: <code>hmac.compare_digest(rec["challenge"], sent_challenge)</code>.', 'Boot state must be exactly <code>"Verified"</code>, and <code>locked</code> must be true; StrongBox only when <code>need_strongbox</code>.'],
    ('keymint', 'formal', 'Server decision'),
    ['''
import hmac
def accept(rec, sent_challenge, need_strongbox):
    return [] if rec["chain_ok"] else ["chain"]
''', '''
import hmac
def accept(rec, sent_challenge, need_strongbox):
    r = []
    if not rec["chain_ok"]: r.append("chain")
    if not hmac.compare_digest(rec["challenge"], sent_challenge): r.append("challenge")
    if rec["level"] == "Software": r.append("software")
    if need_strongbox and rec["level"] != "StrongBox": r.append("sb")
    if rec["boot_state"] not in ("Verified", "SelfSigned", "Unverified"): r.append("boot")
    return r
''', '''
import hmac
def accept(rec, sent_challenge, need_strongbox):
    r = []
    if not rec["chain_ok"]: r.append("chain")
    if rec["level"] == "Software": r.append("software")
    if need_strongbox and rec["level"] != "StrongBox": r.append("sb")
    if rec["boot_state"] != "Verified" or not rec["locked"]: r.append("boot")
    return r
'''], success='Chain, freshness, hardware level and boot state: the four questions a server must ask.'),
],
questions=[
 mc('keymint-q1', 'conceptual', 'What does a StrongBox key add over a TEE-backed key?',
    ('The key lives in a separate, tamper-resistant secure element', 'StrongBox is backed by a dedicated tamper-resistant chip, separate from the main processor\'s TEE.'),
    [('It can be exported from the device for backup and restore', 'Neither TEE nor StrongBox keys are meant to be exported.', 'If true, StrongBox keys would be easier to steal.', ('keymint', 'intuition', 'hardware-backed key')),
     ('It replaces the need for verified boot on the head unit', 'Key protection and boot integrity are separate checks.', 'If true, a modified OS with a StrongBox key would be trustworthy.', ('keymint', 'motivation', 'proves nothing about the software using it')),
     ('It makes key operations faster than keys held in the TEE', 'Secure elements are usually slower.', 'If true, StrongBox would be used for bulk encryption.', ('keymint', 'cost', 'more in a secure element'))]),
 mc('keymint-q2', 'conceptual', 'Why does the server put a fresh random challenge into the attestation request?',
    ('So an old attestation cannot be replayed', 'The signed record must contain the nonce the server just chose.'),
    [('To encrypt the attestation record for transport', 'The challenge is included in the record, not used as a key.', 'If true, a fixed challenge would weaken encryption, not freshness.', ('keymint', 'intuition', 'attestation challenge')),
     ('To identify the app', 'App identity is a separate field.', 'If true, every app would need a different challenge forever.', ('keymint', 'example', 'Edge case: reused challenge')),
     ('It is optional decoration that servers may ignore', 'Without it, replay of old attestations works.', 'If true, a fixed challenge would be safe.', ('keymint', 'example', 'a reused challenge exposes the service'))]),
 mc('keymint-q3', 'tradeoff', 'The remote-unlock service refuses units with unlocked bootloaders, which blocks workshop test units. What is the best fix?',
    ('Keep production strict; give workshops a separate, logged path', 'Weakening the production policy would reopen TS17 for every car.'),
    [('Accept Unverified boot states for everyone, to avoid support calls', 'Then a cloned, modified unit passes.', 'If true, boot state would not matter for impersonation.', ('keymint', 'motivation', 'a cloned head unit on a bench')),
     ('Remove attestation from the service, since workshops need flexibility', 'That removes the only proof of genuine hardware.', 'If true, a key file copy would be as good as a genuine unit.', ('keymint', 'motivation', 'anyone who copies the file can be that car')),
     ('Ask the driver to confirm each unlock with a tap on the screen', 'The problem is workshop enrolment; prompts burden every driver.', 'If true, driver prompts would prove a device is genuine.', ('keymint', 'cost', 'plan a separate, logged path'))]),
 mc('keymint-q4', 'applied', 'Which Android version replaced Keymaster with KeyMint?',
    ('Android 12', 'AOSP: Android 12 introduced the KeyMint HAL, replacing Keymaster.'),
    [('Android 7.0', 'Android 7.0 is when key attestation arrived.', 'If true, attestation and KeyMint would have arrived together.', ('keymint', 'formal', 'from Android 7.0')),
     ('Android 13', 'That is when the VHAL moved to AIDL.', 'If true, the two changes would share a release.', ('aaos-arch', 'intuition', 'From Android 13')),
     ('Android 8.0', 'Android 8.0 brought Treble and the verified-boot reference implementation, not KeyMint.', 'If true, KeyMint would be older than it is.', ('hw-rot', 'formal', 'from Android 8.0'))]),
 num('keymint-n1', 'recall', 'AOSP guidance says an attestation challenge should be at least how many bytes long?',
     16, 0, 'At least 16 bytes, and a nonce.',
     [(32, 'Our example uses 32, which is fine, but the minimum given is smaller.', ('keymint', 'example', 'at least 16 bytes')),
      (128, 'That would be bits for a 16-byte value; the guidance is in bytes.', ('keymint', 'example', 'at least 16 bytes'))],
     ('See the edge-case example.', ('keymint', 'example', 'at least 16 bytes')), unit='bytes'),
 num('keymint-n2', 'computational', 'A record has security level TrustedEnvironment, boot state SelfSigned, deviceLocked true, a fresh challenge and a good chain. The service requires StrongBox. How many reasons for refusal does the course\'s policy give?',
     2, 0, 'Two: StrongBox is required but the key is in the TEE, and SelfSigned is not Verified.',
     [(1, 'Count both the StrongBox requirement and the boot state.', ('keymint', 'formal', 'Server decision')),
      (0, 'SelfSigned is not Verified, and the service requires StrongBox.', ('keymint', 'formal', 'Server decision'))],
     ('Go through the server decision condition by condition.', ('keymint', 'formal', 'Server decision')), unit='reasons'),
],
unlocksText=d('''<p>Keys protect individual credentials. Lesson 15 uses the same hardware to protect everything a driver stores on the head unit, and to separate drivers who share one car.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L15
L.append(lesson(
id='data-users', part='p3', title='Encryption at rest, multiple users and resale',
summary='Each driver\'s data is encrypted with keys tied to that profile; guests are temporary; and a car changing hands must not hand over the last owner\'s life.',
prereqs=['keymint', 'sandbox'], tara=['TS12', 'TS13'], sources=['aosp-fbe', 'aosp-multiuser', 'aosp-keystore'],
widgets=['userData'],
bridge=d('''<p>Lesson 14 kept keys inside hardware. Here those keys protect files. TS12 (risk 3: a previous driver's personal data remains after rental or resale) and TS13 (keys or data read from the storage chip) are about data at rest, and about the fact that a car, unlike a phone, is routinely shared and resold.</p>'''),
motivation=d('''
<p>A phone usually has one owner. A car has a household of drivers, the occasional friend, a valet, a rental customer every few days, and a new owner every few years. The head unit collects contacts and call history from paired phones, frequent destinations, voice requests and account logins. If one profile can see another's data, or the data survives a sale, the car leaks private lives at scale, often to strangers. And a storage chip removed from a scrapped head unit should reveal nothing.</p>'''),
intuition=d('''
<p><dfn data-term="FBE">File-based encryption (FBE)</dfn> encrypts files with keys that can be unlocked independently, per user. All devices launching with Android 10 or higher must use it. Each user has two storage areas:</p>
<ul><li><dfn data-term="CE storage">Credential encrypted (CE) storage</dfn>: the default, available only after that user has unlocked (for example by the user signing in to their profile).</li>
<li><dfn data-term="DE storage">Device encrypted (DE) storage</dfn>: available as soon as the device has booted, during <dfn data-term="Direct Boot">Direct Boot</dfn> (the state before any user unlocks). Only data needed early, such as alarm settings, belongs here.</li></ul>
<p>The keys are protected by the hardware from lessons 12 to 14, so a storage chip read on a bench yields only ciphertext.</p>
<p>AAOS runs system services in a <dfn data-term="headless system user">headless system user</dfn>, which no person uses directly. Every person gets their own secondary user profile, with its own storage and keys. One <dfn data-term="guest user">guest user</dfn> can exist at a time; by default it cannot install apps, add or remove accounts or factory reset the device, and by default it is ephemeral: its data is deleted when the guest session ends. <dfn data-term="factory reset">Factory reset</dfn> deletes all users and the keys for their data, which makes the old ciphertext unreadable. Try each action below and see what stays.</p>'''),
tour=['<b>Switch user</b> from Driver to Passenger. Is anything deleted? What can the passenger see?', '<b>End the guest session</b>. What happens to the guest\'s data?', '<b>Remove a user</b>. What happens to that user\'s CE and DE files?', '<b>Factory reset</b>. Why is deleting the keys as good as deleting the data?'],
selfcheck='A rental company wants the next customer to find no trace of the last one, but keep its own fleet settings. Which mechanisms do they need?',
examples=[
 ('Routine: a rental hand-over', d('''<p>Customers drive as the guest user; fleet settings live in the system image and in an administrator profile the customer cannot use. At return, the guest session ends and the ephemeral guest is wiped. Paired phones, contacts and destinations went into the guest's storage, so they are gone. The next customer starts clean. No full factory reset is needed between rentals, which saves several minutes per hand-over.</p>''')),
 ('Edge case: data in the wrong storage area', d('''<p>A supplier's media app stores the last-played playlist and the user's streaming login token in DE storage "so music starts faster". DE is available before the user unlocks, and it is protected only by device-bound keys, not by the user's credential. Anyone who starts the car before the driver has unlocked their profile can reach that token. The fix: keep secrets in CE; put only non-sensitive early-start data in DE.</p>''')),
],
mistakes=d('''Storing personal data or tokens in DE storage. Using one shared profile for all drivers. Letting guests install apps or add accounts. Relying on "delete my data" menus that miss caches or paired-phone data instead of removing the user or resetting. Forgetting the scrapyard: a removed storage chip must reveal nothing.'''),
formal=d('''
<p><b>AOSP.</b> FBE allows files to be encrypted with different keys that can be unlocked independently; devices launching with Android 10 or higher must use FBE. Each user has CE storage (available after the user unlocks) and DE storage (available during Direct Boot and after). AAOS uses a headless system user that hosts system services and is not used directly; regular users are secondary users. Only one guest user can exist at a time; by default the guest cannot factory reset, delete other users, add or remove accounts or install apps, and by default it is ephemeral.</p>
<p><b>Rule.</b> accessible(file) ⇔ file.user = current user ∧ (file.class = DE ∨ user unlocked). Erasure of user u ⇔ deletion of u's keys (crypto-erase): the ciphertext may remain but cannot be decrypted.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> FBE costs a little CPU on modern hardware, which usually has inline encryption support. The UX costs are design questions. Features that must work before a driver unlocks (for example a welcome chime, or the last audio source) must use only DE data, so separate "what is needed early" from "what is personal". Profiles must be quick to switch, or drivers share one. Ephemeral guests lose their settings on purpose, so offer a quick re-pair of the phone. A factory reset at resale must be easy to trigger from the car and from the dealer tool, or it will not happen.</p>'''),
cells=[
 ex('users-ex', 'Who can read which file?',
    '<p>Write <code>can_access(current_user, unlocked, file)</code>. <code>file</code> is a dict with <code>user</code> and <code>cls</code> (<code>"CE"</code> or <code>"DE"</code>). <code>unlocked</code> is the set of users who have unlocked since boot. A user may read only their own files; DE files are available after boot, CE files only after that user has unlocked.</p>',
    '''
def can_access(current_user, unlocked, file):
    ...
''',
    '''
def can_access(current_user, unlocked, file):
    if file["user"] != current_user:
        return False
    return file["cls"] == "DE" or current_user in unlocked
''',
    '''
expect('can_access' in globals(), "Define can_access(current_user, unlocked, file).")
expect(can_access("driver", {"driver"}, {"user": "driver", "cls": "CE"}) is True, "An unlocked user can read their own CE files.")
expect(can_access("driver", set(), {"user": "driver", "cls": "CE"}) is False, "Before the driver unlocks, CE storage is not available.")
expect(can_access("driver", set(), {"user": "driver", "cls": "DE"}) is True, "DE storage is available during Direct Boot.")
expect(can_access("passenger", {"driver", "passenger"}, {"user": "driver", "cls": "CE"}) is False, "No user can read another user's files, even if both are unlocked.")
expect(can_access("guest", {"guest"}, {"user": "driver", "cls": "DE"}) is False, "The guest cannot read the driver's DE files either.")
''',
    ['First rule: a file of another user is never accessible.', 'DE is available whenever its owner is the current user.', 'CE additionally needs <code>current_user in unlocked</code>.'],
    ('data-users', 'formal', 'accessible(file)'),
    ['''
def can_access(current_user, unlocked, file):
    return file["cls"] == "DE" or file["user"] in unlocked
''', '''
def can_access(current_user, unlocked, file):
    return file["user"] == current_user
''', '''
def can_access(current_user, unlocked, file):
    if file["user"] != current_user:
        return False
    return current_user in unlocked
'''], success='Per-user keys, and the CE/DE split by when data is needed.'),
],
questions=[
 mc('users-q1', 'conceptual', 'What is available before any driver has unlocked their profile after a restart?',
    ('Only DE storage; CE storage stays locked', 'DE is designed for data needed early; CE requires the user\'s unlock.'),
    [('Everything, because the device itself has been unlocked by booting', 'CE storage is keyed to the user\'s credential.', 'If true, CE and DE would be the same.', ('data-users', 'intuition', 'available only after that user has unlocked')),
     ('Nothing at all, not even the system services that need settings', 'System services run in the headless system user and DE data is available.', 'If true, the head unit could not start.', ('data-users', 'intuition', 'headless system user')),
     ("The guest's CE storage", 'The guest has to unlock like any user.', 'If true, guests would have special access.', ('data-users', 'intuition', 'guest user'))]),
 mc('users-q2', 'conceptual', 'Why does deleting a user\'s keys count as deleting their data?',
    ('The files are encrypted with those keys, so they become unreadable', 'Crypto-erase: destroying keys makes data unrecoverable even if bits remain.'),
    [('Because deleting the keys also overwrites every file on the storage chip', 'Overwriting is not required; that is the point.', 'If true, crypto-erase would be as slow as overwriting.', ('data-users', 'formal', 'crypto-erase')),
     ('It does not; data must always be overwritten block by block', 'With strong encryption and destroyed keys, overwriting adds nothing.', 'If true, FBE would not help at resale.', ('data-users', 'intuition', 'makes the old ciphertext unreadable')),
     ('Because the guest user owns all of the keys on the device', 'Each user has their own keys.', 'If true, removing the guest would erase everyone.', ('data-users', 'intuition', 'with its own storage and keys'))]),
 mc('users-q3', 'tradeoff', 'Product wants the driver\'s streaming account to start playing before they unlock their profile. What is the best design?',
    ('Keep the token in CE; play non-personal audio from DE', 'Fast start and protected secrets can coexist if early data is non-sensitive.'),
    [('Move the login token to DE storage so it is available at boot', 'DE is reachable before the user\'s credential protects anything.', 'If true, DE would be as private as CE.', ('data-users', 'example', 'Edge case: data in the wrong storage area')),
     ('Disable FBE for media apps so they can start immediately', 'That removes protection from all media data, including at the scrapyard.', 'If true, unencrypted storage would be acceptable for tokens.', ('data-users', 'intuition', 'yields only ciphertext')),
     ('Refuse any audio at all until the driver unlocks the profile', 'Silent starts annoy drivers for no security gain.', 'If true, playing the radio before unlock would leak data.', ('data-users', 'cost', 'separate "what is needed early" from "what is personal"'))]),
 mc('users-q4', 'applied', 'Which configuration best fits a rental fleet?',
    ('An ephemeral guest per rental, and a factory reset at resale', 'Ephemeral guests clean up between customers; a factory reset handles the change of owner.'),
    [('One shared profile for all customers, cleared by a "delete my data" menu', 'Menus miss caches and paired-phone data, and customers forget.', 'If true, every customer would clean up reliably.', ('data-users', 'example', 'Relying on "delete my data" menus')),
     ('Give each customer a permanent profile that is never removed', 'Profiles accumulate every customer\'s data.', 'If true, old customers\' data would vanish on its own.', ('data-users', 'example', 'Routine: a rental hand-over')),
     ('Factory reset after every rental, including all the fleet settings', 'It works but costs minutes per hand-over and loses fleet setup; the ephemeral guest is cheaper.', 'If true, there would be no cheaper option.', ('data-users', 'example', 'No full factory reset is needed between rentals'))]),
 num('users-n1', 'computational', 'How many guest users can exist on an AAOS device at the same time?',
     1, 0, 'Only one guest user can be defined at a time.',
     [(0, 'AAOS does provide a guest user.', ('data-users', 'intuition', 'One guest user can exist at a time')), (2, 'Only one guest can be defined at a time.', ('data-users', 'intuition', 'One guest user can exist at a time'))],
     ('See the multi-user description.', ('data-users', 'intuition', 'One guest user can exist at a time')), unit='guest users'),
 num('users-n2', 'recall', 'Devices launching with which Android version or higher are required to use file-based encryption?',
     10, 0, 'All devices launching with Android 10 or higher must use FBE.',
     [(7, 'Android 7.0 introduced FBE; the requirement came later.', ('data-users', 'formal', 'devices launching with Android 10 or higher must use FBE'))],
     ('See the formal section.', ('data-users', 'formal', 'devices launching with Android 10 or higher must use FBE')), unit='(Android version)'),
],
unlocksText=d('''<p>So far the attacker came through software. Lesson 16 covers the people with a screwdriver or a workshop tool: debug connectors on the board, and the diagnostic services every ECU offers.</p>'''),
ahead=None,
))
