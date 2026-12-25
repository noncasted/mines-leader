#!/usr/bin/env python3
"""Pack a Unity WebGL export into a webgl-cut input build with symbol map, dead-data zeroing,
and lossless global-metadata.dat v2 + UnityFS data repacking.

Usage:
  python3 tools/scripts/webgl_size/pack.py <export_dir> <packed_dir> [--no-dead-data] [--repack-mode both|bundle|metadata|none]

Expects either:
  - an export produced by export.sh: <export_dir>/raw (Unity WebGL output) and <export_dir>/src/client
  - or a standalone WebGL build directory directly as <export_dir> (no src/client -> legacy mode without symbols)
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WEBCUT = ROOT / "tools/framework/tools/scripts/webgl-cut"
MEASURE = ROOT / "tools/framework/client/measurements/tools"
for _p in (WEBCUT, MEASURE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import dead_data
import repack
import wasm_binary as wb
import wasm_cut
from player import BIN, copy_build, read, replace, sha
from profile import record
from symbols import extract_symbol_map, sidecar_path


def resolve_inputs(export_dir: Path):
    export_dir = export_dir.resolve()
    raw_dir = export_dir / "raw"
    src_client = export_dir / "src/client"
    if raw_dir.is_dir() and (raw_dir / "index.html").is_file():
        return raw_dir, (src_client if src_client.is_dir() else None)
    if (export_dir / "index.html").is_file():
        return export_dir, None
    raise FileNotFoundError(f"Expected WebGL build in {raw_dir} or {export_dir}")


# Unity 7000.0.0b2+ enables Invariant Globalization by default on WebGL and omits Il2CppData/Icu/icudt.dat.
DEFAULT_DROP_DATA = ()

DEFAULT_DROP_BUILTIN_RESOURCES = (
    "Mesh:*",
    "Font:LegacyRuntime",
    "Material:Font Material",
    "Texture2D:Font Texture",
    "Texture2D:UnityWatermark-*",
    "Texture2D:EscToExit_*",
    "Texture2D:WarningSign",
)


def pack_export(
    export_dir: Path,
    packed_dir: Path,
    *,
    enable_dead_data: bool = True,
    repack_mode: str = "both",
    drop_icu: bool = True,
    drop_builtin_resources: bool = True,
):
    raw_dir, src_client = resolve_inputs(export_dir)
    packed_dir = packed_dir.resolve()
    if packed_dir.exists():
        raise FileExistsError(f"Output directory already exists: {packed_dir}")

    raw_wasm = read(raw_dir, ".wasm.br")
    has_names = wb.Module(raw_wasm).has(0, "name")

    named_wasm = None
    if has_names:
        named_wasm = wasm_cut.keep_function_names_only(raw_wasm)
        stripped_wasm = wasm_cut.strip_debug_names(named_wasm, str(BIN))
    else:
        stripped_wasm = raw_wasm

    symbol_map = None
    if named_wasm is not None:
        method_map = wasm_cut.find_method_map(str(src_client)) if src_client is not None else None
        symbol_map = extract_symbol_map(named_wasm, stripped_wasm, method_map_path=method_map)
        print(
            f"[pack] Extracted symbol map: {symbol_map['namedCount']}/{symbol_map['count']} named functions "
            f"(method_map={'yes' if method_map else 'no'})"
        )
    else:
        print("[pack] WARNING: input WASM has no name section; symbol-aware policy will fall back to legacy mode")

    final_wasm = stripped_wasm
    dead_data_stats = None
    if enable_dead_data and src_client is not None:
        dag_files = list((src_client / "Library/Bee").glob("Player*.dag.json"))
        if dag_files:
            try:
                zeroed, dead_data_stats = dead_data.analyse(str(src_client), stripped_wasm)
                final_wasm = zeroed
                print(
                    f"[pack] First-pass dead data zeroed: {dead_data_stats['deadBytes']:,} B "
                    f"(brotli {dead_data_stats['brotliBefore']:,} -> {dead_data_stats['brotliAfter']:,} B)"
                )
            except dead_data.DeadDataError as exc:
                print(f"[pack] WARNING: dead-data analysis skipped ({exc})", file=sys.stderr)
        else:
            print("[pack] No Library/Bee/Player*.dag.json found; skipping first-pass dead-data zeroing")

    # Data repacking (lossless global-metadata.dat v2 + uncompressed UnityFS blocks + ICU/builtin stripping).
    if repack_mode == "none":
        copy_build(raw_dir, packed_dir)
    else:
        repack.pack(
            raw_dir,
            packed_dir,
            repack_mode,
            loader_br=False,
            drop_data=DEFAULT_DROP_DATA if drop_icu else None,
            drop_builtin_resources=DEFAULT_DROP_BUILTIN_RESOURCES if drop_builtin_resources else None,
        )

    # Always write the stripped (and optionally dead-data-zeroed) WASM with Brotli -q 11 -w 24.
    replace(packed_dir, ".wasm.br", final_wasm, quality=11, window=24)

    wasm_hash = sha(final_wasm)
    fw_hash = sha(read(packed_dir, ".framework.js.br"))
    if symbol_map is not None:
        symbol_map["original"] = wasm_hash
        sidecar_path(packed_dir).write_text(json.dumps(symbol_map, indent=2) + "\n")

    record(
        packed_dir,
        original=wasm_hash,
        wasm=wasm_hash,
        framework=fw_hash,
        kind="packed",
        repackMode=repack_mode,
        hasSymbols=symbol_map is not None,
        deadData=dead_data_stats,
    )
    print(f"[pack] PASS: {packed_dir} (wasm={wasm_hash[:12]}, symbols={symbol_map is not None})")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("export_dir", type=Path)
    cli.add_argument("packed_dir", type=Path)
    cli.add_argument("--no-dead-data", action="store_true")
    cli.add_argument("--repack-mode", choices=["both", "bundle", "metadata", "none"], default="both")
    cli.add_argument("--keep-icu", action="store_true")
    cli.add_argument("--keep-builtin-resources", action="store_true")
    args = cli.parse_args()
    pack_export(
        args.export_dir,
        args.packed_dir,
        enable_dead_data=not args.no_dead_data,
        repack_mode=args.repack_mode,
        drop_icu=not args.keep_icu,
        drop_builtin_resources=not args.keep_builtin_resources,
    )


if __name__ == "__main__":
    main()
