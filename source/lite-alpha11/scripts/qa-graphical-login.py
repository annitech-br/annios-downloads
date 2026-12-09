#!/usr/bin/env python3
"""CI-only OEM pilot installation into a fresh disposable disk; verify first boot and provisioning.
Never inject the QA preseed into the distributable ISO."""
import gzip, hashlib, json, os, pathlib, secrets, shutil, socket, subprocess, sys, tempfile, time
iso=pathlib.Path(sys.argv[1]).resolve(strict=True)
out=pathlib.Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
# Disposable guest credential: never included in scripts, logs, or artifacts.
qa_password = secrets.token_hex(12)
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
def keyboard(path, sequences):
    """Use the virtual keyboard only; never send a password via shell or guest agent."""
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as sock:
        sock.settimeout(10)
        sock.connect(str(path))
        f=sock.makefile("rwb")
        json.loads(f.readline())
        def execute(command,args=None):
            request={"execute":command}
            if args is not None: request["arguments"]=args
            f.write((json.dumps(request)+"\n").encode()); f.flush()
            while True:
                result=json.loads(f.readline())
                if "error" in result: raise RuntimeError("QMP input failed")
                if "return" in result: return
        execute("qmp_capabilities")
        for key in sequences:
            execute("human-monitor-command",{"command-line":"sendkey "+key+" 60"})
            time.sleep(0.12)
