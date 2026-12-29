#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=${1:-snapshot}
if [[ $version != snapshot && ! $version =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "Expected snapshot or vMAJOR.MINOR.PATCH" >&2
    exit 2
fi
out="build/packages/$version"
mkdir -p "$out"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
theme=Gargantua-Gravity
addon=gargantua-gravity@ni2
cp -a "build/$theme" "$stage/$theme"
cp -a extension "$stage/$addon"
cp LICENSE "$stage/$theme/"
cp LICENSE "$stage/$addon/"
pack() {
    tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 \
        -czf "$out/$1-$version.tar.gz" -C "$stage" "$2"
    mkdir -p "$stage/check"
    tar -xzf "$out/$1-$version.tar.gz" -C "$stage/check"
    diff -qr --no-dereference "$stage/$2" "$stage/check/$2"
}
pack "$theme" "$theme"
pack Gargantua-Cinnamon "$addon"
cd "$out"
sha256sum "Gargantua-Cinnamon-$version.tar.gz" "$theme-$version.tar.gz" > SHA256SUMS
sha256sum --check SHA256SUMS
