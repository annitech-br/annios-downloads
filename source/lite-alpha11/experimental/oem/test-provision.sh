#!/bin/sh
# CI-only test. Run exclusively in a fresh disposable Debian container.
set -eu
[ "$(id -u)" = 0 ]
case "${1:-}" in fresh|resume) ;; *) exit 2;; esac
src=/src/experimental/oem
for name in prepare provision wizard cleanup; do
    install -D -m 755 "$src/$name" "/usr/local/lib/annios-oem/$name"
done
install -D -m 644 "$src/annios-oem-cleanup.service" /etc/systemd/system/annios-oem-cleanup.service
sh -n "$src/prepare"
sh -n "$src/cleanup"
python3 -c 'import ast,pathlib; [ast.parse(pathlib.Path("/src/experimental/oem",x).read_text()) for x in ("provision","wizard")]'
/usr/local/lib/annios-oem/prepare
passwd -S root | awk '$2=="L"{ok=1} END{exit !ok}'
passwd -S annios-setup | awk '$2=="L"{ok=1} END{exit !ok}'
if id -nG annios-setup | tr ' ' '\n' | grep -qx sudo; then exit 1; fi
if runuser -u annios-setup -- sudo -n /bin/true; then echo 'Unexpected sudo authorization'; exit 1; fi
if runuser -u annios-setup -- sudo -n /usr/local/lib/annios-oem/provision extra; then exit 1; fi
if printf '%s' '{"login":"root","name":"Invalid","password":"invalid-password-test"}' | runuser -u annios-setup -- sudo -n /usr/local/lib/annios-oem/provision; then exit 1; fi
if [ "$1" = resume ]; then
    # Simulate a reboot after a locked personal user was created.
    printf '%s\n' anniosqa >/var/lib/annios-oem/pending
    useradd -m -U -s /bin/bash anniosqa
    passwd -S anniosqa | awk '$2=="L"{ok=1} END{exit !ok}'
    if printf '%s' '{"login":"anotheruser","name":"Invalid","password":"invalid-password-test"}' | runuser -u annios-setup -- sudo -n /usr/local/lib/annios-oem/provision; then exit 1; fi
fi
python3 -c 'import json,secrets; print(json.dumps(dict(login="anniosqa",name="Teste ANNiOS",password=secrets.token_urlsafe(24))))' | runuser -u annios-setup -- sudo -n /usr/local/lib/annios-oem/provision
id -nG anniosqa | tr ' ' '\n' | grep -qx sudo
passwd -S anniosqa | awk '$2=="P"{ok=1} END{exit !ok}'
passwd -S root | awk '$2=="L"{ok=1} END{exit !ok}'
test -f /var/lib/annios-oem/complete
test ! -e /var/lib/annios-oem/ready
test ! -e /etc/sudoers.d/annios-oem
test ! -e /etc/lightdm/lightdm.conf.d/99-annios-oem.conf
if printf '%s' '{"login":"anotheruser","name":"Invalid","password":"invalid-password-test"}' | runuser -u annios-setup -- sudo -n /usr/local/lib/annios-oem/provision; then exit 1; fi
/usr/local/lib/annios-oem/cleanup
! getent passwd annios-setup
! getent passwd anotheruser
if /usr/local/lib/annios-oem/prepare; then echo 'Unexpected second preparation'; exit 1; fi
echo "ANNIOS_OEM_PROVISION_PASS $1"
