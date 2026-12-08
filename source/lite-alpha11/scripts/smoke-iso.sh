#!/usr/bin/env bash
set -euo pipefail
ISO=$(realpath "${1:?Informe o caminho da ISO}")
OUT=$(realpath -m "${ANNIOS_QA_OUT:-$(dirname "$ISO")}")
mkdir -p "$OUT"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
xorriso -indev "$ISO" -report_el_torito plain > "$OUT/boot-catalog.txt" 2>&1
cat "$OUT/boot-catalog.txt"
grep -Eq 'El Torito boot img.*BIOS' "$OUT/boot-catalog.txt"
grep -Eq 'El Torito boot img.*UEFI' "$OUT/boot-catalog.txt"
bash "$(dirname -- "$0")/check-installer-iso.sh" "$ISO" "${ANNIOS_SMOKE_MODE:-graphical}"
# Extrai apenas os componentes necessários para inicializar o kernel.
xorriso -osirrox on -indev "$ISO" -find /live -type f -name 'vmlinuz*' -exec echo -- > "$WORK/kernels"
xorriso -osirrox on -indev "$ISO" -find /live -type f -name 'initrd*' -exec echo -- > "$WORK/initrds"
kernel=$(sed -n "/vmlinuz/{s/^'//;s/'$//;p;q;}" "$WORK/kernels")
initrd=$(sed -n "/initrd/{s/^'//;s/'$//;p;q;}" "$WORK/initrds")
[[ "$kernel" == /live/vmlinuz* && "$initrd" == /live/initrd* ]]
xorriso -osirrox on -indev "$ISO" -extract "$kernel" "$WORK/vmlinuz" -extract "$initrd" "$WORK/initrd"
python3 - "$ISO" "$WORK" "$OUT" "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)" <<'PY'
import os, pathlib, subprocess, sys, time, socket, json, wave, array
iso, work, out, root = map(pathlib.Path, sys.argv[1:])
log = out / "smoke-serial.log"
result = out / "smoke-result.txt"
hostlog = out / "smoke-qemu.log"
log.write_bytes(b"")
base = ["qemu-system-x86_64"]
accel = "tcg"
probe = ["-accel", "kvm", "-cpu", "host", "-nodefaults", "-display", "none",
         "-monitor", "stdio", "-S"]
with hostlog.open("w") as host:
    if os.access("/dev/kvm", os.R_OK | os.W_OK):
        try:
            q = subprocess.run(base + probe, input="quit\n", text=True,
                               stdout=host, stderr=host, timeout=15)
            if q.returncode == 0:
                accel = "kvm"
        except subprocess.TimeoutExpired:
            print("KVM probe timed out; falling back to TCG", file=host)
    else:
        print("KVM device unavailable; using software emulation", file=host)
    host.flush()
mode = ["-accel", "kvm", "-cpu", "host"] if accel == "kvm" else ["-accel", "tcg,thread=multi"]
limit = 600 if accel == "kvm" else 1200
print(f"Smoke test accelerator={accel}, wall-clock limit={limit}s", flush=True)
cmd = base + mode + ["-smp", "2", "-m", os.environ.get("ANNIOS_SMOKE_RAM", "4096"),
       "-cdrom", str(iso), "-kernel", str(work / "vmlinuz"), "-initrd", str(work / "initrd"),
       "-append", "boot=live components locales=pt_BR.UTF-8 keyboard-layouts=br timezone=America/Sao_Paulo hostname=annios username=annios user-fullname=ANNiOS console=ttyS0,115200 systemd.log_color=0 systemd.mask=serial-getty@ttyS0.service annios.smoke=1",
       "-vga", "std", "-display", "none", "-serial", "file:"+str(log), "-monitor", "none", "-qmp", "unix:"+str(work / "qmp.sock")+",server=on,wait=off", "-nic", "none", "-no-reboot"]
audio_file = work / "guest-audio.wav"
graphical = os.environ.get("ANNIOS_SMOKE_MODE") != "headless"
if graphical:
    cmd += ["-audiodev", "wav,id=annios_audio,path="+str(audio_file)]
    model = os.environ.get("ANNIOS_QA_AUDIO_MODEL", "hda")
    if model == "hda":
        cmd += ["-device", "intel-hda", "-device", "hda-duplex,audiodev=annios_audio"]
    elif model == "ac97":
        cmd += ["-device", "AC97,audiodev=annios_audio"]
    else:
        raise SystemExit("Unsupported QA audio model: "+model)
required = {b"ANNIOS_CHECK_AUDIO_PASS", b"ANNIOS_CHECK_INSTALLER_BRAND_PASS", b"ANNIOS_CHECK_LIVE_PASS", b"ANNIOS_CHECK_ACCOUNT_PASS", b"ANNIOS_CHECK_XFCE_SESSION_PASS", b"ANNIOS_CHECK_DESKTOP_IDENTITY_PASS", b"ANNIOS_CHECK_LIGHTDM_PASS", b"ANNIOS_CHECK_BRAND_PASS", b"ANNIOS_APPS_PASS", b"ANNIOS_SMOKE_PASS"}
if os.environ.get("ANNIOS_SMOKE_MODE") == "headless":
    required.remove(b"ANNIOS_CHECK_AUDIO_PASS")
    required.remove(b"ANNIOS_CHECK_INSTALLER_BRAND_PASS")
    required.remove(b"ANNIOS_CHECK_LIGHTDM_PASS")
    required.remove(b"ANNIOS_CHECK_XFCE_SESSION_PASS")
    required.remove(b"ANNIOS_CHECK_DESKTOP_IDENTITY_PASS")
    required.add(b"ANNIOS_CHECK_HEADLESS_PASS")
