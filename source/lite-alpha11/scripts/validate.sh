#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"
for f in scripts/*.sh; do bash -n "$f"; done
sh -n overlay/includes.chroot/usr/local/bin/annios-info
for f in overlay/includes.chroot/usr/local/bin/annios-* overlay/hooks/live/*.hook.chroot; do sh -n "$f"; done
python3 scripts/edition.py validate
python3 -m py_compile scripts/qa-install.py
bash scripts/verify-approved-brand.sh
python3 scripts/unpack-visual-v2.py
python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET
for p in Path('overlay').rglob('*'):
    if p.suffix in ('.xml', '.svg'):
        ET.parse(p)
packages=Path('overlay/package-lists/annios.list.chroot').read_text().splitlines()
assert len(packages)==len(set(packages))
assert 'live-task-xfce' in packages
assert {'user-setup','live-tools','libpam-systemd'}.issubset(packages)
assert set(["libreoffice-writer","libreoffice-calc","libreoffice-impress","libreoffice-draw","libreoffice-math","libreoffice-gtk3","libreoffice-l10n-pt-br","hunspell-pt-br","vlc","vlc-plugin-qt","mousepad","ristretto","atril","xarchiver","zip","unzip","7zip","synaptic","galculator","gparted","xfce4-taskmanager"]).issubset(packages)
import json
assert Path('overlay/includes.chroot/etc/systemd/system/annios-smoke.service').is_file()
json.loads(Path('overlay/includes.chroot/usr/share/annios/brand/tokens.json').read_text())
assert Path('overlay/includes.chroot/usr/share/annios/welcome/index.html').is_file()
print('Sintaxe shell, XML/SVG e lista de pacotes: OK')
PY
