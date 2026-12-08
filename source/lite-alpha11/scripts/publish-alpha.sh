#!/usr/bin/env bash
set -euo pipefail
edition=${1:?edition}
sha=${2:?source sha}
dir=${3:?artifact directory}
[[ "$edition" =~ ^(lite|security|developer|desktop|server|education|enterprise|privacy|gaming|edge)$ ]]
[[ "$sha" =~ ^[0-9a-f]{40}$ ]]
cd "$dir"
shopt -s nullglob
isos=(*.iso)
[[ ${#isos[@]} == 1 ]]
iso=${isos[0]}
[[ "$iso" == annios-"$edition"-*.iso ]]
[[ -s SHA256SUMS && -s packages.tsv && -s iso-size-bytes.txt ]]
# Verify the artifact and byte count before publication.
[[ "$(wc -l < SHA256SUMS)" -eq 1 ]]
[[ "$(awk '{print $2}' SHA256SUMS)" == "$iso" ]]
sha256sum -c SHA256SUMS
size=$(stat -c %s "$iso")
[[ "$size" == "$(cat iso-size-bytes.txt)" ]]
tag="annios-${edition}-0.1-alpha-${sha:0:12}"
assets=(SHA256SUMS packages.tsv iso-size-bytes.txt)
if (( size < 2000000000 )); then
  assets+=("$iso")
else
  # Each release asset must stay below GitHub's per-file limit.
  split -b 1900M -d -a 3 "$iso" "$iso.part-"
  parts=("$iso".part-*)
  sha256sum "${parts[@]}" > PARTS-SHA256SUMS
  assets+=("${parts[@]}" PARTS-SHA256SUMS)
fi
{
  echo "# ANNiOS $edition 0.1 Alpha"
  echo
  echo "Source: $sha"
  echo "ISO bytes: $size"
  echo "Package inventory entries: $(wc -l < packages.tsv)"
  echo "Experimental: automated live kernel boot, not physical installation or firmware boot certification."
  if (( size >= 2000000000 )); then
    echo "ISO split into numbered parts. Verify PARTS-SHA256SUMS, then concatenate in filename order: cat $iso.part-* > $iso"
  fi
  echo "Verify SHA256SUMS before use. Repository access remains private."
} > release-notes.md
# Never overwrite a previously published asset or republish silently.
if gh release view "$tag" --repo "$GITHUB_REPOSITORY" >/dev/null 2>&1; then
  echo "Release already exists: $tag; refusing to overwrite." >&2
  exit 1
fi
gh release create "$tag" "${assets[@]}" --repo "$GITHUB_REPOSITORY" --target "$sha" --prerelease --title "ANNiOS $edition 0.1 Alpha (${sha:0:12})" --notes-file release-notes.md
