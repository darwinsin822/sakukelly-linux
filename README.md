# Sakukelly Music v6.6.0 para Linux (MetroSpot Edition)

[![Descargar .deb](https://img.shields.io/badge/Descargar%20Sakukelly%20.deb-v6.6.0%20(Linux%20Mint%20%2F%20Ubuntu)-1ED760?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/sakukelly_6.6.0-1_all.deb)
[![Latest Release](https://img.shields.io/github/v/release/darwinsin822/sakukelly-linux?style=for-the-badge&labelColor=0d1117)](https://github.com/darwinsin822/sakukelly-linux/releases)
[![License](https://img.shields.io/github/license/darwinsin822/sakukelly-linux?style=for-the-badge&labelColor=0d1117)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux_(Debian_|_Ubuntu_|_Mint)-blue.svg?style=for-the-badge&labelColor=0d1117)](https://github.com/darwinsin822/sakukelly-linux)

> 🐧 **¿Quieres instalar Sakukelly Music en tu PC Linux?**  
> 👉 **[Descarga Directa del Instalador .deb](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/sakukelly_6.6.0-1_all.deb)** *(Compatible con Linux Mint, Ubuntu y Debian — doble clic para instalar)*

---

Reproductor de música avanzado para Linux escrito en Python 3 con PyQt6, QtMultimedia, `ytmusicapi`, `spotdl`, `ffmpeg` y Argos Translate. Diseñado con una interfaz moderna **MetroSpot** de alto contraste (`#000000` / `#1ED760`), catálogo oficial de YouTube Music, gestor de descargas persistente con concurrencia estilo Risuko, salto de silencios, tempo variable y traducción offline de letras sincronizadas a 30 FPS.

---

## 📸 Capturas de Pantalla

<div align="center">

### 🎵 Colección & Reproductor con Espectro de Audio
<img src="./assets/screenshots/screenshot_collection.png" alt="Colección de música y reproductor con visualizador" width="95%" style="border-radius: 8px; margin-bottom: 16px;" />

<br/>

### 🟢 Integración Spotify & Descargador de Playlists
<img src="./assets/screenshots/screenshot_spotify.png" alt="Spotify y servicios de descarga integrados" width="95%" style="border-radius: 8px; margin-bottom: 16px;" />

<br/>

### 🔴 Búsqueda y Streaming Directo de YouTube
<img src="./assets/screenshots/screenshot_youtube.png" alt="Búsqueda y streaming en tiempo real de YouTube" width="95%" style="border-radius: 8px; margin-bottom: 16px;" />

</div>

---

## ✨ Características Principales

- **Rediseño MetroSpot (Tema Metro v6.6.0)**:
  - Interfaz de ultra-alto contraste (`#000000` fondo puro, `#121212` superficies, `#282828` bordes y `#1ED760` acento musical vibrante).
  - Eliminación completa de efectos glassmorphism pesados en favor de una estética limpia, ágil y de hardware moderno.
  - Símbolo e icono vectorial propio restilizado manteniendo el nombre y la identidad **Sakukelly** en toda la aplicación.
- **Catálogo Oficial de YouTube Music (`ytmusicapi`)**:
  - Navegación de portada (Home feed), explorador por géneros/estados de ánimo, búsqueda completa y acceso a listas personales.
  - Login seguro mediante WebView de cookies (almacenadas con permisos estrictos `chmod 0600` en el directorio de usuario).
  - Manejo proactivo de estados de red: sesión caducada → aviso de re-login; sin conexión → caché SQLite local; HTTP 429 → pausa con aviso descriptivo.
- **Gestor de Descargas Paralelo Persistente (Estilo Risuko)**:
  - Motor dual con `spotdl` y fallback `yt-dlp` vía invocación desacoplada por subprocesos.
  - Descargas simultáneas configurables (1 a 5 descargas concurrentes, 3 por defecto).
  - Cola persistente en SQLite con soporte para pausar, reanudar y cancelar tareas individuales.
- **Motor de Audio Profesional y DSP**:
  - **Salto de silencios automático**: Detección inteligente de silencios iniciales mediante análisis FFmpeg con caché local.
  - **Control de tempo/velocidad**: Ajuste fluido de tempo de reproducción de 0.5x a 2.0x (con slot arquitectónico reservado para pitch en v1.1).
  - Ecualizador paramétrico de 10 bandas y normalización ReplayGain (EBU R128).
  - Reproducción continua sin pausas (*Gapless*) y fundido cruzado (*Crossfade*).
- **Letras Sincronizadas & Traducción Offline (Argos Translate)**:
  - Sincronización precisa a 30 FPS con interpolación temporal milimétrica.
  - Traducción de letras offline automática y privada mediante Argos Translate con carga perezosa (cero impacto en el arranque) y modo bilingüe.
  - Preservación matemática de las marcas de tiempo LRC `[mm:ss.xx]`.
- **Integración con el Sistema Desktop**:
  - Integración nativa D-Bus MPRIS v2 (`org.mpris.MediaPlayer2.sakukelly`) para teclas multimedia globales.
  - Bandeja del sistema (Tray icon) y scrobbling automático a **ListenBrainz** y **Last.fm**.
  - Candado de instancia única IPC vía `QLocalSocket`.

---

## 🛠️ Requisitos e Instalación

### Dependencias de Sistema (Linux/Debian/Ubuntu)
```bash
sudo apt update
sudo apt install -y python3 python3-pyqt6 python3-pyqt6.qtmultimedia python3-dbus ffmpeg
```

### 📥 Instalación mediante Paquete Debian `.deb` (1 Clic)
1. **[Descargar sakukelly_6.5.2-1_all.deb aquí](https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/sakukelly_6.5.2-1_all.deb)** *(3.1 MB)*.
2. Haz doble clic sobre el archivo en tu carpeta de Descargas y presiona **«Instalar paquete»**.
3. *O desde la terminal en 1 comando:*
```bash
wget https://github.com/darwinsin822/sakukelly-linux/releases/latest/download/sakukelly_6.6.0-1_all.deb
sudo dpkg -i sakukelly_6.6.0-1_all.deb
sudo apt install -f  # Para resolver dependencias si fuera necesario
```

---

## 🧪 Pruebas Automatizadas

El proyecto cuenta con una suite completa de pruebas unitarias automatizadas (`tests/`):

```bash
# Ejecutar todas las pruebas unitarias
python3 -m unittest discover -s tests -p "test_*.py" -v
```

---

## 📦 Construcción e Integración Continua (DevOps)

Para construir el paquete `.deb` de forma automatizada y verificada:

```bash
./scripts/build_deb.sh
```

El script ejecuta automáticamente:
1. La suite de pruebas unitarias (`tests/`).
2. Verificación de sintaxis de Python (`py_compile`).
3. Empaquetado final con `dpkg-deb`.

---

## 📊 Evidencia de Ejecución en Vivo

A continuación se muestra la evidencia empírica de la ejecución determinista del pipeline de verificación e integridad técnica:

<div align="center">
  <img src="./assets/sakukelly-linux-execution.png" alt="Execution Results" width="95%" style="border-radius: 8px; border: 1px solid #282e3e; margin: 16px 0;" />
</div>

## 👏 Agradecimientos y Créditos

Este proyecto se nutre de la vibrante comunidad de software musical libre:
- **InnerTune**: Agradecimiento especial por la inspiración en los flujos de interacción, navegación de catálogo y streaming musical.
- **Metrolist**: Reconocimiento por la elegancia visual, la sobria estética Metro de alto contraste y los principios ergonómicos de interfaz.

Todo el código de Sakukelly para Linux está escrito desde cero de forma limpia en Python 3 y PyQt6 bajo licencia MIT, sin portar código fuente GPL de terceros.

## 📄 Licencia

Desarrollado para el proyecto Sakukelly. Licencia MIT.
