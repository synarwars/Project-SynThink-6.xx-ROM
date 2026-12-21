#!/usr/bin/env bash
set -euo pipefail
# Run in an empty Linux workspace with repo, git and Python installed.
# AOSP 13 is a candidate baseline, not a verified compatible release.
test ! -e .repo || { echo "Use a fresh workspace" >&2; exit 1; }
repo init -u https://android.googlesource.com/platform/manifest -b android-13.0.0_r75
mkdir -p .repo/local_manifests
curl -fL https://raw.githubusercontent.com/synarwars/Project-SynThink-6.xx-ROM/main/manifests/synthink.xml -o .repo/local_manifests/synthink.xml
repo sync -c -j"${JOBS:-4}"
echo "Sources synced. Integration and build validation still required."
