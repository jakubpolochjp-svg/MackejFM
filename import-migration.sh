#!/usr/bin/env bash
# Run in a GitHub-authenticated, private Codex Cloud environment.
# Usage: bash import-migration.sh /absolute/path/MACKEJ-FM-GITHUB-MIGRACE.zip
# Set CONFIRM_ZERO_BUDGET=1 and IMPORT_EXECUTE=1 only after verifying LFS budget and repo privacy.
set -euo pipefail
repo="jakubpolochjp-svg/MackejFM"
if [[ "${1:-}" == "--from-repo" ]]; then
  root="$(git rev-parse --show-toplevel)"
  transfer_tmp="$(mktemp -d)"
  git -C "$root" fetch --no-tags origin refs/heads/migration-transfer:refs/remotes/origin/migration-transfer
  transfer="$(git -C "$root" rev-parse refs/remotes/origin/migration-transfer)"
  delta="$transfer_tmp/development.bundle"
  git -C "$root" show "$transfer:development.bundle" > "$delta"
  test "$(sha256sum "$delta" | cut -d' ' -f1)" = a39965aa8a8216d79abafa571bc768427f4bd7ce452aac2e4e887b8ca3a696a8
  archive="$transfer_tmp/MACKEJ-FM-GITHUB-MIGRACE.zip"
  for i in {00..21}; do
    git -C "$root" show "$transfer:MACKEJ-FM.part$i" >> "$archive"
  done
else
  archive="$(realpath "${1:?Specify migration ZIP or --from-repo}")"
fi
expected=c3767d37cfe4a8a55b9e2e45bdd319c16c7e7c760931b639131cb2d49ab05a85
test "$(sha256sum "$archive" | cut -d' ' -f1)" = "$expected"
tmp="$(mktemp -d)"
unzip -q "$archive" -d "$tmp"
bash "$tmp/restore.sh" "$tmp/game"
cd "$tmp/game"
base="$(git rev-parse GFX4-TEST)"
dev="$(git rev-parse GFX5-WIP)"
test "$base" = b868e3d6eff555aef08c269e067880c48eb28f4e
test "$dev" = 1448a91088159cd5910dd778f6a054c37e7f897d
if [[ "${1:-}" == "--from-repo" ]]; then
  git bundle verify "$delta"
  git fetch --no-tags "$delta" refs/heads/development
  test "$(git rev-parse FETCH_HEAD)" = 9410978e37f2b4208426e3e1b1b85a18ae95c534
  git merge --ff-only FETCH_HEAD
  dev="$(git rev-parse development)"
  test "$dev" = 9410978e37f2b4208426e3e1b1b85a18ae95c534
elif [[ "${IMPORT_EXECUTE:-0}" == 1 ]]; then
  echo "ZIP alone omits newer commits. Use --from-repo for upload." >&2
  exit 1
fi
git fsck --full
git lfs fsck main development
test -z "$(git status --porcelain)"
echo "Verified full local migration: $tmp/game"
if [[ "${IMPORT_EXECUTE:-0}" != 1 ]]; then
  echo "Dry run passed. No remote writes."
  exit 0
fi
test "${CONFIRM_ZERO_BUDGET:-0}" = 1 || { echo "Confirm free LFS budget before upload"; exit 1; }
test "$(gh repo view "$repo" --json isPrivate --jq .isPrivate)" = true
git remote add origin "https://github.com/$repo.git"
refs="$(git ls-remote --heads --tags origin)"
test "$(printf '%s\n' "$refs" | awk '$2=="refs/heads/migration-transfer"{print $1}')" = "$transfer"
# Reject any non-bootstrap branch or tag; never overwrite existing work.
printf '%s\n' "$refs" | grep -q $'\trefs/heads/main$'
while IFS=$'\t' read -r sha ref; do
  case "$ref" in refs/heads/main|refs/heads/migration-transfer) ;; *) echo "Unexpected remote ref: $ref"; exit 1;; esac
done <<< "$refs"
git fetch --no-tags origin main:refs/remotes/origin/main
old="$(git rev-parse origin/main)"
while IFS= read -r p; do
  case "$p" in README.md|MIGRATION.md|import-migration.sh) ;; *) echo "Unexpected remote file: $p"; exit 1;; esac
done < <(git ls-tree -r --name-only "$old")
# Preserve initial GitHub history and original GFX4 history as parents, without force-push.
git config user.name "MAČKEJ F-M Migration"
git config user.email "migration@local.invalid"
merge="$(git commit-tree "$(git rev-parse "$base^{tree}")" -p "$old" -p "$base" -m 'Import GFX4 test baseline; preserve bootstrap and original history')"
git update-ref refs/heads/main "$merge" "$base"
git lfs push --all origin main development
git push --atomic origin refs/heads/main refs/heads/development refs/tags/GFX4-TEST refs/tags/GFX5-WIP
test "$(git ls-remote origin refs/heads/main | cut -f1)" = "$merge"
test "$(git ls-remote origin refs/heads/development | cut -f1)" = "$dev"
echo "Remote refs verified; next verify a fresh clone with LFS and dev/test.sh."

