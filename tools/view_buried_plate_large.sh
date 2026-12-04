#!/usr/bin/env bash
set -euo pipefail
root_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
case_name="${1:-conductive}"
mode="${2:-internal}"
side="${3:-384}"
grid="${4:-250}"
case "$case_name" in none|conductive|resistive) ;; *) echo 'case: none / conductive / resistive' >&2; exit 2;; esac
case "$mode" in internal|context|potential|section) ;; *) echo 'mode: internal / context / potential / section' >&2; exit 2;; esac
case "$side" in 48|96|192|384|768) ;; *) echo 'side: 48 / 96 / 192 / 384 / 768 [m]' >&2; exit 2;; esac
case "$grid" in 125|250) ;; *) echo 'grid: 125 / 250 [mm]' >&2; exit 2;; esac
model_name="buried_plate_large_${case_name}_L${side}_g${grid}"
model_dir="$root_dir/models/$model_name"
if [[ ! -r "$model_dir/in.dat" ]]; then echo "Model not generated: $model_name" >&2; exit 1; fi
if [[ ! -s "$model_dir/tetra.dat" || ! -s "$model_dir/viewt_${mode}.location" ]]; then
    python3 "$root_dir/tools/prepare_buried_plate_viewt.py" "$model_name"
fi
if [[ -z "${DISPLAY:-}" && -S /tmp/.X11-unix/X0 ]]; then
    export DISPLAY=:0
    auth_file="/run/user/$(id -u)/gdm/Xauthority"
    if [[ -z "${XAUTHORITY:-}" && -r "$auth_file" ]]; then export XAUTHORITY="$auth_file"; fi
fi
if [[ -z "${DISPLAY:-}" ]]; then echo 'Run from a graphical desktop terminal.' >&2; exit 1; fi
cd -- "$model_dir"
if [[ "$mode" == potential || "$mode" == section ]]; then
    exec viewt -n -b "$root_dir/output/$model_name/tempa.dat001" -l "viewt_${mode}.location"
fi
exec viewt -l "viewt_${mode}.location"
