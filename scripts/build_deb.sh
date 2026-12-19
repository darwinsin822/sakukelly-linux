#!/usr/bin/env bash
set -e

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/sakukelly-work.XXXXXX")"
OUTPUT_DEB="${REPO_DIR}/sakukelly_7.2.1-1_all.deb"
trap 'rm -rf "$WORK_DIR"' EXIT

echo "=== 1. Ejecutando Pruebas Automatizadas ==="
python3 -m unittest discover -s "$REPO_DIR/tests" -p "test_*.py" -v

echo "=== 2. Verificando Sintaxis Python ==="
python3 -m py_compile "$REPO_DIR/app.py" "$REPO_DIR"/sakukelly/*.py "$REPO_DIR"/sakukelly/*/*.py "$REPO_DIR"/tests/*.py

echo "=== 3. Sincronizando Archivos al Árbol de Trabajo ==="
mkdir -p "$WORK_DIR/usr/share/sakukelly"
mkdir -p "$WORK_DIR/usr/bin"
mkdir -p "$WORK_DIR/usr/share/applications"
mkdir -p "$WORK_DIR/usr/share/icons/hicolor/scalable/apps"
mkdir -p "$WORK_DIR/usr/share/pixmaps"
mkdir -p "$WORK_DIR/DEBIAN"

cp -r "$REPO_DIR"/* "$WORK_DIR/usr/share/sakukelly/"
find "$WORK_DIR/usr/share/sakukelly" -type d -name "__pycache__" -prune -exec rm -rf {} +
find "$WORK_DIR/usr/share/sakukelly" -type f \( -name "*.pyc" -o -name "*.deb" -o -name "*.AppImage" \) -delete

cp "$REPO_DIR/sakukelly/assets/sakukelly.svg" "$WORK_DIR/usr/share/icons/hicolor/scalable/apps/sakukelly.svg"
cp "$REPO_DIR/sakukelly/assets/sakukelly.svg" "$WORK_DIR/usr/share/pixmaps/sakukelly.svg"

cat << 'EOF' > "$WORK_DIR/usr/bin/sakukelly"
#!/bin/sh
exec python3 /usr/share/sakukelly/app.py "$@"
EOF
chmod +x "$WORK_DIR/usr/bin/sakukelly"

cat << 'EOF' > "$WORK_DIR/usr/share/applications/sakukelly.desktop"
[Desktop Entry]
Version=1.0
Type=Application
Name=Sakukelly Music
Comment=Reproductor de música local Hi-Res (ReChord Edition) con vinilo fluido, temas dopamínicos y letras offline.
Exec=sakukelly %U
TryExec=sakukelly
Icon=sakukelly
Terminal=false
Categories=AudioVideo;Audio;Player;
StartupNotify=true
StartupWMClass=sakukelly
Keywords=music;audio;player;reproductor;flac;vinyl;sakukelly;local;
EOF

INSTALLED_SIZE=$(du -sk "$WORK_DIR/usr" | awk '{print $1}')
cat << EOF > "$WORK_DIR/DEBIAN/control"
Package: sakukelly
Version: 7.2.1-1
Section: sound
Priority: optional
Architecture: all
Installed-Size: ${INSTALLED_SIZE}
Maintainer: Sakukelly Project <darwinsin822@users.noreply.github.com>
Depends: python3, python3-pyqt6, python3-pyqt6.qtmultimedia, python3-dbus, python3-mutagen, ffmpeg
Replaces: rechord (<< 7.2.1-1)
Breaks: rechord (<< 7.2.1-1)
Description: Reproductor de musica 100% local Sakukelly Music (ReChord Edition).
 Sakukelly Music es un reproductor de musica local escrito en Python 3 y PyQt6 con
 disco de vinilo fluido a 60 FPS sin hueco central, skins Poster y Tape Deck,
 temas elegantes (Negro & Dorado) y dopaminicos, controles de blur/transparencia/contraste,
 lectura Hi-Res con Fidelity Score, Sleep Timer, importador .m3u/.m3u8/.pls/.cue,
 mini-player flotante, ecualizador DSP y letras sincronizadas offline con Argos Translate.
EOF

(cd "$WORK_DIR" && find usr -type f -exec md5sum {} + > DEBIAN/md5sums)
chmod 644 "$WORK_DIR/DEBIAN/md5sums"
chmod 755 "$WORK_DIR/DEBIAN"
chmod 644 "$WORK_DIR/DEBIAN/control"

echo "=== 4. Construyendo Paquete Debian ==="
dpkg-deb --build "$WORK_DIR" "$OUTPUT_DEB"

echo "=== SUCCESS: Paquete construido exitosamente en $OUTPUT_DEB ==="
