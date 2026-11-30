#!/usr/bin/env bash
# Build the lab5 load-test session adapter.
#
# The adapter reuses production model/repository code and FTXUI DOM elements.
# It needs the dependencies that the main CMake build already downloaded into
# build/_deps, therefore run the normal build at least once first.
set -euo pipefail

LAB5_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT_DIR="$(cd "$LAB5_DIR/.." && pwd)"
BUILD_DIR="${BUILD_DIR:-$ROOT_DIR/build}"
CXX="${CXX:-g++}"
OUT="$LAB5_DIR/build/session_server"

if [[ ! -f "$BUILD_DIR/_deps/ftxui-src/include/ftxui/dom/elements.hpp" ]]; then
  echo "FTXUI headers not found in $BUILD_DIR/_deps." >&2
  echo "Configure/build the main project first (cmake -S . -B build && cmake --build build)." >&2
  exit 2
fi

mkdir -p "$LAB5_DIR/build"

"$CXX" -std=c++20 -O2 -DNDEBUG -Wall -Wextra -Wpedantic -pthread \
  -I"$ROOT_DIR/TacticalGameEngine/src" \
  -I"$BUILD_DIR/_deps/stduuid-src/include" \
  -I"$BUILD_DIR/_deps/stduuid-src" \
  -I"$BUILD_DIR/_deps/nlohmann_json-src/include" \
  -isystem "$BUILD_DIR/_deps/ftxui-src/include" \
  "$LAB5_DIR/loadtest/session_server.cpp" \
  "$ROOT_DIR/TacticalGameEngine/src/core/utils/id-generator.cpp" \
  "$ROOT_DIR/TacticalGameEngine/src/infrastcructure/persistance/json_project_repository.cpp" \
  -L"$BUILD_DIR/_deps/ftxui-build" -lftxui-dom -lftxui-screen \
  -o "$OUT"

echo "built: $OUT"
