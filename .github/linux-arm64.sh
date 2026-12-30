#!/usr/bin/env bash
# Installs the published SDK for Linux ARM64.
set -euo pipefail
name=foundation-$1-linux-aarch64
base=https://github.com/mirkobrombin/foundation-lang/releases/download/v$1
cd "$RUNNER_TEMP"
curl -fsSLO --retry 5 "$base/$name.tar.gz"
curl -fsSLO --retry 5 "$base/$name.tar.gz.sha256"
sha256sum -c "$name.tar.gz.sha256"
tar -xzf "$name.tar.gz"
echo "FOUNDATION_SDK_ROOT=$RUNNER_TEMP/$name" >> "$GITHUB_ENV"
echo "$RUNNER_TEMP/$name/bin" >> "$GITHUB_PATH"
