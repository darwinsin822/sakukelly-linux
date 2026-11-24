"""Gestor de descargas con cola persistente y concurrencia estilo Risuko.

Soporta descarga mediante spotdl CLI (para canciones, listas y álbumes de
Spotify buscando el equivalente en YouTube sin tocar audio de Spotify) y
yt-dlp para enlaces directos de YouTube/YTM.
Persiste estado en SQLite (`download_queue`), con control de pausa/reanudar,
límite de concurrencia configurable (1 a 5, por defecto 3) y notificación
explícita de errores (429, red caída, etc.).
"""
import re, shutil
from pathlib import Path
try:
    from PyQt6.QtCore import QObject, QProcess, pyqtSignal, QTimer
except ImportError:
    class _Signal:
        def __init__(self, *args):
            self._callbacks = []
        def connect(self, cb):
            self._callbacks.append(cb)
        def emit(self, *args):
            for cb in list(self._callbacks):
                try: cb(*args)
                except Exception: pass

    def pyqtSignal(*args):
        return _Signal(*args)

    class QObject:
        def __init__(self, parent=None):
            self._parent = parent

    class QProcess(QObject):
        class ProcessState:
            NotRunning = 0
            Starting = 1
            Running = 2

        def __init__(self, parent=None):
            super().__init__(parent)
            self.readyReadStandardOutput = _Signal()
            self.readyReadStandardError = _Signal()
            self.finished = _Signal()
            self._state = 0
        def state(self):
            return self._state
        def setProgram(self, p):
            pass
        def setArguments(self, a):
            pass
        def start(self):
            self._state = 2
        def kill(self):
            self._state = 0
        def readAllStandardOutput(self):
            return b""
        def readAllStandardError(self):
            return b""

    class QTimer(QObject):
        @staticmethod
        def singleShot(ms, cb):
            try: cb()
            except Exception: pass
from sakukelly.config import get_ytdlp_bin, get_ffmpeg_bin, get_spotdl_bin, DOWNLOADS_DIR


class DownloadTask(QObject):
    """Tarea individual de descarga ejecutada asíncronamente vía QProcess."""
    progressUpdated = pyqtSignal(int, int, str, str)  # item_id, progress%, speed, eta
    statusChanged = pyqtSignal(int, str, str)         # item_id, status, error_message
    finished = pyqtSignal(int, str)                    # item_id, file_path

    def __init__(self, item_dict, parent=None):
        super().__init__(parent)
        self.item = item_dict
        self.item_id = item_dict["id"]
        self.proc = None
        self._paused = False
        self._cancelled = False

    @property
    def is_running(self):
        return bool(self.proc and self.proc.state() != QProcess.ProcessState.NotRunning)

    def start(self):
        if self.is_running:
            return
        self._paused = False
        self._cancelled = False

        url = self.item.get("source_url", "")
        folder = self.item.get("target_folder") or str(DOWNLOADS_DIR)
        Path(folder).mkdir(parents=True, exist_ok=True)

        is_spotify = ("spotify.com" in url.lower() or self.item.get("provider") == "spotdl")

        p = QProcess(self)
        self.proc = p

        if is_spotify:
            # spotdl: obtiene metadatos de Spotify y descarga audio legal de YouTube
            spotdl_bin = get_spotdl_bin()
            args = ["download", url, "--output", folder, "--ffmpeg", get_ffmpeg_bin()]
            p.setProgram(spotdl_bin)
            p.setArguments(args)
        else:
            # yt-dlp para enlaces directos de YouTube / YTM
            template = str(Path(folder) / "%(title).150s [%(id)s].%(ext)s")
            args = [
                "--no-playlist", "--no-warnings", "--geo-bypass",
                "--ffmpeg-location", get_ffmpeg_bin(),
                "-x", "--audio-format", "mp3", "--audio-quality", "0",
                "--embed-metadata", "--embed-thumbnail",
                "--print", "after_move:filepath",
                "-o", template,
                url
            ]
            p.setProgram(get_ytdlp_bin())
            p.setArguments(args)

        p.readyReadStandardOutput.connect(self._on_stdout)
        p.readyReadStandardError.connect(self._on_stderr)
        p.finished.connect(self._on_process_finished)

        p.start()
        self.statusChanged.emit(self.item_id, "downloading", "")

    def pause(self):
        self._paused = True
        if self.is_running:
            self.proc.kill()
        self.statusChanged.emit(self.item_id, "paused", "")

    def cancel(self):
        self._cancelled = True
        if self.is_running:
            self.proc.kill()
        self.statusChanged.emit(self.item_id, "cancelled", "")

    def _on_stdout(self):
        if not self.proc:
            return
        data = bytes(self.proc.readAllStandardOutput()).decode("utf-8", "ignore")
        self._parse_progress(data)

    def _on_stderr(self):
        if not self.proc:
            return
        data = bytes(self.proc.readAllStandardError()).decode("utf-8", "ignore")
        self._parse_progress(data)

    def _parse_progress(self, text):
        # Detectar porcentaje [download]  45.2% of 5.32MiB at 1.25MiB/s ETA 00:02
        pct_match = re.search(r"(\d{1,3}(?:\.\d+)?)%", text)
        speed_match = re.search(r"at\s+([~0-9.]+\s*[kKMGT]?i?B/s)", text)
        eta_match = re.search(r"ETA\s+([0-9:]+)", text)

        progress = int(float(pct_match.group(1))) if pct_match else None
        speed = speed_match.group(1) if speed_match else ""
        eta = eta_match.group(1) if eta_match else ""

        if progress is not None:
            self.progressUpdated.emit(self.item_id, progress, speed, eta)

    def _on_process_finished(self, exit_code, exit_status):
        if self._paused or self._cancelled:
            return
        if exit_code == 0:
            # Buscar archivo descargado en la carpeta
            out_raw = bytes(self.proc.readAllStandardOutput()).decode("utf-8", "ignore")
            lines = [l.strip() for l in out_raw.splitlines() if l.strip()]
            resolved_path = next((l for l in reversed(lines) if Path(l).exists()), "")
            self.finished.emit(self.item_id, resolved_path)
            self.statusChanged.emit(self.item_id, "completed", "")
        else:
            err_raw = bytes(self.proc.readAllStandardError()).decode("utf-8", "ignore")
            err_msg = "Error de descarga"
            if "429" in err_raw:
                err_msg = "HTTP 429: Límite de peticiones alcanzado"
            elif "network" in err_raw.lower() or "connection" in err_raw.lower():
                err_msg = "Fallo de red o sin conexión"
            elif err_raw.strip():
                err_msg = err_raw.strip().splitlines()[-1][:120]
            self.statusChanged.emit(self.item_id, "failed", err_msg)


