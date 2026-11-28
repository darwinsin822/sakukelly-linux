# Plan de rebranding y reestructuración — Sakukelly Linux v7

**Estado:** en implementación — dirección visual aprobada por el usuario  
**Repositorio canónico:** `/home/darwinsin/sakukelly-linux`  
**Base:** `main` @ `f272d7f` (v6.6.0, limpio, sin cambios pendientes)  
**Objetivo:** eliminar completamente la integración de YouTube Music, dejar Spotify con solo SpotDown + Player, y renovar la identidad visual completa con una estética **Material You / Material 3**, conservando las funciones restantes.

> **Decisión Zeus:** se mantiene el nombre Sakukelly y el identificador interno para proteger la biblioteca, ajustes, MPRIS y la instancia única. YouTube Music se elimina de UI, lógica, dependencias, pruebas y empaquetado. Material You será el único sistema visual: roles semánticos, superficies tonales, estados accesibles y componentes consistentes.

---

## 1. Resumen ejecutivo

La app actual mezcla tres lenguajes visuales:

1. **MetroSpot**: negro puro + verde Spotify `#1ED760`, inspirado en Spotify.
2. **Liquid Glass**: tarjetas translúcidas, sombras y gradientes en la sección Spotify.
3. **Poweramp/neón**: botón de reproducción con biseles, halos y efectos.

El rebranding propone un único sistema de diseño, sobrio y consistente, con acento cálido (Sakura/Champagne), tipografía más fina, iconografía vectorial propia y componentes unificados. La limpieza funcional se hace primero, para que el rediseño no arrastre secciones que el usuario ya no quiere.

---

## 2. Hallazgos concretos en el código

| Área | Archivo / línea | Situación |
|---|---|---|
| Barra lateral | `sakukelly/ui/main_window.py:117` | Incluye `("⚡","YouTube Music")`. La versión anterior (v6.5.2) no lo tenía. |
| Navegación | `sakukelly/ui/main_window.py:859-906` | `nav()` tiene ramas para `YouTube Music`, `Explorar YTM` y títulos especiales. |
| Vista YTM | `sakukelly/ui/main_window.py:1632-1691` | `render_ytmusic_view()` carga feed y playlists de YouTube Music. |
| Spotify | `sakukelly/ui/main_window.py:620-847` | Panel con input, tarjeta “Spotify Web”, tarjeta `spotdl (Gestor Risuko)`, `SpotDown`, `SoundLoaders` y `SpotMate`. |
| Servicios Spotify | `sakukelly/ui/main_window.py:734-791` | Lista `SERVICES` con cuatro tarjetas; solo deben quedar dos acciones. |
| Tema global | `sakukelly/ui/main_window.py:308-448` | QSS “metro” con negro puro y verde Spotify; el resto de temas usa glassmorphism. |
| Ajustes | `sakukelly/ui/settings_dialog.py:24-60` | Constantes `SPOTIFY_GREEN` y QSS con estética Spotify. |
| Cuentas | `sakukelly/ui/settings_dialog.py:290-322` | Bloque de login de YouTube Music (cookies). |
| Temas | `sakukelly/config.py:124-131` | Seis temas con paletas muy distintas entre sí. |
| Widgets | `sakukelly/ui/widgets.py` | `glass_shadow`, `mini_player_qss`, `MaterialPlayButton`, `WaveformWidget`. |
| Iconos | `sakukelly/ui/icons.py` | Registro vectorial existente; la barra lateral todavía usa emojis. |
| Empaquetado | `scripts/build_deb.sh` | Nombre, descripción y versión heredan la identidad MetroSpot. |

**Baseline técnico:** 32 tests unitarios en verde (`python3 -m unittest discover -s tests -p "test_*.py"`). La app importa correctamente en modo offscreen.

---

## 3. Alcance

### Incluido

- Quitar YouTube Music de la barra lateral y de la navegación visible.
- Dejar la sección Spotify con solo dos acciones: **SpotDown** y **Player de Spotify**.
- Rebranding visual completo: logo, wordmark, paleta, tipografía, iconografía, componentes, ajustes, reproductor, listas, tarjetas y diálogos.
- Unificar la estética de todas las pantallas bajo un mismo sistema de diseño.
- Actualizar documentación, capturas, versión y paquete `.deb`.

### Fuera de alcance (salvo que se pida)

