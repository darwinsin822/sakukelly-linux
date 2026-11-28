"""Material You design tokens and QSS for Sakukelly.

The palette uses semantic Material 3 roles instead of product-specific
colours.  Keeping the roles here prevents the sidebar, player, dialogs and
feature panels from drifting into separate visual languages.
"""

M3 = {
    "surface": "#141218",
    "surface_container": "#211F26",
    "surface_container_high": "#2B2930",
    "surface_variant": "#49454F",
    "outline": "#938F99",
    "outline_variant": "#49454F",
    "on_surface": "#E6E1E9",
    "on_surface_variant": "#CAC4D0",
    "primary": "#D0BCFF",
    "on_primary": "#381E72",
    "primary_container": "#4F378B",
    "on_primary_container": "#EADDFF",
    "secondary": "#CCC2DC",
    "on_secondary": "#332D41",
    "tertiary": "#EFB8C8",
    "error": "#F2B8B5",
}


def material_you_qss():
    c = M3
    return f"""
    QWidget#base {{
        background:{c['surface']};
        color:{c['on_surface']};
        font-family:'Inter','Segoe UI Variable','Segoe UI','Ubuntu','Noto Sans',sans-serif;
        font-size:14px;
    }}
    QWidget {{
        color:{c['on_surface']};
        selection-background-color:{c['primary_container']};
        selection-color:{c['on_primary_container']};
    }}
    QToolTip {{
        background:{c['surface_container_high']};
        color:{c['on_surface']};
        border:1px solid {c['outline']};
        border-radius:8px;
        padding:7px 10px;
    }}
    #topbar {{
        background:{c['surface']};
        border-bottom:1px solid {c['outline_variant']};
    }}
    #topBrand {{
        color:{c['on_surface']};
        font-size:20px;
        font-weight:600;
        letter-spacing:.2px;
    }}
    #sidebar {{
        background:{c['surface_container']};
        border-right:1px solid {c['outline_variant']};
    }}
    #eyebrow {{
        color:{c['on_surface_variant']};
        font-size:11px;
        font-weight:700;
        letter-spacing:1.4px;
        margin:6px 8px;
    }}
    #nav {{
        text-align:left;
        background:transparent;
        border:none;
        border-radius:22px;
        padding:10px 16px;
        color:{c['on_surface_variant']};
        font-weight:500;
    }}
    #nav:hover {{
        background:{c['surface_container_high']};
        color:{c['on_surface']};
    }}
    #nav:checked, #nav:focus {{
        background:{c['primary_container']};
        color:{c['on_primary_container']};
    }}
    #search, QLineEdit {{
        background:{c['surface_container_high']};
        border:1px solid transparent;
        border-radius:24px;
        padding:10px 16px;
        color:{c['on_surface']};
    }}
    #search:focus, QLineEdit:focus {{
        border:2px solid {c['primary']};
        padding:9px 15px;
    }}
    #avatar {{
        background:{c['primary']};
        color:{c['on_primary']};
        border-radius:20px;
        font-weight:700;
    }}
    #heading {{ font-size:28px; font-weight:600; color:{c['on_surface']}; }}
    #sectionTitle {{ font-size:19px; font-weight:600; color:{c['on_surface']}; }}
    #hero, #spotifyPanel QFrame {{
        background:{c['surface_container']};
        border:1px solid {c['outline_variant']};
        border-radius:16px;
    }}
    #heroText {{ color:{c['on_surface']}; font-weight:500; }}
    QPushButton {{
        background:{c['surface_container_high']};
        color:{c['on_surface']};
        border:1px solid transparent;
        border-radius:20px;
        padding:9px 16px;
        font-weight:600;
    }}
    QPushButton:hover {{ background:{c['surface_variant']}; }}
    QPushButton:focus {{ border:2px solid {c['primary']}; }}
    #primary {{
        background:{c['primary']};
        color:{c['on_primary']};
        border:none;
    }}
    #primary:hover {{ background:{c['on_primary_container']}; }}
    #cards, QListWidget#list, #tracks, #miniList {{
        background:transparent;
        border:none;
        outline:none;
    }}
    #cards::item {{
        background:{c['surface_container']};
        border:1px solid {c['outline_variant']};
        border-radius:16px;
        padding:12px;
    }}
    #cards::item:hover, #cards::item:selected {{
        background:{c['primary_container']};
        border-color:{c['primary']};
    }}
    QListWidget#list::item, #tracks::item, #miniList::item {{
        background:transparent;
        border-bottom:1px solid {c['outline_variant']};
        padding:10px 12px;
        border-radius:8px;
    }}
    QListWidget#list::item:hover, #tracks::item:hover, #miniList::item:hover {{
        background:{c['surface_container_high']};
    }}
    QListWidget#list::item:selected, #tracks::item:selected, #miniList::item:selected {{
        background:{c['primary_container']};
        color:{c['on_primary_container']};
    }}
    #player {{
        background:{c['surface_container']};
        border-left:1px solid {c['outline_variant']};
        border-radius:28px 0 0 28px;
    }}
    #playerEyebrow {{
        color:{c['on_surface_variant']};
        font-size:10px;
        font-weight:700;
        letter-spacing:1.8px;
        margin:2px 4px;
    }}
    #cover {{
        background:{c['surface_container_high']};
        border:1px solid {c['outline_variant']};
        border-radius:24px;
    }}
    #now {{ font-size:18px; font-weight:600; color:{c['on_surface']}; }}
    #nowArtist {{ font-size:13px; color:{c['on_surface_variant']}; }}
    #playerTime {{ font-size:11px; color:{c['on_surface_variant']}; font-variant-numeric:tabular-nums; }}
    #player QPushButton#actionBtn, #player QPushButton#playerToggleBtn {{
        min-width:40px; min-height:40px; max-width:40px; max-height:40px;
        padding:0; border-radius:20px; border:1px solid transparent;
        background:transparent;
    }}
    #player QPushButton#actionBtn:hover, #player QPushButton#playerToggleBtn:hover {{
        background:{c['surface_container_high']};
    }}
    #player QPushButton#actionBtn:checked, #player QPushButton#playerToggleBtn:checked {{
        background:{c['primary_container']};
        border:1px solid {c['primary']};
    }}
    #player QPushButton#playerNavBtn {{
        min-width:48px; min-height:48px; max-width:48px; max-height:48px;
        padding:0; border-radius:24px;
        background:{c['surface_container_high']};
        border:1px solid transparent;
    }}
    #player QPushButton#playerNavBtn:hover {{ background:{c['surface_variant']}; }}
    #player QPushButton#play, #play {{
        background:transparent; border:none;
        min-width:72px; min-height:72px; max-width:72px; max-height:72px;
    }}
    #player QSlider::groove:horizontal {{ height:4px; background:{c['outline_variant']}; border-radius:2px; }}
    #player QSlider::sub-page:horizontal {{ background:{c['primary']}; border-radius:2px; }}
    #player QSlider::handle:horizontal {{ background:{c['primary']}; width:14px; height:14px; margin:-5px 0; border-radius:7px; }}
    #player QSlider::handle:horizontal:hover {{ background:{c['on_primary_container']}; width:16px; height:16px; margin:-6px 0; border-radius:8px; }}
    QScrollBar:vertical {{ background:transparent; width:8px; }}
    QScrollBar::handle:vertical {{ background:{c['outline']}; border-radius:4px; min-height:24px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
    QStatusBar {{ background:{c['surface']}; color:{c['on_surface_variant']}; border-top:1px solid {c['outline_variant']}; }}
    """


