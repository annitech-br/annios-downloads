#!/usr/bin/env python3
"""Match ISO source versions to current authenticated Debian source indices."""
import argparse
import csv
import json
import pathlib
import re
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("inventory", type=pathlib.Path)
parser.add_argument("output", type=pathlib.Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
with args.inventory.open(encoding="utf-8", newline="") as f:
    required = {(r["source"], r["version"]) for r in csv.DictReader(f, delimiter="\t")}
if not required:
    raise SystemExit("No source inventory")

def records(lines):
    entry = {}
    field = None
    for line in lines:
        line = line.rstrip("\n")
        if not line.strip():
            if entry:
                yield entry
            entry, field = {}, None
        elif line[0].isspace() and field:
            entry[field] += "\n" + line.strip()
        elif ":" in line:
            field, val = line.split(":", 1)
            entry[field] = val.strip()
        else:
            raise ValueError("Malformed source index")
    if entry:
        yield entry

def archive_url(index):
    name = index.name
    if name.startswith("deb.debian.org_debian_dists_"):
        return "https://deb.debian.org/debian/"
    if name.startswith("security.debian.org_debian-security_dists_"):
        return "https://security.debian.org/debian-security/"
    raise ValueError("Unexpected index origin: " + name)

indices = sorted(p for p in pathlib.Path("/var/lib/apt/lists").glob("*_source_Sources*") if p.is_file())
if not indices:
    raise SystemExit("No authenticated source indices available")
found = {}
versions = {}
for index in indices:
    base = archive_url(index)
    with subprocess.Popen(["/usr/lib/apt/apt-helper", "cat-file", str(index)],
                          stdout=subprocess.PIPE, text=True, encoding="utf-8") as proc:
        for r in records(proc.stdout):
            package, version = r.get("Package"), r.get("Version")
            if not package or not version:
                continue
            versions.setdefault(package, set()).add(version)
            if (package, version) not in required:
                continue
            directory = r["Directory"]
            if not directory.startswith("pool/") or ".." in pathlib.PurePosixPath(directory).parts:
                raise ValueError("Invalid source archive directory")
            files = []
            for line in r.get("Checksums-Sha256", "").splitlines():
                if not line.strip():
                    continue
                sha, size, filename = line.split()
                if not re.fullmatch(r"[a-f0-9]{64}", sha) or not size.isdigit() or not re.fullmatch(r"[A-Za-z0-9.+_~:-]+", filename):
                    raise ValueError("Invalid source archive metadata")
                files.append({"url": base + directory + "/" + filename,
                              "sha256": sha, "bytes": int(size)})
            if not files or not any(x["url"].endswith(".dsc") for x in files):
                raise ValueError("Missing source archive checksums")
            found.setdefault((package, version), []).append({"index": index.name, "files": files})
        if proc.wait() != 0:
            raise RuntimeError("Unable to read source index")

missing = sorted(required - found.keys())
with (args.output / "source-matches.tsv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["source", "version", "status", "index_count", "other_indexed_versions"])
    for package, version in sorted(required):
        matches = found.get((package, version), [])
        w.writerow([package, version, "EXACT_INDEX_MATCH" if matches else "NEEDS_ARCHIVE_LOOKUP",
                    len(matches), ";".join(sorted(versions.get(package, set()))) if not matches else ""])
manifest = [{"source": package, "version": version, "candidates": found[(package, version)]}
            for package, version in sorted(found)]
(args.output / "source-archive-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
with (args.output / "source-versions-missing.tsv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["source", "version"])
    w.writerows(missing)
summary = {"source_versions_required": len(required),
           "exact_versions_indexed": len(found),
           "versions_requiring_archive_lookup": len(missing),
           "indexed_archive_bytes_first_candidate": sum(x["bytes"] for item in manifest for x in item["candidates"][0]["files"]),
           "source_indices_examined": [p.name for p in indices],
           "archive_files_downloaded": False,
           "license_compliance_certified": False,
           "publication_approved": False}
(args.output / "source-availability-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
print("ANNIOS_SOURCE_INDEX_AUDIT_COMPLETE")
