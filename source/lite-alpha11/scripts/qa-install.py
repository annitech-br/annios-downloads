#!/usr/bin/env python3
"""CI-only offline GTK install into a fresh disposable disk, then firmware boot.
Never inject the QA preseed into the distributable ISO."""
import gzip, hashlib, json, os, pathlib, socket, subprocess, sys, tempfile, time
iso=pathlib.Path(sys.argv[1]).resolve(strict=True)
out=pathlib.Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
def run(*args,**kw):
    return subprocess.run(args,check=True,**kw)
def qmp(path,shot):
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
        s.settimeout(5)
        s.connect(str(path))
        f=s.makefile("rwb")
        json.loads(f.readline())
        for command in ({"execute":"qmp_capabilities"},{"execute":"screendump","arguments":{"filename":str(shot)}}):
            f.write((json.dumps(command)+"\n").encode()); f.flush()
            while True:
                result=json.loads(f.readline())
                if "error" in result: raise RuntimeError(result["error"])
                if "return" in result: break
def guest(cmd,name,marker,seconds,require_exit):
    serial=out/(name+".serial.log")
    serial.write_bytes(b"")
    sock=work/(name+".sock")
    started=time.monotonic()
    with (out/(name+".qemu.log")).open("w") as h:
        p=subprocess.Popen(cmd+["-serial","file:"+str(serial),"-qmp","unix:"+str(sock)+",server=on,wait=off"],stdout=h,stderr=h)
        try:
            last=-60
            previous_frame=None
            serial_offset=0
            while time.monotonic()-started<seconds:
                elapsed=int(time.monotonic()-started)
                data=serial.read_bytes()
                if elapsed-last>=30:
                    try:
                        qmp(sock,out/(name+"-last.ppm"))
                        first=out/(name+"-first.ppm")
                        if elapsed>=10 and not first.exists():
                            first.write_bytes((out/(name+"-last.ppm")).read_bytes())
                    except (OSError,RuntimeError,ValueError): pass
                    frame=out/(name+"-last.ppm")
                    digest=hashlib.sha256(frame.read_bytes()).hexdigest()[:16] if frame.exists() else 'unavailable'
                    print(name,elapsed,"s",len(data),"serial bytes; framebuffer",digest,"changed" if digest!=previous_frame else "unchanged",flush=True)
                    previous_frame=digest
                    if len(data)>serial_offset:
                        # Keep diagnostic progress in the workflow log even if artifact quota is exhausted.
                        print(data[serial_offset:].decode(errors='replace')[-4000:],flush=True)
                        serial_offset=len(data)
                    last=elapsed
                rc=p.poll()
                if marker in data and (not require_exit or rc==0):
                    try: qmp(sock,out/(name+"-last.ppm"))
                    except (OSError,RuntimeError,ValueError): pass
                    return
                if rc is not None: raise RuntimeError(name+" exited without completion marker: "+str(rc))
                time.sleep(2)
            raise RuntimeError(name+" deadline exceeded")
        finally:
            if p.poll() is None:
                p.terminate()
                try: p.wait(timeout=10)
                except subprocess.TimeoutExpired: p.kill(); p.wait()
            print(serial.read_text(errors="replace")[-10000:],flush=True)
            print((out/(name+".qemu.log")).read_text(errors="replace")[-4000:],flush=True)