- Cambiar el motor de audio, la base de datos o la lógica de descargas.
- Añadir un reproductor Spotify embebido con QtWebEngine.
- Eliminar por completo el backend de YouTube Music, sus credenciales, caché y dependencia.
- Cambiar el nombre interno `sakukelly` que usan datos, MPRIS y la instancia única.

---

## 4. Dirección de diseño propuesta

### 4.1 Identidad

- **Nombre recomendado:** conservar **Sakukelly** para no romper reconocimiento, datos de usuario ni el paquete `.deb`.
- **Wordmark:** `sakukelly` en minúsculas, con etiqueta `music` en versalitas y tracking amplio.
- **Símbolo:** monograma “S” construido con dos arcos de onda, dentro de un squircle. Sin nota musical literal, sin degradados neón.
- **Alternativa si se quiere renombrar:** `Saku`, `Sakura`, `Sonora`. Requiere decidir si se conserva `APP_ID=sakukelly` internamente para no perder biblioteca, ajustes ni historial.

### 4.2 Paleta Material You “Sakura”

| Token | Valor propuesto | Uso |
|---|---|---|
| `surface` | `#141218` | Fondo principal Material 3 |
| `surface_container` | `#211F26` | Sidebar y tarjetas |
| `surface_container_high` | `#2B2930` | Hover, menús y diálogos |
| `outline` | `#938F99` | Bordes y divisores |
| `on_surface` | `#E6E1E9` | Texto principal |
| `on_surface_variant` | `#CAC4D0` | Texto secundario |
| `primary` | `#D0BCFF` | Acento Sakura/lavanda |
| `on_primary` | `#381E72` | Texto sobre acciones principales |
| `primary_container` | `#4F378B` | Selección y estado activo |
| `tertiary` | `#EFB8C8` | Detalles Sakura |
| `error` | `#F2B8B5` | Errores |

**Regla de uso:** la mayor parte de la interfaz es neutra; `primary` aparece solo en estado activo, foco, progreso y acciones principales. Los componentes se generan desde `sakukelly/ui/design_system.py`, no con colores aislados.

**Variantes de acento** (misma base neutra, solo cambia el acento):

- `sakura`: `#E2A9A2`
- `champagne`: `#C9A86A`
- `matcha`: `#A9C3A2`
- `mono`: `#D8D8D8`

Los nombres antiguos de tema (`metro`, `noche`, `sunset`, `forest`, `mono`, `candy`) se pueden conservar como alias para no romper `settings.json`, pero todos se renderizan con la misma estructura visual.

### 4.3 Tipografía y forma

- **Familia:** `Inter`, `SF Pro Display`, `Segoe UI Variable`, `Ubuntu`, `Noto Sans`.
- **Pesos:** 500/600 para títulos, 400/500 para cuerpo. Evitar 800/900.
- **Escala:** 11, 12, 13, 15, 18, 24, 32 px.
- **Radios:** 8 px (inputs), 12 px (tarjetas), 16 px (paneles), 999 px (pills).
- **Espaciado:** base 8 px (8/12/16/24/32/40).
- **Sombras:** una sola sombra suave `0 8px 24px rgba(0,0,0,.25)`, sin halos neón.
- **Bordes:** 1px, con `border-strong` solo en foco.

### 4.4 Layout

- Topbar: 64 px.
- Sidebar: 216 px, con iconos vectoriales y estado activo de 2 px.
- Panel derecho del reproductor: 320 px.
- Contenido: padding 24–32 px, grid de 8 px.
- Tarjetas de Spotify: 2 columnas en escritorio, apiladas en ventanas estrechas.
- Fondo: color sólido/gradiente muy sutil por defecto. El wallpaper personalizado se conserva, pero con overlay oscuro para mantener legibilidad.

### 4.5 Iconografía

- Iconos de línea de 1.5 px, 20 px, trazo redondeado.
- Sustituir emojis de la barra lateral por iconos del registro `icons.py`:
  `home`, `stream`, `spotify`, `download`, `heart`, `music`, `folder`, `album`, `artist`, `genre`, `playlist`.
- Un mismo set para barra lateral, ajustes, reproductor y menús.

---

## 5. Cambios funcionales

### 5.1 YouTube Music

**Decisión de producto:** quitar la entrada de la barra lateral y la vista dedicada, dejando “Streaming” (búsqueda de YouTube) como única vía de streaming.

