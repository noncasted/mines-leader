#!/usr/bin/env bash
# Produces a disposable Unity 7000.0.0b1 WebGL export with embedded WASM function names
# preserved (RemoveEmbeddedDebugSymbols: 0 in the copy only) and Bee/MethodMap artifacts
# retained for symbol-aware cutting and dead-data zeroing.
#
# Usage: bash tools/scripts/webgl_size/export.sh <rev> <platform> <export_dir>
#   <rev>        informational revision tag (e.g. HEAD); builds the current working tree
#   <platform>   target name from .claude/deploy-client.json (default: web)
#   <export_dir> output directory; creates <export_dir>/src, <export_dir>/raw, <export_dir>/build.log
set -euo pipefail

REV="${1:-HEAD}"
PLATFORM="${2:-web}"
EXPORT_DIR="${3:?Usage: export.sh <rev> <platform> <export_dir>}"

ROOT="$(pwd)"
CONFIG="$ROOT/.claude/deploy-client.json"
[[ -f "$CONFIG" ]] || { echo "Missing $CONFIG (run from project root)" >&2; exit 2; }

PROFILE="$(jq -r --arg name "$PLATFORM" '.targets[] | select(.name == $name) | .profile' "$CONFIG")"
[[ -n "$PROFILE" && "$PROFILE" != null ]] || { echo "Unknown platform target: $PLATFORM" >&2; exit 2; }

EXPORT_DIR="$(realpath -m "$EXPORT_DIR")"
SRC="$EXPORT_DIR/src"
RAW="$EXPORT_DIR/raw"
LOG="$EXPORT_DIR/build.log"

mkdir -p "$EXPORT_DIR" /tmp/claude-1000
rm -rf "$SRC" "$RAW"

# Reuse deploy-client helpers for reflink snapshot, Unity lookup, and machine-wide build slots.
LIB="$ROOT/tools/framework/tools/scripts/deploy-client"
# shellcheck source=../../framework/tools/scripts/deploy-client/common.sh
source "$LIB/common.sh"
# shellcheck source=../../framework/tools/scripts/deploy-client/snapshot.sh
source "$LIB/snapshot.sh"
# shellcheck source=../../framework/tools/scripts/deploy-client/build.sh
source "$LIB/build.sh"

load_config
SNAP="$SRC"
take_snapshot >"$EXPORT_DIR/snapshot.log" 2>&1

# Reuse the target's cached Library when newer than the working tree's Library (same logic as deploy-client).
GAME="$(basename "$ROOT")"
SAVED_LIB="$(target_library "$PLATFORM")"
(
    flock 6
    if [[ -d "$SAVED_LIB/Library" ]] && (($(library_time "$SAVED_LIB/Library") > $(library_time "$SRC/client/Library"))); then
        mv "$SRC/client/Library" "$SRC/client/Library.tree"
        cp -a --reflink=always "$SAVED_LIB/Library" "$SRC/client/Library"
        if [[ -d "$SRC/client/Library.tree/Bee" ]]; then
            mv "$SRC/client/Library.tree/Bee" "$SRC/client/Library/"
        fi
        rm -rf "$SRC/client/Library.tree"
        echo "[export] Library: reused from $SAVED_LIB"
    else
        echo "[export] Library: from working tree snapshot"
    fi
) 6>"$SAVED_LIB.lock"

# Keep WASM function names through Unity Submodule Stripping in this disposable copy so pack.py
# can extract exact .symbols.json before stripping debug names with wasm-opt --strip-debug.
STRIPPING_ASSET="$SRC/client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset"
if [[ -f "$STRIPPING_ASSET" ]]; then
    sed -i 's/^  RemoveEmbeddedDebugSymbols: 1$/  RemoveEmbeddedDebugSymbols: 0/' "$STRIPPING_ASSET"
    grep -q '^  RemoveEmbeddedDebugSymbols: 0$' "$STRIPPING_ASSET" || {
        echo "[export] Failed to disable RemoveEmbeddedDebugSymbols in $STRIPPING_ASSET" >&2
        exit 1
    }
fi

UNITY="$(find_unity "$SRC/client")"
echo "[export] Building $PLATFORM ($REV) with $UNITY, profile $PROFILE -> $RAW"

acquire_build_slot
LIMIT="${UNITY_BUILD_TIMEOUT:-1800}"
MARKER="WEBGL_CUT_EXPORT=$EXPORT_DIR/$PLATFORM"
rm -rf "$SRC/client/Temp"
code=0
(
    env "$MARKER" timeout --signal=KILL "$LIMIT" "$UNITY" -batchmode -quit \
        -projectPath "$SRC/client" \
        -buildTarget WebGL \
        -activeBuildProfile "$PROFILE" \
        -executeMethod Internal.WebGlBuild.Build \
        -buildOutput "$RAW" \
        -logFile "$LOG"
    exit $?
) >/dev/null 2>&1 9>&- &
wait $! || code=$?
kill_markers "$MARKER" || true
exec 9>&-

if ((code != 0)); then
    echo "[export] Unity build failed (exit $code). Tail of $LOG:" >&2
    grep -n -E "emcc: error|Tundra build failed|BuildFailedException|Submodule stripping failed|Caught fatal signal|Exception:|error CS" "$LOG" 2>/dev/null | tail -25 >&2 || true
    exit "$code"
fi

if ! grep -q "UnityLinker.*--dotnet-runtime-feature=InvariantGlobalization,UseSystemResourceKeys" "$LOG"; then
    echo "[export] FAIL: UnityLinker did not receive InvariantGlobalization,UseSystemResourceKeys in $LOG" >&2
    exit 1
fi

echo "[export] PASS: $RAW ($(du -sh "$RAW" | cut -f1))"
