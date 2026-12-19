"""Sakukelly Music — Sistema de diseño ReChord parametrizable.

Soporta:
- Temas elegantes y dopamínicos (Obsidiana, Negro & Dorado, AMOLED, Vinyl Esmeralda,
  Cyberpunk Neón, Aurora Dopamina, Solar Pop, Vaporwave, Rubí Terciopelo, etc.)
- Control real de **Transparencia** (opacidad de paneles), **Contraste** (scrim
  oscuro de legibilidad para listas y letras) y **Blur** (radio de desenfoque).
"""
from sakukelly.config import THEMES

RECHORD = {
    "background": "#000000",
    "surface": "#000000",
    "surface_low": "#0D0D0F",
    "surface_container": "#141416",
    "surface_container_high": "#1C1C1E",
    "surface_container_highest": "#242426",
    "surface_variant": "#2C2C2E",
    "outline": "#3A3A3C",
    "outline_variant": "#2C2C2E",
    "on_surface": "#FFFFFF",
    "on_surface_variant": "#9A9AA2",
    "secondary": "#D1D1D6",
    "primary": "#FFFFFF",
    "on_primary": "#000000",
    "primary_container": "#2C2C2E",
    "on_primary_container": "#FFFFFF",
    "tertiary": "#AEAEB2",
    "accent_red": "#FA2D48",
    "error": "#FF453A",
}

M3 = RECHORD


def _rgb(hex_color: str, fallback=(20, 20, 22)):
    h = str(hex_color or "").lstrip("#")
    if len(h) != 6:
        return fallback
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return fallback


def _rgba(hex_color: str, alpha: float) -> str:
    r, g, b = _rgb(hex_color)
    a = max(0.0, min(1.0, float(alpha)))
    return f"rgba({r},{g},{b},{a:.2f})"


def _is_light(hex_color: str) -> bool:
    r, g, b = _rgb(hex_color, (255, 255, 255))
    return (0.299 * r + 0.587 * g + 0.114 * b) > 155


