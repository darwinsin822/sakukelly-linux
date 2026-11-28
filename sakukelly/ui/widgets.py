"""Widgets Qt reutilizables sin dependencia de la ventana principal:
letra karaoke animada, forma de onda decorativa, lista con arrastre y
marco con soporte de "soltar" (drag & drop) de pistas."""
import json, re, math
from PyQt6.QtCore import Qt, QRect, QRectF, QPointF, QMimeData, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QBrush, QLinearGradient, QRadialGradient, QDrag
from PyQt6.QtWidgets import QLabel, QWidget, QListWidget, QFrame, QPushButton, QGraphicsDropShadowEffect
from PyQt6.QtMultimedia import QMediaPlayer
from sakukelly.config import THEMES
from sakukelly.ui.design_system import M3

def hex_to_rgb(h):
    """Convierte '#rrggbb' a una tupla (r,g,b) para usar en rgba() de QSS."""
    h=str(h).lstrip("#")
    if len(h)!=6:return (124,92,255)
    try:return tuple(int(h[i:i+2],16) for i in (0,2,4))
    except Exception:return (124,92,255)


def glass_shadow(widget,blur=16,dx=0,dy=4,alpha=80):
    """Aplica una sombra/borde limpio de alto contraste estilo Metro UI."""
    eff=QGraphicsDropShadowEffect(widget);eff.setBlurRadius(blur);eff.setOffset(dx,dy);eff.setColor(QColor(0,0,0,alpha))
    widget.setGraphicsEffect(eff)


def mini_player_qss(t):
    """Hoja de estilos Material You 3 para el mini-player."""
    c = M3
    return f"""
    #miniPlayer{{background:{c['surface']};border:1px solid {c['outline_variant']};border-radius:24px;color:{c['on_surface']};font-family:'Inter','Segoe UI Variable','Segoe UI','Ubuntu','Noto Sans',sans-serif;font-size:13px}}
    #miniPlayer QLabel{{color:{c['on_surface']}}}
    #miniPlayer QPushButton{{background:{c['surface_container_high']};border:1px solid transparent;border-radius:20px;padding:8px 16px;color:{c['on_surface']};font-weight:600}}
    #miniPlayer QPushButton:hover{{background:{c['surface_variant']}}}
    #miniPlayer QPushButton:checked{{background:{c['primary_container']};border-color:{c['primary']};color:{c['on_primary_container']}}}
    #miniPlayer QSlider::groove:horizontal{{height:4px;background:{c['outline_variant']};border-radius:2px}}
    #miniPlayer QSlider::sub-page:horizontal{{background:{c['primary']};border-radius:2px}}
    #miniPlayer QSlider::handle:horizontal{{background:{c['primary']};width:14px;height:14px;margin:-5px 0;border-radius:7px}}
    #miniPlayer QCheckBox{{color:{c['on_surface_variant']};spacing:8px}}
    #miniPlayer QCheckBox::indicator{{width:16px;height:16px;border-radius:4px;background:{c['surface_container_high']};border:1px solid {c['outline']}}}
    #miniPlayer QCheckBox::indicator:checked{{background:{c['primary']};border:1px solid {c['primary']}}}
    """


class KaraokeLabel(QLabel):
    """Etiqueta de letra estilo Karaoke real.
    Dibuja el texto con un degradado animado que se llena progresivamente
    a lo largo de la línea según el tiempo transcurrido de la canción."""

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setObjectName("lyricLine")
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._progress = 0.0
        self._is_active = False
        self._accent1 = "#1ED760"
        self._accent2 = "#25f46e"
        self._dim_color = QColor(255, 255, 255, 120)

    def set_active_progress(self, is_active, progress=0.0, accent1="#1ED760", accent2="#25f46e", dim_color="rgba(255,255,255,0.4)"):
        changed = (self._is_active != is_active or abs(self._progress - progress) > 0.012)
        self._is_active = is_active
        self._progress = max(0.0, min(1.0, progress)) if is_active else 0.0
        self._accent1 = accent1
        self._accent2 = accent2
        # dim_color may be a CSS rgba() string or a QColor — always store as QColor
        if isinstance(dim_color, QColor):
            self._dim_color = dim_color
        elif isinstance(dim_color, str):
            m = re.search(r"rgba\((\d+),(\d+),(\d+),([\d.]+)\)", dim_color.replace(" ",""))
            if m:
                self._dim_color = QColor(int(m.group(1)),int(m.group(2)),int(m.group(3)),int(float(m.group(4))*255))
            else:
                self._dim_color = QColor(255,255,255,100)
        else:
            self._dim_color = QColor(255,255,255,100)
        if changed:
            self.update()

    def paintEvent(self, event):
        if not self._is_active:
            super().paintEvent(event)
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        text_flags = int(Qt.AlignmentFlag.AlignCenter) | int(Qt.AlignmentFlag.AlignVCenter) | int(Qt.TextFlag.TextWordWrap)

        # ---- 1) Capa base: texto inactivo estilo Apple Music ----
        painter.setFont(self.font())
        painter.setPen(getattr(self, "_dim_color", QColor(255, 255, 255, 110)))
        painter.drawText(rect, text_flags, self.text())

        # ---- 2) Capa de relleno karaoke: degradado progresivo de acento ----
        if self._progress > 0.0:
            fill_w = max(1, int(rect.width() * self._progress))
            clip_rect = QRect(rect.x(), rect.y(), fill_w, rect.height())
            painter.setClipRect(clip_rect)

            grad = QLinearGradient(float(rect.x()), 0.0, float(rect.x() + rect.width()), 0.0)
            try: c1 = QColor(getattr(self, "_accent1", "#00f2fe"))
            except Exception: c1 = QColor(0, 242, 254)
            try: c2 = QColor(getattr(self, "_accent2", "#4facfe"))
            except Exception: c2 = QColor(79, 172, 254)
            grad.setColorAt(0.0, c1)
            grad.setColorAt(1.0, c2)

            painter.setPen(QPen(QBrush(grad), 1.0))
            painter.drawText(rect, text_flags, self.text())

        painter.end()


