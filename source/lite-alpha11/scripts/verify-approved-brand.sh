#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."
python3 scripts/unpack-approved-brand.py
sha256sum --strict -c ci/approved-brand.sha256 || {
  echo "ERROR: original approved 3D panda/logo assets are missing or changed. Import the reviewed identity package before generating another ISO." >&2
  exit 1
}
