#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
bash "$ROOT/scripts/verify-approved-brand.sh"
python3 "$ROOT/scripts/unpack-visual-v2.py"
[[ $EUID == 0 ]] || { echo 'Execute com sudo em uma VM Debian 13 amd64.' >&2; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_CODENAME:-} == trixie && $(dpkg --print-architecture) == amd64 ]] || { echo 'Host exigido: Debian 13 amd64.' >&2; exit 1; }
command -v lb >/dev/null || { echo 'Instale live-build primeiro.' >&2; exit 1; }
mkdir -p "$ROOT/build" "$ROOT/dist"
MODE=${1:-full}
EDITION=${ANNIOS_EDITION:-lite}
ISO_APP="ANNiOS Lite"; ISO_VOLUME=ANNIOS_LITE_A12; INSTALL_GUI=true
if [[ "$EDITION" != lite ]]; then
  [[ "$MODE" == configure ]] || { echo "Use o workflow de edições ou configure." >&2; exit 2; }
  EDITION_NAME=$(python3 "$ROOT/scripts/edition.py" name "$EDITION")
  ISO_APP="ANNiOS $EDITION_NAME"; ISO_VOLUME="ANNIOS_${EDITION^^}_A1"
  [[ $(python3 "$ROOT/scripts/edition.py" mode "$EDITION") != headless ]] || INSTALL_GUI=false
fi
case "$MODE" in
 full) WORK=$(mktemp -d "$ROOT/build/annios.XXXXXX");;
 configure) WORK="$ROOT/build/staged"; mkdir "$WORK";;
 *) echo 'Uso: build.sh [full|configure]' >&2; exit 2;;
esac
INSTALL_ARGS='debian-installer/locale=pt_BR.UTF-8 keyboard-configuration/xkb-keymap=br time/zone=America/Sao_Paulo passwd/root-login=false priority=high'
ISO_FILENAME=annios-lite-0.1-alpha12-amd64.iso
if [[ "${ANNIOS_EXPRESS:-0}" == 1 ]]; then
  [[ "$EDITION" == lite && "$INSTALL_GUI" == true ]] || { echo 'Express pilot requires Lite graphical edition.' >&2; exit 2; }
  ISO_VOLUME=ANNIOS_LITE_OEM_PILOT
  ISO_FILENAME=annios-lite-0.1-alpha12-oem-pilot-amd64.iso
  INSTALL_ARGS='debian-installer/locale=pt_BR.UTF-8 keyboard-configuration/xkb-keymap=br time/zone=America/Sao_Paulo auto=true priority=high preseed/file=/cdrom/annios-express.cfg'
fi
cd "$WORK"
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
umask 022
printf "Build workspace: %s\n" "$WORK"
findmnt -T "$WORK" || true
echo ":: ANNiOS stage: configure"
lb config --mode debian --distribution trixie --architecture amd64 --apt apt-get --apt-recommends false --cache false --apt-options '--yes -o Acquire::Retries=3' \
  --binary-image iso-hybrid --bootloaders 'syslinux grub-efi' --checksums sha256 --archive-areas 'main non-free-firmware' --parent-archive-areas 'main non-free-firmware' \
  --debian-installer live --debian-installer-gui "$INSTALL_GUI" \
  --bootappend-install "$INSTALL_ARGS" \
  --firmware-chroot true --firmware-binary true --security true --updates true \
  --apt-secure true --apt-indices true --keyring-packages debian-archive-keyring \
  --mirror-binary https://deb.debian.org/debian/ --parent-mirror-binary https://deb.debian.org/debian/ \
  --mirror-binary-security https://security.debian.org/debian-security/ --parent-mirror-binary-security https://security.debian.org/debian-security/ \
  --bootappend-live 'boot=live components quiet locales=pt_BR.UTF-8 keyboard-layouts=br timezone=America/Sao_Paulo hostname=annios username=annios user-fullname=ANNiOS' \
  --iso-application "$ISO_APP" --iso-publisher 'AnnITech' --iso-volume "$ISO_VOLUME"
cp -a "$ROOT/overlay/." config/
if [[ "${ANNIOS_EXPRESS:-0}" == 1 ]]; then
  pilot="$ROOT/experimental/oem"
  for tool in prepare provision wizard cleanup; do
    install -D -m 755 "$pilot/$tool" "config/includes.chroot/usr/local/lib/annios-oem/$tool"
  done
  install -D -m 644 "$pilot/annios-oem-cleanup.service" config/includes.chroot/etc/systemd/system/annios-oem-cleanup.service
  install -D -m 644 "$pilot/annios-express.cfg" config/includes.binary/annios-express.cfg
  printf '%s\n' python3 python3-gi gir1.2-gtk-3.0 > config/package-lists/annios-oem.list.chroot