Cambios:

1. Eliminar `("⚡","YouTube Music")` de `main_window.py:117`.
2. Restaurar el orden de la versión anterior:
   `Inicio`, `Streaming`, `Spotify`, `Offline`/`Descargas`, `Favoritos`, `Canciones`, `Carpetas`, `Álbumes`, `Artistas`, `Géneros`, `Playlists`.
3. Quitar de `nav()` las ramas `YouTube Music` y `Explorar YTM`, y el heading especial.
4. Quitar la llamada a `render_ytmusic_view()` y el manejo de `ytm_playlist` en la lista.
5. Quitar el bloque de “Cuentas conectadas → YouTube Music” de Ajustes.
6. Borrar `streaming/ytmusic_catalog.py`, `streaming/ytm_auth.py` y `tests/test_ytm.py`; eliminar también caché, credenciales, tabla SQLite y dependencia `ytmusicapi`.
7. Revisar textos de `render_downloads()` que mencionan “YouTube Music”.

**Criterio de aceptación:** la barra lateral no muestra YouTube Music; no hay ninguna ruta visible que abra el catálogo YTM; “Streaming” sigue funcionando con búsqueda y reproducción de YouTube.

### 5.2 Spotify

**Decisión de producto:** dejar solo dos acciones:

1. **Player de Spotify**: abre `https://open.spotify.com/` en el navegador.
2. **SpotDown**: recibe un enlace de Spotify y abre `https://spotdown.org/es8?q=...`.

Cambios:

1. Reducir `SERVICES` a esas dos entradas.
2. Eliminar `spotdl (Gestor Risuko)`, `SoundLoaders` y `SpotMate`.
3. Eliminar el separador “SERVICIOS DE DESCARGA”, el hint genérico y las tarjetas sobrantes.
4. Integrar el input y el badge de detección dentro de la tarjeta SpotDown.
5. Eliminar de `_spotify_open_service()` las ramas de `spotdl://local`, `soundloaders.app` y `spotmate.online`; conservar `spotdown.org` y el player.
6. Mantener `RisukoDownloadManager` y la sección de descargas global: solo se quita del apartado Spotify.
7. Nuevo título: “Spotify” y subtítulo “Escucha en la web o descarga con SpotDown”.

**Criterio de aceptación:** el panel Spotify solo muestra dos tarjetas/acciones; no aparece spotdl, SoundLoaders ni SpotMate; pegar un enlace y pulsar SpotDown abre la URL correcta; el player abre Spotify Web.

**Pendiente de confirmar:** si “player de Spotify” significa la tarjeta “Spotify Web” (recomendado, sin dependencias nuevas) o un reproductor embebido real. Un reproductor embebido requeriría `PyQt6-WebEngine` y cambia el alcance.

---

## 6. Fases de implementación

### Fase 0 — Preparación y baseline (2–3 h)

- [ ] Usar el repo local canónico; no crear copias.
- [ ] Crear rama `rebrand/v7`.
- [ ] Ejecutar tests y guardar baseline (32 OK).
- [ ] Capturar screenshots actuales: Inicio, Streaming, Spotify, Ajustes, Player.
- [ ] Crear `docs/REBRANDING_V7_PLAN.md` (este documento).
- [ ] Acordar las decisiones de la sección 9.

**Entregable:** baseline reproducible y decisiones cerradas.

### Fase 1 — Limpieza funcional (4–6 h)

- [x] Quitar YouTube Music de sidebar, `nav()` y vista.
- [x] Quitar el bloque YTM de Ajustes.
- [ ] Reducir Spotify a SpotDown + Player.
- [ ] Actualizar textos y `_spotify_open_service()`.
- [x] Ajustar `render_downloads()` y cualquier referencia a YTM.
- [ ] Pasar tests y smoke test de navegación.

**Entregable:** app sin YTM visible y Spotify simplificado, todavía con la estética actual. Se puede publicar como `v6.7.0` si se quiere separar la limpieza del rediseño.

### Fase 2 — Sistema de diseño (8–12 h)

- [ ] Crear `sakukelly/ui/design_system.py`:
  - tokens de color, tipografía, espaciado, radios, sombras e iconos;
  - `build_app_qss(theme)`, `build_settings_qss(theme)`, `build_mini_qss(theme)`.
