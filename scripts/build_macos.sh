#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "error: this build must run on macOS" >&2
  exit 1
fi

build_python="${BUILD_PYTHON:-.build-venv/bin/python}"
mode="${1:-package}"
case "$mode" in
  app|package) ;;
  *) echo "error: expected 'app' or 'package'" >&2; exit 2 ;;
esac

case "$(uname -m)" in
  arm64) artifact_arch="arm64" ;;
  x86_64) artifact_arch="x86_64" ;;
  *) echo "error: unsupported architecture: $(uname -m)" >&2; exit 1 ;;
esac

version="$($build_python -c 'import ast; p=ast.parse(open("backuplens.py", encoding="utf-8").read()); print(next(n.value.value for n in p.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__version__" for t in n.targets)))')"
icon_dir="build/BackupLens.iconset"
icon_file="build/BackupLens.icns"

rm -rf "$icon_dir" "$icon_file" "dist/BackupLens.app"
mkdir -p "$icon_dir" dist

for size in 16 32 128 256 512; do
  sips -z "$size" "$size" assets/icon-1024.png --out "$icon_dir/icon_${size}x${size}.png" >/dev/null
  double=$((size * 2))
  sips -z "$double" "$double" assets/icon-1024.png --out "$icon_dir/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns "$icon_dir" -o "$icon_file"

"$build_python" -m PyInstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name BackupLens \
  --icon "$icon_file" \
  --osx-bundle-identifier com.mrgunes.backuplens \
  --collect-all iphone_backup_decrypt \
  backuplens.py

executable="dist/BackupLens.app/Contents/MacOS/BackupLens"
lipo "$executable" -verify_arch "$artifact_arch"

echo "built: dist/BackupLens.app ($artifact_arch)"

if [[ "$mode" == "package" ]]; then
  zip_path="dist/BackupLens-${version}-macos-${artifact_arch}.zip"
  rm -f "$zip_path"
  ditto -c -k --sequesterRsrc --keepParent dist/BackupLens.app "$zip_path"
  echo "packaged: $zip_path"
fi
