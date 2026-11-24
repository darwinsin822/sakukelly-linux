"""Cliente de catálogo de YouTube Music para Sakukelly.

Proporciona acceso desacoplado al catálogo oficial de YouTube Music
utilizando ytmusicapi, con soporte de caché persistente en SQLite,
resiliencia ante caídas de red, detección de sesión caducada y manejo de
límites de tasa (HTTP 429).
"""
import time, json
from pathlib import Path
from sakukelly.config import CREDENTIALS_FILE, load_secure_json

try:
    from ytmusicapi import YTMusic
    YTMUSIC_AVAILABLE = True
except ImportError:
    YTMusic = None
    YTMUSIC_AVAILABLE = False


class YTMError(Exception):
    """Excepción base para errores de YouTube Music."""
    pass

class YTMSessionExpiredError(YTMError):
    """La sesión de usuario ha expirado y requiere re-autenticación."""
    pass

class YTMRateLimitError(YTMError):
    """Se ha alcanzado el límite de peticiones (HTTP 429)."""
    pass

class YTMNetworkError(YTMError):
    """Error de red o sin conexión a internet."""
    pass


class YTMClient:
    """Cliente de catálogo y biblioteca personal de YouTube Music."""

    def __init__(self, db=None, credentials_path=None):
        self.db = db
        self.credentials_path = credentials_path or CREDENTIALS_FILE
        self._ytm = None
        self._is_auth = False
        self._auth_type = None  # 'cookie' o 'oauth'
        self._init_client()

    def _init_client(self):
        if not YTMUSIC_AVAILABLE:
            return

        creds = load_secure_json(self.credentials_path)
        if creds and isinstance(creds, dict):
            # 1. Probar autenticación por cookies (vía principal)
            if "cookie" in creds or "headers" in creds:
                try:
                    headers = creds.get("headers") or creds
                    self._ytm = YTMusic(auth=headers)
                    self._is_auth = True
                    self._auth_type = "cookie"
                    return
                except Exception:
                    self._is_auth = False

            # 2. Probar autenticación por OAuth (vía opcional)
            elif "oauth" in creds or "token_type" in creds:
                try:
                    oauth_data = creds.get("oauth") or creds
                    self._ytm = YTMusic(auth=oauth_data)
                    self._is_auth = True
                    self._auth_type = "oauth"
                    return
                except Exception:
                    self._is_auth = False

        # 3. Fallback a cliente público sin autenticación
        try:
            self._ytm = YTMusic()
            self._is_auth = False
            self._auth_type = None
        except Exception:
            self._ytm = None

    @property
    def is_authenticated(self):
        return self._is_auth

    @property
    def auth_type(self):
        return self._auth_type

    def reload_auth(self):
        """Recarga credenciales tras un login exitoso."""
        self._init_client()

    def get_home(self, limit=6, use_cache=True):
        """Obtiene la sección principal (Home) con categorías y recomendaciones."""
        cache_key = "ytm_home_feed"
        if use_cache and self.db:
            cached = self.db.ytm_get_cache(cache_key, max_age_seconds=1800)
            if cached:
                return cached

        if not self._ytm:
            if self.db:
                cached = self.db.ytm_get_cache(cache_key, max_age_seconds=0)
                if cached:
                    return cached
            return []

        try:
            raw = self._ytm.get_home(limit=limit)
            sections = []
            for item in raw:
                title = item.get("title", "Recomendados")
                contents = []
                for entry in item.get("contents", []):
                    c = self._normalize_entry(entry)
                    if c:
                        contents.append(c)
                if contents:
                    sections.append({"title": title, "contents": contents})

            if self.db and sections:
                self.db.ytm_set_cache(cache_key, sections)
            return sections
        except Exception as e:
            err_msg = str(e).lower()
            if "429" in err_msg or "rate" in err_msg:
                raise YTMRateLimitError("Límite de peticiones de YouTube Music alcanzado.")
            if "login" in err_msg or "auth" in err_msg or "cookie" in err_msg:
                raise YTMSessionExpiredError("Sesión de YouTube Music caducada. Por favor, re-autentícate.")
            if self.db:
                cached = self.db.ytm_get_cache(cache_key, max_age_seconds=0)
                if cached:
                    return cached
            raise YTMNetworkError(f"Error de conexión con YouTube Music: {e}")

    def get_explore(self, use_cache=True):
        """Obtiene novedades, listas destacadas y géneros / estados de ánimo."""
        cache_key = "ytm_explore_feed"
        if use_cache and self.db:
            cached = self.db.ytm_get_cache(cache_key, max_age_seconds=3600)
            if cached:
                return cached

        if not self._ytm:
            if self.db:
                return self.db.ytm_get_cache(cache_key, max_age_seconds=0) or {}
            return {}

        try:
            raw = self._ytm.get_mood_categories() or {}
            if self.db and raw:
                self.db.ytm_set_cache(cache_key, raw)
            return raw
        except Exception as e:
            if self.db:
                cached = self.db.ytm_get_cache(cache_key, max_age_seconds=0)
                if cached:
                    return cached
            raise YTMNetworkError(f"Error al obtener exploración: {e}")

    def search(self, query, filter_type="songs", limit=25):
        """Busca pistas, álbumes, artistas o playlists en YouTube Music."""
        if not self._ytm:
            return []
        try:
            results = self._ytm.search(query, filter=filter_type, limit=limit)
            normalized = []
            for item in results:
                entry = self._normalize_entry(item)
                if entry:
                    normalized.append(entry)
            return normalized
        except Exception as e:
            err_msg = str(e).lower()
            if "429" in err_msg:
                raise YTMRateLimitError("HTTP 429: Demasiadas solicitudes a YouTube Music.")
            raise YTMNetworkError(f"Fallo en búsqueda: {e}")

    def get_user_playlists(self):
        """Obtiene las listas de reproducción privadas o del usuario autenticado."""
        if not self.is_authenticated or not self._ytm:
            return []
        try:
            return self._ytm.get_library_playlists(limit=50)
        except Exception as e:
            if "auth" in str(e).lower() or "login" in str(e).lower():
                raise YTMSessionExpiredError("Sesión de usuario expirada.")
            raise YTMNetworkError(f"Error al obtener playlists de usuario: {e}")

    def get_liked_songs(self, limit=100):
        """Obtiene la lista de 'Canciones que te gustan' del usuario autenticado."""
        if not self.is_authenticated or not self._ytm:
            return []
        try:
            raw = self._ytm.get_liked_songs(limit=limit)
            tracks = []
            for item in raw.get("tracks", []):
                norm = self._normalize_entry(item)
                if norm:
                    tracks.append(norm)
            return tracks
        except Exception as e:
            if "auth" in str(e).lower():
                raise YTMSessionExpiredError("Sesión expirada.")
            raise YTMNetworkError(f"Error al obtener 'Me gusta': {e}")

    def get_playlist_items(self, playlist_id):
        """Obtiene las canciones de una lista de reproducción."""
        if not self._ytm:
            return []
        try:
            data = self._ytm.get_playlist(playlist_id)
            tracks = []
            for item in data.get("tracks", []):
                norm = self._normalize_entry(item)
                if norm:
                    tracks.append(norm)
            return tracks
        except Exception as e:
            raise YTMNetworkError(f"Error al cargar playlist: {e}")

    def _normalize_entry(self, entry):
        """Convierte entradas heterogéneas de ytmusicapi a un diccionario estándar."""
        if not entry or not isinstance(entry, dict):
            return None
        video_id = entry.get("videoId") or entry.get("id") or ""
        title = entry.get("title") or "Pista sin título"
        artists = entry.get("artists") or []
        if isinstance(artists, list):
            artist_str = ", ".join(a.get("name", "") for a in artists if isinstance(a, dict))
        elif isinstance(artists, str):
            artist_str = artists
        else:
            artist_str = "Artista desconocido"

        album = entry.get("album")
        album_str = album.get("name", "") if isinstance(album, dict) else (album or "")

        # Portada
        thumbs = entry.get("thumbnails") or []
        thumb_url = thumbs[-1].get("url", "") if thumbs and isinstance(thumbs[-1], dict) else ""

        duration = entry.get("duration") or entry.get("duration_seconds") or 0

        return {
            "id": video_id,
            "title": title,
            "artist": artist_str,
            "album": album_str,
            "thumb": thumb_url,
            "duration": duration,
        }
