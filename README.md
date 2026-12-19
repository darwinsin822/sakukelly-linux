# Sakukelly Music v7.2.1 para Linux

[![Descargar .deb](https://img.shields.io/badge/Descargar%20.deb-v7.2.1%20(Mint%20%7C%20Ubuntu%20%7C%20Debian)-1ED760?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/sakukelly_7.2.1-1_all.deb)
[![Descargar AppImage](https://img.shields.io/badge/Descargar%20AppImage-v7.2.1%20(x86__64)-3C6EB4?style=for-the-badge&logo=fedora&logoColor=white)](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/SakukellyMusic-7.2.1-x86_64.AppImage)
[![Latest Release](https://img.shields.io/github/v/release/darwinsin822/sakukelly-linux?style=for-the-badge&labelColor=0d1117)](https://github.com/darwinsin822/sakukelly-linux/releases)
[![License](https://img.shields.io/github/license/darwinsin822/sakukelly-linux?style=for-the-badge&labelColor=0d1117)](LICENSE)

> 🐧 **Descargas directas de Sakukelly Music v7.2.1**
> - **Linux Mint / Ubuntu / Debian (`.deb`):** [sakukelly_7.2.1-1_all.deb](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/sakukelly_7.2.1-1_all.deb)
> - **AppImage x86_64:** [SakukellyMusic-7.2.1-x86_64.AppImage](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/SakukellyMusic-7.2.1-x86_64.AppImage)

Reproductor de música local de alta fidelidad para Linux escrito en Python 3 y PyQt6. Combina una estética minimalista inspirada en **ReChord** con disco de vinilo fluido a 60 FPS (sin hueco central), **12 temas** (elegantes como *Negro & Dorado* y dopamínicos), controles en vivo de **Blur, Opacidad y Contraste**, apartado **Spotify · Descargador** de alto contraste, letras karaoke sincronizadas con traducción offline (**Argos Translate**) y herramientas de audio **DSP**.

---

## 📸 Capturas de Pantalla

<div align="center">

### 🎵 Inicio & Reproductor de Vinilo Fluido (60 FPS)
<img src="./assets/screenshot-home.jpg" alt="Sakukelly Music inicio y reproductor de vinilo" width="95%" />

<br/>

### 🟢 Spotify · Descargador (Alto Contraste)
<img src="./assets/screenshot-spotify.jpg" alt="Spotify Descargador en Sakukelly Music" width="95%" />

<br/>

### 📁 Biblioteca Local por Carpetas
<img src="./assets/screenshot-folders.jpg" alt="Explorador de carpetas locales en Sakukelly Music" width="95%" />

<br/>

### ⚙️ Configuración Minimalista Estilo Spotify
<img src="./assets/screenshot-settings.jpg" alt="Configuración estilo Spotify en Sakukelly Music" width="95%" />

</div>

---

## ✨ Características Principales

- **Reproductor de Alta Fidelidad (100% local, sin streaming de YouTube)**:
  - **Disco de vinilo fluido a 60 FPS** con caché offscreen a 2×, rotación por delta real (`time.monotonic()`), brazo mecánico animado y **carátula circular limpia sin hueco central**.
  - **2 skins**: *Vinilo giratorio* y *Poster*.
  - **Vinyl Studio**: 5 acabados del disco (*Color de la carátula*, *Vinilo negro clásico*, *Obsidiana dorada*, *Esmeralda*, *Humo translúcido*).
  - **Audio Fidelity Score (0–100)** real calculado desde códec, bit depth, sample rate, bitrate y canales.
- **Apariencia Personalizable (Estilo Spotify)**:
  - **12 temas de color**: *Obsidiana*, *Negro & Dorado*, *AMOLED Puro*, *Vinyl Esmeralda*, *Cyberpunk Neón*, *Aurora Dopamina*, *Solar Pop*, *Vaporwave*, *Rubí Terciopelo*, *Noche Estrellada*, *Atardecer* y *Monocromo*.
  - Sliders en vivo de **Desenfoque (Blur)**, **Opacidad de paneles** y **Contraste de fondo** con scrim dedicado para máxima legibilidad en letras y listas.
- **Spotify · Descargador (Alto Contraste)**:
  - Detector de enlaces de Spotify y accesos directos a **SpotDown** y proveedores web de descarga con tarjetas oscuras de alto contraste.
- **Productividad y Audio DSP**:
  - **Sleep Timer** (`15/30/45/60 min` o fin de pista).
  - **Mini Player flotante** siempre visible.
  - **Importador de listas locales** `.m3u`, `.m3u8`, `.pls` y `.cue`.
  - **Letras karaoke sincronizadas** con ajuste de offset, traducción offline (**Argos Translate**) y exportación de **tarjeta PNG** para compartir.
  - **Ecualizador de 8 bandas**, **ReplayGain**, **Skip Silence**, **Tempo variable** (`0.5x`–`2.0x`), *Crossfade* y *Gapless*.
  - **Escaneo de biblioteca tolerante a fallos** (SQLite WAL, coerción segura de tags y limpieza de pistas fantasma).
  - **Atajos de teclado**: `Espacio` (play/pausa), `Ctrl+→`/`Ctrl+←` (sig/ant), `Ctrl+F` (buscar), `Ctrl+L` (letras), `Ctrl+K` (cola), `M` (silenciar).
- **Controles y letras mejorados (v7.2.0)**:
  - Cola, historial, estadísticas y secciones de biblioteca adicionales; navegación con estado activo.
  - Volumen y silencio desde el reproductor, búsqueda segura al arrastrar el seek y duración de respaldo.
  - Letras estilo Apple Music con ajuste de sincronización, búsqueda asíncrona de traducciones y salto al tocar una línea.
  - Mini reproductor actualizado y controles MPRIS sincronizados con reproducción aleatoria y repetición.
- **Volumen mejorado (v7.2.1)**:
  - Volumen inicial al 100% y migración del antiguo 78% predeterminado.
  - Normalización EBU R128/ReplayGain activada por defecto, con análisis secuencial en segundo plano que se puede detener desde Ajustes.
  - Salida limitada al máximo real de Qt (100%); no se aplica ganancia falsa por encima de escala ni se eleva el volumen global del sistema.

---

## 🛠️ Instalación

### Linux Mint / Ubuntu / Debian (`.deb`)
```bash
sudo apt install ./sakukelly_7.2.1-1_all.deb
```
*(Incluye dependencias automáticas: `python3`, `python3-pyqt6`, `python3-pyqt6.qtmultimedia`, `python3-dbus`, `python3-mutagen` y `ffmpeg`.)*

### Fedora y otras distribuciones (`.AppImage`)
```bash
sudo dnf install -y python3-pyqt6 python3-mutagen ffmpeg
chmod +x SakukellyMusic-7.2.1-x86_64.AppImage
./SakukellyMusic-7.2.1-x86_64.AppImage
```
El AppImage x86_64 incluye la aplicación; Qt/PyQt6 y Mutagen se instalan como dependencias del sistema.

---

## 🧪 Pruebas y Empaquetado

```bash
# Ejecutar suite de pruebas unitarias (28 pruebas)
python3 -m unittest discover -s tests -p "test_*.py" -v

# Generar paquete .deb
./scripts/build_deb.sh

# Generar paquete .AppImage
./scripts/build_appimage.sh
```
Para empaquetar el AppImage se necesitan `curl`, ImageMagick (`convert`), `mksquashfs` y `python3-pip`; el script descarga `appimagetool` si hace falta.

---

## 👏 Créditos y Licencia

Desarrollado bajo licencia **MIT** (ver [LICENSE](LICENSE)). Estética inspirada en [ReChord](https://github.com/dabestakoh/ReChord) manteniendo la identidad, logo y arquitectura de **Sakukelly Music**.
