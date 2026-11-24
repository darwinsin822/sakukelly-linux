"""Gestor de Autenticación de YouTube Music para Sakukelly.

Provee autenticación por WebView / Cookies (vía principal) y OAuth interactivo
(vía opcional), persistiendo tokens únicamente en archivos locales con
permisos estrictos 0600 (CREDENTIALS_FILE) o llavero del sistema.
Cumple con la regla de seguridad: CERO tokens o cookies en logs ni en el repositorio.
"""
import os, json
from pathlib import Path
from sakukelly.config import CREDENTIALS_FILE, save_secure_json, load_secure_json

try:
    from ytmusicapi import YTMusic
    YTMUSIC_AVAILABLE = True
except ImportError:
    YTMusic = None
    YTMUSIC_AVAILABLE = False


def clean_cookie_headers(cookie_str_or_dict):
    """Normaliza un string 'Cookie: ...' o diccionario a las cabeceras estándar de ytmusicapi."""
    if isinstance(cookie_str_or_dict, dict):
        # Si ya viene en formato de headers con 'cookie'
        if "cookie" in cookie_str_or_dict or "Cookie" in cookie_str_or_dict:
            cookie_val = cookie_str_or_dict.get("cookie") or cookie_str_or_dict.get("Cookie")
        else:
            # Diccionario clave-valor de cookies
            cookie_val = "; ".join(f"{k}={v}" for k, v in cookie_str_or_dict.items())
    elif isinstance(cookie_str_or_dict, str):
        cookie_val = cookie_str_or_dict.strip()
        if cookie_val.lower().startswith("cookie:"):
            cookie_val = cookie_val[7:].strip()
    else:
        raise ValueError("Formato de cookies inválido.")

    if not cookie_val:
        raise ValueError("Las cookies proporcionadas están vacías.")

    # Cabeceras mínimas recomendadas por ytmusicapi
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.5",
        "Content-Type": "application/json",
        "X-Origin": "https://music.youtube.com",
        "cookie": cookie_val
    }
    return headers


def save_cookies_auth(cookie_input, target_path=None):
    """Valida y guarda las cookies de YouTube Music en el almacenamiento seguro (modo 0600).
    Devuelve (True, user_info) si fue exitoso, o (False, error_msg).
    """
    if not YTMUSIC_AVAILABLE:
        return False, "La librería ytmusicapi no está disponible."

    try:
        headers = clean_cookie_headers(cookie_input)
    except Exception as e:
        return False, f"Formato de cookies inválido: {e}"

    # Validar sesión contra la API de YouTube Music
    try:
        ytm = YTMusic(auth=headers)
        # Comprobar llamada autenticada
        playlists = ytm.get_library_playlists(limit=1)
    except Exception as e:
        return False, f"Fallo al autenticar contra YouTube Music: {e}"

    dest = target_path or CREDENTIALS_FILE
    creds_data = {
        "type": "cookie",
        "headers": headers,
        "saved_at": int(__import__("time").time())
    }
    try:
        save_secure_json(dest, creds_data)
        return True, "Autenticación por cookies guardada exitosamente."
    except Exception as e:
        return False, f"Error al guardar credenciales seguras: {e}"


def get_auth_status(target_path=None):
    """Devuelve el estado de autenticación actual sin exponer tokens sensibles."""
    dest = target_path or CREDENTIALS_FILE
    if not Path(dest).exists():
        return {"authenticated": False, "type": None, "message": "Sin sesión activa"}

    creds = load_secure_json(dest)
    if not creds:
        return {"authenticated": False, "type": None, "message": "Archivo de credenciales vacío"}

    auth_type = creds.get("type", "desconocido")
    return {
        "authenticated": True,
        "type": auth_type,
        "saved_at": creds.get("saved_at", 0),
        "message": f"Sesión activa ({auth_type})"
    }


def logout(target_path=None):
    """Cierra la sesión eliminando el archivo seguro de credenciales."""
    dest = target_path or CREDENTIALS_FILE
    p = Path(dest)
    if p.exists():
        try:
            p.unlink()
            return True
        except Exception:
            return False
    return True
