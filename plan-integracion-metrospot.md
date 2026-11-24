# Plan de Integración: MetroSpot en Sakukelly Linux (v6.6.0)

> **Documento:** `plan-integracion-metrospot.md`  
> **Proyecto:** Sakukelly Linux (`sakukelly-linux`, v6.5.2 -> v6.6.0)  
> **Licencia:** MIT estricta (Sin código GPL de `innertube/` ni arte GPL)  
> **Filosofía:** PERA (Planificación -> Ejecución -> Revisión -> Aplicación). Una fase a la vez, commit por fase.  
> **Regla de Oro:** Cero regresiones. El reproductor existente, cola, MPRIS, scrobbling y DSP base permanecen intactos salvo los puntos de integración requeridos.

---

## 1. M0: Auditoría del Repositorio y Congelamiento de Límites

### 1.1 Inventario de Archivos Intocables (Protegidos)
Estos módulos NO se reescriben ni alteran sustancialmente:
- `sakukelly/core/queue.py`: Cola de reproducción en memoria (next_index, prev_index).
- `sakukelly/services/mpris.py`: D-Bus MPRIS v2 (`org.mpris.MediaPlayer2.sakukelly`).
- `sakukelly/services/lastfm.py` & `sakukelly/services/listenbrainz.py`: Scrobbling.
- `sakukelly/database/database.py`: Esquema existente de biblioteca local y favoritos (solo se añaden nuevas tablas no invasivas como `download_queue` y `ytm_cache`).
- `sakukelly/dsp/audio_backend.py`: LADSPA mbeq y ecualizador de 10 bandas.
- `sakukelly/lyrics/lyrics.py`: Parser de archivos `.lrc` locales y marcos ID3 SYLT.

### 1.2 Archivos a Modificar / Crear
- `requirements.txt`: Crear con dependencias fijas y reproducibles:
  - `ytmusicapi>=1.8.0`
  - `spotdl>=4.2.0`
  - `argostranslate>=1.9.0`
  - `mutagen>=1.47.0`
- `sakukelly/config.py`:
  - Bump a `APP_VERSION = "6.6.0"`.
  - Inclusión de paleta Metro oficial: Negro puro `#000000`, Superficie `#121212`, Hover `#1e1e1e`, Verde Metro/Spotify `#1ED760`, Acento secundario `#25f46e`, Texto `#ffffff`, Atenuado `#b3b3b3`.
  - Rutas seguras para cookies/tokens con permisos estrictos `0600` (`~/.local/share/sakukelly/credentials.json`).
- `sakukelly/ui/widgets.py` & `sakukelly/ui/icons.py`:
  - Supresión de sombras difusas glassmorphic (`glass_shadow` pasa a estilo Metro plano/sutil).
  - Estilos de listas, sliders y botones cuadrados/redondeo sutil Metro.
  - Símbolo propio restilizado conservando la identidad Sakukelly.
- `sakukelly/ui/main_window.py`:
  - Vistas añadidas a navegación lateral: Catálogo YTM ("Explorar YTM") y Gestor de Descargas ("Descargas").
  - Integración de salto de silencio y slider de velocidad (Tempo).
- `sakukelly/streaming/ytmusic_catalog.py` (Nuevo): Cliente desacoplado de YouTube Music con `ytmusicapi`.
- `sakukelly/streaming/ytm_auth.py` (Nuevo): Login WebView / Cookies como vía principal y OAuth opcional.

---

## 2. M4 + M1: Rediseño Metro Completo y Catálogo YouTube Music

### 2.1 M4: Rediseño Visual Metro
- **Paleta de Color:**
  - Fondo de ventana: `#000000` (Negro absoluto OLED)
  - Tarjetas y paneles: `#121212`
  - Contornos y separadores: `#282828`
  - Acento principal: `#1ED760` (Verde característico)
  - Hover: `#1e1e1e`
  - Tipografía de alto contraste: Texto blanco `#FFFFFF`, secundario `#B3B3B3`
