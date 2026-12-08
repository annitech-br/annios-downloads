#!/usr/bin/env bash
# Verify the actual ISO, not just the build configuration or desktop launcher.
set -euo pipefail
ISO=$(realpath "${1:?ISO required}")
MODE=${2:-graphical}
OUT=$(realpath -m "${ANNIOS_QA_OUT:-$(dirname "$ISO")}")
mkdir -p "$OUT"
WORK=$(mktemp -d)
# ISO extraction preserves read-only directory modes. Restore write permission
# on directories in our own temporary tree before deleting them.
cleanup() {
  local rc=$?
  trap - EXIT
  find "$WORK" -type d -exec chmod u+w {} +
  rm -rf -- "$WORK"
  exit "$rc"
}
trap cleanup EXIT
exec > >(tee "$OUT/installer-check.txt") 2>&1
files=(/install/vmlinuz /install/initrd.gz)
if [[ "$MODE" != headless ]]; then files+=(/install/gtk/vmlinuz /install/gtk/initrd.gz); fi
for file in "${files[@]}"; do
  target="$WORK$file"
  mkdir -p "$(dirname "$target")"
  xorriso -osirrox on -indev "$ISO" -extract "$file" "$target"
  test -s "$target"
  case "$file" in
    */vmlinuz)
      test "$(dd if="$target" bs=1 skip=514 count=4 status=none)" = HdrS
      ;;
    *.gz) gzip -t "$target";;
  esac
  printf 'Installer payload OK: %s (%s bytes)\n' "$file" "$(stat -c %s "$target")"
done
# Both boot menus must reference the installer payloads that actually exist.
for directory in isolinux boot/grub; do
  target="$WORK/menu/$directory"
  mkdir -p "$(dirname "$target")"
  xorriso -osirrox on -indev "$ISO" -extract "/$directory" "$target"
  for file in "${files[@]}"; do
    grep -rF --include='*.cfg' -- "$file" "$target" >/dev/null || {
      echo "Missing installer menu reference: $directory $file" >&2
      exit 1
    }
  done
done
printf 'PASS: installer payload, gzip integrity, x86 kernel and BIOS/UEFI menu references\n'
# Direct boot of the real text installer, no host storage attached, no network.
python3 - "$ISO" "$WORK" "$OUT" <<'PY'
import os, pathlib, re, subprocess, sys, time
iso, work, out=map(pathlib.Path,sys.argv[1:])
serial=out/'installer-serial.log'
hostlog=out/'installer-qemu.log'
serial.write_bytes(b'')
accel=['-accel','kvm','-cpu','host'] if os.access('/dev/kvm',os.R_OK|os.W_OK) else ['-accel','tcg,thread=multi']
cmd=['qemu-system-x86_64',*accel,'-m','2048','-smp','2','-cdrom',str(iso),'-kernel',str(work/'install/vmlinuz'),'-initrd',str(work/'install/initrd.gz'),'-append','console=ttyS0,115200n8 DEBIAN_FRONTEND=text priority=high debian-installer/locale=en_US.UTF-8 ---','-display','none','-serial','file:'+str(serial),'-monitor','none','-nic','none','-no-reboot']
# With locale preselected, expect a human-facing installer question (not just kernel output).
pattern=re.compile(rb'choose (?:a |your )?language|select (?:a |your )?language|select your location|choose your location|configure the keyboard|keymap to use|detect and mount installation media|detect and mount cd-rom|configure the network|no network interfaces detected|debian installer main menu|select the keyboard layout|country, territory or area',re.I)
deadline=time.monotonic()+240
success=False
with hostlog.open('w') as h:
    p=subprocess.Popen(cmd,stdout=h,stderr=h)
    try:
        while time.monotonic()<deadline:
            data=serial.read_bytes()
            m=pattern.search(data)
            if m:
                print('PASS: installer interactive prompt:',m.group().decode(errors='replace'),flush=True)
                success=True
                break
            if p.poll() is not None: break
            time.sleep(2)
    finally:
        if p.poll() is None:
            p.terminate()
            try: p.wait(timeout=10)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
if not success:
    print(serial.read_text(errors='replace')[-12000:])
    raise SystemExit('Installer boot prompt was not observed; publication blocked')
PY
printf 'PASS: text installer starts; graphical interaction and complete install/reboot still need separate homologation.\n'
