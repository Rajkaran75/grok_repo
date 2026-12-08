from dsl import *
L = []
# ---------------------------------------------------------------- L13
MERKLE = '''
import hashlib
BLOCK = 4096
def leaves(data):
    return [hashlib.sha256(data[i:i + BLOCK]).digest() for i in range(0, len(data), BLOCK)]
def merkle_root(data):
    level = leaves(data)
    while len(level) > 1:
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0]
'''
L.append(lesson(
id='avb', part='p3', title='Android Verified Boot: signed metadata, hash trees and rollback',
summary='How Android checks gigabytes of system software without slowing boot: one signed metadata structure, a hash per block in a tree, and a rollback index that only goes up.',
prereqs=['hw-rot'], tara=['TS06', 'TS07'], sources=['aosp-vboot', 'avb-readme', 'aosp-dmverity', 'aosp-bootflow', 'aosp-attest'],
widgets=['avbStepper'],
bridge=d('''<p>Lesson 12 built a chain from the boot ROM to the bootloader and kernel. The system and vendor partitions are far larger: hashing all of them before every boot would delay the screen and the rear-view camera. This lesson shows how Android extends the chain to them cheaply, and how it stops TS07 (an older, genuinely signed but vulnerable version installed again).</p>'''),
motivation=d('''
<p>TS06 is the attacker's dream: having once gained full control, modify a system file so the backdoor comes back after every restart and every reset. On a device with an unchecked system partition, a single successful attack becomes permanent. With the system partition verified, a restart puts back genuine software, and the backdoor must be re-installed each time, which needs the original vulnerability every time, which an update can close. TS07 is the mirror image: instead of changing software, the attacker installs an old genuine version with a known hole. Both need to be covered.</p>'''),
intuition=d('''
<p><dfn data-term="AVB">Android Verified Boot (AVB)</dfn> is Android's implementation of verified boot. Its centre is <dfn data-term="vbmeta">vbmeta</dfn>, a small structure signed with the manufacturer's key and checked by the bootloader. It contains descriptors for each partition:</p>
<ul><li>For small partitions such as <code>boot</code>, a <b>hash descriptor</b>: the hash of the whole image. The bootloader hashes the image and compares, before running it.</li>
<li>For large partitions such as <code>system</code> and <code>vendor</code>, a <b>hashtree descriptor</b>: only the root hash of a <dfn data-term="hash tree">hash tree</dfn> (also called a Merkle tree).</li></ul>
<p>The hash tree works like this: split the partition into 4 KiB blocks, hash each block with SHA-256, then hash pairs (or groups) of hashes, level by level, up to one root hash. The kernel feature <dfn data-term="dm-verity">dm-verity</dfn> checks each block <i>when it is read</i>, by recomputing the path from that block up to the root. Only the root hash needs to be trusted, and it is inside the signed vbmeta. Boot does not wait for the whole partition; a modified block fails the moment anyone reads it.</p>
<p>Each vbmeta also carries a <dfn data-term="rollback index">rollback index</dfn>. The device stores the highest index it has accepted in tamper-evident storage and refuses vbmeta with a lower index, even if correctly signed.</p>
<p>Finally, the <dfn data-term="bootloader lock">bootloader lock</dfn>. On a locked device, everything above is enforced. An unlocked device (for development) boots anything but shows a warning on every boot. Android names the outcome as a <dfn data-term="boot state">boot state</dfn>: GREEN (locked, verified with the manufacturer's key, no warning), YELLOW (locked, verified with a root of trust the user configured), ORANGE (unlocked), RED (verification failed). Try each case below.</p>'''),
tour=['Locked, nothing modified: GREEN. Modify one byte in <b>boot</b>. Why does the boot stop before the kernel runs?', 'Modify one byte in <b>system</b> instead. Why does boot start, and when does the error appear?', 'Set the vbmeta rollback index below the stored index. Why is a genuinely signed image refused?', 'Unlock the bootloader. What does the driver see, and what will a remote server learn (lesson 14)?'],
selfcheck='Why is it enough to sign only the root hash of the hash tree, and not every block?',
examples=[
 ('Routine: sizing a hash tree', d('''<p>A 1 GiB system partition has 1 GiB ÷ 4 KiB = 262,144 blocks. At 32 bytes per SHA-256 hash, the bottom level of the tree is 262,144 × 32 B = 8 MiB. dm-verity packs 128 hashes (128 × 32 B = 4 KiB) into each tree block, so that bottom level fills 262,144 ÷ 128 = 2,048 tree blocks. The level above holds the hashes of those 2,048 blocks (16 tree blocks), the next one 1 block, and the root hash is the hash of that top block: three levels in all, about 8.1 MiB. Reading any data block costs at most a few extra hash checks, most of them already cached. Compare that with hashing the full gigabyte before the screen turns on.</p>''')),
 ('Edge case: when to raise the stored index', d('''<p>An update installs vbmeta with rollback index 8; the device has stored 7. If the device stored 8 immediately and the new version then failed to boot, the fallback copy (index 7) would also be refused: no bootable system. AOSP's boot-flow guidance is to mark the new slot as successfully booted first and only then update the rollback metadata. Our simulator follows the same rule: the stored index rises only after a successful boot.</p>''')),
],
mistakes=d('''Leaving a partition out of vbmeta. Treating an unlocked development unit as representative of production security. Forgetting to raise the rollback index for security releases. Raising the stored index before the new version is confirmed. Assuming dm-verity checks everything at boot: it checks on read, which is the point.'''),
formal=d('''
<p><b>From the AVB README and AOSP.</b> The vbmeta struct is signed; it holds hash descriptors (for example for boot) and hashtree descriptors with root hash and salt (for example for system and vendor). Each vbmeta image has a rollback index; the device stores the last seen rollback index in tamper-evident storage and refuses lower ones. dm-verity provides transparent integrity checking of block devices using a hash tree over (typically 4 KiB) blocks with SHA-256; only the root hash must be trusted. Boot states: YELLOW for locked devices with a custom root of trust, ORANGE for unlocked devices, RED for failed verification; a signed statement that the device's secure hardware can make about the device's state (lesson 14 shows how a server checks it) reports the matching state as Verified, SelfSigned, Unverified or Failed, where Verified corresponds to GREEN.</p>
<p><b>Hash tree property.</b> If H is collision resistant, changing any block changes its leaf hash and therefore every hash on its path, including the root. An attacker who cannot forge the vbmeta signature cannot make a modified block verify.</p>
<p><b>Rollback rule.</b> accept ⇔ signature valid ∧ index(vbmeta) ≥ stored. After a successful boot: stored ← max(stored, index(vbmeta)).</p>
<p><b>What verified boot does not cover.</b> AOSP describes the chain as running from the hardware root of trust through the bootloader to the boot partition and the other verified partitions: system, vendor and optionally oem. Three things are outside it. (1) <b>The user data partition.</b> Its contents change all the time, so it cannot carry a fixed signed hash. It needs different protection: encryption and the app sandbox. (2) <b>Code running in memory.</b> A bug exploited after boot still runs. AOSP states dm-verity's aim as preventing <em>persistent</em> rootkits: the attacker cannot quietly modify a verified partition, and the next boot starts clean. (3) <b>Other ECUs.</b> The head unit's verified boot says nothing about the gateway or a brake controller; each needs its own secure boot and signed updates. An unlocked bootloader changes the boot state to ORANGE; the next lesson shows how a backend server can learn that state.</p>'''),
cost=d('''
<p><b>Cost to features and UX.</b> AVB is designed to keep boot fast: only small images are hashed up front, large ones are verified on read. The hash tree costs about 0.8 % extra storage (8 MiB per GiB, plus small upper levels). The visible costs are elsewhere. A corrupted block makes the read fail, so a damaged system partition is noticed rather than silently used, and the device must handle that safely (a RED warning or a fallback to the other copy of the system, lesson 21), not by blanking the rear-view camera (lesson 26). Locked bootloaders mean workshops and developers need a controlled unlock process. Rollback protection means a bad release is fixed forward, never by reinstalling the old one.</p>'''),
cells=[
 demo('AVB lab: build a tree, sign vbmeta, tamper, roll back', MERKLE + '''
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature
oem = Ed25519PrivateKey.generate()      # demo signing key, fresh each run
system = bytes(8 * BLOCK)               # an 8-block toy "system partition"
root = merkle_root(system)
vbmeta = {"system_root": root, "rollback_index": 8}
blob = vbmeta["system_root"] + vbmeta["rollback_index"].to_bytes(8, "big")
sig = oem.sign(blob)
pub = oem.public_key()

def bootloader_accepts(vb, sig, stored_index):
    try:
        pub.verify(sig, vb["system_root"] + vb["rollback_index"].to_bytes(8, "big"))
    except InvalidSignature:
        return "RED: vbmeta signature invalid"
    if vb["rollback_index"] < stored_index:
        return f"RED: rollback index {vb['rollback_index']} < stored {stored_index}"
    return "GREEN"

print("boot:", bootloader_accepts(vbmeta, sig, stored_index=7))
tampered = bytearray(system); tampered[5 * BLOCK + 10] ^= 1
print("tampered root equals signed root?", merkle_root(bytes(tampered)) == vbmeta["system_root"])
bad_vb = dict(vbmeta, rollback_index=6)
print("old vbmeta re-signed by the real key:", bootloader_accepts(bad_vb, oem.sign(bad_vb["system_root"] + (6).to_bytes(8, "big")), stored_index=7))
print("attacker edits the index without the key:", bootloader_accepts(dict(vbmeta, rollback_index=9), sig, stored_index=7))
''', predict='Which line prints GREEN, and which reason does each RED give?'),
 ex('avb-ex', 'Compute the hash-tree root and find the bad block',
    '<p>Using the binary tree from the demo (SHA-256 of each 4096-byte block; each parent is SHA-256 of left child + right child; the number of blocks is a power of two), write <code>merkle_root(data)</code>, and <code>bad_blocks(data, good_leaves)</code> that returns the list of block numbers whose leaf hash differs from <code>good_leaves</code>, the leaf hashes of the genuine image.</p>',
    '''
import hashlib
BLOCK = 4096
def merkle_root(data):
    ...
def bad_blocks(data, good_leaves):
    ...
''',
    MERKLE + '''
def bad_blocks(data, good_leaves):
    return [i for i, h in enumerate(leaves(data)) if h != good_leaves[i]]
''',
    '''
import hashlib
B = 4096
img = b"".join(bytes([i]) * B for i in range(8))
L0 = [hashlib.sha256(img[i:i + B]).digest() for i in range(0, len(img), B)]
L1 = [hashlib.sha256(L0[i] + L0[i + 1]).digest() for i in range(0, 8, 2)]
L2 = [hashlib.sha256(L1[i] + L1[i + 1]).digest() for i in range(0, 4, 2)]
R = hashlib.sha256(L2[0] + L2[1]).digest()
expect('merkle_root' in globals() and 'bad_blocks' in globals(), "Define merkle_root(data) and bad_blocks(data, good_leaves).")
r = merkle_root(img)
expect(isinstance(r, bytes) and len(r) == 32, "merkle_root should return the 32-byte SHA-256 root (use .digest(), not .hexdigest()).")
expect(r != hashlib.sha256(img).digest(), "That is the hash of the whole image, not a hash tree. Hash each 4096-byte block, then combine pairs level by level.")
expect(r == R, "Root does not match. Leaves are SHA-256 of each block; each parent is SHA-256(left + right).")
expect(merkle_root(img[:B]) == L0[0], "A one-block image: the root is that block's hash.")
t = bytearray(img); t[3 * B + 7] ^= 0x40; t[6 * B] ^= 1
expect(merkle_root(bytes(t)) != R, "A modified block must change the root.")
expect(bad_blocks(bytes(t), L0) == [3, 6], f"Blocks 3 and 6 were modified; got {bad_blocks(bytes(t), L0)}.")
expect(bad_blocks(img, L0) == [], "The genuine image has no bad blocks.")
''',
    ['Leaves: <code>[hashlib.sha256(data[i:i+4096]).digest() for i in range(0, len(data), 4096)]</code>.', 'Repeat while more than one hash remains: replace the list by the hashes of consecutive pairs.', 'For <code>bad_blocks</code>, compare each leaf with <code>good_leaves[i]</code> and collect the indexes that differ.'],
    ('avb', 'intuition', 'split the partition into 4 KiB blocks'),
    ['''
import hashlib
BLOCK = 4096
def merkle_root(data):
    return hashlib.sha256(data).digest()
def bad_blocks(data, good_leaves):
    return []
''', '''
import hashlib
BLOCK = 4096
def leaves(data):
    return [hashlib.sha256(data[i:i + BLOCK]).digest() for i in range(0, len(data), BLOCK)]
def merkle_root(data):
    level = leaves(data)
    while len(level) > 1:
        level = [hashlib.sha256(level[i + 1] + level[i]).digest() for i in range(0, len(level), 2)]
    return level[0]
def bad_blocks(data, good_leaves):
    return [i for i, h in enumerate(leaves(data)) if h != good_leaves[i]]
''', '''
import hashlib
BLOCK = 4096
def leaves(data):
    return [hashlib.sha256(data[i:i + BLOCK]).digest() for i in range(0, len(data), BLOCK)]
def merkle_root(data):
    level = leaves(data)
    while len(level) > 1:
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0]
def bad_blocks(data, good_leaves):
    return [i for i, h in enumerate(leaves(data)) if h == good_leaves[i]]
'''], success='This is the structure dm-verity checks on every read (with 128 hashes per tree block instead of 2).'),
 ex('avb-ex2', 'The rollback rule',
    '<p>Write <code>avb_decision(sig_ok, vb_index, stored, boot_ok)</code> returning a tuple <code>(boots, new_stored)</code>. The image boots only if the signature is valid and <code>vb_index &gt;= stored</code>. The stored index rises to <code>vb_index</code> only if the image booted <i>and</i> <code>boot_ok</code> (the system reported a successful boot); otherwise it stays.</p>',
    '''
def avb_decision(sig_ok, vb_index, stored, boot_ok):
    ...
''',
    '''
def avb_decision(sig_ok, vb_index, stored, boot_ok):
    boots = sig_ok and vb_index >= stored
    new_stored = max(stored, vb_index) if (boots and boot_ok) else stored
    return boots, new_stored
''',
    '''
expect('avb_decision' in globals(), "Define avb_decision(sig_ok, vb_index, stored, boot_ok).")
expect(avb_decision(True, 8, 7, True) == (True, 8), "Valid, newer, booted fine: boot and raise the stored index to 8.")
expect(avb_decision(True, 8, 7, False) == (True, 7), "The new version did not report a successful boot: keep the stored index at 7, so the previous version can still boot.")
expect(avb_decision(True, 6, 7, True) == (False, 7), "Index 6 is below the stored 7: refuse, even with a valid signature.")
expect(avb_decision(False, 9, 7, True) == (False, 7), "An invalid signature never boots and never changes the stored index.")
expect(avb_decision(True, 7, 7, True) == (True, 7), "An equal index is allowed (same release).")
''',
    ['<code>boots</code> needs both conditions: valid signature and index not lower than stored.', 'Raise the stored value only when the image booted and the boot was confirmed successful.', 'Use <code>max(stored, vb_index)</code> so the stored value never goes down.'],
    ('avb', 'example', 'Edge case: when to raise the stored index'),
    ['''
def avb_decision(sig_ok, vb_index, stored, boot_ok):
    boots = sig_ok and vb_index >= stored
    return boots, (max(stored, vb_index) if boots else stored)
''', '''
def avb_decision(sig_ok, vb_index, stored, boot_ok):
    boots = sig_ok
    return boots, (max(stored, vb_index) if boots and boot_ok else stored)
'''], success='Rollback refused, and the counter only moves after a confirmed good boot.'),
],
questions=[
 mc('avb-q1', 'conceptual', 'Why does AVB sign only the root hash of the system partition\'s hash tree, not the whole partition?',
    ('Any block change changes the signed root, and reads can be checked', 'This keeps boot fast while still covering the entire partition.'),
    [('Because system partitions are not security-relevant at run time', 'They contain the operating system; they are central to TS06.', 'If true, a backdoor in system files would be harmless.', ('avb', 'motivation', 'TS06')),
     ('Because signatures cannot cover more than 32 bytes of data', 'Signatures can cover any amount of data via hashing.', 'If true, firmware signing in lesson 2 would be impossible.', ('foundations', 'intuition', 'digital signature')),
     ('Because dm-verity encrypts the partition as it is written', 'dm-verity checks integrity; it does not encrypt.', 'If true, AVB would provide confidentiality.', ('avb', 'intuition', 'dm-verity'))]),
 mc('avb-q2', 'conceptual', 'One byte of the system partition is modified on a locked device. When is it detected?',
    ('When that block is read: the read fails', 'Large partitions are verified on read, not all at boot.'),
    [('Before the bootloader starts the kernel, during the full scan', 'That is the behaviour for hash descriptors on small partitions like boot.', 'If true, boot time would include hashing the whole partition.', ('avb', 'intuition', 'hash descriptor')),
     ('Never; only boot is verified', 'system has a hashtree descriptor in vbmeta.', 'If true, TS06 would remain open.', ('avb', 'intuition', 'hashtree descriptor')),
     ('At the next OTA update, when the image is compared', 'Integrity is checked continuously by dm-verity.', 'If true, a modified system could run for months.', ('avb', 'intuition', 'checks each block <i>when it is read</i>'))]),
 mc('avb-q3', 'tradeoff', 'A team wants to skip dm-verity on the vendor partition to save a few milliseconds of read latency. What is the best answer?',
    ('Keep it: the cost is small, and TS06 would reopen', 'The latency cost is minor compared with an unverified partition attackers can modify persistently.'),
    [('Agree: vendor code is written by trusted suppliers anyway', 'Trusting the author does not protect against modification after installation.', 'If true, signed firmware would be unnecessary for trusted suppliers.', ('avb', 'motivation', 'the backdoor comes back after every restart')),
     ('Agree, but hash the whole vendor partition at boot instead', 'That costs far more boot time than on-read checks.', 'If true, verifying everything up front would be faster than verifying on demand.', ('avb', 'cost', 'only small images are hashed up front')),
     ('Remove verification only on development units and ship the same configuration', 'Shipping development configuration is a classic mistake.', 'If true, production and development builds could share security settings.', ('avb', 'example', 'Treating an unlocked development unit'))]),
 mc('avb-q4', 'applied', 'A server receives a signed report from the device\'s secure hardware saying its verified boot state is Unverified. What does that mean?',
    ('The bootloader is unlocked (ORANGE)', 'Unverified corresponds to ORANGE.'),
    [('The device is locked with a user-set root of trust', 'That is SelfSigned (YELLOW).', 'If true, Unverified and SelfSigned would be the same.', ('avb', 'formal', 'SelfSigned')),
     ('Fully verified (GREEN)', 'That is Verified (GREEN).', 'If true, unverified would mean verified.', ('avb', 'formal', 'Verified corresponds to GREEN')),
     ('Verification failed and the device did not boot', 'That is Failed (RED).', 'If true, the device could not have produced the attestation.', ('avb', 'formal', 'Failed'))]),
 num('avb-n1', 'computational', 'How many 4 KiB blocks does a 2 GiB partition have?',
     524288, 0, '2 GiB = 2 × 2<sup>30</sup> bytes; 4 KiB = 2<sup>12</sup>. 2<sup>31</sup> ÷ 2<sup>12</sup> = 2<sup>19</sup> = 524,288.',
     [(262144, 'That is for 1 GiB. Double it.', ('avb', 'example', 'Routine: sizing a hash tree')),
      (500000, 'Use binary units: 1 GiB is 2^30 bytes, 1 KiB is 2^10 bytes.', ('avb', 'example', 'Routine: sizing a hash tree'))],
     ('Divide the partition size by the block size, in powers of two.', ('avb', 'example', 'Routine: sizing a hash tree')), unit='blocks', placeholder='e.g. 2^18'),
 num('avb-n2', 'computational', 'The device has stored rollback index 7. A correctly signed vbmeta with index 8 boots, but the system does not report a successful boot. What is the stored index afterwards?',
     7, 0, 'The stored index rises only after a confirmed successful boot, so it stays 7 and the previous version can still boot.',
     [(8, 'Raising it now would block the fallback to the previous version if the new one is broken.', ('avb', 'example', 'Edge case: when to raise the stored index'))],
     ('When does the stored index rise?', ('avb', 'formal', 'Rollback rule')), unit='(index)'),
],
unlocksText=d('''<p>The device can now prove to itself that it runs genuine software. Lesson 14 lets it prove that to someone else, such as the car maker's servers, and protects the keys that make such proofs possible.</p>'''),
ahead=None,
))