- **Eliminación de Glassmorphism:**
  - Sin gradientes multicolores ni translúcidos pastel.
  - El nombre de la aplicación permanece inalterable: **Sakukelly Music**.
  - Iconos monocromáticos limpios SVG con relleno/trazo `#1ED760` en estado activo.

### 2.2 M1: Catálogo de YouTube Music con ytmusicapi
- **Métodos de Autenticación:**
  1. **Principal:** Captura de Cookies vía WebView / asistente interactivo de cookies de sesión (`__Secure-3PAPISID`, `SAPISID`, etc.). Guardado seguro en archivo con permisos `chmod 600`.
  2. **Secundaria:** OAuth 2.0 interactivo opcional (`ytmusicapi.setup_oauth()`).
- **Navegación del Catálogo:**
  - Exploración: Listas de éxitos, novedades, estados de ánimo / géneros.
  - Biblioteca personal del usuario: Playlists creadas, canciones marcadas como "Me gusta", artistas seguidos.
- **Resiliencia y Manejo de Estados de Red:**
  - Sesión expirada: Notificación clara solicitando renovación de login.
  - Falta de conexión a Internet: Respaldo inmediato a la caché local SQLite.
  - HTTP 429 (Rate Limit): Pausa inmediata de peticiones salientes con banner visible de espera.
- **Seguridad:**
  - Claves expuestas de PoToken o de MetroSpot Android quedan terminantemente prohibidas en el repositorio.
  - 100% código MIT.

---

## 3. M2: Salto de Silencios y Control de Tempo (DSP)

### 3.1 Salto de Silencios (Skip Silence)
- Detección de silencios en el stream o archivo previo/durante la reproducción mediante umbral RMS/dB (ej. < -50 dB).
- Adelanto automático al siguiente punto de audio audible evitando pausas muertas al inicio o final de las pistas.
- Conmutable on/off desde Configuración y panel de reproducción.

### 3.2 Control de Tempo (Velocidad de Reproducción)
- Control deslizante en la interfaz: `0.5x` a `2.0x` (pasos de `0.05x`, por defecto `1.0x`).
- Integración en `QMediaPlayer` vía `setPlaybackRate()`.
- Espacio arquitectónico reservado para alteración de Tono (*Pitch Shift*) en la futura versión v1.1.

---

## 4. M3: Traducción de Letras Offline con Argos Translate

### 4.1 Arquitectura Desacoplada y Carga Perezosa (Lazy Loading)
- Módulo `sakukelly/lyrics/translator.py`.
- No se importa ni inicializa en el arranque de la app para no demorar el inicio.
- Al activarse por primera vez:
  - Carga el paquete de traducción local instalado (ej. Inglés -> Español).
  - Traduce los versos LRC manteniendo intactos los timestamps `[mm:ss.xx]`.
  - Muestra la letra sincronizada traducida o bilingüe en `KaraokeLabel`.

---

## 5. M6: Pruebas, CI, Empaquetado Debian v6.6.0 y Changelog

### 5.1 Suite de Pruebas Unitarias
- `tests/test_database.py`: Esquema de biblioteca + cola de descargas persistente.
- `tests/test_lrc.py`: Parsing LRC y sincronización.
- `tests/test_resolver.py`: Búsqueda y streaming con YouTube / YTM.
- `tests/test_ytm.py` (Nuevo): Mocking de llamadas a `ytmusicapi` y manejo de caché.
- `tests/test_tempo_silence.py` (Nuevo): Parámetros de tempo y umbral de silencio.

### 5.2 DevOps y Empaquetado
- Actualización de `scripts/ci.sh` para verificar lint, AST, cero rutas privadas y pruebas unitarias.
- Actualización de `scripts/build_deb.sh` generando `sakukelly_6.6.0-1_all.deb`.
- Actualización de `CHANGELOG.md` documentando exhaustivamente las novedades de la v6.6.0.
- Revisión minuciosa del `git diff` antes del commit final de la fase.