class RisukoDownloadManager(QObject):
    """Gestor concurrente con semáforo y cola persistente estilo Risuko."""
    queueChanged = pyqtSignal()
    taskProgress = pyqtSignal(int, int, str, str)
    taskStatus = pyqtSignal(int, str, str)

    def __init__(self, db, parent=None, max_concurrent=3):
        super().__init__(parent)
        self.db = db
        self.max_concurrent = max(1, min(5, int(max_concurrent)))
        self._active_tasks = {}  # item_id -> DownloadTask

    def set_max_concurrent(self, val):
        self.max_concurrent = max(1, min(5, int(val)))
        self._schedule_next()

    def add_download(self, source_url, title, artist="", album="", cover_url="", folder=None, provider=None):
        if not provider:
            provider = "spotdl" if "spotify.com" in str(source_url).lower() else "yt-dlp"
        target_folder = folder or str(DOWNLOADS_DIR)

        item_id = self.db.queue_add_download(
            source_url=source_url,
            provider=provider,
            title=title,
            artist=artist,
            album=album,
            cover_url=cover_url,
            target_folder=target_folder
        )
        self.queueChanged.emit()
        self._schedule_next()
        return item_id

    def list_queue(self, status=None):
        return self.db.queue_list_downloads(status=status)

    def pause_task(self, item_id):
        task = self._active_tasks.pop(item_id, None)
        if task:
            task.pause()
        self.db.queue_update_status(item_id, "paused")
        self.queueChanged.emit()
        self._schedule_next()

    def resume_task(self, item_id):
        self.db.queue_update_status(item_id, "queued")
        self.queueChanged.emit()
        self._schedule_next()

    def cancel_task(self, item_id):
        task = self._active_tasks.pop(item_id, None)
        if task:
            task.cancel()
        self.db.queue_delete_download(item_id)
        self.queueChanged.emit()
        self._schedule_next()

    def pause_all(self):
        for item_id, task in list(self._active_tasks.items()):
            task.pause()
            self.db.queue_update_status(item_id, "paused")
        self._active_tasks.clear()
        # Marcar todas las en cola como pausadas
        for item in self.db.queue_list_downloads(status="queued"):
            self.db.queue_update_status(item["id"], "paused")
        self.queueChanged.emit()

    def resume_all(self):
        for item in self.db.queue_list_downloads(status="paused"):
            self.db.queue_update_status(item["id"], "queued")
        self.queueChanged.emit()
        self._schedule_next()

    def clear_completed(self):
        self.db.queue_clear_completed()
        self.queueChanged.emit()

    def _schedule_next(self):
        running_count = len(self._active_tasks)
        if running_count >= self.max_concurrent:
            return

        available_slots = self.max_concurrent - running_count
        queued_items = self.db.queue_list_downloads(status="queued")
        for item in queued_items[:available_slots]:
            item_id = item["id"]
            if item_id in self._active_tasks:
                continue
            task = DownloadTask(item, parent=self)
            task.progressUpdated.connect(self._on_task_progress)
            task.statusChanged.connect(self._on_task_status)
            task.finished.connect(self._on_task_finished)
            self._active_tasks[item_id] = task
            task.start()

    def _on_task_progress(self, item_id, pct, speed, eta):
        self.db.queue_update_status(item_id, "downloading", progress=pct, speed=speed, eta=eta)
        self.taskProgress.emit(item_id, pct, speed, eta)

    def _on_task_status(self, item_id, status, error_message):
        self.db.queue_update_status(item_id, status, error_message=error_message)
        if status in ("completed", "failed", "cancelled", "paused"):
            self._active_tasks.pop(item_id, None)
            QTimer.singleShot(50, self._schedule_next)
        self.taskStatus.emit(item_id, status, error_message)
        self.queueChanged.emit()

    def _on_task_finished(self, item_id, file_path):
        item = self.db.queue_get_download(item_id)
        if item:
            # Registrar también en la tabla de descargas de la biblioteca
            self.db.add_download(
                str(item_id),
                item.get("title", ""),
                item.get("artist", ""),
                file_path or str(DOWNLOADS_DIR / f"{item.get('title')}.mp3")
            )
        self.db.queue_update_status(item_id, "completed", progress=100, file_path=file_path)
        self._active_tasks.pop(item_id, None)
        self._schedule_next()
        self.queueChanged.emit()
