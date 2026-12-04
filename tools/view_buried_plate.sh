#!/usr/bin/env bash
set -euo pipefail
root_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
case_name="${1:-conductive}"
grid="${2:-h050}"
mode="${3:-internal}"
case "$case_name" in none|conductive|resistive) ;; *) echo 'case: none / conductive / resistive' >&2; exit 2;; esac
case "$grid" in h050|h025) ;; *) echo 'grid: h050 / h025' >&2; exit 2;; esac
case "$mode" in internal|context|potential) ;; *) echo 'mode: internal / context / potential' >&2; exit 2;; esac
model_name="buried_plate_${case_name}_${grid}"
model_dir="$root_dir/models/$model_name"
if [[ ! -s "$model_dir/tetra.dat" || ! -s "$model_dir/viewt_${mode}.location" ]]; then
    python3 "$root_dir/tools/prepare_buried_plate_viewt.py" "$model_name"
fi
if [[ -z "${DISPLAY:-}" && -S /tmp/.X11-unix/X0 ]]; then
    export DISPLAY=:0
    auth_file="/run/user/$(id -u)/gdm/Xauthority"
    if [[ -z "${XAUTHORITY:-}" && -r "$auth_file" ]]; then export XAUTHORITY="$auth_file"; fi
fi
if [[ -z "${DISPLAY:-}" ]]; then
    echo 'No X display. Run this command from a graphical desktop terminal.' >&2; exit 1
fi
cd -- "$model_dir"
if [[ "$mode" == potential ]]; then
    exec viewt -n -b "$root_dir/output/$model_name/tempa.dat001" -l "viewt_${mode}.location"
fi
exec viewt -l "viewt_${mode}.location"
