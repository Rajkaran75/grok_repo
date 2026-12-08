"""The running TARA of the course's example head unit, 'Aurora IVI'. Every control lesson starts
from one of these threat scenarios (lesson field `tara`), and the capstone must treat all of them.
Ratings are the course's worked example, not data about any real product."""
IMPACT = ['Negligible', 'Moderate', 'Major', 'Severe']
FEAS = ['Very low', 'Low', 'Medium', 'High']
# Example risk matrix (rows = impact, cols = feasibility). ISO/SAE 21434 clause 15.8 asks for a risk
# value from impact and feasibility; the matrix itself is an organisation's choice. This one is ours.
MATRIX = [[1, 1, 1, 1], [1, 2, 2, 3], [1, 2, 3, 4], [2, 3, 4, 5]]
def risk(impact, feas): return MATRIX[IMPACT.index(impact)][FEAS.index(feas)]
def treatment(r): return 'reduce' if r >= 3 else ('reduce or retain with a written rationale' if r == 2 else 'retain')

ITEM = ("Aurora IVI: an AAOS head unit in a mid-range car. It has Bluetooth, Wi-Fi hotspot, USB media and phone projection, "
        "a third-party app store, and an Ethernet link to a separate telematics unit (TCU) with the cellular modem. It reaches the "
        "vehicle networks only through the central gateway (comfort CAN for climate and doors; read-only speed and gear), runs as a "
        "virtual machine next to the instrument-cluster VM, and receives over-the-air updates.")
ASSETS = {
 'A1': ('Vehicle control messages on CAN', 'integrity, authenticity, availability'),
 'A2': ('Personal data: contacts, location history, voice', 'confidentiality'),
 'A3': ('IVI system software and firmware', 'integrity, authenticity'),
 'A4': ('Device keys and credentials', 'confidentiality, integrity'),
 'A5': ('Update packages and their metadata', 'integrity, authenticity, freshness'),
 'A6': ('Diagnostic and reprogramming access', 'authorization'),
 'A7': ('Rear-view camera and safety-relevant displays', 'availability, integrity'),
 'A8': ('Backend account and vehicle identity', 'authenticity'),
}
# id: (title, asset, STRIDE letter(s), damage scenario, impact category, impact, feasibility, lessons that treat it)
TS = {
 'TS01': ('An attacker on the internet runs their own code on the head unit through a network service reachable over cellular', 'A3', 'E', 'Attacker controls the head unit from anywhere and can move on towards the vehicle networks', 'operational', 'Major', 'Medium', ['why', 'ee-arch', 'connectivity']),
 'TS02': ('A head unit under attacker control sends forged CAN messages to engine or brake ECUs', 'A1', 'S,T', 'Loss of vehicle control while driving', 'safety', 'Severe', 'Low', ['why', 'ee-arch', 'can-gateway', 'secoc', 'hypervisor', 'ids-vsoc']),
 'TS03': ('A third-party app reads precise location and speed with no stated purpose and without the driver\'s agreement', 'A2', 'I', 'Driver tracked; personal data processed unlawfully', 'privacy', 'Major', 'High', ['aaos-arch', 'sandbox', 'vhal', 'privacy']),
 'TS04': ('A malicious app tricks a trusted built-in app into changing vehicle settings on its behalf', 'A1', 'E', 'Climate or door settings changed without the user', 'operational', 'Moderate', 'High', ['aaos-arch', 'binder', 'vhal', 'selinux']),
 'TS05': ('A booby-trapped media file (from USB, Bluetooth or a connected phone) hits a bug in the code that reads media files', 'A3', 'E,T', 'Attacker code runs inside the media service; first step of a chain', 'operational', 'Major', 'Medium', ['selinux', 'hardening', 'supply-sdl']),
 'TS06': ('An attacker with full administrator control changes the operating-system files so a backdoor survives a restart', 'A3', 'T', 'Persistent compromise across reboots and updates', 'operational', 'Major', 'Low', ['hw-rot', 'avb']),
 'TS07': ('An older, genuinely signed but vulnerable software version is installed again', 'A5', 'T', 'Fixed vulnerabilities return', 'operational', 'Major', 'Medium', ['avb', 'ota-uptane']),
 'TS08': ('A compromised update server or signing key pushes tampered updates or freezes updates', 'A5', 'T,D', 'Fleet-wide malicious or stale software', 'safety', 'Severe', 'Low', ['ota-uptane']),
 'TS09': ('A recorded CAN command (for example door unlock) is replayed later', 'A1', 'S', 'Vehicle unlocked; theft', 'financial', 'Major', 'Medium', ['secoc']),
 'TS10': ('A test or debug connector left active on production units gives full control', 'A3', 'E', 'Full control of one unit; keys and firmware extracted for wider attacks', 'operational', 'Major', 'High', ['physical-diag']),
 'TS11': ('An unauthorised diagnostic session is routed through the head unit to reprogram another ECU', 'A6', 'E', 'Safety-relevant ECU reprogrammed', 'safety', 'Severe', 'Low', ['physical-diag', 'can-gateway']),
 'TS12': ("A previous driver's personal data remains on the head unit after rental or resale", 'A2', 'I', "Next user sees the previous driver's contacts and trips", 'privacy', 'Moderate', 'High', ['data-users', 'privacy']),
 'TS13': ('Device keys or credentials are read out of the storage chip directly', 'A4', 'I', 'Keys reused to impersonate the vehicle or decrypt data', 'financial', 'Major', 'Medium', ['hw-rot', 'keymint', 'data-users']),
 'TS14': ('A nearby attacker uses a bug in the Bluetooth software', 'A3', 'E', 'Code runs on the head unit without pairing', 'operational', 'Major', 'Medium', ['hardening', 'connectivity', 'vuln-mgmt']),
 'TS15': ('A known vulnerability in a chip supplier\'s software component stays unfixed in cars on the road', 'A3', 'E', 'A publicly known attack path stays open', 'operational', 'Major', 'Medium', ['supply-sdl', 'vuln-mgmt']),
 'TS16': ('Code in the Android VM breaks out through a shared device or shared memory into the instrument-cluster VM', 'A7', 'E', 'Safety displays (warning lights, camera) corrupted', 'safety', 'Severe', 'Very low', ['hypervisor']),
 'TS17': ('A cloned or modified head unit pretends to be a genuine vehicle to the manufacturer\'s online services', 'A8', 'S', 'Fraudulent use of connected services; data of the real owner exposed', 'financial', 'Moderate', 'Medium', ['keymint']),
 'TS18': ('A fleet-wide attack campaign goes undetected for months', 'A1', 'R', 'Damage grows unnoticed; no evidence for response', 'operational', 'Major', 'Medium', ['ids-vsoc', 'vuln-mgmt']),
 'TS19': ('A security control fails closed and blanks the rear-view camera or bricks the head unit', 'A7', 'D', 'Safety function lost through our own control; recalls', 'safety', 'Severe', 'Medium', ['usable']),
}
def rows():
    out = []
    for k, v in TS.items():
        r = risk(v[5], v[6])
        out.append(dict(id=k, title=v[0], asset=v[1], stride=v[2], damage=v[3], category=v[4], impact=v[5], feas=v[6], risk=r, treat=treatment(r), lessons=v[7]))
    return out
if __name__ == '__main__':
    for r in rows(): print(r['id'], r['impact'], r['feas'], r['risk'], r['treat'])