with tempfile.TemporaryDirectory(prefix="annios-install-qa-") as td:
    work=pathlib.Path(td)
    run("xorriso","-osirrox","on","-indev",str(iso),"-extract","/install/gtk/vmlinuz",str(work/"kernel"),"-extract","/install/gtk/initrd.gz",str(work/"initrd.gz"))
    password=run("openssl","rand","-hex","24",capture_output=True).stdout.strip()
    pw=run("openssl","passwd","-6","-stdin",input=password+b"\n",capture_output=True).stdout.decode().strip()
    preseed="""d-i debian-installer/locale string pt_BR.UTF-8
d-i keyboard-configuration/xkb-keymap select br
d-i netcfg/enable boolean false
d-i netcfg/get_hostname string annios-qa
d-i netcfg/get_domain string local
d-i hw-detect/load_firmware boolean true
d-i clock-setup/utc boolean true
d-i time/zone string America/Sao_Paulo
d-i clock-setup/ntp boolean false
d-i passwd/root-login boolean false
d-i passwd/user-fullname string ANNiOS QA
d-i passwd/username string anniosqa
d-i passwd/user-password-crypted password """+pw+"""
d-i partman-auto/disk string /dev/sda
d-i partman-auto/method string regular
d-i partman-auto/choose_recipe select atomic
d-i partman-partitioning/confirm_write_new_label boolean true
d-i partman/choose_partition select finish
d-i partman/confirm boolean true
d-i partman/confirm_nooverwrite boolean true
d-i live-installer/enable boolean true
d-i apt-setup/use_mirror boolean false
d-i apt-setup/services-select multiselect
d-i apt-setup/cdrom/set-first boolean false
d-i pkgsel/run_tasksel boolean false
d-i pkgsel/upgrade select none
popularity-contest popularity-contest/participate boolean false
d-i grub-installer/only_debian boolean true
d-i grub-installer/with_other_os boolean false
d-i grub-installer/bootdev string /dev/sda
d-i finish-install/reboot_in_progress note
d-i preseed/late_command string sh /annios-qa-late.sh
"""
    (work/"preseed.cfg").write_text(preseed)
    (work/"annios-qa-late.sh").write_text("""#!/bin/sh
set -eu
exec >/dev/ttyS0 2>&1
test -c /dev/fb0
# Verify actual graphical server and frontend, not a kernel argument.
ps | grep -E '[X]org|[X]fbdev'
found=false
for p in /proc/[0-9]*/environ; do
    if tr '\\000' '\\n' < "$p" 2>/dev/null | grep -qx 'DEBIAN_FRONTEND=gtk'; then found=true; break; fi
done
[ "$found" = true ]
test -x /target/usr/bin/xfce4-session
test -s /target/usr/share/annios/brand/logo.svg
mkdir -p /target/usr/local/lib /target/etc/systemd/system/graphical.target.wants
cat >/target/usr/local/lib/annios-qa-installed <<'EOF'
#!/bin/sh
set -eu
exec >/dev/ttyS0 2>&1
! mountpoint -q /run/live/medium
! grep -qw 'boot=live' /proc/cmdline
getent passwd anniosqa
# Validate installed account metadata without exposing password hashes.
uid=$(id -u anniosqa)
[ "$uid" -ge 1000 ]
id -nG anniosqa | tr ' ' '\\n' | grep -qx sudo
test "$(stat -c %u /home/anniosqa)" = "$uid"
passwd -S root | awk '$2=="L"{ok=1} END{exit !ok}'
passwd -S anniosqa | awk '$2=="P"{ok=1} END{exit !ok}'
locale -a | grep -qi '^pt_BR[.]utf8
grep -q '^PRETTY_NAME="ANNiOS ' /etc/os-release
systemctl is-active --quiet lightdm.service
printf '\\nANNIOS_INSTALLED_BOOT_PASS\\n'
EOF
chmod 755 /target/usr/local/lib/annios-qa-installed
cat >/target/etc/systemd/system/annios-qa-installed.service <<'EOF'
[Unit]
Description=Disposable CI installed-system verification
After=display-manager.service
Wants=display-manager.service
[Service]
Type=oneshot
ExecStart=/usr/local/lib/annios-qa-installed
[Install]
WantedBy=graphical.target
EOF
ln -s ../annios-qa-installed.service /target/etc/systemd/system/graphical.target.wants/annios-qa-installed.service
printf '\\nANNIOS_GTK_INSTALL_LATE_PASS\\n'
""")
    # Start diagnostic logging from the installer startup hooks, independent of
    # whether a preseed early_command is supported for initrd preseeding.
    # The ISO is never modified: only the disposable QA initramfs receives this hook.
    hook=work/'lib/debian-installer-startup.d/S99annios-qa-serial'
    hook.parent.mkdir(parents=True,exist_ok=True)
    hook.write_text("""#!/bin/sh
if [ -c /dev/ttyS0 ]; then
    (
        printf '\\nANNIOS_QA_INSTALLER_STARTUP\\n'
        while [ ! -f /var/log/syslog ]; do sleep 1; done
        # Avoid verbose debconf output and exclude credential-related lines.
        tail -n +1 -f /var/log/syslog | grep -viE 'password|passwd|secret|credential'
    ) </dev/null >/dev/ttyS0 2>&1 &
    (
        while :; do
            sleep 60
            echo 'ANNIOS_QA_PROCESS_SNAPSHOT'
            ps | grep -E '[X]org|[m]ain-menu|[d]ebconf|[p]artman|[l]ive-installer|[g]rub-installer' | grep -viE 'password|passwd|secret|credential' || true
            if [ -f /var/log/Xorg.0.log ]; then tail -n 10 /var/log/Xorg.0.log; fi
        done
    ) </dev/null >/dev/ttyS0 2>&1 &
fi
""")
    hook.chmod(0o755)
    # Let the graphical initrd select GTK at S60frontend, after startup/preseed.
    # Do not export DEBIAN_FRONTEND=gtk from the kernel command line: early
    # debconf invocations may start a competing X server. Leave VGA as console;
    # the diagnostic hook writes directly to ttyS0 independently.
    # Concatenated gzip newc archive is supported by the Linux initramfs loader.
    with (work/"qa-initrd.gz").open("wb") as f:
        f.write((work/"initrd.gz").read_bytes())
        archive=run("cpio","-o","-H","newc",input=b"preseed.cfg\nannios-qa-late.sh\nlib/debian-installer-startup.d/S99annios-qa-serial\n",cwd=work,capture_output=True).stdout
        f.write(gzip.compress(archive,mtime=0))
    disk=work/"target.qcow2"
    run("qemu-img","create","-f","qcow2",str(disk),"20G")
    kvm=os.access("/dev/kvm",os.R_OK|os.W_OK)
    accel=["-accel","kvm","-cpu","host"] if kvm else ["-accel","tcg,thread=multi"]
    base=["qemu-system-x86_64",*accel,"-m","4096","-smp","2","-display","none","-vga","std","-nic","none","-monitor","none","-drive",f"file={disk},format=qcow2,if=ide,index=0"]
    guest(base+["-cdrom",str(iso),"-kernel",str(work/"kernel"),"-initrd",str(work/"qa-initrd.gz"),"-append","vga=788 auto=true priority=critical debian-installer/locale=pt_BR.UTF-8 keyboard-configuration/xkb-keymap=br ---","-no-reboot"],"gtk-install",b"ANNIOS_GTK_INSTALL_LATE_PASS",1500,True)
    guest(base+["-boot","c","-no-reboot"],"installed-boot",b"ANNIOS_INSTALLED_BOOT_PASS",300,False)
    (out/"install-result.txt").write_text("PASS: GTK installer completed and installed system booted from disposable disk without ISO; LightDM active.\n")
    print("ANNIOS_FULL_INSTALL_PASS",flush=True)

