#!/usr/bin/env bash
# Explicit install-sdk and bundle targets only. No repository lookup, downgrades or forced overwrites.
set -euo pipefail
product=$1
version=$(rpmspec -q --srpm --qf '%{VERSION}-%{RELEASE}' --define "pgmajorversion ${product##*-}" "SPECS/${product%-*}.spec")
arch=$(uname -m)
files=()
names=("$product-core" "$product-devel")
if [[ $product == mimus-19 ]]; then names=("$product" "$product-devel" "$product-contrib"); fi
for part in "${names[@]}"; do
    file="RPMS/$arch/$part-$version.$arch.rpm"
    test -s "$file"
    files+=("$file")
done
flock -w 600 /run/lock/pgsty-kernel-sdk.lock rpm -Uvh --replacepkgs "${files[@]}"
