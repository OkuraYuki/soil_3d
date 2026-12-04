#!/usr/bin/env bash
set -euo pipefail
root_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
position="${1:-near_tx}"
sigma="${2:-1}"
mode="${3:-section}"
case "$position" in center|near_tx|near_rx|side_minus|side_plus|depth2|depth5) ;; *) echo 'Unknown study position' >&2;exit 2;; esac
case "$mode" in internal|context|section|potential) ;; *) echo 'mode: internal / context / section / potential' >&2;exit 2;; esac
sigma_tag="$(python3 -c 'import sys,math; v=float(sys.argv[1]); assert math.isfinite(v) and v>0; print(("s{:.0e}".format(v)).replace("+","p").replace("-","m"))' "$sigma")"
model_name="buried_effect_${position}_${sigma_tag}_L384_g250"
model_dir="$root_dir/models/$model_name"
if [[ ! -r "$model_dir/in.dat" ]]; then echo "Model not generated: $model_name" >&2;exit 1;fi
if [[ ! -s "$model_dir/tetra.dat" || ! -s "$model_dir/viewt_${mode}.location" ]]; then python3 "$root_dir/tools/prepare_buried_plate_viewt.py" "$model_name";fi
if [[ -z "${DISPLAY:-}" && -S /tmp/.X11-unix/X0 ]];then
 export DISPLAY=:0
 auth_file="/run/user/$(id -u)/gdm/Xauthority"
 if [[ -z "${XAUTHORITY:-}" && -r "$auth_file" ]];then export XAUTHORITY="$auth_file";fi
fi
if [[ -z "${DISPLAY:-}" ]];then echo 'Run from a graphical desktop terminal.' >&2;exit 1;fi
cd -- "$model_dir"
if [[ "$mode" == section || "$mode" == potential ]];then exec viewt -n -b "$root_dir/output/$model_name/tempa.dat001" -l "viewt_${mode}.location";fi
exec viewt -l "viewt_${mode}.location"
