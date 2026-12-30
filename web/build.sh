#!/usr/bin/env bash
# Builds digest.wasm and pendulum.wasm in web/dist. It needs foundationc, clang and wasm-ld.
set -euo pipefail
cd "$(dirname "$0")/.."
cc=${CLANG:-clang}
triple=wasm32-unknown-unknown
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp -r foundation.package src tests "$work"
mkdir -p web/dist

module() {
    local name=$1 exports=()
    shift
    for function; do
        exports+=("-Wl,-u,$function" "-Wl,--export=$function")
    done
    mkdir "$work/$name"
    cp -r "$name/foundation.package" "$name/src" "$work/$name"
    (
        cd "$work/$name"
        foundationc package resolve . --target freestanding
        foundationc build-library . -o dist --kind static --backend c \
            --target freestanding --triple "$triple" --cc "$cc"
    )
    "$cc" --target="$triple" -fuse-ld=lld -ffreestanding -nostdlib -O2 \
        -I "$FOUNDATION_SDK_ROOT/runtime/include" -I "$FOUNDATION_SDK_ROOT/include" \
        -Wl,--no-entry -Wl,--allow-undefined-file=web/imports.txt "${exports[@]}" \
        web/host.c "$work/$name"/dist/lib/*.a -o "web/dist/$name.wasm"
}

module digest science_digest
module pendulum pendulum_advance pendulum_flip pendulum_fold pendulum_point pendulum_row