test -s /usr/share/icons/ANNiOS/index.theme
test -x /usr/bin/atril
test -x /usr/local/bin/annios-datetime
test -x /usr/bin/apt
test -x /usr/bin/xfce4-session
grep -q '^PRETTY_NAME="ANNiOS ' /etc/os-release
systemctl is-active --quiet lightdm.service
printf '\\nANNIOS_INSTALLED_BOOT_PASS\\n'
EOF
chmod 755 /target/usr/local/lib/annios-qa-installed
cat >/target/etc/systemd/system/annios-qa-installed.service <<'EOF'
[Unit]
Description=Disposable CI installed-system verification
After=display-manager.service
Wants=display-manager.service
[Service]
Type=oneshot
ExecStart=/usr/local/lib/annios-qa-installed
[Install]
WantedBy=graphical.target
EOF
ln -s ../annios-qa-installed.service /target/etc/systemd/system/graphical.target.wants/annios-qa-installed.service
printf '\\nANNIOS_GTK_INSTALL_LATE_PASS\\n'
""")
    # Start diagnostic logging from the installer startup hooks, independent of
    # whether a preseed early_command is supported for initrd preseeding.
    # The ISO is never modified: only the disposable QA initramfs receives this hook.
    hook=work/'lib/debian-installer-startup.d/S99annios-qa-serial'
    hook.parent.mkdir(parents=True,exist_ok=True)
    hook.write_text("""#!/bin/sh
