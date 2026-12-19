# Changelog - Sakukelly Music

## [7.2.1] - 2026-12-18

### Volumen y normalización
- Salida inicial al 100% en vez del 78% previo; migra una sesión que aún guarde ese valor predeterminado.
- ReplayGain/EBU R128 se activa una vez para instalaciones existentes y en instalaciones nuevas.
- Análisis de sonoridad secuencial al iniciar y al activar la opción; desactivarlo sigue siendo posible desde Ajustes.
- El mapeo de salida valida valores y respeta el límite real 0–100% de Qt, sin modificar el volumen maestro del sistema.
- La normalización se presenta como objetivo aproximado de Spotify (−14 LUFS).

## [7.2.0] - 2026-12-18

### Interfaz, reproducción y letras
- Navegación ampliada con cola, reproducciones recientes, Top Picks y estadísticas.
- Controles de volumen/silencio, seek robusto, duración de respaldo y estado sincronizado del mini reproductor.
- Letras estilo Apple Music con salto por línea y traducción asíncrona de letras sincronizadas y texto plano.
- Sincronización de Shuffle/Repeat con MPRIS y correcciones de navegación entre biblioteca, letras y descargador.
- Nuevas pruebas de regresión de interfaz, controles de reproducción y acciones locales.

### Distribución y calidad
- Versionado uniforme 7.2.0 para el paquete Debian y AppImage x86_64.
- Dependencias Python declaradas y verificación automatizada en GitHub Actions.

## [6.6.0] - 2026-11-24 (MetroSpot & Risuko Edition)

### 🚀 Nuevas Características Principales
- **Rediseño Completo MetroSpot (M4)**:
  - Estética oscura de alto contraste `#000000` con superficies `#121212`, acento verde vibrante `#1ED760` y bordes sutiles `#282828`.
  - Eliminación total de efectos glassmorphism pesados para una experiencia fluida y reactiva.
  - Símbolo musical y logotipo vectorial restilizado manteniendo el nombre y branding **Sakukelly** en toda la interfaz.
- **Streaming de YouTube**:
  - Búsqueda y reproducción mediante `yt-dlp`, sin catálogo ni autenticación adicional.
- **Gestor de Descargas Paralelo estilo Risuko (Fases 0–3)**:
  - Motor desacoplado mediante binario `spotdl` y fallback `yt-dlp` vía `QProcess`.
  - Cola persistente en base de datos SQLite con estados `queued`, `downloading`, `paused`, `completed`, `failed`.
  - Concurrencia multihilo personalizable (de 1 a 5 descargas en paralelo, 3 por defecto).
  - Menú contextual interactivo para pausar, reanudar o cancelar descargas activas.
- **DSP: Salto de Silencios y Tempo Variable (M2)**:
  - Detección y salto automático de silencios introductorios mediante análisis de audio con FFmpeg (`SkipSilenceProcessor`) y caché en disco.
  - Control de tempo de reproducción en tiempo real (`0.5x` a `2.0x`) mediante `TempoPitchProcessor`, con ranura reservada en el pipeline para ajuste de tono (pitch) en v1.1.
- **Traducción Offline de Letras con Argos Translate (M3)**:
  - Motor de traducción local y privado (`ArgosLyricsTranslator`) con carga perezosa (lazy load) para no penalizar el arranque.
  - Preservación exacta de las marcas de tiempo sincronizadas del formato `.lrc` para karaoke sin desfases.
  - Modo bilingüe opcional y conmutador visual accesible desde el encabezado de letras.
- **Infraestructura y Calidad (M6 + Fase 4)**:
  - Suite completa de 32 pruebas unitarias deterministas en verde.
  - Script de integración continua `scripts/ci.sh` con verificación de rutas y sintaxis.
  - Empaquetador Debian actualizado `scripts/build_deb.sh` generando `sakukelly_6.6.0-1_all.deb`.

## [6.5.0-RC1] - 2026-08-15

### 🚀 Nuevas Características y Soporte Multiplataforma
- **Soporte Nativo para Windows (.exe)**:
  - Generación de instalador setup gráfico `Sakukelly-Setup.exe` y ejecutable portable `Sakukelly.exe`.
  - Ocultación total de ventana de consola CMD (`--noconsole`) al ejecutar el reproductor.
  - Integración nativa de almacenamiento en `%LOCALAPPDATA%\sakukelly`.
- **Icono Vectorial de Alta Definición**:
  - Incorporación del asset vectorial `sakukelly/assets/sakukelly.svg` y bindeos a iconos de aplicación.
- **Suite de Pruebas Automatizadas (QA)**:
  - Pruebas unitarias para parsing LRC (`tests/test_lrc.py`), base de datos SQLite (`tests/test_database.py`) y caché TTL de streaming (`tests/test_resolver.py`).
- **DevOps Build Pipeline**:
  - Scripts de compilación reproducibles para Linux (`build_deb.sh`) y Windows (`build_windows.bat` y `Sakukelly-Setup.iss`).

### 🐛 Correcciones de Errores
- Corrección de lanzamiento duplicado de instancia única IPC vía socket timeout de 1000ms.
- Limpieza de títulos de canales de YouTube (VEVO / Topic) en la resolución de letras.
- Restablecimiento del estilo estético Apple Music en la sincronización de letras a 30 FPS.
