#!/bin/sh
# Download pinned build inputs once. Run from site/.
set -eu
theme=themes/hextra
revision=adf732f8d97cb8e149d4aba232a449d41cd9e38c
if [ ! -d "$theme" ]; then
  git -c advice.detachedHead=false clone --quiet --depth 1 --branch v0.13.0 https://github.com/imfing/hextra.git "$theme"
fi
if [ "$(git -C "$theme" rev-parse HEAD)" != "$revision" ]; then
  echo "Hextra 版本不匹配，请检查 $theme (v0.13.0)" >&2
  exit 1
fi

mkdir -p assets/vendor static/katex
fetch() {
  archive=".cache/$1-$2.tgz"
  mkdir -p .cache
  if [ ! -f "$archive" ]; then
    curl -fsSL --retry 3 "https://registry.npmjs.org/$1/-/$1-$2.tgz" -o "$archive.tmp"
    mv "$archive.tmp" "$archive"
  fi
  echo "$3  $archive" | shasum -a 256 -c - >/dev/null
  shift 3
  tar -xzf "$archive" --strip-components=2 "$@"
}

fetch flexsearch 0.8.143 6dab54282cc4a775ebca83d2c9120c3f160ccaeda1d8c28ed43107c10ad9a03f \
  -C assets/vendor package/dist/flexsearch.bundle.min.js
fetch katex 0.18.4 0090b1ebccc77d1402ec95e85ee539e1da514d6cd6934156c00baf39dcb0e3aa \
  -C static/katex package/dist/katex.min.css package/dist/fonts
cp static/katex/katex.min.css static/katex/katex.css
if [ "${1:-}" = "--mermaid" ]; then
  fetch mermaid 11.12.0 93492e4d609be83653a41c435f4cbd7e74419f7fa6b4fc90a8c983195f64af82 \
    -C assets/vendor package/dist/mermaid.min.js
fi