fi
chmod 755 config/hooks/live/0999-annios-locale.hook.chroot config/includes.chroot/usr/local/lib/annios/apt-first-boot
sed -i 's/^VERSION=0.1-alpha11$/VERSION=0.1-alpha12/' config/includes.chroot/usr/share/annios/release
sed -i 's/0.1 alpha 11/0.1 alpha 12/g' config/includes.chroot/usr/share/annios/welcome/index.html
if [[ "$EDITION" != lite ]]; then python3 "$ROOT/scripts/edition.py" prepare "$EDITION" config; fi
# Use the same panel defaults for new XFCE users and sessions without a local profile.
if [[ "$EDITION" == lite ]]; then
  overlay=config/includes.chroot
  panel=xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml
  whisker=xfce4/panel/whiskermenu-1.rc
  install -D -m 644 "$overlay/etc/skel/.config/$panel" "$overlay/etc/xdg/$panel"
  install -D -m 644 "$overlay/etc/skel/.config/$whisker" "$overlay/etc/xdg/$whisker"
  # Theme is restored from the approved visual archive before copying the overlay.
  test -s "$overlay/usr/share/icons/ANNiOS/index.theme"
  xsettings=xfce4/xfconf/xfce-perchannel-xml/xsettings.xml
  python3 - "$overlay" "$xsettings" <<'PYTHEME'
from pathlib import Path
import sys, xml.etree.ElementTree as ET
overlay=Path(sys.argv[1])
paths=[overlay/"etc/xdg"/sys.argv[2],overlay/"etc/skel/.config"/sys.argv[2]]
for p in paths:
    root=ET.parse(p).getroot() if p.exists() else ET.Element("channel",name="xsettings",version="1.0")
    net=root.find("./property[@name='Net']")
    if net is None: net=ET.SubElement(root,"property",name="Net",type="empty")
    icon=net.find("./property[@name='IconThemeName']")
    if icon is None: icon=ET.SubElement(net,"property",name="IconThemeName")
    icon.set("type","string")
    icon.set("value","ANNiOS")
    p.parent.mkdir(parents=True,exist_ok=True)
    ET.ElementTree(root).write(p,encoding="utf-8",xml_declaration=True)
PYTHEME
fi
chmod 755 config/includes.chroot/usr/local/bin/annios-info config/includes.chroot/usr/local/bin/annios-app-check config/includes.chroot/usr/local/bin/annios-datetime config/includes.chroot/usr/local/bin/annios-control config/includes.chroot/usr/local/bin/annios-audio-info
# Preserve the upstream boot mechanics; customize only the copied templates.
bash "$ROOT/scripts/brand-boot.sh" config "$ISO_APP"
if [[ "$INSTALL_GUI" == true ]]; then
  # Official live-build installer overlay; use the approved light/dark logos.
  graphics=config/includes.installer/usr/share/graphics
  mkdir -p "$graphics"
  for variant in light dark; do
    source=config/includes.chroot/usr/share/annios/brand/logo.svg
    target="$graphics/logo_installer"
    if [[ "$variant" == dark ]]; then
      source=config/includes.chroot/usr/share/annios/brand/logo-inverse.svg
      target="${target}_dark"
    fi
    cp "$source" "$target.svg"
    rsvg-convert -w 300 "$source" -o "$target.png"
    # Some rootskel-gtk versions use symlinks to logo_debian*.
    legacy="${target/logo_installer/logo_debian}"
    cp "$target.png" "$legacy.png"
    cp "$target.svg" "$legacy.svg"
  done
fi
echo ":: ANNiOS stage: validate live-build config"
lb config --validate
if [[ "$MODE" == configure ]]; then
  echo "Configuração validada: $WORK"
  exit 0
fi
echo ":: ANNiOS stage: bootstrap, chroot and binary"
if ! lb build 2>&1 | tee "$ROOT/dist/build.log"; then
  echo ":: ANNiOS build failed; collecting diagnostics" >&2
  for f in chroot/debootstrap/debootstrap.log chroot/var/log/apt/term.log chroot/var/log/apt/history.log; do
    if [ -f "$f" ]; then tail -n 150 "$f" >> "$ROOT/dist/build-diagnostics.log"; fi
  done
  exit 1
fi
shopt -s nullglob
isos=("$WORK"/*.iso)
[[ ${#isos[@]} == 1 ]] || { echo 'ISO não encontrada ou saída ambígua.' >&2; exit 1; }
cp -- "${isos[0]}" "$ROOT/dist/$ISO_FILENAME"
cd "$ROOT/dist"
sha256sum "$ISO_FILENAME" > SHA256SUMS
printf 'ISO gerada em %s\n' "$ROOT/dist"
