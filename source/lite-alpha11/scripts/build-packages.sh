#!/usr/bin/env bash
# Build a versioned .deb from ANNiOS-owned desktop utilities and optionally
# prepare a signed APT repository. No network publication or private-key export.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
version=${ANNIOS_PACKAGE_VERSION:-0.1~alpha12.1}
out=${1:-"$root/dist/packages"}
key=${ANNIOS_SIGNING_KEY:-}
dpkg --validate-version "$version"
mkdir -p "$out"
out=$(realpath "$out")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
pkg="$tmp/annios-desktop-tools"
overlay="$root/overlay/includes.chroot"
mkdir -p "$pkg/DEBIAN"
for name in annios-control annios-audio-info annios-datetime; do
    install -D -m 755 "$overlay/usr/local/bin/$name" "$pkg/usr/bin/$name"
done
for name in annios-control annios-sound annios-packages annios-backup annios-first-steps annios-datetime; do
    src="$overlay/usr/share/applications/$name.desktop"
    install -D -m 644 "$src" "$pkg/usr/share/applications/$name.desktop"
    sed -i 's|/usr/local/bin/annios-control|/usr/bin/annios-control|g; s|/usr/local/bin/annios-datetime|/usr/bin/annios-datetime|g' "$pkg/usr/share/applications/$name.desktop"
done
sed -i 's|/usr/local/bin/annios-audio-info|/usr/bin/annios-audio-info|g' "$pkg/usr/bin/annios-control"
install -D -m 644 "$overlay/etc/xdg/autostart/annios-first-login.desktop" "$pkg/etc/xdg/autostart/annios-first-login.desktop"
sed -i 's|/usr/local/bin/annios-control|/usr/bin/annios-control|g' "$pkg/etc/xdg/autostart/annios-first-login.desktop"
install -D -m 644 "$root/LICENSE" "$pkg/usr/share/doc/annios-desktop-tools/copyright"
cat >"$pkg/DEBIAN/control" <<EOF
Package: annios-desktop-tools
Version: $version
Architecture: all
Maintainer: AnnITech
Section: utils
Priority: optional
Depends: zenity, coreutils, systemd, alsa-utils, pipewire-pulse, wireplumber, pavucontrol, xdg-utils, network-manager-gnome, xfce4-settings, xfce4-power-manager, synaptic
Description: ANNiOS desktop configuration and diagnostics
 Graphical control center, audio diagnostics, date and time,
 file backup and first-login welcome guide for ANNiOS Lite.
EOF
mkdir -p "$out/pool/main/a/annios-desktop-tools"
deb="$out/pool/main/a/annios-desktop-tools/annios-desktop-tools_${version}_all.deb"
dpkg-deb --root-owner-group --build "$pkg" "$deb"
dpkg-deb --info "$deb"
# No trust bypass: refuse to generate usable repository metadata without a key.
if [[ -z "$key" ]]; then
    printf '%s\n' 'Pacote experimental gerado. Repositório assinado NÃO publicado.'
    exit 0
fi
command -v apt-ftparchive >/dev/null
command -v gpg >/dev/null
gpg --batch --list-secret-keys "$key" >/dev/null
(
    cd "$out"
    dist=dists/experimental
    mkdir -p "$dist/main/binary-amd64"
    apt-ftparchive packages pool > "$dist/main/binary-amd64/Packages"
    gzip -n -k -f "$dist/main/binary-amd64/Packages"
    rm -f "$dist/InRelease" "$dist/Release.gpg" "$dist/Release"
    apt-ftparchive -o APT::FTPArchive::Release::Origin=ANNiOS \
      -o APT::FTPArchive::Release::Label=ANNiOS \
      -o APT::FTPArchive::Release::Suite=experimental \
      -o APT::FTPArchive::Release::Codename=experimental \
      -o APT::FTPArchive::Release::Architectures=amd64 \
      -o APT::FTPArchive::Release::Components=main \
      release "$dist" > "$tmp/Release"
    cp "$tmp/Release" "$dist/Release"
    gpg --batch --yes --local-user "$key" --clearsign --output "$dist/InRelease" "$dist/Release"
    gpg --batch --yes --local-user "$key" --armor --detach-sign --output "$dist/Release.gpg" "$dist/Release"
    gpg --batch --export "$key" > "$tmp/annios-archive-keyring.gpg"
    gpgv --keyring "$tmp/annios-archive-keyring.gpg" "$dist/InRelease"
    install -m 644 "$tmp/annios-archive-keyring.gpg" annios-archive-keyring.gpg
)
printf '%s\n' 'Metadados assinados preparados localmente; publicação e integração do cliente são etapas separadas.'
