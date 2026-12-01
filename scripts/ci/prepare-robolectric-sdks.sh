#!/usr/bin/env bash
set -euo pipefail

manifest="$(cd "$(dirname "$0")" && pwd)/robolectric-sdks.sha256"
destination=${1:?Provide a Robolectric SDK directory}
mkdir -p "$destination"
cd "$destination"

while read -r digest archive; do
    if printf '%s  %s\n' "$digest" "$archive" | sha256sum --check --status 2>/dev/null; then
        continue
    fi
    version=${archive#android-all-instrumented-}
    version=${version%.jar}
    pending="$archive.download"
    artifact="org/robolectric/android-all-instrumented/$version/$archive"
    for repository in \
        https://maven-central.storage-download.googleapis.com/maven2 \
        https://repo.maven.apache.org/maven2 \
        https://repo1.maven.org/maven2; do
        if curl --fail --silent --show-error --location --retry 2 --retry-all-errors \
            --connect-timeout 10 --max-time 120 "$repository/$artifact" --output "$pending" &&
            printf '%s  %s\n' "$digest" "$pending" | sha256sum --check --status; then
            break
        fi
        printf 'Unable to verify %s from %s\n' "$archive" "$repository" >&2
    done
    printf '%s  %s\n' "$digest" "$pending" | sha256sum --check
    mv "$pending" "$archive"
done < "$manifest"

sha256sum --check "$manifest"