if [ -c /dev/ttyS0 ]; then
    (
        printf '\\nANNIOS_QA_INSTALLER_STARTUP\\n'
        while [ ! -f /var/log/syslog ]; do sleep 1; done
        # Avoid verbose debconf output and exclude credential-related lines.
        tail -n +1 -f /var/log/syslog | grep -viE 'password|passwd|secret|credential'
    ) </dev/null >/dev/ttyS0 2>&1 &
    (
        while :; do
            sleep 60
            echo 'ANNIOS_QA_PROCESS_SNAPSHOT'
            ps | grep -E '[X]org|[m]ain-menu|[d]ebconf|[p]artman|[l]ive-installer|[g]rub-installer' | grep -viE 'password|passwd|secret|credential' || true
            if [ -f /var/log/Xorg.0.log ]; then tail -n 10 /var/log/Xorg.0.log; fi
        done
    ) </dev/null >/dev/ttyS0 2>&1 &
fi
""")
    hook.chmod(0o755)
    # Let the graphical initrd select GTK at S60frontend, after startup/preseed.
    # Do not export DEBIAN_FRONTEND=gtk from the kernel command line: early
    # debconf invocations may start a competing X server. Leave VGA as console;
    # the diagnostic hook writes directly to ttyS0 independently.
    # Concatenated gzip newc archive is supported by the Linux initramfs loader.
    with (work/"qa-initrd.gz").open("wb") as f:
        f.write((work/"initrd.gz").read_bytes())
        archive=run("cpio","-o","-H","newc",input=b"preseed.cfg\nannios-qa-late.sh\nlib/debian-installer-startup.d/S99annios-qa-serial\n",cwd=work,capture_output=True).stdout
        f.write(gzip.compress(archive,mtime=0))
    disk=work/"target.qcow2"
    run("qemu-img","create","-f","qcow2",str(disk),"20G")
    kvm=os.access("/dev/kvm",os.R_OK|os.W_OK)
    accel=["-accel","kvm","-cpu","host"] if kvm else ["-accel","tcg,thread=multi"]
    base=["qemu-system-x86_64",*accel,"-m","4096","-smp","2","-display","none","-vga","std","-nic","none","-monitor","none","-drive",f"file={disk},format=qcow2,if=ide,index=0"]
    guest(base+["-cdrom",str(iso),"-kernel",str(work/"kernel"),"-initrd",str(work/"qa-initrd.gz"),"-append","vga=788 auto=true priority=critical debian-installer/locale=pt_BR.UTF-8 keyboard-configuration/xkb-keymap=br ---","-no-reboot"],"gtk-install",b"ANNIOS_GTK_INSTALL_LATE_PASS",1500,True)
    guest(base+["-boot","c","-no-reboot"],"installed-boot",b"ANNIOS_INSTALLED_BOOT_PASS",300,False)
    (out/"install-result.txt").write_text("PASS: GTK installer completed and installed system booted from disposable disk without ISO; LightDM active.\n")
    print("ANNIOS_FULL_INSTALL_PASS",flush=True)
