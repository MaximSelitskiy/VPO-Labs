#!/usr/bin/env bash
# Static analysis for lab5: compiler warnings + clang-tidy.
#
# The script is intentionally read-only: it writes reports into
# lab5/static-analysis/ and does not modify sources.
set -uo pipefail

LAB5_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT_DIR="$(cd "$LAB5_DIR/.." && pwd)"
BUILD_DIR="${BUILD_DIR:-$ROOT_DIR/build}"
OUT="$LAB5_DIR/static-analysis"
CXX="${CXX:-g++}"

mkdir -p "$OUT"

INCLUDES=(
  -I"$ROOT_DIR/TacticalGameEngine/src"
  -I"$BUILD_DIR/_deps/stduuid-src/include"
  -I"$BUILD_DIR/_deps/stduuid-src"
  -I"$BUILD_DIR/_deps/nlohmann_json-src/include"
  -isystem "$BUILD_DIR/_deps/ftxui-src/include"
)

CORE_SOURCES=(
  "$ROOT_DIR/TacticalGameEngine/src/core/runtime/game-engine.cpp"
  "$ROOT_DIR/TacticalGameEngine/src/core/utils/id-generator.cpp"
  "$ROOT_DIR/TacticalGameEngine/src/infrastcructure/persistance/json_project_repository.cpp"
  "$ROOT_DIR/TacticalGameEngine/src/adapters/shared/state-manager.cpp"
  "$ROOT_DIR/TacticalGameEngine/src/adapters/editor/menu-components.cpp"
  "$ROOT_DIR/TacticalGameEngine/src/adapters/runtime_ui/game-terminal-presenter.cpp"
  "$ROOT_DIR/TacticalGameEngine/TacticalGameEngine.cpp"
)

echo "[1/2] compiler warnings (-Wall -Wextra -Wpedantic)"
"$CXX" -std=c++20 -O2 -DNDEBUG -Wall -Wextra -Wpedantic -pthread \
  "${INCLUDES[@]}" -fsyntax-only "${CORE_SOURCES[@]}" \
  >"$OUT/compiler-warnings.txt" 2>&1
compiler_status=$?

# The adapter is a separate target; check it with the same warning set.
"$CXX" -std=c++20 -O2 -DNDEBUG -Wall -Wextra -Wpedantic -pthread \
  "${INCLUDES[@]}" -fsyntax-only "$LAB5_DIR/loadtest/session_server.cpp" \
  >>"$OUT/compiler-warnings.txt" 2>&1
adapter_status=$?

if [[ -s "$OUT/compiler-warnings.txt" ]]; then
  echo "  warnings/errors found: $(wc -l <"$OUT/compiler-warnings.txt") lines"
else
  echo "  clean: no warnings"
fi

echo "[2/2] clang-tidy"
if ! command -v clang-tidy >/dev/null 2>&1; then
  echo "  clang-tidy not installed; skipped" | tee "$OUT/clang-tidy.txt"
else
  CHECKS="-*,bugprone-*,performance-*,modernize-use-override,modernize-use-nullptr,modernize-use-equals-default,modernize-use-auto,readability-container-size-empty,readability-redundant-string-cstr,readability-const-return-type,readability-qualified-auto,readability-avoid-const-params-in-decls,clang-analyzer-*"
  : >"$OUT/clang-tidy.txt"
  for source in "${CORE_SOURCES[@]}"; do
    echo "===== $source" >>"$OUT/clang-tidy.txt"
    clang-tidy -p "$BUILD_DIR" --checks="$CHECKS" \
      --header-filter="^$ROOT_DIR/TacticalGameEngine/src/" \
      "$source" >>"$OUT/clang-tidy.txt" 2>&1 || true
  done

  echo "===== $LAB5_DIR/loadtest/session_server.cpp" >>"$OUT/clang-tidy.txt"
  clang-tidy --checks="$CHECKS" \
    --header-filter="^$ROOT_DIR/(TacticalGameEngine/src|lab5/)" \
    "$LAB5_DIR/loadtest/session_server.cpp" -- \
    -std=c++20 "${INCLUDES[@]}" >>"$OUT/clang-tidy.txt" 2>&1 || true

  warning_count=$(grep -cE 'warning:|error:' "$OUT/clang-tidy.txt" || true)
  echo "  diagnostics: $warning_count"
fi

echo "reports: $OUT/compiler-warnings.txt, $OUT/clang-tidy.txt"
exit $(( compiler_status != 0 || adapter_status != 0 ))
