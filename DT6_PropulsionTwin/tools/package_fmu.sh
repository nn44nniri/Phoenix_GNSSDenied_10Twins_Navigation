#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
B=${1:-build}
arch=$(uname -m)
case "$arch" in x86_64) plat=linux64;; aarch64) plat=aarch64-linux;; *) echo unsupported; exit 1;; esac
stage=$(mktemp -d); trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/binaries/$plat" "$stage/resources" "$stage/sources"
"$B/xmlgen" > "$stage/modelDescription.xml"
cp "$B/PropulsionTwin.so" "$stage/binaries/$plat/"
cp src/{core.hpp,schema.hpp,io.hpp,fmi.cpp} "$stage/sources/" 2>/dev/null || cp src/core.hpp src/schema.hpp src/io.hpp src/fmi.cpp "$stage/sources/"
printf 'Analytical fixtures are not real calibration. Set absolute map paths before initialization.\n' > "$stage/resources/README.txt"
mkdir -p fmu; rm -f fmu/PropulsionTwin.fmu
(cd "$stage" && zip -q -r "$OLDPWD/fmu/PropulsionTwin.fmu" .)