started = time.monotonic()
passed = False
reason = "wall-clock deadline exceeded"
seen = set()
last_report = -30
with hostlog.open("a") as host:
    p = subprocess.Popen(cmd, stdout=host, stderr=host)
    try:
        while time.monotonic() - started < limit:
            data = log.read_bytes().replace(b"\r", b"")
            lines = data.splitlines()
            seen = required.intersection(lines)
            failure = next((x for x in lines if x.startswith(b"ANNIOS_SMOKE_FAIL:")), None)
            if failure:
                reason = failure.decode(errors="replace")
                break
            if required.issubset(seen):
                if os.environ.get("ANNIOS_SMOKE_MODE") != "headless":
                    # Capture actual guest framebuffer and check for our distinctive navy/orange artwork.
                    time.sleep(3)
                    shot = out / "desktop-screenshot.ppm"
                    try:
                        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as q:
                            q.settimeout(10)
                            q.connect(str(work / "qmp.sock"))
                            f = q.makefile("rwb")
                            json.loads(f.readline())
                            def execute(name, args=None):
                                request = {"execute": name}
                                if args: request["arguments"] = args
                                f.write((json.dumps(request)+"\n").encode()); f.flush()
                                while True:
                                    response=json.loads(f.readline())
                                    if "error" in response: raise RuntimeError(response["error"])
                                    if "return" in response: return response["return"]
                            execute("qmp_capabilities")
                            execute("screendump", {"filename":str(shot)})
                        with shot.open("rb") as fp:
                            assert fp.readline().strip() == b"P6"
                            dims=fp.readline().strip()
                            while dims.startswith(b"#"): dims=fp.readline().strip()
                            w,h=map(int,dims.split())
                            assert fp.readline().strip()==b"255"
                            pixels=fp.read()
                        assert len(pixels)==w*h*3
                        navy=orange=0
                        for r,g,b in zip(pixels[::3],pixels[1::3],pixels[2::3]):
                            navy += abs(r-16)<=5 and abs(g-42)<=5 and abs(b-67)<=5
                            orange += abs(r-249)<=15 and abs(g-108)<=15 and abs(b-40)<=15
                        print(f"Framebuffer {w}x{h}: navy={navy/(w*h):.3f}; orange={orange}",flush=True)
                        subprocess.run(["/usr/bin/python3",str(root/"scripts/check-wallpaper.py"),str(root/"overlay/includes.chroot/usr/share/backgrounds/annios/default.svg"),str(shot)], check=True,timeout=30)
                    except Exception as e:
                        reason=f"desktop capture failed: {e}"
                        break
                passed = True
                reason = "all guest checks passed; graphical framebuffer checked when applicable"
                break
            if p.poll() is not None:
                reason = f"QEMU exited before success (exit {p.returncode})"
                break
            elapsed = int(time.monotonic() - started)
            if elapsed - last_report >= 30:
                print(f"Boot progress: {elapsed}s, serial={len(data)} bytes, checks={len(seen)}/{len(required)}", flush=True)
                last_report = elapsed
            time.sleep(2)
    finally:
        if p.poll() is None:
            p.terminate()
            try: p.wait(timeout=10)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
# A successful client call alone does not demonstrate that sound left the guest.
# QEMU closes the WAV on termination; check the captured signed PCM signal.
if passed and graphical:
    try:
        with wave.open(str(audio_file),"rb") as wav:
            assert wav.getsampwidth() == 2, "Expected 16-bit PCM"
            count=0
            peak=0
            nonzero=0
            while True:
                chunk=wav.readframes(8192)
                if not chunk: break
                samples=array.array("h",chunk)
                if sys.byteorder != "little": samples.byteswap()
                count+=len(samples)
                peak=max(peak,max(map(abs,samples),default=0))
                nonzero+=sum(abs(s)>100 for s in samples)
        summary_audio=f"Captured PCM samples={count}; peak={peak}; audible_samples={nonzero}"
        print(summary_audio,flush=True)
        (out/"audio-result.txt").write_text(summary_audio+"\n")
        if peak<500 or nonzero<1000:
            passed=False
            reason="guest audio capture was silent"
    except Exception as e:
        passed=False
        reason=f"guest audio capture failed: {e}"
duration = round(time.monotonic() - started, 1)
summary = f"{'PASS' if passed else 'FAIL'}: {reason}\naccelerator={accel}\nelapsed_seconds={duration}\nchecks={len(seen)}/{len(required)}\n"
result.write_text(summary)
print(summary)
print(log.read_text(errors="replace")[-12000:])
print(hostlog.read_text(errors="replace")[-3000:])
sys.exit(0 if passed else 1)
PY
