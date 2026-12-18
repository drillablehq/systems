#!/bin/sh
# Minimal reproducer for BurntSushi/ripgrep#3668 (globset parse_class backslash escape bug)
set -e
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
git init -q
printf '[a\\-z].txt\n[\\]].txt\n' > .gitignore
touch a.txt -- -.txt z.txt m.txt _.txt '].txt' '\].txt'

echo "=== git check-ignore (expected ignored: a.txt, -.txt, z.txt, ].txt) ==="
git check-ignore --no-index a.txt -- -.txt z.txt m.txt _.txt '].txt' '\].txt'

echo "=== rg --files (expected visible: m.txt, _.txt, \].txt) ==="
rg --files --no-ignore-parent --no-ignore-global
