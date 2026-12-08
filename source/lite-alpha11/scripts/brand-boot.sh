#!/usr/bin/env bash
set -euo pipefail
config=${1:?config}
name=${2:?edition name}
command -v python3 >/dev/null || { echo "Instale python3 com scripts/install-build-deps.sh." >&2; exit 1; }
# Documented live-build template override, not a replacement bootloader.
mkdir -p "$config/bootloaders"
cp -a /usr/share/live/build/bootloaders/. "$config/bootloaders/"
# Root splash.svg is shared by live-build's BIOS and GRUB themes.
cp "$config/includes.chroot/usr/share/backgrounds/annios/default.svg" "$config/bootloaders/splash.svg"
# Human-facing labels; do not rewrite paths, package IDs, kernel options or licensing.
python3 - "$config/bootloaders" "$name" <<'PY'
import pathlib, re, sys
root=pathlib.Path(sys.argv[1])
name=sys.argv[2]
for p in root.rglob("*"):
    if not p.is_file() or p.suffix not in (".cfg",".in",".txt",".lst"):
        continue
    try:
        content=p.read_text()
    except UnicodeError:
        continue
    lines=[]
    for line in content.splitlines(keepends=True):
        if re.match(r"\s*(?:menu\s+(?:title|label)|menuentry|submenu|title|title-text|desktop-color|label\s*:|text\s*=)",line,re.I):
            line=line.replace("Debian GNU/Linux",name).replace("Debian",name)
            line=line.replace("@DISTRIBUTION@",name).replace("@DISTRIBUTION_NAME@",name)
            line=re.sub(r"Graphical install\b", "Instalar "+name+" (modo gráfico)", line, flags=re.I)
            line=re.sub(r"(?<=menu label )Install(?=\s*$)", "Instalar "+name+" (modo texto)", line, flags=re.I)
            line=line.replace("Install "+name, "Instalar "+name)
        lines.append(line)
    p.write_text("".join(lines))
PY