def rechord_qss(theme_name: str = "rechord", opacity: float = 0.88, contrast: float = 0.80):
    t = THEMES.get(theme_name, THEMES["rechord"])
    op = max(0.40, min(1.0, float(opacity)))
    ct = max(0.35, min(0.98, float(contrast)))

    deep = t["deep"]
    mid = t["mid"]
    surface = t["surface"]
    border = t["border"]
    accent = t["accent"]
    accent2 = t["accent2"]
    text = t["text"]
    dim = t["dim"]
    on_accent = "#050505" if _is_light(accent) else "#FFFFFF"

    panel_bg = _rgba(mid, op)
    card_bg = _rgba(surface, min(1.0, op + 0.04))
    bar_bg = _rgba(deep, min(1.0, max(op, ct)))
    # Scrim dedicado para que letras y listas sean SIEMPRE legibles incluso con transparencia
    scrim_alpha = max(0.55, min(0.96, ct * 0.92 + 0.10))
    lyrics_scrim = _rgba(deep, scrim_alpha)
    list_scrim = _rgba(mid, max(0.45, min(0.94, op * 0.85 + ct * 0.15)))
    accent_soft = _rgba(accent, 0.18)
    accent_border = _rgba(accent, 0.52)

    return f"""
    QWidget#base {{
        background:{deep};
        color:{text};
        font-family:'SF Pro Display','Inter','Segoe UI Variable','Ubuntu','Noto Sans',sans-serif;
        font-size:14px;
    }}
    QWidget {{
        color:{text};
        selection-background-color:{accent_soft};
        selection-color:{text};
    }}
    QToolTip {{
        background:{_rgba(surface, 0.97)};
        color:{text};
        border:1px solid {accent_border};
        border-radius:10px;
        padding:6px 10px;
        font-size:12px;
    }}
    #topbar {{
        background:{bar_bg};
        border-bottom:1px solid {border};
    }}
    #topBrand {{
        color:{text};
        font-size:20px;
        font-weight:700;
        letter-spacing:-0.3px;
    }}
    #brandSub {{
        color:{accent2};
        font-size:10px;
        font-weight:700;
        letter-spacing:1.3px;
        padding:2px 8px;
        border:1px solid {accent_border};
        border-radius:8px;
        background:{_rgba(accent, 0.10)};
    }}
    #sidebar {{
        background:{panel_bg};
        border-right:1px solid {border};
    }}
    #eyebrow {{
        color:{dim};
        font-size:10px;
        font-weight:700;
        letter-spacing:1.6px;
        margin:6px 10px;
    }}
    #nav {{
        text-align:left;
        background:transparent;
        border:1px solid transparent;
        border-radius:12px;
        padding:10px 14px;
        color:{dim};
        font-size:13.5px;
        font-weight:500;
    }}
    #nav:hover {{
        background:{_rgba(accent, 0.12)};
        color:{text};
        border-color:{_rgba(accent, 0.25)};
    }}
    #nav:checked, #nav:focus {{
        background:{accent_soft};
        color:{text};
        border-color:{accent_border};
        font-weight:600;
    }}
    #search, QLineEdit {{
        background:{_rgba(surface, min(1.0, op + 0.06))};
        border:1px solid {border};
        border-radius:19px;
        padding:6px 16px;
        color:{text};
        font-size:13.5px;
    }}
    #search:focus, QLineEdit:focus {{
        border:1.5px solid {accent};
        background:{_rgba(surface, 0.96)};
    }}
    #circle {{
        min-width:38px; min-height:38px; max-width:38px; max-height:38px;
        border-radius:19px;
        padding:0;
        background:{card_bg};
        border:1px solid {border};
        color:{text};
        font-size:15px;
    }}
    #circle:hover {{
        background:{accent_soft};
        border-color:{accent};
    }}
    #avatar {{
        background:{accent};
        color:{on_accent};
        border:1px solid {accent2};
        border-radius:19px;
        font-weight:800;
        font-size:13px;
    }}
    #heading {{
        font-size:30px;
        font-weight:700;
        letter-spacing:-0.5px;
        color:{text};
    }}
    #sectionTitle {{
        font-size:18px;
        font-weight:600;
        color:{text};
    }}
    #hero {{
        background:{card_bg};
        border:1px solid {border};
        border-radius:16px;
    }}
    #heroText {{
        color:{text};
        font-size:13.5px;
        font-weight:500;
    }}
    QPushButton {{
        background:{card_bg};
        color:{text};
        border:1px solid {border};
        border-radius:18px;
        padding:8px 16px;
        font-weight:600;
        font-size:13px;
    }}
    QPushButton:hover {{
        background:{accent_soft};
        border-color:{accent_border};
    }}
    QPushButton:focus {{
        border:1.5px solid {accent};
    }}
    #primary {{
        background:{accent};
        color:{on_accent};
        border:none;
        font-weight:700;
    }}
    #primary:hover {{
        background:{accent2};
    }}
    #cards {{
        background:transparent;
        border:none;
        outline:none;
    }}
    #cards::item {{
        background:{card_bg};
        border:1px solid {border};
        border-radius:16px;
        padding:10px;
        color:{text};
    }}
    #cards::item:hover {{
        background:{accent_soft};
        border-color:{accent_border};
    }}
    #cards::item:selected {{
        background:{accent_soft};
        border:1.5px solid {accent};
    }}
    QListWidget#list, #tracks, #miniList {{
        background:{list_scrim};
        border:1px solid {border};
        border-radius:16px;
        outline:none;
        padding:4px;
    }}
    QListWidget#list::item, #tracks::item, #miniList::item {{
        background:transparent;
        border-bottom:1px solid {_rgba('#FFFFFF', 0.06)};
        padding:10px 12px;
        border-radius:10px;
        color:{text};
    }}
    QListWidget#list::item:hover, #tracks::item:hover, #miniList::item:hover {{
        background:{accent_soft};
    }}
    QListWidget#list::item:selected, #tracks::item:selected, #miniList::item:selected {{
        background:{accent_soft};
        color:{text};
        border:1px solid {accent_border};
    }}
    /* === Panel Reproductor (Vinilo / Poster / Tape) === */
    #player {{
        background:qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {_rgba(mid, min(1.0, op + 0.06))}, stop:0.6 {_rgba(deep, min(1.0, op + 0.08))}, stop:1 {_rgba(deep, 0.96)});
        border-left:1px solid {border};
    }}
    #playerEyebrow {{
        color:{dim};
        font-size:10px;
        font-weight:700;
        letter-spacing:1.8px;
    }}
    #skinBadge {{
        color:{accent2};
        font-size:10px;
        font-weight:700;
        letter-spacing:1.1px;
        padding:3px 10px;
        border-radius:10px;
        background:{_rgba(accent, 0.14)};
        border:1px solid {accent_border};
    }}
    #skinBadge:hover {{
        background:{_rgba(accent, 0.28)};
    }}
    #now {{
        font-size:19px;
        font-weight:700;
        letter-spacing:-0.3px;
        color:{text};
    }}
    #nowArtist {{
        font-size:13px;
        font-weight:500;
        color:{dim};
    }}
    #formatReadout {{
        font-size:11px;
        font-weight:600;
        letter-spacing:0.4px;
        color:{dim};
    }}
    #qualityBadge {{
        font-size:10.5px;
        font-weight:700;
        color:{accent2};
        background:{_rgba(accent, 0.12)};
        border:1px solid {accent_border};
        border-radius:10px;
        padding:2px 10px;
    }}
    #playerTime {{
        font-size:11px;
        font-weight:600;
        color:{dim};
    }}
    #player QPushButton#actionBtn, #player QPushButton#playerToggleBtn {{
        min-width:38px; min-height:38px; max-width:38px; max-height:38px;
        padding:0; border-radius:19px;
        background:{_rgba('#FFFFFF', 0.08)};
        border:1px solid {_rgba('#FFFFFF', 0.08)};
    }}
    #player QPushButton#actionBtn:hover, #player QPushButton#playerToggleBtn:hover {{
        background:{accent_soft};
        border-color:{accent_border};
    }}
    #player QPushButton#actionBtn:checked, #player QPushButton#playerToggleBtn:checked {{
        background:{accent_soft};
        border:1px solid {accent};
    }}
    #player QPushButton#playerNavBtn {{
        min-width:46px; min-height:46px; max-width:46px; max-height:46px;
        padding:0; border-radius:23px;
        background:{_rgba('#FFFFFF', 0.10)};
        border:1px solid {_rgba('#FFFFFF', 0.10)};
    }}
    #player QPushButton#playerNavBtn:hover {{
        background:{accent_soft};
        border-color:{accent_border};
    }}
    #player QPushButton#play, #play {{
        background:transparent; border:none;
        min-width:68px; min-height:68px; max-width:68px; max-height:68px;
    }}
    #player QSlider::groove:horizontal {{
        height:4px;
        background:{_rgba('#FFFFFF', 0.18)};
        border-radius:2px;
    }}
    #player QSlider::sub-page:horizontal {{
        background:{accent};
        border-radius:2px;
    }}
    #player QSlider::handle:horizontal {{
        background:{accent2};
        width:12px; height:12px; margin:-4px 0;
        border-radius:6px;
        border:1px solid {deep};
    }}
    /* === Panel de Letras con SCRIM de alto contraste para legibilidad === */
    #lyricsPanel {{
        background:{lyrics_scrim};
        border:1px solid {border};
        border-radius:18px;
        padding:10px;
    }}
    #lyricsScroll, #lyricsScroll QWidget#lyricsInner {{
        background:transparent;
        border:0;
    }}
    /* El tamaño, peso y color de cada verso se pintan dinámicamente en
       KaraokeLabel.paintEvent (Apple Music); evitamos que el QSS pise la
       QFont de la etiqueta activa. */
    QLabel#lyricLine, QLabel#lyricLine[current="true"] {{
        background:transparent;
        border:0;
        padding:0;
    }}
    #lyricsEmpty {{
        color:{dim};
        font-size:15px;
        font-weight:600;
        padding:40px;
    }}
    #lyricsBadge {{
        color:{accent2};
        font-size:10.5px;
        font-weight:700;
        letter-spacing:1.4px;
        padding:3px 10px;
        border-radius:10px;
        background:{_rgba(accent, 0.12)};
        border:1px solid {accent_border};
    }}
    QMenu {{
        background:{_rgba(mid, 0.97)};
        color:{text};
        border:1px solid {border};
        border-radius:12px;
        padding:6px;
    }}
    QMenu::item {{
        padding:8px 14px;
        border-radius:8px;
    }}
    QMenu::item:selected {{
        background:{accent_soft};
        color:{text};
    }}
    QScrollBar:vertical {{ background:transparent; width:7px; }}
    QScrollBar::handle:vertical {{ background:{border}; border-radius:3px; min-height:28px; }}
    QScrollBar::handle:vertical:hover {{ background:{accent}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
    QStatusBar {{
        background:{bar_bg};
        color:{dim};
        border-top:1px solid {border};
        font-size:12px;
    }}
    """


