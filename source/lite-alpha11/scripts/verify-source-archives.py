#!/usr/bin/env python3
"""Download and verify exact source archives against previously authenticated indices.

This is evidence of retrieval and integrity, not a license certification.
Archives are streamed into a hash and deliberately not republished or retained.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import http.client
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("manifest", type=pathlib.Path)
parser.add_argument("output", type=pathlib.Path)
parser.add_argument("--workers", type=int, default=6)
args = parser.parse_args()
if not 1 <= args.workers <= 8:
    raise SystemExit("Use between 1 and 8 workers")
args.output.mkdir(parents=True, exist_ok=True)
manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
if not isinstance(manifest, list) or not manifest:
    raise SystemExit("Missing source manifest")

HOSTS = {"deb.debian.org", "security.debian.org"}
tasks = {}
packages = {}
for item in manifest:
    package = (item["source"], item["version"])
    if package in packages or not item["candidates"]:
        raise ValueError("Duplicate or missing source candidate")
    # Use the first authenticated index candidate. Additional mirrors may
    # be tried only for the identical file size and SHA-256.
    first = item["candidates"][0]["files"]
    if not first or not any(x["url"].endswith(".dsc") for x in first):
        raise ValueError("Incomplete source manifest")
    package_keys = []
    for entry in first:
        key = (entry["sha256"], entry["bytes"])
        if not re.fullmatch(r"[a-f0-9]{64}", key[0]) or not isinstance(key[1], int) or key[1] < 0:
            raise ValueError("Invalid archive digest or size")
        package_keys.append(key)
        urls = tasks.setdefault(key, set())
        for candidate in item["candidates"]:
            for file in candidate["files"]:
                if (file["sha256"], file["bytes"]) == key:
                    parsed = urllib.parse.urlsplit(file["url"])
                    if (parsed.scheme != "https" or parsed.hostname not in HOSTS
                            or parsed.username or parsed.password or parsed.query
                            or parsed.fragment or parsed.port is not None
                            or not parsed.path.startswith(("/debian/pool/", "/debian-security/pool/"))
                            or ".." in pathlib.PurePosixPath(urllib.parse.unquote(parsed.path)).parts):
                        raise ValueError("Unexpected authenticated archive URL")
                    urls.add(file["url"])
    packages[package] = set(package_keys)

def verify(task):
    (expected, size), urls = task
    last_error = "not attempted"
    for url in sorted(urls):
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "ANNiOS-source-verification/1"})
                digest = hashlib.sha256()
                count = 0
                with urllib.request.urlopen(req, timeout=45) as response:
                    final = urllib.parse.urlsplit(response.geturl())
                    if final.scheme != "https" or final.hostname not in HOSTS:
                        raise ValueError("Unexpected redirect")
                    while True:
                        block = response.read(1024 * 1024)
                        if not block:
                            break
                        count += len(block)
                        if count > size:
                            raise ValueError("Archive exceeds authenticated size")
                        digest.update(block)
                if count != size or digest.hexdigest() != expected:
                    raise ValueError("Archive size or digest does not match authenticated index")
                return (expected, size), ("VERIFIED", url, "")
            except (OSError, ValueError, http.client.HTTPException, urllib.error.URLError) as exc:
                last_error = str(exc)[:300]
                if attempt < 2:
                    time.sleep(2 ** attempt)
    return (expected, size), ("FAILED", "", last_error)

results = {}
with (args.output / "archive-verification.tsv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["sha256", "bytes", "result", "verified_url", "error"])
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(verify, task) for task in tasks.items()]
        for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
            key, result = future.result()
            results[key] = result
            writer.writerow([*key, *result])
            f.flush()
            if i % 50 == 0 or result[0] != "VERIFIED" or i == len(tasks):
                print(f"Source archive checks: {i}/{len(tasks)}; verified={sum(v[0]=='VERIFIED' for v in results.values())}", flush=True)
with (args.output / "source-package-verification.tsv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["source", "version", "files", "verified_files", "result"])
    for package, keys in sorted(packages.items()):
        passed = sum(results[k][0] == "VERIFIED" for k in keys)
        writer.writerow([*package, len(keys), passed, "VERIFIED" if passed == len(keys) else "INCOMPLETE"])

verified = {k for k, v in results.items() if v[0] == "VERIFIED"}
summary = {
    "source_versions_required": len(packages),
    "source_versions_verified": sum(keys.issubset(verified) for keys in packages.values()),
    "unique_archive_files_required": len(tasks),
    "archive_files_verified": len(verified),
    "archive_bytes_verified": sum(k[1] for k in verified),
    "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
    "source_files_retained_for_distribution": False,
    "license_compliance_certified": False,
    "publication_approved": False,
}
(args.output / "source-file-verification-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2), flush=True)
if len(verified) != len(tasks):
    raise SystemExit("One or more corresponding source archives could not be verified")
print("ANNIOS_CORRESPONDING_SOURCE_BYTES_VERIFIED_PASS", flush=True)
