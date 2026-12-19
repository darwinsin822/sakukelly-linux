"""Diálogo de configuración de Sakukelly Music (temas, blur, transparencia,
contraste, Vinyl Studio, skins, ecualizador, DSP, MPRIS, carátulas y cuentas).
"""
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QSlider, QCheckBox, QFileDialog, QLineEdit, QListWidget, QListWidgetItem,
    QStackedWidget, QWidget, QFrame, QScrollArea, QSizePolicy)
from sakukelly.config import THEMES, VINYL_FINISHES
from sakukelly.ui.design_system import material_settings_qss

try:
    import dbus
    DBUS_AVAILABLE = True
except Exception:
    DBUS_AVAILABLE = False

SPOTIFY_GREEN = "#1db954"
SPOTIFY_GREEN_HOVER = "#1ed760"

SETTINGS_QSS = f"""
QDialog#settings{{background:#121212;color:#ffffff;font-family:'Inter','SF Pro Display','Segoe UI','Ubuntu','Noto Sans',sans-serif;font-size:13px}}
QWidget#settingsSidebar{{background:#000000}}
QLabel#settingsBrand{{color:#ffffff;font-size:15px;font-weight:800;padding:2px 22px 16px 22px}}
QListWidget#settingsNav{{background:transparent;border:none;outline:0;padding:0 10px}}
QListWidget#settingsNav::item{{color:#b3b3b3;font-size:13px;font-weight:700;padding:11px 12px;border-radius:6px;margin:1px 0}}
QListWidget#settingsNav::item:hover{{color:#ffffff;background:rgba(255,255,255,.06)}}
QListWidget#settingsNav::item:selected{{color:#ffffff;background:rgba(255,255,255,.10)}}
QScrollArea#settingsScroll{{background:transparent;border:none}}
QWidget#settingsPage{{background:transparent}}
QLabel#pageTitle{{color:#ffffff;font-size:22px;font-weight:800;letter-spacing:-.2px;padding-bottom:2px}}
QLabel#pageSubtitle{{color:#b3b3b3;font-size:12.5px;padding-bottom:6px}}
QLabel#sectionLabel{{color:#ffffff;font-size:13px;font-weight:800;letter-spacing:.4px;padding-top:14px}}
QLabel#hint{{color:#b3b3b3;font-size:12px}}
QLabel#value{{color:#b3b3b3;font-size:12px;font-weight:700}}
QWidget#card{{background:#181818;border-radius:10px}}
QDialog#settings QPushButton{{background:rgba(255,255,255,.08);color:#ffffff;border:none;border-radius:18px;padding:9px 18px;font-weight:700;font-size:12.5px}}
QDialog#settings QPushButton:hover{{background:rgba(255,255,255,.16)}}
QDialog#settings QPushButton#navBtn{{background:transparent;border:1px solid #7a7a7a;border-radius:18px;padding:8px 22px}}
QDialog#settings QPushButton#navBtn:hover{{border-color:#ffffff}}
QDialog#settings QPushButton#primary{{background:{SPOTIFY_GREEN};color:#000000;border-radius:22px;padding:11px 30px;font-weight:800}}
QDialog#settings QPushButton#primary:hover{{background:{SPOTIFY_GREEN_HOVER}}}
QDialog#settings QPushButton#themeSwatch{{border-radius:10px;padding:14px 10px;font-weight:800;color:#ffffff}}
QDialog#settings QLineEdit{{background:#2a2a2a;border:1px solid #3a3a3a;border-radius:6px;padding:9px 10px;color:#ffffff}}
QDialog#settings QLineEdit:focus{{border:1px solid {SPOTIFY_GREEN}}}
QDialog#settings QSlider::groove:horizontal{{height:4px;background:#4d4d4d;border-radius:2px}}
QDialog#settings QSlider::sub-page:horizontal{{background:{SPOTIFY_GREEN};border-radius:2px}}
QDialog#settings QSlider::handle:horizontal{{background:#ffffff;width:14px;height:14px;margin:-5px 0;border-radius:7px}}
QDialog#settings QSlider::groove:vertical{{width:4px;background:#4d4d4d;border-radius:2px}}
QDialog#settings QSlider::add-page:vertical{{background:{SPOTIFY_GREEN};border-radius:2px}}
QDialog#settings QSlider::handle:vertical{{background:#ffffff;height:14px;width:14px;margin:0 -5px;border-radius:7px}}
QDialog#settings QCheckBox{{color:#ffffff;font-size:13px;spacing:12px;padding:2px 0}}
QDialog#settings QCheckBox::indicator{{width:36px;height:20px;border-radius:10px;background:#4d4d4d}}
QDialog#settings QCheckBox::indicator:checked{{background:{SPOTIFY_GREEN}}}
QFrame#hr{{background:#2a2a2a;max-height:1px;min-height:1px;border:none}}
"""
SETTINGS_QSS = material_settings_qss()


class SettingsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent); self.parent=parent
        self.setWindowTitle("Configuración"); self.resize(940,660); self.setObjectName("settings")
        self.setStyleSheet(material_settings_qss(getattr(parent, "theme", "rechord")))

        root=QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        body=QHBoxLayout(); body.setContentsMargins(0,0,0,0); body.setSpacing(0)

        sidebar=QWidget(); sidebar.setObjectName("settingsSidebar"); sidebar.setFixedWidth(230)
        sv=QVBoxLayout(sidebar); sv.setContentsMargins(0,22,0,22); sv.setSpacing(0)
        brand=QLabel("Configuración"); brand.setObjectName("settingsBrand"); sv.addWidget(brand)
        self.navList=QListWidget(); self.navList.setObjectName("settingsNav")
        self.navList.setFrameShape(QFrame.Shape.NoFrame)
        self.navList.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.navList.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.navList.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        sv.addWidget(self.navList,1)
        body.addWidget(sidebar)

        self.stack=QStackedWidget(); self.stack.setObjectName("settingsStack")
        body.addWidget(self.stack,1)
        root.addLayout(body,1)

        footer=QHBoxLayout(); footer.setContentsMargins(28,14,28,18)
        footer.addStretch()
        close=QPushButton("Cerrar"); close.setObjectName("primary"); close.clicked.connect(self.accept)
        footer.addWidget(close)
        root.addLayout(footer)

        pages=[
            ("Reproducción", self._page_playback),
            ("Apariencia", self._page_appearance),
            ("Carátulas y metadatos", self._page_covers),
            ("Sistema", self._page_system),
            ("Cuentas conectadas", self._page_accounts),
        ]
        for name,_ in pages:
            self.navList.addItem(QListWidgetItem(name))
        for _,builder in pages:
            self.stack.addWidget(self._wrap_scroll(builder()))
        self.navList.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.navList.setCurrentRow(0)

        self.coverTimer=QTimer(self); self.coverTimer.setInterval(900)
        self.coverTimer.timeout.connect(self._refresh_covers_label); self.coverTimer.start()

    # ---- helpers de layout -------------------------------------------------
    def _wrap_scroll(self,inner):
        scroll=QScrollArea(); scroll.setObjectName("settingsScroll"); scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        return scroll

    def _page(self,title,subtitle=None):
        page=QWidget(); page.setObjectName("settingsPage")
        v=QVBoxLayout(page); v.setContentsMargins(36,30,36,30); v.setSpacing(10)
        t=QLabel(title); t.setObjectName("pageTitle"); v.addWidget(t)
        if subtitle:
            s=QLabel(subtitle); s.setObjectName("pageSubtitle"); s.setWordWrap(True); v.addWidget(s)
        return page,v

    def label(self,t):
        x=QLabel(t); x.setObjectName("sectionLabel"); return x

    def _hr(self,v):
        line=QFrame(); line.setObjectName("hr"); line.setFrameShape(QFrame.Shape.HLine); v.addWidget(line)

    def _card(self):
        card=QWidget(); card.setObjectName("card")
        cv=QVBoxLayout(card); cv.setContentsMargins(18,16,18,16); cv.setSpacing(10)
        return card,cv

    # ---- página: Reproducción ----------------------------------------------
    def _page_playback(self):
        page,v=self._page("Reproducción","Ecualizador, transiciones entre canciones y normalización de volumen.")

        v.addWidget(self.label("ECUALIZADOR"))
        presets=QHBoxLayout()
        for n in ["Plano","Graves","Voces","Agudos","Rock"]:
            b=QPushButton(n); b.clicked.connect(lambda _,x=n:self.preset(x)); presets.addWidget(b)
        v.addLayout(presets)
        bands=QHBoxLayout(); self.eq=[]
        for hz in ["60","150","400","1K","2.4K","6K","12K","16K"]:
            col=QVBoxLayout(); sl=QSlider(Qt.Orientation.Vertical); sl.setRange(-12,12); sl.setValue(0); sl.setMinimumHeight(150)
            self.eq.append(sl); sl.valueChanged.connect(self.eq_changed); col.addWidget(sl,0,Qt.AlignmentFlag.AlignHCenter)
            lab=QLabel(hz); lab.setObjectName("value"); lab.setAlignment(Qt.AlignmentFlag.AlignCenter); col.addWidget(lab)
            bands.addLayout(col)
        v.addLayout(bands)
        saved=self.parent.eq_values
        for sl,val in zip(self.eq,saved): sl.blockSignals(True); sl.setValue(int(val)); sl.blockSignals(False)
        self.dspStatus=QLabel("DSP: comprobando…"); self.dspStatus.setObjectName("hint"); v.addWidget(self.dspStatus)
        self.eqTimer=QTimer(self); self.eqTimer.setSingleShot(True); self.eqTimer.setInterval(180); self.eqTimer.timeout.connect(self.commit_eq)

        self._hr(v)
        v.addWidget(self.label("TRANSICIONES"))
        self.crossfade=QCheckBox("Crossfade entre canciones"); self.crossfade.setChecked(self.parent.crossfade); self.crossfade.toggled.connect(self.crossfade_changed); v.addWidget(self.crossfade)
        cfrow=QHBoxLayout(); cfrow.addWidget(QLabel("Duración del crossfade"))
        self.crossfadeSlider=QSlider(Qt.Orientation.Horizontal); self.crossfadeSlider.setRange(1,10); self.crossfadeSlider.setValue(max(1,min(10,self.parent.crossfade_ms//1000))); self.crossfadeSlider.valueChanged.connect(self.crossfade_duration_changed)
        cfrow.addWidget(self.crossfadeSlider,1)
        self.crossfadeValue=QLabel(f"{self.crossfadeSlider.value()} s"); self.crossfadeValue.setObjectName("value"); cfrow.addWidget(self.crossfadeValue)
        v.addLayout(cfrow)
        self.gapless=QCheckBox("Reproducción gapless (pistas sin corte, ideal para álbumes en vivo o conceptuales)"); self.gapless.setChecked(self.parent.gapless); self.gapless.toggled.connect(self.gapless_changed); v.addWidget(self.gapless)

        self._hr(v)
        v.addWidget(self.label("VOLUMEN"))
        self.normalize=QCheckBox("Normalizar volumen al nivel Spotify (~−14 LUFS)"); self.normalize.setToolTip("Analiza tu biblioteca en segundo plano y ajusta cada pista evitando exceder el límite digital."); self.normalize.setChecked(self.parent.replaygain); self.normalize.toggled.connect(self.replaygain_changed); v.addWidget(self.normalize)
        rgrow=QHBoxLayout()
        done,total=self.parent.d.loudness_progress()
        self.rgLabel=QLabel(f"{done}/{total} canciones analizadas" if total else "Sin canciones en la biblioteca")
        self.rgLabel.setObjectName("hint"); rgrow.addWidget(self.rgLabel,1)
        rgscan=QPushButton("Analizar biblioteca"); rgscan.clicked.connect(self.start_rg_scan); rgrow.addWidget(rgscan)
        rgstop=QPushButton("Detener"); rgstop.setToolTip("Detiene el análisis de sonoridad en segundo plano")
        rgstop.clicked.connect(self.parent.stop_loudness_scan); rgrow.addWidget(rgstop)
        v.addLayout(rgrow)

        self._hr(v)
        v.addWidget(self.label("DSP · TEMPO Y SALTO DE SILENCIOS"))
        self.skipSilenceBox = QCheckBox("Omitir silencios iniciales de las canciones (Skip Silence)")
        self.skipSilenceBox.setChecked(getattr(self.parent, "skip_silence", False))
        self.skipSilenceBox.toggled.connect(self.skip_silence_toggled)
        v.addWidget(self.skipSilenceBox)

        tempoRow = QHBoxLayout(); tempoRow.addWidget(QLabel("Velocidad de reproducción (Tempo)"))
        cur_tempo = int(round(getattr(getattr(self.parent, "tempo_pitch_processor", None), "tempo", 1.0) * 100))
        self.tempoSlider = QSlider(Qt.Orientation.Horizontal)
        self.tempoSlider.setRange(50, 200)  # 0.50x a 2.00x
        self.tempoSlider.setValue(cur_tempo)
        self.tempoSlider.valueChanged.connect(self.tempo_changed)
        tempoRow.addWidget(self.tempoSlider, 1)
        self.tempoValue = QLabel(f"{cur_tempo / 100:.2f}x"); self.tempoValue.setObjectName("value")
        tempoRow.addWidget(self.tempoValue)
        v.addLayout(tempoRow)

        pitchHelp = QLabel("Tono (Pitch Shift): Hueco arquitectónico preparado en pipeline — disponible oficialmente en v1.1.")
        pitchHelp.setObjectName("hint"); v.addWidget(pitchHelp)

        v.addStretch()
        self.commit_eq()
        return page

    # ---- página: Apariencia (estilo Spotify minimalista) --------------------
    def _page_appearance(self):
        page, v = self._page("Apariencia", "Personaliza el estilo visual de Sakukelly Music.")
        v.setSpacing(14)

        # Card 1: Temas de color (grid 3 columnas sin recortes)
        v.addWidget(self.label("TEMAS DE COLOR"))
        theme_card, tcv = self._card()
        grid = QGridLayout(); grid.setSpacing(10)
        for idx, (key, info) in enumerate(THEMES.items()):
            lbl = info.get("label", key.title()).replace("&", "&&")
            bg = info["surface"]; ac = info["accent"]; tx = info["text"]
            b = QPushButton(lbl); b.setObjectName("themeSwatch"); b.setMinimumHeight(44)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            b.setStyleSheet(
                f"QPushButton#themeSwatch{{background:{bg};color:{tx};border:1.5px solid {ac};"
                f"border-radius:10px;font-weight:600;font-size:12.5px;padding:6px 12px}}"
                f"QPushButton#themeSwatch:hover{{background:{ac};color:#050505}}"
            )
            b.clicked.connect(lambda _, k=key: self._apply_theme_live(k))
            grid.addWidget(b, idx // 3, idx % 3)
        tcv.addLayout(grid)
        v.addWidget(theme_card)

        # Card 2: Blur, Transparencia y Contraste (filas estilo Spotify)
        v.addWidget(self.label("PANTALLA Y LEGIBILIDAD"))
        vis_card, vcv = self._card()
        vcv.setSpacing(12)

        def _slider_row(title, desc, mn, mx, val, suffix, slot):
            wrap = QHBoxLayout(); wrap.setSpacing(16)
            left = QVBoxLayout(); left.setSpacing(2)
            lt = QLabel(title); lt.setStyleSheet("font-size:13.5px;font-weight:600;")
            ld = QLabel(desc); ld.setObjectName("hint"); ld.setWordWrap(True)
            left.addWidget(lt); left.addWidget(ld)
            wrap.addLayout(left, 1)
            sl = QSlider(Qt.Orientation.Horizontal); sl.setRange(mn, mx); sl.setValue(val)
            sl.setFixedWidth(180)
            vl = QLabel(f"{val}{suffix}"); vl.setObjectName("value"); vl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            sl.valueChanged.connect(slot)
            wrap.addWidget(sl); wrap.addWidget(vl)
            vcv.addLayout(wrap)
            return sl, vl

        cur_blur = int(getattr(self.parent, "bg_blur", 75))
        self.blurSlider, self.blurVal = _slider_row(
            "Desenfoque (Blur)", "Suaviza la carátula o el fondo detrás de los paneles.", 0, 120, cur_blur, "px", self._on_blur_changed
        )
        self._hr(vcv)
        cur_op = int(round(getattr(self.parent, "ui_opacity", 0.88) * 100))
        self.opSlider, self.opVal = _slider_row(
            "Opacidad de paneles", "Controla la transparencia de la barra lateral y listas.", 40, 100, cur_op, "%", self._on_opacity_changed
        )
        self._hr(vcv)
        cur_ct = int(round(getattr(self.parent, "bg_contrast", 0.80) * 100))
        self.ctSlider, self.ctVal = _slider_row(
            "Contraste de fondo", "Oscurece el fondo para leer mejor las letras y canciones.", 35, 98, cur_ct, "%", self._on_contrast_changed
        )
        v.addWidget(vis_card)

        # Card 3: Estilo del reproductor (solo Vinilo y Poster — sin Tape Deck)
        v.addWidget(self.label("REPRODUCTOR"))
        player_card, pcv = self._card()
        pcv.setSpacing(12)
        srow = QHBoxLayout(); srow.setSpacing(12)
        slbl = QVBoxLayout(); slbl.setSpacing(2)
        st = QLabel("Estilo de carátula"); st.setStyleSheet("font-size:13.5px;font-weight:600;")
        sd = QLabel("Elige entre disco de vinilo fluido o carátula Poster."); sd.setObjectName("hint")
        slbl.addWidget(st); slbl.addWidget(sd); srow.addLayout(slbl, 1)
        for skey, sname in [("vinyl", "◎  Vinilo"), ("poster", "▣  Poster")]:
            sb = QPushButton(sname); sb.setMinimumWidth(112); sb.setCursor(Qt.CursorShape.PointingHandCursor)
            sb.clicked.connect(lambda _, s=skey: self.parent.set_player_skin(s))
            srow.addWidget(sb)
        pcv.addLayout(srow)
        self._hr(pcv)

        vf_title = QLabel("Acabado del disco (Vinyl Studio)"); vf_title.setStyleSheet("font-size:13.5px;font-weight:600;")
        pcv.addWidget(vf_title)
        vf_grid = QGridLayout(); vf_grid.setSpacing(8)
        for idx, (fkey, fname) in enumerate(VINYL_FINISHES.items()):
            fb = QPushButton(fname); fb.setMinimumHeight(38); fb.setCursor(Qt.CursorShape.PointingHandCursor)
            fb.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            fb.clicked.connect(lambda _, f=fkey: self.parent.set_vinyl_finish(f))
            vf_grid.addWidget(fb, idx // 3, idx % 3)
        pcv.addLayout(vf_grid)
        v.addWidget(player_card)

        # Card 4: Fondo personalizado
        v.addWidget(self.label("FONDO PERSONALIZADO"))
        wall_card, wcv = self._card()
        wallrow = QHBoxLayout(); wallrow.setSpacing(10)
        wb = QPushButton("Elegir imagen"); wb.setCursor(Qt.CursorShape.PointingHandCursor); wb.clicked.connect(self.choose_wallpaper); wallrow.addWidget(wb)
        wr = QPushButton("Quitar fondo"); wr.setCursor(Qt.CursorShape.PointingHandCursor); wr.clicked.connect(self.clear_wallpaper); wallrow.addWidget(wr)
        wallrow.addStretch()
        wcv.addLayout(wallrow)
        self.wallLabel = QLabel(self.parent.wallpaper if self.parent.wallpaper else "Fondo dinámico del tema actual")
        self.wallLabel.setObjectName("hint"); self.wallLabel.setWordWrap(True); wcv.addWidget(self.wallLabel)
        v.addWidget(wall_card)

        v.addStretch()
        return page

    def _apply_theme_live(self, key):
        self.parent.apply_theme(key)
        self.setStyleSheet(material_settings_qss(key))

    def _on_blur_changed(self, val):
        self.blurVal.setText(f"{val}px")
        self.parent.set_visual_prefs(blur=int(val))

    def _on_opacity_changed(self, val):
        self.opVal.setText(f"{val}%")
        self.parent.set_visual_prefs(opacity=val / 100.0)

    def _on_contrast_changed(self, val):
        self.ctVal.setText(f"{val}%")
        self.parent.set_visual_prefs(contrast=val / 100.0)

    # ---- página: Carátulas y metadatos --------------------------------------
    def _page_covers(self):
        page,v=self._page("Carátulas y metadatos","Portadas automáticas para tu biblioteca local y limpieza de etiquetas incompletas.")

        v.addWidget(self.label("CARÁTULAS FALTANTES"))
        info=QLabel("Sakukelly Music busca automáticamente las carátulas de tu música local en segundo plano; a la que no se le encuentre una, se le asigna una portada genérica para que nunca quede en blanco.")
        info.setWordWrap(True); info.setObjectName("hint"); v.addWidget(info)
        coversRow=QHBoxLayout()
        self.coversLabel=QLabel(""); self.coversLabel.setObjectName("hint"); coversRow.addWidget(self.coversLabel,1)
        coversBtn=QPushButton("Buscar carátulas ahora"); coversBtn.clicked.connect(self.start_cover_scan); coversRow.addWidget(coversBtn)
        v.addLayout(coversRow)
        self._refresh_covers_label()

        self._hr(v)
        v.addWidget(self.label("METADATOS"))
        mbInfo=QLabel("Completa artista, álbum o año que falten, buscando coincidencias confiables en MusicBrainz. Nunca sobreescribe datos existentes sin que los revises primero.")
        mbInfo.setWordWrap(True); mbInfo.setObjectName("hint"); v.addWidget(mbInfo)
        mbBtn=QPushButton("Buscar y revisar metadatos incompletos"); mbBtn.clicked.connect(self.parent.start_metadata_cleanup_scan); v.addWidget(mbBtn,0,Qt.AlignmentFlag.AlignLeft)

        self._hr(v)
        v.addWidget(self.label("LETRAS Y TRADUCCIÓN OFFLINE"))
        lyInfo=QLabel("Traducción local y privada impulsada por Argos Translate. Preserva la sincronización matemática de cada verso en el karaoke.")
        lyInfo.setWordWrap(True); lyInfo.setObjectName("hint"); v.addWidget(lyInfo)
        self.translateBox=QCheckBox("Habilitar traducción offline de letras (Argos Translate)")
        self.translateBox.setChecked(bool(getattr(self.parent, "translate_lyrics", False)))
        self.translateBox.toggled.connect(self.translate_toggled)
        v.addWidget(self.translateBox)

        v.addStretch()
        return page

    # ---- página: Sistema -----------------------------------------------------
    def _page_system(self):
        page,v=self._page("Sistema","Integración con el sistema operativo.")

        v.addWidget(self.label("PREFERENCIAS GENERALES"))
        self.mprisBox=QCheckBox("Integración con el sistema (teclas multimedia, applet de sonido, bloqueo de pantalla)")
        self.mprisBox.setChecked(self.parent.mpris_enabled); self.mprisBox.toggled.connect(self.mpris_toggled); v.addWidget(self.mprisBox)
        if not DBUS_AVAILABLE:
            self.mprisBox.setEnabled(False)
            note=QLabel("No se encontró python3-dbus en el sistema; instálalo para activar esta opción.")
            note.setObjectName("hint"); v.addWidget(note)

        v.addStretch()
        return page

    # ---- página: Cuentas conectadas ------------------------------------------
    def _page_accounts(self):
        page,v=self._page("Cuentas conectadas","Escrobbleo e historial de escucha.")
        v.addWidget(self.label("LISTENBRAINZ"))
        lbRow=QHBoxLayout()
        self.lbBox=QCheckBox("Activar"); self.lbBox.setChecked(self.parent.lb_enabled); self.lbBox.toggled.connect(self.lb_toggled); lbRow.addWidget(self.lbBox)
        v.addLayout(lbRow)
        self.lbToken=QLineEdit(); self.lbToken.setPlaceholderText("Token personal de listenbrainz.org/settings"); self.lbToken.setText(self.parent.lb_token); self.lbToken.editingFinished.connect(self.lb_token_changed)
        v.addWidget(self.lbToken)
        lbHelp=QLabel('Consigue tu token gratis en <a href="https://listenbrainz.org/settings/">listenbrainz.org/settings</a> (no hace falta crear una app).')
        lbHelp.setOpenExternalLinks(True); lbHelp.setObjectName("hint"); v.addWidget(lbHelp)

        self._hr(v)
        v.addWidget(self.label("LAST.FM"))
        lfKeyRow=QHBoxLayout(); lfKeyRow.addWidget(QLabel("API key"))
        self.lfKey=QLineEdit(); self.lfKey.setText(self.parent.lastfm_key); self.lfKey.editingFinished.connect(self.lastfm_creds_changed)
        lfKeyRow.addWidget(self.lfKey,1); v.addLayout(lfKeyRow)
        lfSecRow=QHBoxLayout(); lfSecRow.addWidget(QLabel("Secret"))
        self.lfSecret=QLineEdit(); self.lfSecret.setEchoMode(QLineEdit.EchoMode.Password); self.lfSecret.setText(self.parent.lastfm_secret); self.lfSecret.editingFinished.connect(self.lastfm_creds_changed)
        lfSecRow.addWidget(self.lfSecret,1); v.addLayout(lfSecRow)
        lfHelp=QLabel('Regístralas gratis en <a href="https://www.last.fm/api/account/create">last.fm/api/account/create</a> — es un registro tuyo, no lo puede hacer la app por ti.')
        lfHelp.setOpenExternalLinks(True); lfHelp.setWordWrap(True); lfHelp.setObjectName("hint"); v.addWidget(lfHelp)
        lfBtnRow=QHBoxLayout()
        lfConnect=QPushButton("Conectar con Last.fm"); lfConnect.clicked.connect(self.parent.lastfm_start_auth); lfBtnRow.addWidget(lfConnect)
        lfConfirm=QPushButton("Confirmar conexión"); lfConfirm.clicked.connect(self.lastfm_confirm); lfBtnRow.addWidget(lfConfirm)
        lfBtnRow.addStretch()
        v.addLayout(lfBtnRow)
        self.lfStatus=QLabel("Last.fm: conectado" if self.parent.lastfm_session else "Last.fm: no conectado")
        self.lfStatus.setObjectName("hint"); v.addWidget(self.lfStatus)

        v.addStretch()
        return page

    # ---- lógica (idéntica a la versión anterior del diálogo) ---------------
    def choose_wallpaper(self):
        f,_=QFileDialog.getOpenFileName(self,"Seleccionar wallpaper","","Imágenes (*.jpg *.jpeg *.png *.webp *.bmp)")
        if f:
            self.parent.wallpaper=f
            self.parent.save_settings()
            self.parent.apply_wallpaper()
            self.wallLabel.setText(f)
    def clear_wallpaper(self):
        self.parent.wallpaper=""
        self.parent.save_settings()
        self.parent.apply_wallpaper()
        self.wallLabel.setText("Fondo del tema actual")
    def crossfade_changed(self,on):
        self.parent.crossfade=bool(on); self.parent.save_settings()
        if on and self.gapless.isChecked():self.gapless.setChecked(False)
    def crossfade_duration_changed(self,value):
        self.parent.crossfade_ms=int(value)*1000; self.crossfadeValue.setText(f"{value} s"); self.parent.save_settings()
    def skip_silence_toggled(self, on):
        self.parent.skip_silence = bool(on)
        if hasattr(self.parent, "skip_silence_processor"):
            self.parent.skip_silence_processor.enabled = bool(on)
        self.parent.save_settings()
    def tempo_changed(self, val):
        rate = val / 100.0
        self.tempoValue.setText(f"{rate:.2f}x")
        self.parent.set_playback_tempo(rate)
        self.parent.save_settings()
    def gapless_changed(self,on):
        self.parent.gapless=bool(on); self.parent.save_settings()
        if on and self.crossfade.isChecked():self.crossfade.setChecked(False)
    def replaygain_changed(self,on):
        self.parent.replaygain=bool(on); self.parent.save_settings()
        self.parent._gain_mult=self.parent._gain_for_path(self.parent.local_current.get("path") if self.parent.local_current else None)
        self.parent._apply_output_volume()
        if on:self.parent.start_loudness_scan()
    def start_rg_scan(self):
        self.parent.start_loudness_scan()
        done,total=self.parent.d.loudness_progress()
        self.rgLabel.setText(f"Analizando… ({done}/{total} hasta ahora, sigue en segundo plano)" if total else "Sin canciones en la biblioteca")
    def start_cover_scan(self):
        self.parent.start_cover_backfill(force=True)
        self._refresh_covers_label()
    def _refresh_covers_label(self):
        if not hasattr(self,"coversLabel"):return
        if getattr(self.parent,"_cover_backfill_active",False):
            done=getattr(self.parent,"_cover_backfill_done",0); total=getattr(self.parent,"_cover_backfill_total",0)
            self.coversLabel.setText(f"Buscando carátulas… {done}/{total} (sigue en segundo plano)")
        else:
            try:
                from sakukelly.metadata.artwork import has_cached_cover
                paths=[r[0] for r in self.parent.d.songs()]
                total=len(paths)
                missing=sum(1 for p in paths if not has_cached_cover(p))
                self.coversLabel.setText(f"{total-missing}/{total} canciones con carátula" if total else "Sin canciones en la biblioteca")
            except Exception:
                self.coversLabel.setText("")
    def translate_toggled(self, on):
        self.parent.translate_lyrics = bool(on)
        if hasattr(self.parent, "btnTranslateLyrics"):
            self.parent.btnTranslateLyrics.setChecked(bool(on))
        self.parent.save_settings()
        if hasattr(self.parent, "load_lyrics_for_current"):
            self.parent.load_lyrics_for_current()

    def mpris_toggled(self,on):
        self.parent.mpris_enabled=bool(on); self.parent.save_settings()
        if on and not getattr(self.parent,"_mpris_service",None):self.parent._setup_mpris()
        elif not on and getattr(self.parent,"_mpris_service",None):
            self.parent._mpris_shutdown(); self.parent._mpris_service=None
    def tray_toggled(self,on):
        pass
    def lb_toggled(self,on):
        self.parent.lb_enabled=bool(on); self.parent.save_settings()
    def lb_token_changed(self):
        self.parent.lb_token=self.lbToken.text().strip(); self.parent.save_settings()
    def lastfm_creds_changed(self):
        self.parent.lastfm_key=self.lfKey.text().strip(); self.parent.lastfm_secret=self.lfSecret.text().strip(); self.parent.save_settings()
    def lastfm_confirm(self):
        self.parent.lastfm_finish_auth()
        QTimer.singleShot(1200,self._refresh_lastfm_status)
    def _refresh_lastfm_status(self):
        self.lfStatus.setText("Last.fm: conectado" if self.parent.lastfm_session else "Last.fm: no conectado")
    def preset(self,n):
        values={"Plano":[0]*8,"Graves":[8,6,4,1,0,-1,-2,-2],"Voces":[-2,-1,2,5,5,3,1,0],"Agudos":[-3,-2,-1,0,2,5,7,8],"Rock":[5,3,-2,-3,1,3,5,6]}[n]
        for sl,v in zip(self.eq,values): sl.setValue(v)
        self.commit_eq()
    def eq_changed(self,_=None):
        self.eqTimer.start()
    def commit_eq(self):
        vals=[sl.value() for sl in self.eq]
        ok,msg=self.parent.set_equalizer(vals)
        self.dspStatus.setText("DSP activo · ecualización aplicada en tiempo real" if ok else "DSP no activo · instala swh-plugins y asegúrate de tener pactl")
