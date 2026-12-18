#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APPDIR="${TMPDIR:-/tmp}/SakukellyMusic.AppDir"
OUT_APPIMAGE="${REPO_DIR}/SakukellyMusic-7.1.2-x86_64.AppImage"
TOOL="/tmp/appimagetool-x86_64.AppImage"

if [ ! -x "$TOOL" ]; then
  echo "Downloading appimagetool..."
  curl -fsSL -o "$TOOL" "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
  chmod +x "$TOOL"
fi

echo "=== 1. Preparando SakukellyMusic.AppDir ==="
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/share/sakukelly"
mkdir -p "$APPDIR/usr/share/icons/hicolor/scalable/apps"
mkdir -p "$APPDIR/usr/lib/python-packages"

cp -r "$REPO_DIR/app.py" "$REPO_DIR/sakukelly" "$APPDIR/usr/share/sakukelly/"
find "$APPDIR/usr/share/sakukelly" -type d -name "__pycache__" -prune -exec rm -rf {} +
find "$APPDIR/usr/share/sakukelly" -type f \( -name "*.pyc" -o -name "*.deb" -o -name "*.AppImage" \) -delete

cp "$REPO_DIR/sakukelly/assets/sakukelly.svg" "$APPDIR/sakukelly.svg"
cp "$REPO_DIR/sakukelly/assets/sakukelly.svg" "$APPDIR/usr/share/icons/hicolor/scalable/apps/sakukelly.svg"
ln -sf sakukelly.svg "$APPDIR/.DirIcon"

cat << 'EOF' > "$APPDIR/sakukelly.desktop"
[Desktop Entry]
Version=1.0
Type=Application
Name=Sakukelly Music
Comment=Reproductor de música local Hi-Res (ReChord Edition) con vinilo fluido, temas dopamínicos y letras offline.
Exec=AppRun %U
Icon=sakukelly
Terminal=false
Categories=AudioVideo;Audio;Player;
StartupNotify=true
StartupWMClass=sakukelly
EOF

cat << 'EOF' > "$APPDIR/AppRun"
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
export PYTHONPATH="${HERE}/usr/share/sakukelly:${HERE}/usr/lib/python-packages${PYTHONPATH:+:$PYTHONPATH}"
exec python3 "${HERE}/usr/share/sakukelly/app.py" "$@"
EOF
chmod +x "$APPDIR/AppRun"

if [ "${BUNDLE_DEPS:-0}" = "1" ]; then
  echo "=== 2. Empaquetando PyQt6 y mutagen en el AppImage ==="
  python3 -m pip install --upgrade --no-cache-dir --target "$APPDIR/usr/lib/python-packages" PyQt6 mutagen
fi

echo "=== 3. Construyendo AppImage ==="
ARCH=x86_64 "$TOOL" --appimage-extract-and-run "$APPDIR" "$OUT_APPIMAGE"
chmod +x "$OUT_APPIMAGE"

echo "=== SUCCESS: AppImage construido en $OUT_APPIMAGE ==="
ls -lh "$OUT_APPIMAGE"
