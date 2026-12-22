#!/usr/bin/env bash
set -euo pipefail
# Run from the synced AOSP workspace root. This is a source audit only.
k=kernel/sdm845
test -f "$k/Makefile" || { echo "Missing kernel source" >&2; exit 1; }
version=$(sed -n 's/^VERSION = //p' "$k/Makefile" | head -1)
patch=$(sed -n 's/^PATCHLEVEL = //p' "$k/Makefile" | head -1)
test "$version.$patch" = 6.18 || { echo "Expected 6.18, got $version.$patch" >&2; exit 1; }
echo "Kernel series: $version.$patch"
echo "Kernel revision: $(git -C "$k" rev-parse HEAD)"
echo "Beryllium DTS candidates:"
find "$k/arch/arm64/boot/dts" -iname '*beryllium*' -print
echo "Android device configuration:"
test -d device/generic/sdm845/beryllium
echo "Source presence only; touch, boot and HALs are not validated."
