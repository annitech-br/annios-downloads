#!/usr/bin/env python3
"""Scoped workaround for trixie live-build firmware discovery.
Do not disable firmware support or fabricate an empty Contents-firmware.
"""
import pathlib
import re
import subprocess
import sys

p = pathlib.Path("/usr/lib/live/build/installer_debian-installer")
source = p.read_text()
marker = "# ANNiOS explicit installer firmware selection"
if marker in source:
    print("Installer firmware workaround already applied")
    sys.exit(0)
version = subprocess.check_output(["dpkg-query", "-W", "-f=${Version}", "live-build"], text=True)
if version != "1:20250505+deb13u1":
    print("Unreviewed live-build version:", version, file=sys.stderr)
    sys.exit(1)
# The exact version logged DI_FIRMWARE_PACKAGES as firmware-linux only,
# a metapackage, before failing to generate a real firmware index.
# Add concrete firmware providers already included in the tested Live profile.
packages = "firmware-amd-graphics firmware-atheros firmware-brcm80211 firmware-intel-sound firmware-ipw2x00 firmware-iwlwifi firmware-realtek firmware-sof-signed firmware-misc-nonfree firmware-linux-free"
matches = list(re.finditer(r'^([ \t]*)Echo_debug[^\n]*DI_FIRMWARE_PACKAGES[^\n]*$', source, re.M))
if len(matches) != 1:
    raise SystemExit("Unexpected upstream script; inspect before changing it")
m = matches[0]
indent = m.group(1)
insertion = indent + marker + "\n" + indent + 'if [ "${LB_FIRMWARE_BINARY}" = "true" ]; then\n' + indent + '\tDI_FIRMWARE_PACKAGES="${DI_FIRMWARE_PACKAGES} ' + packages + '"\n' + indent + 'fi\n'
updated = source[:m.start()] + insertion + source[m.start():]
backup = p.with_name(p.name + ".annios-upstream")
backup.write_text(source)
p.write_text(updated)
subprocess.run(["sh", "-n", str(p)], check=True)
print("Patched live-build", version, "with explicit installer firmware providers:", packages)
