#!/usr/bin/env python3
"""Compose isolated ANNiOS profiles from the approved Lite source tree."""
import argparse, html, json, pathlib, re, shutil, shlex
ROOT = pathlib.Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / "editions/catalog.json").read_text())
EDITIONS = CAT["editions"]
LITE = (ROOT / "overlay/package-lists/annios.list.chroot").read_text().split()
def packages(key):
    e = EDITIONS[key]
    base = {"lite": LITE, "xfce": [p for p in LITE if p not in CAT["productivity_packages"]], "headless": CAT["headless_base"]}[e["base"]]
    return list(dict.fromkeys(base + e["packages"]))
def validate():
    assert set(EDITIONS) == {"lite","security","developer","desktop","server","education","enterprise","privacy","gaming","edge","access"}
    for key,e in EDITIONS.items():
        assert re.fullmatch(r"[a-z]+",key)
        assert e["base"] in {"lite","xfce","headless"}
        assert e["ram_mib"] in (2048,4096,8192)
        assert 0 < e["max_iso_bytes"] < 7_000_000_000
        for field in ("packages","commands"):
            assert len(e[field]) == len(set(e[field])), (key,field)
            assert all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.+_-]*",p) for p in e[field]), (key,field)
        ps=packages(key)
        assert "live-task-xfce" in ps if e["base"] != "headless" else "live-task-xfce" not in ps
        assert "lightdm" in ps if e["base"] != "headless" else "lightdm" not in ps
    assert packages("lite") == LITE
def prepare(key, config):
    e=EDITIONS[key]
    if key=="lite":
        return
    ch=config/"includes.chroot"
    usr=ch/"usr/local/bin"
    share=ch/"usr/share/annios"
    (config/"package-lists/annios.list.chroot").write_text("\n".join(packages(key))+"\n")
    (share/"release").write_text('NAME="ANNiOS '+e["name"]+'"\nVERSION=0.1-alpha\nBASE="Debian 13 (trixie)"\nDEVELOPER="Juan Panda Pablo M Pinheiro"\nALIASES="Panda o Pablo | Panda o Próprio"\nORIGIN="Rio de Janeiro - RJ, Brasil"\nARCH=amd64\nEDITION='+key+'\n')
    info=usr/"annios-info"
    info.write_text(info.read_text().replace("AnnI OS Lite", "ANNiOS "+e["name"]))
    welcome=share/"welcome/index.html"
    body=welcome.read_text().replace("ANNiOS Lite","ANNiOS "+e["name"]).replace("Versão experimental 0.1 alpha 11","Versão experimental 0.1 alpha")
    body=re.sub(r"<section><h2>Aplicativos incluídos</h2>.*?</section>", "<section><h2>Perfil da edição</h2><p>"+html.escape(e["description"])+". "+html.escape(e["notes"])+"</p></section>",body,flags=re.S)
    welcome.write_text(body)
    binary=config/"includes.binary/ANNIOS-LEIA-ME.txt"
    binary.write_text("ANNiOS "+e["name"]+" 0.1 Alpha (amd64)\n"+e["description"]+"\n"+e["notes"]+"\nVersão experimental: testar em VM antes de instalar.\n")
    # All explicit packages, not merely a sample of applications.
    check=usr/"annios-app-check"
    ps=packages(key)
    check.write_text("#!/bin/sh\nset -eu\nexport PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games\n"+
        "for app in "+ " ".join(e["commands"])+"; do command -v \"$app\" >/dev/null || { echo \"Missing executable: $app\" >&2; exit 1; }; done\n"+
        "status=$(dpkg-query -W -f='${db:Status-Status}\\n' "+" ".join(ps)+")\n"+
        "printf '%s\\n' \"$status\" | awk '$0 != \"installed\" {bad=1} END {exit (bad || NR != "+str(len(ps))+")}'\n"+
        "printf '\\nANNIOS_APPS_PASS\\n'\n")
    check.chmod(0o755)
    if key == "security":
        # Only the explicit isolated smoke-test boot omits the online updater.
        for name in ("clamav-freshclam.service", "clamav-freshclam-once.service", "clamav-freshclam-once.timer"):
            dropin = ch / "etc/systemd/system" / (name + ".d") / "90-annios-offline-test.conf"
            dropin.parent.mkdir(parents=True, exist_ok=True)
            dropin.write_text("[Unit]\nConditionKernelCommandLine=!annios.smoke=1\n")
    if e["base"] == "headless":
        for path in ("etc/lightdm","etc/systemd/system/lightdm.service.d","etc/skel/.config/xfce4","etc/xdg/autostart/annios-first-session.desktop","usr/share/applications","usr/share/plymouth","usr/share/backgrounds","usr/share/icons/hicolor/scalable/apps/annios.svg","usr/share/icons/ANNiOS"):
            target=ch/path
            if target.is_dir(): shutil.rmtree(target)
            elif target.exists(): target.unlink()
        for name in ("annios-first-session","annios-welcome","annios-live-lightdm","annios-audio-info","annios-about"):
            (usr/name).unlink(missing_ok=True)
        hook=config/"hooks/live/0900-annios-brand.hook.chroot"
        hook.write_text("#!/bin/sh\nset -eu\nchmod 755 /usr/local/bin/annios-info /usr/local/bin/annios-app-check /usr/local/bin/annios-smoke-check\nsystemctl enable annios-smoke.service\n")
        service=ch/"etc/systemd/system/annios-smoke.service"
        service.write_text(service.read_text().replace("After=live-config.service display-manager.service","After=live-config.service systemd-logind.service").replace("Wants=display-manager.service\n","Wants=systemd-logind.service\n").replace("WantedBy=graphical.target","WantedBy=multi-user.target"))
        script=usr/"annios-smoke-check"
        script.write_text(script.read_text().replace("step=lightdm\nsystemctl is-active --quiet lightdm.service\nprintf '\\nANNIOS_CHECK_LIGHTDM_PASS\\n'","step=headless\ntest ! -x /usr/sbin/lightdm\nsystemctl is-active --quiet systemd-logind.service\nprintf '\\nANNIOS_CHECK_HEADLESS_PASS\\n'").replace("test -s /usr/share/backgrounds/annios/default.png\n","").replace("command -v xfce4-session >/dev/null\n",""))
    # Keep brand and existing verified guest checks for graphical profiles.
def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["validate","list","packages","name","mode","limit","ram","prepare"])
    p.add_argument("edition",nargs="?",choices=EDITIONS)
    p.add_argument("config",nargs="?",type=pathlib.Path)
    args=p.parse_args()
    validate()
    if args.action=="validate": print(f"{len(EDITIONS)} profiles validated"); return
    if args.action=="list": print("\n".join(EDITIONS)); return
    if not args.edition: p.error("edition required")
    key=args.edition; e=EDITIONS[key]
    if args.action=="packages": print("\n".join(packages(key)))
    elif args.action=="name": print(e["name"])
    elif args.action=="mode": print("headless" if e["base"]=="headless" else "graphical")
    elif args.action=="limit": print(int(e["max_iso_bytes"]))
    elif args.action=="ram": print(e["ram_mib"])
    elif args.action=="prepare":
        if not args.config: p.error("config directory required")
        prepare(key,args.config)
if __name__=="__main__":
    main()
