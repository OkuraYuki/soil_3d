#!/usr/bin/env bash
set -euo pipefail
root_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -z "${DISPLAY:-}" ]]; then
    echo 'X11転送が有効なSSH端末で起動してください。' >&2
    exit 1
fi
build_dir="$(mktemp -d)"
trap 'rm -rf -- "$build_dir"' EXIT
read -r -a xft_flags <<< "$(pkg-config --cflags --libs xft)"
cc -D_GNU_SOURCE -Wall -Wextra -shared -fPIC \
    "$root_dir/tools/viewt_japanese_font.c" -o "$build_dir/font.so" \
    "${xft_flags[@]}" -lX11 -ldl
if [[ ${1:-} == -- ]]; then
    shift
    command=(viewt "$@")
else
    command=("$root_dir/tools/view_buried_plate_large.sh" "$@")
fi
LC_ALL=ja_JP.UTF-8 LD_PRELOAD="$build_dir/font.so${LD_PRELOAD:+:$LD_PRELOAD}" \
    "${command[@]}"