- [ ] Migrar `main_window.apply_theme()` al generador.
- [ ] Migrar `settings_dialog.py` y eliminar `SPOTIFY_GREEN`.
- [ ] Migrar `widgets.py` (`mini_player_qss`, sombras, waveform).
- [x] Reemplazar `PowerampPlayButton` por `MaterialPlayButton`, un botón circular sobrio basado en roles Material 3.
- [ ] Revisar los 38 usos de verdes hardcodeados.
- [ ] Definir alias de temas antiguos.

**Entregable:** una sola fuente de verdad visual; sin colores ni estilos duplicados.

### Fase 3 — Rebranding del shell (10–14 h)

- [ ] Nuevo `sakukelly/assets/sakukelly.svg` (squircle + monograma/onda).
- [ ] Nuevo wordmark en topbar y splash si existe.
- [ ] Sidebar con iconos vectoriales, estado activo y jerarquía.
- [ ] Topbar, búsqueda, botón de ajustes y avatar.
- [ ] Panel derecho: portada, título, artista, waveform sutil, controles, progreso.
- [ ] Tarjetas, listas, hero, secciones y estados vacíos.
- [ ] Panel de letras y karaoke.
- [ ] Ajustes, menús, tooltips, scrollbars y diálogos.
- [ ] Mini-player.
- [ ] Wallpaper/ambiente con overlay opcional.

**Entregable:** identidad nueva aplicada a toda la app, misma funcionalidad.

### Fase 4 — Rediseño específico de Spotify (4–6 h)

- [ ] Layout de dos tarjetas: Player y SpotDown.
- [ ] Input integrado, validación inline y botón limpiar.
- [ ] Estado de enlace detectado con tipografía y color del sistema.
- [ ] Responsive: dos columnas → una columna.
- [ ] Microcopy claro: qué hace cada acción y que la descarga ocurre en el navegador.
- [ ] Eliminar cualquier resto visual de las tarjetas retiradas.

**Entregable:** sección Spotify minimalista y coherente con el resto.

### Fase 5 — Consistencia global (6–8 h)

- [x] Recorrer todas las vistas: Inicio, Streaming, Spotify, Favoritos, Canciones, Carpetas, Álbumes, Artistas, Géneros, Descargas, Cola, Recientes, Estadísticas, Top Picks. Offline y Playlists se retiraron en v7.
- [ ] Revisar hover, selección, foco, disabled y active.
- [ ] Revisar contraste (WCAG AA 4.5:1) y tamaños táctiles (≥ 40 px).
- [ ] Revisar iconos, textos y traducciones.
- [ ] Revisar rendimiento de arranque y QSS.
- [ ] Prueba visual en Linux Mint/Cinnamon y en ventana estrecha.

**Entregable:** cero inconsistencias visuales entre pantallas.

### Fase 6 — Documentación, empaquetado y QA (4–6 h)

- [ ] Subir versión a `7.0.0` (o `6.7.0` si no hay cambio de nombre).
- [ ] Actualizar `config.py`, `scripts/build_deb.sh`, `.desktop`, metadatos Debian.
- [ ] Actualizar `README.md`, `CHANGELOG.md` y capturas.
- [ ] Mantener `APP_ID=sakukelly`, `HOME`, MPRIS y single-instance para no perder datos.
- [x] Tests unitarios + nuevo smoke test de UI.
- [x] Construir `.deb` y verificar contenido/launcher.
- [ ] Checklist de regresión manual.
- [ ] Tag y release (opcional).

**Entregable:** `.deb` v7 instalable, documentación y capturas nuevas.

---

## 7. Archivos que se tocarán

### Núcleo visual
- `sakukelly/ui/main_window.py`
- `sakukelly/ui/settings_dialog.py`
- `sakukelly/ui/widgets.py`
- `sakukelly/ui/icons.py`
- `sakukelly/ui/video_player.py`
- `sakukelly/ui/design_system.py` (nuevo)
- `sakukelly/config.py`
- `sakukelly/assets/sakukelly.svg`

### Funcional
- `sakukelly/ui/main_window.py` (sidebar, nav, Spotify, YTM)
- `sakukelly/ui/settings_dialog.py` (cuentas)
- Posibles ajustes menores en `sakukelly/streaming/ytmusic_catalog.py` y `ytm_auth.py` solo si se decide limpieza total.

