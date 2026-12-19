#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APPDIR="$(mktemp -d "${TMPDIR:-/tmp}/SakukellyMusic.AppDir.XXXXXX")"
OUT_APPIMAGE="${REPO_DIR}/SakukellyMusic-7.2.1-x86_64.AppImage"
TOOL="/tmp/appimagetool-x86_64.AppImage"
trap 'rm -rf "$APPDIR"' EXIT

if [ ! -x "$TOOL" ]; then
  echo "Downloading appimagetool..."
  curl -fsSL -o "$TOOL" "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
  chmod +x "$TOOL"
fi

echo "=== 1. Preparando SakukellyMusic.AppDir ==="
mkdir -p "$APPDIR/usr/share/sakukelly"
mkdir -p "$APPDIR/usr/share/icons/hicolor/scalable/apps"
mkdir -p "$APPDIR/usr/lib/python-packages"

cp -r "$REPO_DIR/app.py" "$REPO_DIR/sakukelly" "$APPDIR/usr/share/sakukelly/"
find "$APPDIR/usr/share/sakukelly" -type d -name "__pycache__" -prune -exec rm -rf {} +
find "$APPDIR/usr/share/sakukelly" -type f \( -name "*.pyc" -o -name "*.deb" -o -name "*.AppImage" \) -delete

cp "$REPO_DIR/sakukelly/assets/sakukelly.svg" "$APPDIR/sakukelly.svg"
cp "$REPO_DIR/sakukelly/assets/sakukelly.svg" "$APPDIR/usr/share/icons/hicolor/scalable/apps/sakukelly.svg"
if ! command -v convert >/dev/null 2>&1; then
  echo "ImageMagick (convert) es necesario para generar el icono PNG del AppImage." >&2
  exit 1
fi
convert -background none "$APPDIR/sakukelly.svg" -resize 256x256 "$APPDIR/sakukelly.png"
cp "$APPDIR/sakukelly.png" "$APPDIR/.DirIcon"

cat << 'EOF' > "$APPDIR/io.github.darwinsin822.sakukelly.desktop"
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

mkdir -p "$APPDIR/usr/share/applications"
cp "$APPDIR/io.github.darwinsin822.sakukelly.desktop" \
  "$APPDIR/usr/share/applications/io.github.darwinsin822.sakukelly.desktop"

mkdir -p "$APPDIR/usr/share/metainfo"
cat << 'EOF' > "$APPDIR/usr/share/metainfo/io.github.darwinsin822.sakukelly.appdata.xml"
<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>io.github.darwinsin822.sakukelly</id>
  <name>Sakukelly Music</name>
  <summary>Reproductor de música local de alta fidelidad</summary>
  <developer id="io.github.darwinsin822">
    <name>Sakukelly Project</name>
  </developer>
  <metadata_license>CC0-1.0</metadata_license>
  <project_license>MIT</project_license>
  <description>
    <p>Reproductor de música local para Linux con biblioteca, listas, letras sincronizadas y controles de audio.</p>
  </description>
  <launchable type="desktop-id">io.github.darwinsin822.sakukelly.desktop</launchable>
  <url type="homepage">https://github.com/darwinsin822/sakukelly-linux</url>
  <provides>
    <binary>sakukelly</binary>
  </provides>
</component>
EOF

if [ "${BUNDLE_DEPS:-0}" = "1" ]; then
  echo "=== 2. Empaquetando PyQt6 y mutagen en el AppImage ==="
  python3 -m pip install --upgrade --no-cache-dir --target "$APPDIR/usr/lib/python-packages" PyQt6 mutagen
fi

echo "=== 3. Construyendo AppImage ==="
chmod -R a+rX "$APPDIR"
ARCH=x86_64 "$TOOL" --appimage-extract-and-run "$APPDIR" "$OUT_APPIMAGE"
chmod +x "$OUT_APPIMAGE"

echo "=== SUCCESS: AppImage construido en $OUT_APPIMAGE ==="
ls -lh "$OUT_APPIMAGE"
