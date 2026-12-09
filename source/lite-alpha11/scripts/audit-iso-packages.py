#!/usr/bin/env python3
"""Inventory the installed packages of a verified ISO; not a license certification."""
import argparse
import csv
import hashlib
import json
import pathlib
import re
import shutil

parser = argparse.ArgumentParser()
parser.add_argument("root", type=pathlib.Path)
parser.add_argument("output", type=pathlib.Path)
parser.add_argument("--scope", default="Verified conventional Alpha 12 ISO; not the Express pilot.")
args = parser.parse_args()
root = args.root.resolve(strict=True)
out = args.output
out.mkdir(parents=True, exist_ok=True)
notices = out / "copyright"
notices.mkdir(exist_ok=True)

def read_deb822(path):
    fields = {}
    last = None
    for line in path.read_text(encoding="utf-8", errors="strict").splitlines() + [""]:
        if not line:
            if fields:
                yield fields
            fields = {}
            last = None
        elif line[0].isspace() and last:
            fields[last] += "\n" + line[1:]
        elif ":" in line:
            last, value = line.split(":", 1)
            fields[last] = value.strip()
        else:
            raise ValueError("Invalid package status paragraph")

rows = []
sources = set()
for fields in read_deb822(root / "var/lib/dpkg/status"):
    if fields.get("Status") != "install ok installed":
        continue
    package = fields["Package"]
    version = fields["Version"]
    architecture = fields["Architecture"]
    source = fields.get("Source", package)
    match = re.fullmatch(r"([a-z0-9+.-]+)(?: \(([^)]+)\))?", source)
    if not match or not re.fullmatch(r"[a-z0-9+.-]+", package):
        raise ValueError("Invalid package or source field")
    source_package, source_version = match.group(1), match.group(2) or version
    # A binNMU changes only the binary version, not the source version.
    if not match.group(2):
        source_version = re.sub(r"\+b[0-9]+$", "", source_version)
    section = fields.get("Section", "")
    notice = root / "usr/share/doc" / package / "copyright"
    digest = ""
    try:
        resolved = notice.resolve(strict=True)
        if resolved.is_relative_to(root) and resolved.is_file():
            data = resolved.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            (notices / (package + "_" + architecture + ".copyright")).write_bytes(data)
    except (OSError, RuntimeError):
        pass
    flags = []
    if section.startswith(("non-free/", "non-free-firmware/", "contrib/")):
        flags.append("REVIEW_ARCHIVE_SECTION")
    if re.match(r"^(firmware-|intel-microcode$|amd64-microcode$)", package):
        flags.append("REVIEW_FIRMWARE")
    if not digest:
        flags.append("COPYRIGHT_NOT_RESOLVED")
    sources.add((source_package, source_version))
    rows.append((package, version, architecture, source_package, source_version,
                 section, digest, ";".join(flags)))
rows.sort()
if not rows or not any(r[0] == "xfce4" for r in rows):
    raise SystemExit("Unexpected or incomplete Lite package database")
with (out / "packages.tsv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["binary", "version", "architecture", "source", "source_version",
                     "section", "copyright_sha256", "review_flags"])
    writer.writerows(rows)
with (out / "corresponding-sources.tsv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["source", "version"])
    writer.writerows(sorted(sources))
summary = {
    "installed_binary_packages": len(rows),
    "distinct_source_versions": len(sources),
    "copyright_notices_collected": sum(bool(r[6]) for r in rows),
    "copyright_notices_unresolved": sum(not r[6] for r in rows),
    "packages_flagged_for_review": sum(bool(r[7]) for r in rows),
    "scope": args.scope,
    "license_compliance_certified": False,
    "corresponding_source_archives_collected": False,
    "publication_approved": False,
}
(out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
shutil.copyfile(root / "var/lib/dpkg/status", out / "dpkg-status")
print(json.dumps(summary, ensure_ascii=False, indent=2))
print("ANNIOS_ISO_PACKAGE_INVENTORY_PASS")
