from dsl import *
L = []
# ---------------------------------------------------------------- L12
L.append(lesson(
id='hw-rot', part='p3', title='Hardware root of trust and secure boot',
summary='Trust has to start in something an attacker cannot rewrite. Follow the chain from code in the chip itself to the operating system, and see what a trusted execution environment adds.',
prereqs=['pki', 'tara'], tara=['TS06', 'TS13'], sources=['aosp-vboot', 'aosp-trusty', 'avb-readme', 'aosp-keystore', 'nhtsa-bp'],
widgets=['bootChain'],
bridge=d('''<p>Lesson 3 ended with a promise: the trust anchor must be stored where an attacker cannot change it. TS06 (risk 2: an attacker with full control changes the operating-system files so a backdoor survives a restart) and TS13 (risk 3: keys read straight out of the storage chip) both attack what the device trusts at the lowest level. This lesson is that lowest level.</p>'''),
motivation=d('''
<p>Every check in Parts 1 and 2 is performed by software. If an attacker can replace that software, every check can be switched off: a modified kernel can ignore SELinux, a modified system image can grant itself any permission. So the device must check the software before running it, and the code that does the first check must itself be beyond the attacker's reach. If it is not, the attacker simply replaces the checker. That first, unchangeable piece is the root of everything else, which is why the AOSP documentation describes verified boot as a chain of trust that starts at a hardware-protected root of trust.</p>'''),
intuition=d('''
<p>A <dfn data-term="hardware root of trust">hardware root of trust</dfn> is the small set of hardware and immutable code the device trusts without checking: typically the <dfn data-term="boot ROM">boot ROM</dfn> (code built into the chip at manufacture, which cannot be rewritten) plus a few one-time-programmable fuses that hold a hash of the manufacturer's public key.</p>
<p><dfn data-term="secure boot">Secure boot</dfn> is the chain built on it. The boot ROM checks that the first-stage <dfn data-term="bootloader">bootloader</dfn> (the program that loads the next stage) is signed by the key whose hash is in the fuses, then runs it. That bootloader checks the next stage, and so on up to the kernel. Each stage verifies the next before handing over control. If any check fails, the chain stops.</p>
<p>A valid signature is not enough on its own: an old, genuinely signed version with a known bug would also pass. So the chain also checks a version against an <dfn data-term="anti-rollback counter">anti-rollback counter</dfn>, a minimum version stored in fuses or other tamper-resistant storage that can only go up. Preventing a return to older software is called <dfn data-term="rollback protection">rollback protection</dfn>.</p>
<p>Keys need the same protection. A <dfn data-term="TEE">trusted execution environment (TEE)</dfn> is a separate, isolated environment on the main processor, with its own small operating system, where keys can be used without ever being visible to Android. On ARM chips the isolation comes from <dfn data-term="TrustZone">TrustZone</dfn>, and Android's own TEE operating system is <dfn data-term="Trusty">Trusty</dfn>. Keys created inside the TEE and stored only in encrypted form (wrapped by a key that never leaves the TEE) are useless to someone who reads the storage chip directly: TS13.</p>
<p>Step through the chain below. Tamper with a stage, use a bootloader signed with the wrong key, or try an older image.</p>'''),
tour=['Run the default chain. Every stage verifies the next.', 'Tamper with the <b>Bootloader</b>. Which stage stops the boot, and what does it print?', 'Untick <b>signed with the key whose hash is in the fuses</b>. Why does a perfectly valid signature from a different key fail?', 'Set the image version below the fused minimum. Why is a genuine old image refused?'],
selfcheck='Why must the very first check be performed by code that cannot be updated, even though updatable code is usually better?',
examples=[
 ('Routine: why the fuse stores a hash, not the key', d('''<p>Fuses are expensive and few. A 256-bit hash of the public key fits in 32 bytes of fuses, whatever the key type. At boot, the boot ROM reads the public key from the bootloader image, hashes it, compares the hash with the fuses, and only then uses the key to check the bootloader's signature. An attacker who supplies their own key in a modified image fails the hash comparison. An attacker who keeps the genuine key cannot sign a modified image.</p>''')),
 ('Edge case: the counter that never moves', d('''<p>A team ships a bug fix but forgets to raise the image's security version. The anti-rollback counter stays at 3, so the old vulnerable image (version 3) still boots. Rollback protection works only if releases that fix security bugs raise the version and the device raises the counter once the new version boots successfully. Raise it too early, before the new version is known to work, and a failed update can leave the unit unable to boot any image: a cost we return to in lesson 26.</p>''')),
],
mistakes=d('''Leaving the chain open at the top (verifying the bootloader but not the kernel). Shipping production units with development keys in the fuses. Forgetting rollback protection. Raising the anti-rollback counter before the new image has booted successfully. Storing long-term keys in plain files instead of keeping them inside the TEE.'''),
formal=d('''
<p><b>AOSP.</b> Verified boot builds a chain of trust that starts at a root of trust protected by hardware and extends through the bootloader to the boot partition and on to the other verified partitions, such as system and vendor. Rollback protection keeps a device from booting an older version. Android ships a reference implementation of this chain (lesson 13) from Android 8.0. Trusty is a TEE isolated from Android; on ARM it uses TrustZone.</p>
<p><b>Chain property.</b> Let stage s<sub>0</sub> be immutable. Stage s<sub>i</sub> runs only if s<sub>i-1</sub> verified sig(s<sub>i</sub>) with a key it trusts and version(s<sub>i</sub>) ≥ counter. By induction, every running stage is genuine and not older than the counter, provided s<sub>0</sub> is correct and the signing keys are safe. Both conditions are why the boot ROM must be tiny and the signing keys must live in an HSM (lesson 3).</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> Signature checks on small boot stages take milliseconds; verifying large partitions is handled differently (lesson 13) so boot time stays acceptable. The bigger costs are operational. Development units need different keys, and the factory must never ship development keys. Fuses are permanent: a mistake bricks hardware. Rollback protection means the car maker cannot simply roll a bad release back to an older one: it must ship a newer fixed version instead, so release processes must plan for that. In return, a compromise cannot survive a restart (TS06), and a "recovery by reboot" is real.</p>'''),
cells=[
 demo('A two-stage signed chain', '''
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import hashlib, hmac
raw = lambda k: k.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
oem = Ed25519PrivateKey.generate()                 # demo key, generated fresh each run
FUSES = hashlib.sha256(raw(oem.public_key())).digest()   # burned at the factory
bootloader = b"bootloader v7"
image = {"code": bootloader, "pubkey": raw(oem.public_key()), "sig": oem.sign(bootloader)}

def boot_rom(img):
    if not hmac.compare_digest(hashlib.sha256(img["pubkey"]).digest(), FUSES):
        return "refused: key does not match fuses"
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        Ed25519PublicKey.from_public_bytes(img["pubkey"]).verify(img["sig"], img["code"])
    except InvalidSignature:
        return "refused: bad signature"
    return "runs " + img["code"].decode()

print(boot_rom(image))
print(boot_rom(dict(image, code=b"bootloader v7 + implant")))
evil = Ed25519PrivateKey.generate()
print(boot_rom({"code": b"evil loader", "pubkey": raw(evil.public_key()), "sig": evil.sign(b"evil loader")}))
''', predict='Which of the three images runs?'),
 ex('hwrot-ex', 'The boot ROM\'s two checks before the signature',
    '<p>Write <code>rom_precheck(pubkey, fuse_hash, version, min_version)</code>. Return <code>"ok"</code> only if SHA-256 of <code>pubkey</code> equals <code>fuse_hash</code> (compare with <code>hmac.compare_digest</code>) and <code>version &gt;= min_version</code>. Otherwise return <code>"wrong key"</code> or <code>"rollback"</code>, checking the key first.</p>',
    '''
import hashlib, hmac
def rom_precheck(pubkey, fuse_hash, version, min_version):
    ...
''',
    '''
import hashlib, hmac
def rom_precheck(pubkey, fuse_hash, version, min_version):
    if not hmac.compare_digest(hashlib.sha256(pubkey).digest(), fuse_hash):
        return "wrong key"
    if version < min_version:
        return "rollback"
    return "ok"
''',
    '''
import hashlib
k = bytes(range(32))  # demo public-key bytes
F = hashlib.sha256(k).digest()
expect('rom_precheck' in globals(), "Define rom_precheck(pubkey, fuse_hash, version, min_version).")
expect(rom_precheck(k, F, 5, 5) == "ok", "Right key and version equal to the minimum: boot (ok).")
expect(rom_precheck(k, F, 6, 5) == "ok", "A newer version than the minimum is fine.")
expect(rom_precheck(k, F, 4, 5) == "rollback", "Version 4 below minimum 5 must be refused as a rollback.")
expect(rom_precheck(bytes(32), F, 5, 5) == "wrong key", "A key whose hash is not in the fuses must be refused, whatever it signs.")
expect(rom_precheck(bytes(32), F, 1, 5) == "wrong key", "Check the key first: an unknown key is refused as 'wrong key'.")
expect(rom_precheck(F, F, 5, 5) == "wrong key", "Compare the HASH of the key with the fuses, not the key bytes themselves.")
expect(uses_call('compare_digest', _src), "Use hmac.compare_digest to compare the hashes.")
''',
    ['Hash the key: <code>hashlib.sha256(pubkey).digest()</code>.', 'Compare with <code>hmac.compare_digest(..., fuse_hash)</code>; return "wrong key" if different.', 'Then <code>if version &lt; min_version: return "rollback"</code>.'],
    ('hw-rot', 'example', 'Routine: why the fuse stores a hash, not the key'),
    ['''
import hashlib, hmac
def rom_precheck(pubkey, fuse_hash, version, min_version):
    if not hmac.compare_digest(pubkey, fuse_hash):
        return "wrong key"
    return "ok" if version >= min_version else "rollback"
''', '''
import hashlib, hmac
def rom_precheck(pubkey, fuse_hash, version, min_version):
    if not hmac.compare_digest(hashlib.sha256(pubkey).digest(), fuse_hash):
        return "wrong key"
    return "ok"
''', '''
import hashlib, hmac
def rom_precheck(pubkey, fuse_hash, version, min_version):
    if version < min_version:
        return "rollback"
    if not hmac.compare_digest(hashlib.sha256(pubkey).digest(), fuse_hash):
        return "wrong key"
    return "ok"
'''], success='Key anchored in fuses, version anchored in the counter.'),
],
questions=[
 mc('hwrot-q1', 'conceptual', 'Why must the first verification in the boot chain be done by immutable code?',
    ('Otherwise an attacker could replace the checker itself', 'The root of trust is trusted without being checked, so it must be unchangeable.'),
    [('Because immutable code runs faster than updatable code', 'Speed is not the reason.', 'If true, the boot ROM would be chosen for performance.', ('hw-rot', 'motivation', 'the attacker simply replaces the checker')),
     ('Because signatures can only ever be checked in hardware', 'Signatures are checked in software at every later stage.', 'If true, the bootloader could not check the kernel.', ('hw-rot', 'intuition', 'Each stage verifies the next')),
     ('Because updatable code is always less secure than ROM', 'Updatable code is usually better, because bugs can be fixed; the first link is the exception.', 'If true, nothing should ever be updated.', ('hw-rot', 'intuition', 'cannot be rewritten'))]),
 mc('hwrot-q2', 'conceptual', 'An old, genuinely signed bootloader with a known vulnerability is flashed. What stops it?',
    ('The anti-rollback counter', 'Signatures prove origin, not currency; the counter handles currency.'),
    [('The signature check, because old signatures expire', 'Signatures do not expire by themselves.', 'If true, rollback protection would be unnecessary.', ('hw-rot', 'intuition', 'A valid signature is not enough on its own')),
     ('The TEE, which deletes them', 'The TEE protects keys; it does not manage boot images.', 'If true, the TEE would decide which bootloader runs.', ('hw-rot', 'intuition', 'trusted execution environment')),
     ('Nothing; genuine images always boot', 'That is exactly the gap the counter closes.', 'If true, every fixed vulnerability could be brought back.', ('hw-rot', 'intuition', 'rollback protection'))]),
 mc('hwrot-q3', 'tradeoff', 'A release fixes a serious boot-chain bug. When should the device raise its anti-rollback counter?',
    ('After the new version has booted successfully', 'Raising too early risks bricking; raising after success keeps both safety and protection.'),
    [('Before installing the update, to block the old version immediately', 'If the new version then fails, no bootable image remains.', 'If true, a failed update would be harmless.', ('hw-rot', 'example', 'Raise it too early')),
     ('Never, so that the car maker can roll back freely at any time', 'Then the vulnerable version can be reinstalled by an attacker too.', 'If true, rollback protection would be optional.', ('hw-rot', 'cost', 'must ship a newer fixed version instead')),
     ('Only when the driver approves in a dialog', 'Drivers cannot judge this, and a prompt adds friction for no benefit.', 'If true, security decisions about boot images would belong to drivers.', ('hw-rot', 'cost', 'release processes must plan for that'))]),
 mc('hwrot-q4', 'applied', 'Which control addresses TS13 (keys read straight out of the storage chip)?',
    ('Keep keys in the TEE, stored only in wrapped form', 'Then the storage chip holds only ciphertext that is useless elsewhere.'),
    [('Secure boot alone, since it checks every stage', 'Secure boot checks software; it does not hide keys stored in plain files.', 'If true, reading the chip on a desk would be blocked by a boot check.', ('hw-rot', 'intuition', 'useless to someone who reads the storage chip')),
     ("A longer PIN on the head unit's lock screen", 'The attacker reads the chip directly, never sees the PIN screen.', 'If true, the lock screen would protect desoldered chips.', ('why', 'example', 'A control only counts if it sits on the attack path')),
     ('Rollback protection for the boot images', 'Rollback is about old software versions.', 'If true, version checks would hide keys.', ('hw-rot', 'intuition', 'anti-rollback counter'))]),
 num('hwrot-n1', 'computational', 'The fuses store a SHA-256 hash of the manufacturer\'s public key. How many bytes of fuses does that take?',
     32, 0, 'SHA-256 output is 256 bits = 32 bytes, whatever the key\'s own size.',
     [(256, 'That is bits. Divide by 8.', ('hw-rot', 'example', '32 bytes of fuses'))],
     ('SHA-256 output length in bytes.', ('hw-rot', 'example', '32 bytes of fuses')), unit='bytes'),
 num('hwrot-n2', 'computational', 'The chain has the boot ROM and 3 further stages (first-stage bootloader, bootloader, kernel). How many signature verifications happen in a successful boot?',
     3, 0, 'Each of the 3 later stages is verified once by the stage before it. The boot ROM itself is trusted, not verified.',
     [(4, 'The boot ROM is the root of trust; nothing verifies it.', ('hw-rot', 'intuition', 'trusts without checking'))],
     ('Count the stages that are verified by an earlier stage.', ('hw-rot', 'intuition', 'Each stage verifies the next')), unit='verifications'),
],
unlocksText=d('''<p>The chain reaches the kernel. Lesson 13 extends it to the large system and vendor partitions with Android Verified Boot, where checking a whole gigabyte at boot would take too long.</p>'''),
ahead=None,
))