def material_settings_qss():
    c = M3
    return f"""
    QDialog#settings {{ background:{c['surface']}; color:{c['on_surface']}; font-family:'Inter','Segoe UI','Ubuntu',sans-serif; }}
    QWidget#settingsSidebar {{ background:{c['surface_container']}; }}
    QLabel#settingsBrand {{ color:{c['on_surface']}; font-size:16px; font-weight:600; padding:2px 22px 16px; }}
    QListWidget#settingsNav {{ background:transparent; border:none; outline:0; padding:0 10px; }}
    QListWidget#settingsNav::item {{ color:{c['on_surface_variant']}; padding:11px 12px; border-radius:20px; }}
    QListWidget#settingsNav::item:hover {{ background:{c['surface_container_high']}; color:{c['on_surface']}; }}
    QListWidget#settingsNav::item:selected {{ background:{c['primary_container']}; color:{c['on_primary_container']}; }}
    QScrollArea#settingsScroll, QWidget#settingsPage {{ background:transparent; border:none; }}
    QLabel#pageTitle {{ color:{c['on_surface']}; font-size:24px; font-weight:600; }}
    QLabel#pageSubtitle, QLabel#hint {{ color:{c['on_surface_variant']}; }}
    QLabel#sectionLabel {{ color:{c['on_surface']}; font-size:13px; font-weight:700; letter-spacing:.4px; }}
    QWidget#card {{ background:{c['surface_container']}; border-radius:16px; }}
    QDialog#settings QPushButton {{ background:{c['surface_container_high']}; color:{c['on_surface']}; border:none; border-radius:20px; padding:9px 18px; font-weight:600; }}
    QDialog#settings QPushButton:hover {{ background:{c['surface_variant']}; }}
    QDialog#settings QPushButton#primary {{ background:{c['primary']}; color:{c['on_primary']}; }}
    QDialog#settings QLineEdit {{ background:{c['surface_container_high']}; border:1px solid transparent; border-radius:8px; padding:9px 10px; color:{c['on_surface']}; }}
    QDialog#settings QLineEdit:focus {{ border:2px solid {c['primary']}; }}
    QDialog#settings QSlider::groove:horizontal {{ height:4px; background:{c['outline_variant']}; }}
    QDialog#settings QSlider::sub-page:horizontal {{ background:{c['primary']}; }}
    QDialog#settings QSlider::handle:horizontal {{ background:{c['primary']}; width:14px; height:14px; margin:-5px 0; border-radius:7px; }}
    QFrame#hr {{ background:{c['outline_variant']}; max-height:1px; min-height:1px; border:none; }}
    """