### Documentación y empaquetado
- `README.md`
- `CHANGELOG.md`
- `scripts/build_deb.sh`
- `assets/screenshots/*`
- `docs/REBRANDING_V7_PLAN.md`

### Tests
- `tests/test_ui_smoke.py` (nuevo)
- Ajustes mínimos si algún test depende de textos de UI.

---

## 8. Criterios de aceptación globales

1. La barra lateral no contiene “YouTube Music”.
2. La sección Spotify solo contiene SpotDown y Player.
3. No quedan referencias visibles a SoundLoaders, SpotMate ni spotdl dentro de Spotify.
4. Toda la app comparte la misma paleta, tipografía, radios y espaciados.
5. El logo y el wordmark nuevos aparecen en topbar, icono de app, `.desktop` y `.deb`.
6. Las funciones existentes siguen operativas: biblioteca local, streaming YouTube, cola, favoritos, letras/karaoke, DSP, descargas, MPRIS, bandeja, mini-player, temas y wallpaper.
7. Los 32 tests actuales siguen en verde y el nuevo smoke test de UI pasa.
8. El `.deb` se construye y el launcher abre la app.
9. Contraste AA y navegación con teclado en los controles principales.
10. No hay colores Spotify hardcodeados fuera del sistema de diseño.

---

## 9. Decisiones pendientes antes de implementar

1. **Nombre:** ¿mantener “Sakukelly” (recomendado) o renombrar? Si se renombra, ¿qué nombre?
2. **“Player de Spotify”:** ¿es la tarjeta que abre Spotify Web (recomendado) o un reproductor embebido? Lo segundo añade `PyQt6-WebEngine` y más alcance.
3. **Sidebar:** ¿etiqueta “Offline” como la versión anterior o “Descargas”? ¿Se mantiene el orden exacto de v6.5.2?
4. **YouTube Music:** ¿solo quitar la UI y dejar el backend dormido (recomendado) o eliminar también código, ajustes y tests?
5. **Temas:** ¿mantener los 6 nombres con la nueva base visual o reducir a 4 variantes de acento (Sakura, Champagne, Matcha, Mono)?
6. **Wallpaper:** ¿se conserva tal cual, con overlay automático, o se desactiva por defecto para un look más limpio?

---

## 10. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Dejar código YTM muerto o imports rotos | Eliminar solo la ruta UI; conservar backend y tests; limpieza total en fase aparte. |
| Colores hardcodeados repartidos | Centralizar en `design_system.py`; auditar con `grep` los verdes y grises. |
| Romper datos del usuario al renombrar | Mantener `APP_ID`, `HOME`, MPRIS y single-instance; cambiar solo textos visibles. |
| QSS de PyQt6 no soporta todo (animaciones, sombras) | Probar en Linux Mint/Cinnamon; usar `QGraphicsDropShadowEffect` con moderación. |
| El wallpaper rompe la legibilidad | Overlay oscuro configurable; fondo sólido por defecto. |
| Regresiones en reproducción/descargas | Tests + checklist manual de reproducción local, streaming, cola y descargas. |
| El rediseño se vuelve enorme | Fases separadas con commits pequeños y criterios de aceptación por fase. |

---

## 11. Estrategia de commits sugerida

```text
feat(nav): remove YouTube Music entry and restore previous sidebar
refactor(spotify): keep only SpotDown and Spotify player
feat(design): add unified design tokens and QSS builders
refactor(ui): migrate main window, settings and widgets to design system
feat(brand): new wordmark, icon and app shell
feat(ui): redesign player, lists, cards and dialogs
feat(spotify): rebuild Spotify section with two minimal cards
docs(release): update README, changelog and screenshots for v7
test(ui): add offscreen navigation and Spotify smoke tests
chore(release): bump to 7.0.0 and build deb
```

---

## 12. Definition of Done

- [x] Limpieza funcional aprobada y verificada.
- [x] Sistema de diseño único aplicado a toda la app.
- [ ] Identidad visual nueva (logo, paleta, tipografía, iconos).
- [ ] Spotify con solo SpotDown + Player.
- [ ] Sin YouTube Music en la barra lateral.
- [x] Tests y smoke tests en verde.
- [x] `.deb` v7 construido y probado.
- [ ] README, CHANGELOG y capturas actualizados.
- [ ] Sin duplicados del proyecto en el sistema.
