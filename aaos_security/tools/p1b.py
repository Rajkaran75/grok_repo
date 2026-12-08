from dsl import *
L = []
# ---------------------------------------------------------------- L2
L.append(lesson(
id='foundations', part='p1', title='Security foundations: goals, keys and tags',
summary='What "secure" means for a message (secret, unchanged, genuine, new) and which tool gives which guarantee: hashes, MACs, signatures and encryption.',
prereqs=['why'], tara=[], sources=['nist-fips198', 'nist-80038b', 'autosar-secoc', 'pyodide-pkgs'],
widgets=['primitiveLab'],
bridge=d('''<p>Lesson 1 showed controls such as "accept only firmware signed by the manufacturer" and "an allowlist of messages". Each of those quietly assumes you can tell whether data is genuine and unchanged. This lesson makes that precise, because every later control (verified boot, secure updates, protected CAN messages, attestation) is built from the same four or five tools.</p>'''),
motivation=d('''
<p>On a classic CAN bus a message has no sender field anyone can check. The brake ECU cannot tell a message from the gateway apart from one forged by a compromised head unit. Firmware files are similar: a file is just bytes, and if the receiving chip does not check where they came from, whoever delivers the bytes decides what runs. In the Jeep chain, the bridge chip accepted modified firmware because nothing checked who had produced it.</p>
<p>Engineers often reach for the wrong tool here. A checksum or a plain hash detects accidental corruption, but an attacker can recompute it. Encryption hides content, but does not by itself stop someone changing it. To pick correctly you need names for the goals and a clear picture of what each tool guarantees, against whom.</p>'''),
intuition=d('''
<p>Security goals for data are usually stated as <dfn data-term="confidentiality">confidentiality</dfn> (only the intended parties can read it), <dfn data-term="integrity">integrity</dfn> (it has not been changed) and <dfn data-term="availability">availability</dfn> (it is there when needed): together, the CIA triad. For a car two more matter just as much: <dfn data-term="authenticity">authenticity</dfn> (it really came from who it claims) and <dfn data-term="freshness">freshness</dfn> (it is new, not an old copy played again). Sending an old, genuine message again to trigger the same effect is a <dfn data-term="replay attack">replay attack</dfn>.</p>
<p>The tools:</p>
<ul>
<li>A <dfn data-term="hash function">hash function</dfn> such as SHA-256 maps any input to a fixed-size fingerprint (32 bytes for SHA-256). Changing one bit changes the fingerprint completely. It has <b>no key</b>, so anyone can compute it, including an attacker who has just changed the message.</li>
<li>A <dfn data-term="message authentication code">message authentication code (MAC)</dfn> is a fingerprint that needs a secret key. Only holders of that key can compute a valid tag. <dfn data-term="HMAC">HMAC</dfn> builds a MAC from a hash function; <dfn data-term="CMAC">CMAC</dfn> builds one from a block cipher such as AES. Because sender and receiver share the same key, this is <dfn data-term="symmetric cryptography">symmetric cryptography</dfn>.</li>
<li>A <dfn data-term="digital signature">digital signature</dfn> uses a key pair: a <dfn data-term="private key">private key</dfn> that only the signer holds, and a <dfn data-term="public key">public key</dfn> that anyone may hold to verify. This is <dfn data-term="asymmetric cryptography">asymmetric (public-key) cryptography</dfn>. A verifier cannot forge, which a MAC key holder can.</li>
<li>Encryption gives confidentiality. <dfn data-term="authenticated encryption">Authenticated encryption</dfn> (for example AES-GCM) gives confidentiality and integrity together and is the normal choice when you need both.</li>
</ul>
<p>None of these tools gives freshness on its own. For that the receiver must check something that changes: a counter, a timestamp, or a <dfn data-term="nonce">nonce</dfn> (a value used once, often a random challenge). Try each tool against each attacker below.</p>'''),
tour=['Pick <b>Message + SHA-256 hash</b> and the <b>tamper</b> attacker. Why does the forged message pass?', 'Switch to <b>HMAC</b>. What does the attacker now lack?', 'Keep HMAC and choose the <b>replay</b> attacker. Which goal is missing, and what would provide it?', 'Choose the <b>key-holding insider</b> with HMAC, then with a digital signature. Why do they differ?', 'Choose <b>Encrypted only</b> with the tamper attacker. Why is secrecy not the same as integrity?'],
selfcheck='A firmware file must be checked by thousands of cars, and none of them should be able to produce a valid file themselves. Which tool fits, and why not a MAC?',
examples=[
 ('Routine: choosing a tool for each job', d('''<p><b>Door-unlock command on an internal bus</b>, both ends inside the car, tight on time and bytes: a MAC with a shared key plus a counter for freshness. A MAC is cheap to compute, and both ends are trusted to hold the key.</p><p><b>Firmware image checked by every car of a model</b>: a digital signature. Every car holds only the public key. If one car is taken apart and its public key read out, the attacker still cannot sign new firmware.</p><p><b>Contacts synced to the manufacturer's server</b>: authenticated encryption, because they must be both secret and unchanged.</p>''')),
 ('Edge case: the comparison that leaks', d('''<p>A receiver computes the expected tag and compares it with the received tag using an ordinary equality test that stops at the first differing byte. An attacker who can measure response times learns how many leading bytes were right and can guess the tag byte by byte instead of all at once. The fix is a <dfn data-term="constant-time comparison">constant-time comparison</dfn>, which always examines every byte: in Python, <code>hmac.compare_digest</code>. The cryptography was sound; the glue code broke it. This is why the labs in this course always compare tags with <code>compare_digest</code>.</p>''')),
],
mistakes=d('''Using a plain hash or CRC as "authentication". Encrypting without integrity and assuming changes would be noticed. Forgetting freshness, so a perfectly authenticated message can be replayed. Comparing tags with <code>==</code>. Writing a real key into source code: in these labs, keys in code are always marked as demo keys.'''),
formal=d('''
<p><b>HMAC</b> is specified in FIPS 198-1 as a keyed-hash MAC. <b>CMAC</b> is specified in NIST SP 800-38B as a block-cipher-based MAC; AUTOSAR's secure onboard communication uses MACs such as CMAC (lesson 19). A signature scheme has three operations: generate a key pair, sign with the private key, verify with the public key. Security means that without the private key nobody can produce a new message-signature pair that verifies, even after seeing many valid ones.</p>
<table class="tbl"><tr><th>Tool</th><th>Integrity vs attacker</th><th>Authenticity</th><th>Confidentiality</th><th>Freshness</th><th>Who can create</th></tr>
<tr><td>Hash</td><td>no</td><td>no</td><td>no</td><td>no</td><td>anyone</td></tr>
<tr><td>MAC (HMAC, CMAC)</td><td>yes</td><td>yes, among key holders</td><td>no</td><td>no</td><td>every key holder</td></tr>
<tr><td>Signature</td><td>yes</td><td>yes, to one signer</td><td>no</td><td>no</td><td>private-key holder only</td></tr>
<tr><td>Authenticated encryption</td><td>yes</td><td>yes, among key holders</td><td>yes</td><td>no</td><td>every key holder</td></tr></table>
<p>Freshness always needs an extra input the receiver checks: a counter that must increase, a time window, or a nonce it chose itself.</p>'''),
cost=None,
cells=[
 demo('A hash does not stop a tamperer; a MAC does', '''
import hashlib, hmac
msg = b"set fan speed 2"
digest = hashlib.sha256(msg).hexdigest()
forged = b"unlock all doors"
print("attacker recomputes the hash:", hashlib.sha256(forged).hexdigest()[:16], "... receiver accepts")

key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")  # demo key only: real keys never live in source code
tag = hmac.new(key, msg, "sha256").digest()
guess = hmac.new(b"wrong key", forged, "sha256").digest()
print("tag length in bytes:", len(tag))
print("forged tag accepted?", hmac.compare_digest(guess, hmac.new(key, forged, "sha256").digest()))
''', predict='How many bytes long is an HMAC-SHA256 tag?'),
 demo('A signature: verify with the public key, sign only with the private key', '''
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature
signer = Ed25519PrivateKey.generate()          # fresh random key each run (demo)
public = signer.public_key()
image = b"firmware v2.1"
sig = signer.sign(image)
public.verify(sig, image); print("genuine image verifies")
try:
    public.verify(sig, b"firmware v2.1 + backdoor")
except InvalidSignature:
    print("changed image rejected")
'''),
 ex('foundations-ex', 'Verify a MAC tag the safe way',
    '<p>Write <code>verify(key, msg, tag)</code> that returns <code>True</code> only if <code>tag</code> is the HMAC-SHA256 of <code>msg</code> under <code>key</code>. Compare in constant time.</p>',
    '''
import hmac, hashlib
def verify(key, msg, tag):
    ...
''',
    '''
import hmac, hashlib
def verify(key, msg, tag):
    expected = hmac.new(key, msg, hashlib.sha256).digest()
    return hmac.compare_digest(expected, tag)
''',
    '''
import hmac, hashlib
expect('verify' in globals(), "Define a function called verify(key, msg, tag).")
k = bytes(range(16))  # demo key
m = b"lock doors"
good = hmac.new(k, m, hashlib.sha256).digest()
expect(verify(k, m, good) is True, "A correct tag must be accepted (return True).")
expect(verify(k, b"unlock doors", good) is False, "A tag for a different message must be rejected.")
expect(verify(b"other key 123456", m, good) is False, "A tag made with a different key must be rejected: your check must use the key.")
expect(verify(k, m, hashlib.sha256(m).digest()) is False, "A plain SHA-256 hash is not a valid tag: anyone can compute it.")
expect(uses_call('compare_digest', _src), "Compare tags with hmac.compare_digest, not ==, so the comparison takes the same time whatever the input.")
''',
    ['Compute the expected tag with <code>hmac.new(key, msg, hashlib.sha256).digest()</code>.', 'Do not compare with <code>==</code>; it can stop at the first differing byte.', '<code>return hmac.compare_digest(expected, tag)</code>'],
    ('foundations', 'example', 'constant-time comparison'),
    ['''
import hmac, hashlib
def verify(key, msg, tag):
    return hmac.new(key, msg, hashlib.sha256).digest() == tag
''', '''
import hmac, hashlib
def verify(key, msg, tag):
    return hmac.compare_digest(hashlib.sha256(msg).digest(), tag)
''', '''
import hmac, hashlib
def verify(key, msg, tag):
    return True
'''], success='Correct tool, correct key use, constant-time comparison.'),
],
questions=[
 mc('foundations-q1', 'conceptual', 'An attacker can change a message on the wire. The receiver checks a SHA-256 hash sent with the message. Why does this not detect the attack?',
    ('The hash needs no key, so the attacker recomputes it', 'Anyone can compute a hash. Protection against a deliberate change needs a key the attacker lacks (a MAC) or a private key (a signature).'),
    [('SHA-256 is too short; a 512-bit hash would stop the attacker', 'Length is not the issue; any keyless function can be recomputed.', 'If true, SHA-512 alone would authenticate messages, but the attacker can recompute it just as easily.', ('foundations', 'intuition', 'It has <b>no key</b>')),
     ('The attacker can reverse the hash to recover and edit the original', 'Hashes are not reversible in practice; the attacker does not need to reverse anything.', 'If true, hashes would leak their input, and password storage would be pointless.', ('foundations', 'intuition', 'fixed-size fingerprint')),
     ('Hashes only work when the message is encrypted first', 'Encryption and hashing are independent; neither alone stops a deliberate change.', 'If true, encrypting would make the hash a MAC, but it still has no secret in its computation.', ('foundations', 'formal', 'Freshness always needs an extra input'))]),
 mc('foundations-q2', 'conceptual', 'A door-unlock command is protected by a valid HMAC. An attacker records it and sends the identical bytes an hour later. What stops this?',
    ('A freshness check, such as a rising counter', 'The copy carries a valid tag, so integrity and authenticity checks pass. Freshness is a separate goal.'),
    [('The HMAC itself, because tags expire after a few seconds', 'A tag is a function of key and message only. Nothing in it expires.', 'If true, MACs would provide freshness by themselves, and the table in this lesson would show "yes" in that column.', ('foundations', 'formal', 'Freshness always needs an extra input')),
     ('Encrypting the command, so the attacker cannot read it', 'The attacker does not need to read it; they replay the bytes as they are.', 'If true, replaying an encrypted message would fail, but the receiver decrypts it to the same valid command.', ('foundations', 'intuition', 'replay attack')),
     ('Nothing; every MAC allows replay', 'A counter or challenge, checked together with the MAC, does stop it.', 'If true, no protocol could ever resist replay, yet counters and nonces are standard practice.', ('foundations', 'intuition', 'counter, a timestamp'))]),
 mc('foundations-q3', 'applied', 'Every car of a model must verify firmware, but no car must be able to create valid firmware. Which tool fits?',
    ('A digital signature: cars hold the public key only', 'Verification needs only the public key, so reading it out of one car does not let anyone sign.'),
    [('An HMAC with a key stored in every car', 'Every car holding the MAC key could also create valid tags.', 'If true, a key that lets you check would not let you create, but with a MAC it is the same key.', ('foundations', 'example', 'If one car is taken apart')),
     ('SHA-256 of the firmware, published on the manufacturer\'s website', 'A published hash helps only if the hash itself arrives authenticated; anyone can compute one for a modified file.', 'If true, a keyless fingerprint would prove who produced the file.', ('foundations', 'formal', 'Who can create')),
     ('AES-GCM encryption of the firmware with a fleet-wide key', 'Anyone with the fleet key, which every car holds, can create a valid encrypted file.', 'If true, shared-key encryption would separate checking from creating, which it does not.', ('foundations', 'formal', 'every key holder'))]),
 mc('foundations-q4', 'applied', 'Code review finds <code>if computed_tag == received_tag:</code> in a receiver. What is the right comment?',
    ('Use hmac.compare_digest: == can leak how many bytes matched', 'An early-exit comparison lets an attacker who can time responses guess the tag byte by byte.'),
    [('Fine: the tag is already secret, so the comparison cannot leak anything', 'The leak is how long the comparison takes, not the value.', 'If true, timing would never reveal secrets, yet early-exit comparisons are a known weakness.', ('foundations', 'example', 'measure response times')),
     ('Replace the tag with a SHA-256 hash so no comparison is needed', 'A hash would remove the key and with it all protection.', 'If true, removing the secret would make the check safer.', ('foundations', 'intuition', 'It has <b>no key</b>')),
     ('Compare only the first four bytes to save time on every frame', 'Truncating the comparison makes guessing far easier.', 'If true, checking less of the tag would be as strong as checking all of it.', ('foundations', 'example', 'always examines every byte'))]),
 num('foundations-n1', 'computational', 'How many bytes long is an HMAC-SHA256 tag (untruncated)?',
     32, 0, 'SHA-256 produces 256 bits = 32 bytes, and HMAC-SHA256 tags have the same length.',
     [(256, 'That is the length in bits. Divide by 8 for bytes.', ('foundations', 'intuition', '32 bytes for SHA-256')),
      (64, 'That is the hex-string length (two characters per byte) or SHA-256\'s internal block size, not the tag length.', ('foundations', 'intuition', '32 bytes for SHA-256'))],
     ('Run the first Python demo: it prints the tag length.', ('foundations', 'intuition', '32 bytes for SHA-256')), unit='bytes', placeholder='e.g. 16'),
 num('foundations-n2', 'computational', 'An attacker submits one random guess for a 32-bit tag. What is the probability that the guess is accepted? (You can type it as a power of two, such as 2^-10.)',
     2**-32, 1e-15, 'There are 2<sup>32</sup> possible tags and exactly one is right: probability 2<sup>-32</sup>, about 2.3 × 10<sup>-10</sup>.',
     [(2**-31, 'Each extra bit halves the chance. For 32 bits it is 2^-32.', ('foundations', 'example', 'guess the tag byte by byte')),
      (1/32, 'That treats the tag as having 32 possible values; it has 2^32.', ('foundations', 'example', 'guess the tag byte by byte'))],
     ('Count how many different 32-bit values exist, then take one over that.', ('foundations', 'example', 'guess the tag byte by byte')), placeholder='e.g. 2^-16'),
],
unlocksText=d('''<p>A signature is only useful if the verifier holds the right public key. Lesson 3 asks how a car learns which public keys to trust, and how keys are created, stored, replaced and retired.</p>'''),
ahead=None,
))
# ---------------------------------------------------------------- L3
L.append(lesson(
id='pki', part='p1', title='Certificates, trust chains and the key lifecycle',
summary='How a device decides which public keys to trust, why a certificate chain must end at a trust anchor, and what happens to keys from birth to retirement.',
prereqs=['foundations'], tara=[], sources=['uptane-std', 'tuf', 'aosp-attest', 'autosar-dcm', 'nist-fips198'],
widgets=['certChain'],
bridge=d('''<p>Lesson 2 showed that a digital signature proves who signed, but only to someone who already holds the signer's genuine public key. A car talks to many signers: the manufacturer's update service, workshop tools, other ECUs. This lesson explains how those public keys are vouched for and managed, which later lessons on boot, attestation, diagnostics and updates all rely on.</p>'''),
motivation=d('''
<p>Suppose a workshop tool presents a public key and says "I am an authorised tester". Anyone can generate a key pair and say that. What the car needs is evidence from someone it already trusts. On the web this is how browsers trust websites. In vehicles, the same mechanism appears in certificate-based authentication of workshop tools, in proofs that an app's key lives in protected hardware, and in software update systems that separate keys by role so that stealing one is not enough. Getting the chain-checking logic wrong is a classic failure: accepting an expired certificate, a certificate from an issuer that was never allowed to issue, or a chain that ends at a key nobody configured as trusted.</p>'''),
intuition=d('''
<p>A <dfn data-term="certificate">certificate</dfn> is a small signed document: "the public key P belongs to subject S, valid until date D, allowed to do X", signed by an issuer. An issuer trusted to sign certificates is a <dfn data-term="certificate authority">certificate authority (CA)</dfn>.</p>
<p>Certificates form a <dfn data-term="certificate chain">certificate chain</dfn>: a workshop tool's certificate is signed by an intermediate CA, whose certificate is signed by a root CA. The device checks each link, and the chain must end at a <dfn data-term="trust anchor">trust anchor</dfn>, a root public key stored in the device in a way an attacker cannot change (lesson 12 shows where). Everything rests on the anchor.</p>
<p>At each link the verifier checks: the signature verifies with the issuer's public key; the certificate is within its validity dates; it has not been revoked (<dfn data-term="revocation">revocation</dfn> is the issuer withdrawing a certificate before it expires, for example after a key leak); every certificate except the leaf is allowed to act as a CA; and each certificate names as issuer the next certificate in the chain.</p>
<p>Keys also have a life: generated (ideally inside protected hardware, so they never exist in readable form), distributed, used, rotated (<dfn data-term="key rotation">key rotation</dfn> replaces a key on a schedule or after suspicion), revoked and destroyed. That whole path is the <dfn data-term="key lifecycle">key lifecycle</dfn>. Signing keys for a fleet belong in a <dfn data-term="hardware security module">hardware security module (HSM)</dfn>, a tamper-resistant box that performs signatures without ever releasing the private key.</p>'''),
tour=['Validate the default chain: tool certificate ← intermediate ← root. It passes. Read the reason.', 'Mark the intermediate as <b>expired</b>. Which link fails?', 'Undo, then mark the intermediate as <b>not a CA</b>. Why must an issuer be explicitly allowed to issue?', 'Remove the root from the device\'s trust anchors. Every signature still verifies; why is the chain still rejected?', 'Mark the tool certificate as revoked. Who would revoke it, and why?'],
selfcheck='Every signature in a chain verifies. Name two other reasons the chain can still be rejected.',
examples=[
 ('Routine: walking a three-link chain', d('''<p>Chain: <i>Tester-17</i> (issued by <i>Workshop-CA</i>) → <i>Workshop-CA</i> (issued by <i>OEM-Root</i>) → <i>OEM-Root</i>. The device stores <i>OEM-Root</i> as a trust anchor.</p><ol><li>Tester-17: signature verifies with Workshop-CA's key, valid today, not revoked, names Workshop-CA as issuer, and the next certificate is Workshop-CA. ✓</li><li>Workshop-CA: verifies with OEM-Root's key, valid, not revoked, marked as a CA. ✓</li><li>OEM-Root: is a trust anchor on this device. ✓</li></ol><p>Accept. The tool is now authenticated; what it may do (authorisation) is a separate decision, usually encoded as roles in the certificate.</p>''')),
 ('Edge case: the self-made root', d('''<p>An attacker builds a perfect-looking chain: every signature verifies, all dates are fine. But their chain ends at <i>Attacker-Root</i>, which the device never stored. The validation fails at the last step. This is the single most important check. Code that "verifies the chain" but takes the root from the chain itself has checked only that the attacker is consistent.</p>''')),
],
mistakes=d('''Trusting the root certificate that arrives with the chain instead of the one stored in the device. Skipping expiry or revocation checks "because the car's clock may be wrong" without a deliberate alternative (such as freshness from a trusted time source). Using one key for everything, so a single leak breaks every function. Leaving fleet signing keys on a build server instead of in an HSM.'''),
formal=d('''
<p><b>Chain validation, stated generally.</b> A chain c<sub>0</sub>…c<sub>n</sub> (leaf first) is valid at time t for trust-anchor set A if, for every i: the signature on c<sub>i</sub> verifies with the public key of c<sub>i+1</sub> (or of the anchor, for the last); t is within c<sub>i</sub>'s validity period; c<sub>i</sub> is not revoked; c<sub>i</sub> is permitted to issue if i &gt; 0; and the chain terminates in A. Real systems use the X.509 format and add constraints such as permitted key usages.</p>
<p><b>Separating keys by role.</b> Secure software-update designs (lesson 21) give distinct jobs (for example "approve which images exist" and "say what is current") their own keys and require a threshold of required signatures (a minimum number of separate keys that must each sign before metadata counts as valid) for the most powerful role, kept offline, so that stealing one online key is not enough to install malicious software. Android can return a certificate chain that proves to a server where a key lives (lesson 14), and the server validates it to a known root. Workshop tools can authenticate to ECUs with certificates instead of shared secrets (lesson 16).</p>'''),
cost=None,
cells=[
 demo('Sign a certificate and check it with the issuer key', '''
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
raw = lambda pub: pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)

root = Ed25519PrivateKey.generate()            # in reality: generated and kept in an HSM
tool = Ed25519PrivateKey.generate()
cert_body = b"subject=Tester-17;issuer=OEM-Root;until=2027-12-31;" + raw(tool.public_key())
cert_sig = root.sign(cert_body)

anchor = root.public_key()                     # stored in the device at manufacture
try:
    anchor.verify(cert_sig, cert_body); print("certificate verifies against the stored anchor")
except InvalidSignature:
    print("rejected")
evil_root = Ed25519PrivateKey.generate()
try:
    anchor.verify(evil_root.sign(cert_body), cert_body)
except InvalidSignature:
    print("certificate signed by an unknown root: rejected")
'''),
 ex('pki-ex', 'Validate a simplified certificate chain',
    '<p>Each certificate is a dict with <code>name</code>, <code>issuer</code>, <code>until</code> (an integer day number), <code>revoked</code>, <code>is_ca</code> and <code>sig_ok</code> (whether its signature verifies with the issuer\'s key). The list is leaf first. Write <code>chain_ok(chain, anchors, today)</code> that returns <code>True</code> only if every check from this lesson passes and the last certificate\'s issuer is in <code>anchors</code>.</p>',
    '''
def chain_ok(chain, anchors, today):
    for i, c in enumerate(chain):
        ...
    ...
''',
    '''
def chain_ok(chain, anchors, today):
    if not chain:
        return False
    for i, c in enumerate(chain):
        if c["until"] < today or c["revoked"] or not c["sig_ok"]:
            return False
        if i > 0 and not c["is_ca"]:
            return False
        if i + 1 < len(chain) and chain[i + 1]["name"] != c["issuer"]:
            return False
    return chain[-1]["issuer"] in anchors
''',
    '''
def C(name, issuer, until=100, revoked=False, is_ca=True, sig_ok=True):
    return dict(name=name, issuer=issuer, until=until, revoked=revoked, is_ca=is_ca, sig_ok=sig_ok)
expect('chain_ok' in globals(), "Define chain_ok(chain, anchors, today).")
good = [C("Tester-17", "Workshop-CA", is_ca=False), C("Workshop-CA", "OEM-Root"), C("OEM-Root", "OEM-Root")]
A = {"OEM-Root"}
expect(chain_ok(good, A, 50) is True, "A valid chain that ends at a stored anchor must be accepted.")
expect(chain_ok(good, {"Attacker-Root"}, 50) is False, "The chain must end at one of the device's own trust anchors, not just any root.")
expect(chain_ok(good, A, 101) is False, "Expired certificates (until < today) must be rejected.")
bad = [dict(c) for c in good]; bad[1]["revoked"] = True
expect(chain_ok(bad, A, 50) is False, "A revoked certificate anywhere in the chain must be rejected.")
bad = [dict(c) for c in good]; bad[1]["is_ca"] = False
expect(chain_ok(bad, A, 50) is False, "Every issuer above the leaf must be allowed to issue (is_ca).")
bad = [dict(c) for c in good]; bad[0]["sig_ok"] = False
expect(chain_ok(bad, A, 50) is False, "A signature that does not verify must be rejected.")
bad = [C("Tester-17", "Other-CA", is_ca=False), C("Workshop-CA", "OEM-Root"), C("OEM-Root", "OEM-Root")]
expect(chain_ok(bad, A, 50) is False, "Each certificate must name the next certificate in the chain as its issuer.")
expect(chain_ok([], A, 50) is False, "An empty chain proves nothing.")
''',
    ['Loop over the chain and return <code>False</code> as soon as any check fails.', 'Inside the loop: expiry, revoked, signature, <code>is_ca</code> for <code>i &gt; 0</code>, and the issuer name linking to <code>chain[i+1]</code>.', 'After the loop, the last certificate\'s issuer must be in <code>anchors</code>; handle an empty chain first.'],
    ('pki', 'intuition', 'At each link the verifier checks'),
    ['''
def chain_ok(chain, anchors, today):
    return bool(chain) and all(c["sig_ok"] for c in chain)
''', '''
def chain_ok(chain, anchors, today):
    if not chain:
        return False
    for i, c in enumerate(chain):
        if c["until"] < today or c["revoked"] or not c["sig_ok"]:
            return False
        if i > 0 and not c["is_ca"]:
            return False
        if i + 1 < len(chain) and chain[i + 1]["name"] != c["issuer"]:
            return False
    return True
''', '''
def chain_ok(chain, anchors, today):
    if not chain:
        return False
    for c in chain:
        if c["revoked"] or not c["sig_ok"]:
            return False
    return chain[-1]["issuer"] in anchors
'''], success='Your validator checks signatures, dates, revocation, issuer rights, links and the anchor.'),
],
questions=[
 mc('pki-q1', 'conceptual', 'Every signature in a presented chain verifies, and no certificate has expired. The device still rejects it. What is the most likely reason?',
    ('The chain ends at a root the device never stored', 'Consistent signatures only show the chain was built by one party. The anchor check ties it to someone the device trusts.'),
    [('Chains longer than two certificates are never accepted by devices', 'Chain length is not limited in principle; three links is normal.', 'If true, intermediate CAs could not exist, yet the worked example uses one.', ('pki', 'example', 'Routine: walking a three-link chain')),
     ('Signatures must also be encrypted to be accepted', 'Signatures are public; encrypting them adds nothing to validation.', 'If true, verification would need a decryption key, but it needs only the public key.', ('pki', 'intuition', 'signed document')),
     ('The device must first contact the tool\'s manufacturer by phone', 'Validation is a local computation against stored anchors.', 'If true, offline validation would be impossible.', ('pki', 'formal', 'terminates in A'))]),
 mc('pki-q2', 'conceptual', 'What does a certificate authority do?',
    ('It signs certificates binding a key to a subject, and revokes them', 'That is the CA role: vouch for key ownership and withdraw that vouching if needed.'),
    [("It stores every user's private key so that it can recover lost ones", 'A CA never needs private keys of subjects; they stay with the subject.', 'If true, compromising one CA would expose every private key, and signatures would not identify the signer.', ('pki', 'intuition', 'An issuer trusted to sign certificates')),
     ('It encrypts all traffic between the car and the backend server', 'Certificates help set up secure channels, but a CA does not carry traffic.', 'If true, a CA outage would stop all communication.', ('pki', 'intuition', 'certificate authority')),
     ('It generates the random numbers that the car uses as its nonces', 'Nonces are generated locally by the verifier.', 'If true, nonces would be predictable to whoever ran the CA.', ('pki', 'intuition', 'certificate authority'))]),
 mc('pki-q3', 'applied', 'A team keeps the fleet firmware-signing private key in a file on the build server "so nightly builds can be signed". What is the best recommendation?',
    ('Move signing into an HSM and split release from nightly keys', 'An HSM signs without exposing the key; separate keys limit what a leaked build key can do.'),
    [('Encrypt the key file with a strong password stored next to it', 'A password next to the file protects nothing from someone on that server.', 'If true, putting the lock and key in the same drawer would be secure.', ('pki', 'intuition', 'hardware security module')),
     ('It is fine as long as the build server sits behind a firewall', 'Build servers are attacked through their software supply chain, not only from the network edge.', 'If true, a single perimeter would be enough, which lesson 1 argued against.', ('pki', 'example', 'Edge case: the self-made root')),
     ('Rotate the key every night so that a leak only matters for one day', 'Every car must trust the new key, so nightly fleet-wide rotation is impractical and a leaked key still signs firmware cars accept.', 'If true, rotation alone would fix poor storage, but a stolen key is usable until revoked everywhere.', ('pki', 'intuition', 'key rotation'))]),
 mc('pki-q4', 'applied', 'A leaked workshop certificate is still within its validity dates. What should stop it being used?',
    ('Revocation, checked by every verifier', 'Revocation exists exactly for keys that are compromised before they expire.'),
    [('Nothing; it stays valid', 'That is the reason revocation exists.', 'If true, a leaked key would be usable for its whole validity period.', ('pki', 'intuition', 'revocation')),
     ('Changing the trust anchor in every car immediately', 'Replacing a root is far more disruptive than revoking one leaf certificate.', 'If true, every small leak would force a fleet-wide root change.', ('pki', 'intuition', 'trust anchor')),
     ('The tool refuses to run once the leak is announced', 'The attacker controls their copy of the key, not the genuine tool.', 'If true, attackers would follow announcements and stop.', ('pki', 'intuition', 'revocation'))]),
 num('pki-n1', 'computational', 'A chain has a leaf certificate, two intermediate CA certificates and a root that is the device\'s trust anchor. How many signature verifications must the device perform?',
     3, 0, 'One per issued certificate: the leaf (by intermediate 2), intermediate 2 (by intermediate 1) and intermediate 1 (by the root). The anchor is trusted because it is stored, not because of its own signature.',
     [(4, 'The trust anchor is trusted because it is stored in the device; checking its self-signature adds no trust.', ('pki', 'intuition', 'Everything rests on the anchor')),
      (2, 'Every issued certificate needs its own check, including the leaf.', ('pki', 'example', 'Routine: walking a three-link chain'))],
     ('Count the certificates that someone else signed.', ('pki', 'example', 'Routine: walking a three-link chain')), unit='verifications'),
 num('pki-n2', 'computational', 'Update metadata for the most powerful role needs at least 2 of 3 signatures from that role\'s keys (a threshold). An attacker has stolen 1 of those keys. How many more must they steal before they can sign that metadata alone?',
     1, 0, 'With a threshold of 2 they need two keys; they have one, so one more.',
     [(2, 'They already hold one of the two required keys.', ('pki', 'formal', 'a threshold of required signatures')),
      (0, 'One key is below the threshold of two, so they cannot sign yet.', ('pki', 'formal', 'a threshold of required signatures'))],
     ('Threshold minus keys already held.', ('pki', 'formal', 'a threshold of required signatures')), unit='keys'),
],
unlocksText=d('''<p>You now have the cryptographic vocabulary. The next lessons draw the car itself: lesson 4 maps the vehicle network and where the head unit sits in it, and lesson 5 opens up the Android system inside the head unit.</p>'''),
ahead=None,
))