def textkeys(value):
    return ["spc" if c==" " else c for c in value]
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
            wizard_sent=False
            login_sent=0
            while time.monotonic()-started<seconds:
                elapsed=int(time.monotonic()-started)
                data=serial.read_bytes()
                # No internal provisioning call: exercise the actual GTK fields.
                if b"ANNIOS_QA_WIZARD_READY" in data and not wizard_sent:
                    time.sleep(3)
                    qmp(sock,out/(name+"-wizard.ppm"))
                    keyboard(sock,["ctrl-a"]+textkeys("teste annios")+["tab"]+textkeys("anniosqa")+["tab"]+textkeys(qa_password)+["tab"]+textkeys(qa_password)+["ret"])
                    wizard_sent=True
                    print("QA: submitted account via virtual keyboard",flush=True)
                if b"ANNIOS_QA_GREETER_READY" in data and not login_sent:
                    # Verified screenshot: username is initially focused and the
                    # password is a separate entry. Do not type secrets into username.
                    time.sleep(3)
                    qmp(sock,out/(name+"-greeter.ppm"))
                    keyboard(sock,["ctrl-a"]+textkeys("anniosqa")+["tab","ctrl-a"]+textkeys(qa_password)+["ret"])
                    login_sent=1
                    print("QA: submitted username and password to separate fields",flush=True)
                if b"ANNIOS_QA_GUEST_FAIL" in data:
                    qmp(sock,out/(name+"-failure.ppm"))
                    raise RuntimeError(name+" guest assertion failed")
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
    # Read the actual pilot preseed from the ISO. Add disk automation ONLY
    # to the disposable VM initrd, never to the distributed image.
    run("xorriso","-osirrox","on","-indev",str(iso),"-extract","/annios-express.cfg",str(work/"express.cfg"))
    original=(work/"express.cfg").read_text()
    assert "d-i passwd/make-user boolean false" in original
    assert "d-i passwd/root-password-crypted password !!" in original.splitlines()
    assert not any(line.startswith("d-i partman") for line in original.splitlines())
    preseed="\n".join(line for line in original.splitlines() if not line.startswith("d-i preseed/late_command"))+"\n"
    preseed+="""d-i partman-auto/disk string /dev/sda
d-i partman-auto/method string regular
d-i partman-partitioning/default_label string gpt
d-i partman-partitioning/choose_label select gpt
d-i partman-auto/choose_recipe select atomic
d-i partman-partitioning/confirm_write_new_label boolean true
d-i partman/choose_partition select finish
d-i partman/confirm boolean true
d-i partman/confirm_nooverwrite boolean true
d-i live-installer/enable boolean true
d-i grub-installer/only_debian boolean true
d-i grub-installer/with_other_os boolean false
d-i grub-installer/bootdev string /dev/sda
d-i finish-install/reboot_in_progress note
d-i preseed/late_command string in-target /usr/local/lib/annios-oem/prepare && sh /annios-qa-late.sh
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
test -d /sys/firmware/efi
test -d /target/boot/efi/EFI
find /target/boot/efi/EFI -type f -iname '*.efi' | grep -q .
echo ANNIOS_QA_UEFI_INSTALL_PASS
mkdir -p /target/usr/local/lib /target/etc/systemd/system/graphical.target.wants
cat >/target/usr/local/lib/annios-qa-installed <<'EOF'
#!/bin/sh
set -eu
exec >/dev/ttyS0 2>&1
trap 'rc=$?; if [ "$rc" -ne 0 ]; then echo ANNIOS_QA_GUEST_FAIL; fi' EXIT
! mountpoint -q /run/live/medium
! grep -qw 'boot=live' /proc/cmdline
test -d /sys/firmware/efi
mountpoint -q /boot/efi
test "$(findmnt -n -o FSTYPE /boot/efi)" = vfat
find /boot/efi/EFI -type f -iname '*.efi' | grep -q .
echo ANNIOS_QA_UEFI_DISK_BOOT_PASS
if [ ! -f /var/lib/annios-oem/complete ]; then
    test -f /var/lib/annios-oem/ready
    ! getent passwd anniosqa
    passwd -S root | awk '$2=="L"{ok=1} END{exit !ok}'
    passwd -S annios-setup | awk '$2=="L"{ok=1} END{exit !ok}'
    attempt=0
    until pgrep -u annios-setup -f '/usr/local/lib/annios-oem/wizard' >/dev/null; do
        attempt=$((attempt+1))
        [ "$attempt" -lt 90 ] || { echo 'OEM wizard did not start'; exit 1; }
        sleep 1
    done
    echo ANNIOS_QA_WIZARD_READY
    attempt=0
    until test -f /var/lib/annios-oem/complete; do
        attempt=$((attempt+1))
        [ "$attempt" -lt 150 ] || { echo 'GUI account creation did not complete'; exit 1; }
        sleep 1
    done
    echo ANNIOS_QA_GUI_PROVISION_PASS
else
    ! getent passwd annios-setup
    echo ANNIOS_QA_REBOOT_CLEANUP_PASS
fi
getent passwd anniosqa
uid=$(id -u anniosqa)
[ "$uid" -ge 1000 ]
id -nG anniosqa | tr ' ' '\\n' | grep -qx sudo
test "$(stat -c %u /home/anniosqa)" = "$uid"
passwd -S root | awk '$2=="L"{ok=1} END{exit !ok}'
passwd -S anniosqa | awk '$2=="P"{ok=1} END{exit !ok}'
test ! -e /etc/sudoers.d/annios-oem
test ! -e /etc/lightdm/lightdm.conf.d/99-annios-oem.conf
attempt=0
until ! pgrep -u annios-setup -f '/usr/local/lib/annios-oem/wizard' >/dev/null 2>&1 && pgrep -u lightdm -f 'lightdm-gtk-greeter' >/dev/null; do
    attempt=$((attempt+1))
    [ "$attempt" -lt 90 ] || { echo 'Normal login screen did not start'; exit 1; }
    sleep 1
done
echo ANNIOS_QA_GREETER_READY
attempt=0
until pgrep -u anniosqa -x xfce4-session >/dev/null; do
    attempt=$((attempt+1))
    if [ "$attempt" -ge 150 ]; then
        echo 'Graphical authentication did not create an XFCE session'
        # Log only authentication/session outcomes for this disposable account.
        # Do not dump arbitrary usernames, environment variables or credentials.
        journalctl -b -u lightdm.service --no-pager -o cat | grep -E 'session (opened|closed) for user anniosqa([ (]|$)|authentication failure.*user=anniosqa([ ]|$)' || :
        loginctl list-sessions --no-legend | awk '$3=="anniosqa" {print "Session:",$1,$2,$3,$4}'
        exit 1
    fi
    sleep 1
done
session_pid=$(pgrep -u anniosqa -x xfce4-session | head -n 1)
tr '\\000' '\\n' </proc/"$session_pid"/environ | grep -Ei '^LANG=pt_BR[.]UTF-8$'
echo ANNIOS_QA_GRAPHICAL_LOGIN_PASS
# Verify the effective per-user settings of the actual graphical session.
attempt=0
until test -S /run/user/"$uid"/bus && pgrep -u anniosqa -x xfce4-panel >/dev/null; do
    attempt=$((attempt+1))
    [ "$attempt" -lt 60 ] || exit 1
    sleep 1
done
query() {
    runuser -u anniosqa -- env XDG_RUNTIME_DIR="/run/user/$uid" DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" "$@"
}
query xfconf-query -c xfce4-panel -p /panels/panel-1/position | grep -q '^p=10;'
query xfconf-query -c xfce4-panel -p /plugins/plugin-9 | grep -qx power-manager-plugin
query env XDG_CURRENT_DESKTOP=XFCE xdg-mime query default application/pdf | grep -qx atril.desktop
echo ANNIOS_QA_DESKTOP_DEFAULTS_PASS
locale -a | grep -qi '^pt_BR[.]utf8$'
test -s /usr/share/icons/ANNiOS/index.theme
test -x /usr/bin/atril
test -x /usr/local/bin/annios-datetime
test -x /usr/local/bin/annios-control
test -x /usr/local/bin/annios-audio-info
test -s /etc/xdg/autostart/annios-first-login.desktop
test -s /usr/share/applications/annios-control.desktop
sh -n /usr/local/bin/annios-control
test -x /usr/bin/apt
test -f /var/lib/annios/apt-first-boot/complete
systemctl is-enabled --quiet annios-apt-first-boot.service
/usr/bin/python3 -c 'import apt_pkg; apt_pkg.init(); s=apt_pkg.SourceList(); assert s.read_main_list(); assert {"trixie","trixie-updates","trixie-security"}.issubset({i.dist for i in s.list if i.uri.startswith(("http://","https://"))}); assert not any(i.uri.startswith("cdrom:") for i in s.list)'
echo ANNIOS_INSTALLED_APT_SOURCES_PASS
test -x /usr/bin/xfce4-session
grep -q '^PRETTY_NAME="ANNiOS ' /etc/os-release
systemctl is-active --quiet lightdm.service
sync
printf '\\nANNIOS_OEM_INSTALLED_BOOT_PASS\\n'
systemctl --no-block poweroff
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
    # Use a real virtual UEFI implementation and persistent NVRAM.
    # Secure Boot remains outside this non-secure OVMF test.
    code=pathlib.Path("/usr/share/OVMF/OVMF_CODE_4M.fd").resolve(strict=True)
    nvram=work/"OVMF_VARS.fd"
    shutil.copyfile("/usr/share/OVMF/OVMF_VARS_4M.fd",nvram)
    base=["qemu-system-x86_64",*accel,"-machine","q35","-m","4096","-smp","2","-display","none","-vga","std","-monitor","none",
          "-drive",f"if=pflash,unit=0,format=raw,readonly=on,file={code}",
          "-drive",f"if=pflash,unit=1,format=raw,file={nvram}",
          "-drive",f"file={disk},format=qcow2,if=ide,index=0"]
    guest(base+["-nic","none","-cdrom",str(iso),"-kernel",str(work/"kernel"),"-initrd",str(work/"qa-initrd.gz"),"-append","vga=788 auto=true priority=critical debian-installer/locale=pt_BR.UTF-8 keyboard-configuration/xkb-keymap=br ---","-no-reboot"],"gtk-install",b"ANNIOS_GTK_INSTALL_LATE_PASS",1500,True)
    guest(base+["-nic","none","-boot","c","-no-reboot"],"installed-boot",b"ANNIOS_OEM_INSTALLED_BOOT_PASS",720,True)
    guest(base+["-nic","none","-boot","c","-no-reboot"],"reboot-login",b"ANNIOS_OEM_INSTALLED_BOOT_PASS",720,True)
    assert b"ANNIOS_QA_UEFI_INSTALL_PASS" in (out/"gtk-install.serial.log").read_bytes()
    assert b"ANNIOS_QA_GUI_PROVISION_PASS" in (out/"installed-boot.serial.log").read_bytes()
    assert b"ANNIOS_QA_REBOOT_CLEANUP_PASS" in (out/"reboot-login.serial.log").read_bytes()
    for name in ("installed-boot","reboot-login"):
        assert b"ANNIOS_QA_UEFI_DISK_BOOT_PASS" in (out/(name+".serial.log")).read_bytes()
        assert b"ANNIOS_QA_GRAPHICAL_LOGIN_PASS" in (out/(name+".serial.log")).read_bytes()
        assert b"ANNIOS_QA_DESKTOP_DEFAULTS_PASS" in (out/(name+".serial.log")).read_bytes()
    (out/"install-result.txt").write_text("PASS: UEFI installation with GPT and mounted ESP; virtual keyboard completed the installed first-boot wizard, authenticated the new XFCE account, verified locale and desktop defaults, rebooted, removed temporary account, and authenticated again.\n")
    print("ANNIOS_UEFI_INSTALL_AND_REBOOT_PASS",flush=True)