class WaveformWidget(QWidget):
    """Decorative waveform styled with Material You 3 tonal roles."""
    def __init__(self,parent=None):
        super().__init__(parent);self.setObjectName("waveform");self.setFixedHeight(52);self.phase=0
        self.timer=QTimer(self);self.timer.setInterval(140);self.timer.timeout.connect(self.tick);self.timer.start()
    def tick(self):
        self.phase=(self.phase+1)%1000;self.update()
    def paintEvent(self,event):
        pa=QPainter(self);pa.setRenderHint(QPainter.RenderHint.Antialiasing)
        w,h=self.width(),self.height();cy=h/2;bars=37;gap=3.0;bw=max(2.0,(w-gap*(bars-1))/bars)
        playing=False
        try: playing=self.window().p.playbackState()==QMediaPlayer.PlaybackState.PlayingState
        except Exception: pass
        primary=QColor(M3["primary"]);idle=QColor(M3["on_surface_variant"]);idle.setAlpha(115)
        ph=self.phase*0.12;half=(bars-1)/2
        for i in range(bars):
            x=i*(bw+gap);d=abs(i-half)/half
            env=max(.14,1-d*.88)
            wave=(.48+.52*abs(math.sin(i*.67+ph))) if playing else (.34+.30*abs(math.sin(i*.55)))
            bh=max(4,h*env*wave)
            c=primary if (playing and i<bars*.58) or i<bars*.30 else idle
            pa.setPen(QPen(c,bw,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
            pa.drawLine(int(x+bw/2),int(cy-bh/2),int(x+bw/2),int(cy+bh/2))


class TrackListWidget(QListWidget):
    """List optimized for mouse and touch drag-to-player."""
    def startDrag(self,supportedActions):
        it=self.currentItem()
        if not it:return
        data=it.data(Qt.ItemDataRole.UserRole)
        mime=QMimeData();mime.setText("sakukelly:"+json.dumps(data,ensure_ascii=False))
        drag=QDrag(self);drag.setMimeData(mime);drag.exec(Qt.DropAction.CopyAction)


class DropPlayerFrame(QFrame):
    dropped=pyqtSignal(object)
    def __init__(self,parent=None):
        super().__init__(parent);self.setAcceptDrops(True)
    def dragEnterEvent(self,e):
        md=e.mimeData()
        if md.hasUrls() or (md.hasText() and md.text().startswith("sakukelly:")):e.acceptProposedAction()
        else:e.ignore()
    def dropEvent(self,e):
        md=e.mimeData()
        if md.hasUrls():
            files=[u.toLocalFile() for u in md.urls() if u.isLocalFile()]
            if files:self.dropped.emit(("files",files));e.acceptProposedAction();return
        if md.hasText() and md.text().startswith("sakukelly:"):
            try:self.dropped.emit(("item",json.loads(md.text()[11:])));e.acceptProposedAction();return
            except Exception:pass
        e.ignore()


class MaterialPlayButton(QPushButton):
    """Botón Play/Pause Material You 3.

    Superficie circular plana con los roles ``primary`` / ``on_primary`` y una
    capa de estado tonal al pasar el ratón. Sustituye el antiguo bisel neón de
    Poweramp por el lenguaje visual de Material 3.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(72, 72)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._is_playing = False
        self._primary = QColor(M3["primary"])
        self._on_primary = QColor(M3["on_primary"])

    def set_theme_colors(self, accent_hex, accent2_hex):
        # Compatibilidad con el resto del reproductor: Material You conserva el
        # rol semántico primary en lugar de los acentos neón heredados.
        self.update()

    def set_playing_state(self, playing: bool):
        if self._is_playing != playing:
            self._is_playing = playing
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        center = QPointF(w / 2.0, h / 2.0)
        radius = min(w, h) / 2.0 - 2.0

        base = QColor(self._primary)
        if self.isDown():
            base = base.darker(112)
        elif self.underMouse():
            base = base.lighter(106)

        # Capa de estado M3: un anillo tonal suave, nunca un halo neón.
        if self.underMouse() or self._is_playing:
            ring = QColor(self._primary)
            ring.setAlpha(46)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(ring))
            p.drawEllipse(center, radius + 3.0, radius + 3.0)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(base))
        p.drawEllipse(center, radius, radius)

        p.setBrush(QBrush(self._on_primary))
        p.setPen(Qt.PenStyle.NoPen)
        if self._is_playing:
            bar_w = 5.0
            bar_h = 20.0
            gap = 5.0
            y = center.y() - bar_h / 2.0
            p.drawRoundedRect(QRectF(center.x() - gap - bar_w, y, bar_w, bar_h), 2.0, 2.0)
            p.drawRoundedRect(QRectF(center.x() + gap, y, bar_w, bar_h), 2.0, 2.0)
        else:
            path = QPainterPath()
            path.moveTo(center.x() - 7.0, center.y() - 11.0)
            path.lineTo(center.x() + 11.0, center.y())
            path.lineTo(center.x() - 7.0, center.y() + 11.0)
            path.closeSubpath()
            p.fillPath(path, self._on_primary)
        p.end()

