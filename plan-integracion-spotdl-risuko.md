# Plan de Integración: spotdl CLI + Gestor de Descargas estilo Risuko en Sakukelly Linux

> **Documento:** `plan-integracion-spotdl-risuko.md`  
> **Proyecto:** Sakukelly Linux (`sakukelly-linux`, v6.5.2 -> v6.6.0)  
> **Patrón de Arquitectura:** Cola persistente con Worker Pool concurrente desacoplado (estilo Risuko Music)  
> **Licencia:** MIT (100% legal, sin descarga de audio desde Spotify, solo búsqueda de metadatos y extracción desde YouTube)

---

## 1. Fase 0: Arquitectura del Proveedor spotdl por CLI

### 1.1 Principios y Regla de Oro
- **Spotify es solo para metadatos:** Ningún byte de audio cifrado se descarga de Spotify. `spotdl` toma la URL de la canción, álbum o playlist de Spotify, extrae título, artista, álbum, portada y metadatos ISRC, y busca y descarga la pista de audio de mejor calidad directamente desde YouTube / YouTube Music.
- **Ejecución Desacoplada Asíncrona:**
  - El CLI `spotdl` o `yt-dlp` se ejecuta a través de procesos hijos controlados (`QProcess` o subprocesos en background workers).
  - Nunca bloquea la interfaz de usuario de PyQt6 ni congela la reproducción de música en curso.
- **Detección Dinámica del Binario:**
  - `get_spotdl_bin()` busca en `~/.local/share/sakukelly/bin/spotdl`, `usr/bin/spotdl`, `PATH` del sistema, o módulo de Python `python3 -m spotdl`.

---

## 2. Fase 1: Cola Persistente de Descargas (SQLite)

### 2.1 Modelo de Datos en SQLite (`download_queue`)
Se añade a la base de datos de Sakukelly una tabla dedicada e indexada:
```sql
CREATE TABLE IF NOT EXISTS download_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL,
    provider TEXT NOT NULL,          -- 'spotdl', 'yt-dlp', 'ytmusic'
    title TEXT NOT NULL,
    artist TEXT,
    album TEXT,
    cover_url TEXT,
    target_folder TEXT NOT NULL,
    file_path TEXT,
    status TEXT NOT NULL,           -- 'queued', 'downloading', 'paused', 'completed', 'failed', 'cancelled'
    progress INTEGER DEFAULT 0,     -- 0 a 100%
    speed TEXT,
    eta TEXT,
    error_message TEXT,
    created_at INTEGER NOT NULL,
    completed_at INTEGER
);
CREATE INDEX IF NOT EXISTS idx_download_status ON download_queue(status);
```

### 2.2 Persistencia y Resiliencia
- Al iniciar la aplicación, los trabajos con estado `downloading` interrumpidos por cierre abrupto pasan automáticamente a `queued` para reanudarse limpiamente.
- Las tareas `paused` mantienen su estado hasta que el usuario decida reanudarlas.

---

## 3. Fase 2: Concurrencia y Paralelismo estilo Risuko

### 3.1 Worker Pool Concurrente
- Cola con semáforo de concurrencia ajustable:
  - **Por defecto:** 3 descargas simultáneas en paralelo.
  - **Rango configurable:** 1 a 5 descargas simultáneas (ajuste en Diálogo de Configuración).
- Detección de fin de tarea y asignación inmediata de la siguiente en cola.

### 3.2 Acciones de Control
- **Pausar Tarea:** Detiene el proceso en ejecución de una descarga activa y marca el estado en `paused`.
- **Reanudar Tarea:** Reactiva la descarga de la pista pausada o en error.
- **Pausar Todo / Reanudar Todo:** Control global del gestor.
- **Cancelar y Eliminar:** Remueve la descarga de la cola y limpia archivos temporales parciales.
- **Limpiar Completadas:** Purga las entradas exitosas de la lista visual.

---

## 4. Fase 3: Interfaz de Usuario del Gestor de Descargas

### 4.1 Vista Dedicada "Descargas" en Navegación Lateral
- Accesible desde el menú lateral con icono `⇩ Descargas` con contador numérico de descargas activas en badge.
- Encabezado con estadísticas: Total en cola, velocidad global, botones "Pausar Todo", "Reanudar Todo", "Limpiar Finalizadas".
- Lista de descargas con tarjetas estilo Metro:
  - Portada del track/álbum (thumbnail).
  - Título y artista.
  - Barra de progreso horizontal animada con verde Metro `#1ED760`.
  - Etiqueta de estado: porcentaje, velocidad, tamaño o mensaje descriptivo de error.
  - Botones de acción rápida por fila: Pausar/Reanudar, Cancelar.

### 4.2 Detección y Notificación Inteligente de Errores
- **Falta de Red:** La cola se detiene pacíficamente y muestra advertencia "Sin conexión".
- **HTTP 429 / Rate Limit:** Advertencia clara con tiempo de espera estimado sin reintentos descontrolados.
- **Sin Espacio en Disco:** Notificación de alerta y pausa de seguridad.

---

## 5. Fase 4: Pruebas, Verificación e Integración

### 5.1 Pruebas Unitarias de la Cola y Gestor
- Inserción, actualización de progreso y cambio de estados deterministas en `download_queue`.
- Verificación del comportamiento del pool concurrente ante cancelaciones y fallos de subproceso.
- Mock de CLI para garantizar ejecución aislada en pruebas de CI sin requerir acceso de red externo.