def material_you_qss():
    return rechord_qss()


def material_settings_qss(theme_name: str = "rechord"):
    t = THEMES.get(theme_name, THEMES["rechord"])
    deep, mid, surface, border = t["deep"], t["mid"], t["surface"], t["border"]
    accent, accent2, text, dim = t["accent"], t["accent2"], t["text"], t["dim"]
    on_accent = "#050505" if _is_light(accent) else "#FFFFFF"
    return f"""
    QDialog#settings {{
        background:{deep};
        color:{text};
        font-family:'SF Pro Display','Inter','Segoe UI','Ubuntu',sans-serif;
    }}
    QWidget#settingsSidebar {{
        background:{mid};
        border-right:1px solid {border};
    }}
    QLabel#settingsBrand {{
        color:{text};
        font-size:17px;
        font-weight:700;
        padding:2px 22px 16px;
    }}
    QListWidget#settingsNav {{
        background:transparent; border:none; outline:0; padding:0 10px;
    }}
    QListWidget#settingsNav::item {{
        color:{dim}; padding:10px 14px; border-radius:12px; font-weight:500;
    }}
    QListWidget#settingsNav::item:hover {{
        background:{surface}; color:{text};
    }}
    QListWidget#settingsNav::item:selected {{
        background:{_rgba(accent, 0.18)}; color:{text}; border:1px solid {_rgba(accent, 0.5)}; font-weight:600;
    }}
    QScrollArea#settingsScroll, QWidget#settingsPage {{ background:transparent; border:none; }}
    QLabel#pageTitle {{ color:{text}; font-size:24px; font-weight:700; }}
    QLabel#pageSubtitle, QLabel#hint {{ color:{dim}; }}
    QLabel#value {{ color:{accent2}; font-size:12px; font-weight:700; min-width:44px; }}
    QLabel#sectionLabel {{ color:{accent2}; font-size:11px; font-weight:700; letter-spacing:1.2px; padding-top:8px; }}
    QWidget#card {{
        background:{surface};
        border:1px solid {border};
        border-radius:14px;
    }}
    QDialog#settings QPushButton {{
        background:{surface};
        color:{text};
        border:1px solid {border};
        border-radius:18px;
        padding:8px 16px;
        font-weight:600;
    }}
    QDialog#settings QPushButton:hover {{ border-color:{accent}; background:{_rgba(accent, 0.14)}; }}
    QDialog#settings QPushButton#primary {{
        background:{accent}; color:{on_accent}; border:none; font-weight:700;
    }}
    QDialog#settings QPushButton#primary:hover {{ background:{accent2}; }}
    QDialog#settings QLineEdit {{
        background:{surface};
        border:1px solid {border};
        border-radius:10px;
        padding:9px 12px;
        color:{text};
    }}
    QDialog#settings QLineEdit:focus {{ border:1.5px solid {accent}; }}
    QDialog#settings QSlider::groove:horizontal {{ height:4px; background:{border}; border-radius:2px; }}
    QDialog#settings QSlider::sub-page:horizontal {{ background:{accent}; border-radius:2px; }}
    QDialog#settings QSlider::handle:horizontal {{ background:{accent2}; width:12px; height:12px; margin:-4px 0; border-radius:6px; }}
    QDialog#settings QCheckBox {{ color:{text}; spacing:10px; }}
    QFrame#hr {{ background:{border}; max-height:1px; min-height:1px; border:none; }}
    """
