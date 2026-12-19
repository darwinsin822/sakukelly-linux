"""Widgets Qt de Sakukelly Music (estética ReChord optimizada a 60 FPS):
- VinylDiscWidget: disco de vinilo con caché offscreen de alta resolución,
  rotación ultra-fluida basada en tiempo real (monotonic delta),
  carátula circular limpia SIN hueco central, 5 acabados Vinyl Studio y brazo animado.
- PosterSkinWidget: carátula grande estilo Poster con sombra y brillo sutil.
- TapeDeckWidget: pletina de cinta magnetofónica (dual reel-to-reel) animada a 60 FPS.
- RechordPlayButton (alias MaterialPlayButton): botón circular adaptable al tema.
- KaraokeLabel, WaveformWidget, TrackListWidget, DropPlayerFrame, MiniPlayerDialog.
"""
import json, re, math, time
from PyQt6.QtCore import Qt, QRect, QRectF, QPointF, QMimeData, pyqtSignal, QTimer
from PyQt6.QtGui import (
    QColor, QFont, QPainter, QPainterPath, QPen, QBrush,
    QLinearGradient, QRadialGradient, QConicalGradient, QDrag, QPixmap, QImage,
    QTextLayout, QTextOption,
)
from PyQt6.QtWidgets import (
    QLabel, QWidget, QListWidget, QFrame, QPushButton,
    QGraphicsDropShadowEffect, QDialog, QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtMultimedia import QMediaPlayer
from sakukelly.ui.design_system import RECHORD


def hex_to_rgb(h):
    h = str(h).lstrip("#")
    if len(h) != 6:
        return (255, 255, 255)
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return (255, 255, 255)


def glass_shadow(widget, blur=16, dx=0, dy=4, alpha=80):
    eff = QGraphicsDropShadowEffect(widget)
    eff.setBlurRadius(blur)
    eff.setOffset(dx, dy)
    eff.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(eff)


def extract_dominant_color(pixmap: QPixmap) -> QColor:
    if not pixmap or pixmap.isNull():
        return QColor("#2C2C2E")
    img = pixmap.toImage().scaled(24, 24, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation)
    img = img.convertToFormat(QImage.Format.Format_RGB32)
    r_sum = g_sum = b_sum = weight_sum = 0.0
    for y in range(img.height()):
        for x in range(img.width()):
            c = img.pixelColor(x, y)
            s = c.saturationF()
            v = c.valueF()
            if v < 0.08 or v > 0.96:
                continue
            w = 0.25 + s * 1.5
            r_sum += c.red() * w
            g_sum += c.green() * w
            b_sum += c.blue() * w
            weight_sum += w
    if weight_sum <= 0.01:
        return QColor("#2C2C2E")
    col = QColor(int(r_sum / weight_sum), int(g_sum / weight_sum), int(b_sum / weight_sum))
    h, s, v, a = col.getHsvF()
    col.setHsvF(h if h >= 0 else 0.0, min(0.58, max(0.18, s)), min(0.45, max(0.18, v)), 1.0)
    return col


def mini_player_qss(t=None):
    c = RECHORD
    return f"""
    #miniPlayer{{background:{c['surface_container']};border:1px solid {c['outline_variant']};border-radius:20px;color:{c['on_surface']};font-family:'SF Pro Display','Inter','Segoe UI','Ubuntu',sans-serif;font-size:13px}}
    #miniPlayer QLabel{{color:{c['on_surface']}}}
    #miniPlayer QPushButton{{background:{c['surface_container_high']};border:1px solid {c['outline_variant']};border-radius:18px;padding:8px 16px;color:{c['on_surface']};font-weight:600}}
    #miniPlayer QPushButton:hover{{background:{c['surface_variant']}}}
    """


class VinylDiscWidget(QWidget):
    """Disco de vinilo ULTRA-FLUIDO (60 FPS, caché offscreen + delta de reloj real).
    SIN hueco central para lucir la carátula limpia e intacta.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("vinylDisc")
        self.setFixedSize(304, 290)
        self._pixmap = None
        self._tint = QColor("#2C2C2E")
        self._finish = "artwork"  # artwork | classic | gold | emerald | smoke
        self._angle = 0.0
        self._arm_pos = 0.0
        self._is_playing = False
        self._disc_cache = None  # QPixmap pre-renderizado a 2x para rotación sedosa
        self._last_ts = time.monotonic()
        self._timer = QTimer(self)
        self._timer.setInterval(16)  # ~60 FPS fluidos
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.timeout.connect(self._tick)

    def _effective_tint(self) -> QColor:
        if self._finish == "classic":
            return QColor("#1E1E22")
        if self._finish == "gold":
            return QColor("#8F6E1E")
        if self._finish == "emerald":
            return QColor("#185C47")
        if self._finish == "smoke":
            return QColor("#4A4A52")
        return self._tint

    def set_finish(self, finish: str):
        if finish != self._finish:
            self._finish = finish
            self._disc_cache = None
            self.update()

    def set_pixmap(self, pixmap: QPixmap | None):
        self._pixmap = pixmap if (pixmap and not pixmap.isNull()) else None
        self._tint = extract_dominant_color(self._pixmap) if self._pixmap else QColor("#2C2C2E")
        self._disc_cache = None
        self.update()

    def clear(self):
        self._pixmap = None
        self._tint = QColor("#2C2C2E")
        self._disc_cache = None
        self.update()

    def set_playing_state(self, playing: bool):
        self._is_playing = bool(playing)
        self._last_ts = time.monotonic()
        if not self._timer.isActive() and self.isVisible():
            self._timer.start()
        self.update()

    def showEvent(self, event):
        super().showEvent(event)
        target = 1.0 if self._is_playing else 0.0
        if self._is_playing or abs(self._arm_pos - target) > 0.01:
            self._last_ts = time.monotonic()
            if not self._timer.isActive():
                self._timer.start()

    def hideEvent(self, event):
        if self._timer.isActive():
            self._timer.stop()
        super().hideEvent(event)

    def _tick(self):
        now = time.monotonic()
        dt = min(0.05, max(0.001, now - self._last_ts))
        self._last_ts = now
        target_arm = 1.0 if self._is_playing else 0.0
        if self._is_playing:
            # 33.3 RPM feels natural & calm (~24 deg/s visually comfortable)
            self._angle = (self._angle + dt * 28.0) % 360.0
        diff = target_arm - self._arm_pos
        if abs(diff) > 0.005:
            self._arm_pos += diff * min(1.0, dt * 8.0)
        else:
            self._arm_pos = target_arm
        self.update()
        if not self._is_playing and abs(self._arm_pos - target_arm) <= 0.005:
            self._timer.stop()

    def dominant_color(self) -> QColor:
        return QColor(self._effective_tint())

    def _rebuild_disc_cache(self, r: float):
        dpr = max(2.0, self.devicePixelRatioF())
        size = int(math.ceil(r * 2 + 8))
        px_size = int(size * dpr)
        img = QImage(px_size, px_size, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)
        img.setDevicePixelRatio(dpr)

        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        c = size / 2.0
        p.translate(c, c)

        tint = self._effective_tint()
        dark_edge = tint.darker(260)
        mid_tint = tint.darker(145)
        sheen_hi = tint.lighter(195)

        vinyl_grad = QRadialGradient(0, 0, r)
        vinyl_grad.setColorAt(0.0, dark_edge)
        vinyl_grad.setColorAt(0.50, mid_tint)
        vinyl_grad.setColorAt(0.92, dark_edge)
        vinyl_grad.setColorAt(1.0, QColor(10, 10, 12))
        p.setBrush(QBrush(vinyl_grad))
        p.setPen(QPen(QColor(255, 255, 255, 42), 1.4))
        p.drawEllipse(QPointF(0, 0), r, r)

        conic = QConicalGradient(0, 0, 28)
        hi = QColor(sheen_hi); hi.setAlpha(78)
        lo = QColor(0, 0, 0, 0)
        conic.setColorAt(0.00, lo)
        conic.setColorAt(0.09, hi)
        conic.setColorAt(0.18, lo)
        conic.setColorAt(0.50, lo)
        conic.setColorAt(0.59, hi)
        conic.setColorAt(0.68, lo)
        conic.setColorAt(1.00, lo)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(conic))
        p.drawEllipse(QPointF(0, 0), r - 1.5, r - 1.5)

        # Surcos concéntricos
        label_r = r * 0.50  # portada ligeramente más grande y limpia sin hueco central
        step = max(3.8, (r - label_r) / 13.0)
        gr = label_r + 5.0
        idx = 0
        while gr < r - 3.5:
            alpha = 34 if idx % 2 == 0 else 18
            p.setPen(QPen(QColor(255, 255, 255, alpha), 0.85))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(0, 0), gr, gr)
            gr += step
            idx += 1

        # Carátula circular central limpia — SIN HUECO CENTRAL
        label_rect = QRectF(-label_r, -label_r, label_r * 2, label_r * 2)
        clip = QPainterPath()
        clip.addEllipse(label_rect)
        p.save()
        p.setClipPath(clip)
        if self._pixmap and not self._pixmap.isNull():
            target = int(label_r * 2 * dpr) + 4
            scaled = self._pixmap.scaled(
                target, target,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            sw, sh = scaled.width(), scaled.height()
            side = min(sw, sh)
            sx = (sw - side) / 2.0
            sy = (sh - side) / 2.0
            p.drawPixmap(label_rect, scaled, QRectF(sx, sy, side, side))
        else:
            p.fillRect(label_rect, tint.lighter(115))
            p.setPen(QColor(255, 255, 255, 200))
            f = p.font()
            f.setPointSize(30)
            f.setBold(True)
            p.setFont(f)
            p.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, "♪")
        p.restore()

        # Aro sutil metálico alrededor de la carátula
        rim_col = QColor("#D4AF37") if self._finish == "gold" else QColor(255, 255, 255, 82)
        p.setPen(QPen(rim_col, 1.8))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(0, 0), label_r, label_r)
        p.end()

        self._disc_cache = QPixmap.fromImage(img)
        self._disc_cache_size = size

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w, h = self.width(), self.height()
        cx = w * 0.45
        cy = h * 0.50
        r = min(w, h) * 0.455

        if self._disc_cache is None:
            self._rebuild_disc_cache(r)

        # Sombra suave
        shadow = QRadialGradient(cx, cy + 5, r + 12)
        shadow.setColorAt(0.76, QColor(0, 0, 0, 175))
        shadow.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(shadow))
        p.drawEllipse(QPointF(cx, cy + 5), r + 12, r + 12)

        # Rotación sedosa desde el caché pre-renderizado
        p.save()
        p.translate(cx, cy)
        p.rotate(self._angle)
        half = self._disc_cache_size / 2.0
        p.drawPixmap(QRectF(-half, -half, self._disc_cache_size, self._disc_cache_size), self._disc_cache,
                     QRectF(0, 0, self._disc_cache.width(), self._disc_cache.height()))
        p.restore()

        # Brazo mecánico (Tonearm)
        pivot_x = w * 0.88
        pivot_y = h * 0.16
        arm_angle = -24.0 + self._arm_pos * 24.0

        p.setPen(QPen(QColor(255, 255, 255, 48), 1.0))
        p.setBrush(QBrush(QColor("#1C1C1E")))
        p.drawRoundedRect(QRectF(pivot_x - 18, pivot_y - 22, 36, 48), 16, 16)

        p.save()
        p.translate(pivot_x, pivot_y)
        p.rotate(arm_angle)
        arm_grad = QLinearGradient(-3, 0, 3, 0)
        if self._finish == "gold":
            arm_grad.setColorAt(0.0, QColor("#8F6E1E"))
            arm_grad.setColorAt(0.45, QColor("#F5D76E"))
            arm_grad.setColorAt(1.0, QColor("#6E5212"))
        else:
            arm_grad.setColorAt(0.0, QColor("#8E8E93"))
            arm_grad.setColorAt(0.45, QColor("#FFFFFF"))
            arm_grad.setColorAt(1.0, QColor("#636366"))

        arm_path = QPainterPath()
        arm_path.moveTo(0, 0)
        arm_path.lineTo(-4, 106)
        arm_path.lineTo(-22, 132)
        p.setPen(QPen(QBrush(arm_grad), 4.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(arm_path)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor("#D1D1D6")))
        p.drawRoundedRect(QRectF(-7, -20, 14, 16), 4, 4)

        p.translate(-22, 132)
        p.rotate(34)
        p.setBrush(QBrush(QColor("#141416")))
        p.setPen(QPen(QColor("#8E8E93"), 1.0))
        p.drawRoundedRect(QRectF(-6.5, -2, 13, 24), 3, 3)
        p.setBrush(QBrush(QColor("#FA2D48" if self._is_playing else "#8E8E93")))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(0, 18), 2.0, 2.0)
        p.restore()

        p.setPen(QPen(QColor(255, 255, 255, 90), 1.0))
        p.setBrush(QBrush(QColor("#F5D76E" if self._finish == "gold" else "#D1D1D6")))
        p.drawEllipse(QPointF(pivot_x, pivot_y), 11, 11)
        p.setBrush(QBrush(QColor("#2C2C2E")))
        p.drawEllipse(QPointF(pivot_x, pivot_y), 4.5, 4.5)
        p.end()


class PosterSkinWidget(QWidget):
    """Skin Poster de ReChord: carátula grande cuadrada con esquinas redondeadas."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("posterSkin")
        self.setFixedSize(304, 290)
        self._pixmap = None
        self._tint = QColor("#2C2C2E")

    def set_pixmap(self, pixmap: QPixmap | None):
        self._pixmap = pixmap if (pixmap and not pixmap.isNull()) else None
        self._tint = extract_dominant_color(self._pixmap) if self._pixmap else QColor("#2C2C2E")
        self.update()

    def clear(self):
        self._pixmap = None
        self._tint = QColor("#2C2C2E")
        self.update()

    def set_playing_state(self, playing: bool):
        pass

    def dominant_color(self) -> QColor:
        return QColor(self._tint)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        rect = QRectF(14, 7, 276, 276)
        clip = QPainterPath()
        clip.addRoundedRect(rect, 22, 22)
        p.save()
        p.setClipPath(clip)
        if self._pixmap and not self._pixmap.isNull():
            scaled = self._pixmap.scaled(280, 280, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            sx = (scaled.width() - 276) / 2.0
            sy = (scaled.height() - 276) / 2.0
            p.drawPixmap(rect, scaled, QRectF(sx, sy, 276, 276))
        else:
            grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
            grad.setColorAt(0.0, self._tint.lighter(130))
            grad.setColorAt(1.0, QColor("#0D0D0F"))
            p.fillRect(rect, grad)
            p.setPen(QColor(255, 255, 255, 190))
            f = p.font(); f.setPointSize(42); f.setBold(True); p.setFont(f)
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, "♪")
        p.restore()
        p.setPen(QPen(QColor(255, 255, 255, 45), 1.4))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(rect, 22, 22)
        p.end()


class TapeDeckWidget(QWidget):
    """Skin Tape Deck (reel-to-reel) inspirado en dabestakoh/ReChord."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("tapeSkin")
        self.setFixedSize(304, 290)
        self._pixmap = None
        self._tint = QColor("#2C2C2E")
        self._angle = 0.0
        self._is_playing = False
        self._last_ts = time.monotonic()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)

    def set_pixmap(self, pixmap: QPixmap | None):
        self._pixmap = pixmap if (pixmap and not pixmap.isNull()) else None
        self._tint = extract_dominant_color(self._pixmap) if self._pixmap else QColor("#2C2C2E")
        self.update()

    def clear(self):
        self._pixmap = None
        self.update()

    def set_playing_state(self, playing: bool):
        self._is_playing = bool(playing)
        self._last_ts = time.monotonic()
        if self._is_playing and self.isVisible() and not self._timer.isActive():
            self._timer.start()
        elif not self._is_playing and self._timer.isActive():
            self._timer.stop()
        self.update()

    def hideEvent(self, event):
        if self._timer.isActive():
            self._timer.stop()
        super().hideEvent(event)

    def _tick(self):
        now = time.monotonic()
        dt = min(0.05, max(0.001, now - self._last_ts))
        self._last_ts = now
        self._angle = (self._angle + dt * 55.0) % 360.0
        self.update()

    def dominant_color(self) -> QColor:
        return QColor(self._tint)

    def _draw_reel(self, p, cx, cy, r, with_art=False):
        p.save()
        p.translate(cx, cy)
        p.rotate(self._angle)
        p.setBrush(QBrush(QColor("#1A1A1E")))
        p.setPen(QPen(QColor("#D1D1D6"), 2.0))
        p.drawEllipse(QPointF(0, 0), r, r)
        # Cinta enrollada
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor("#3E2B18")))
        p.drawEllipse(QPointF(0, 0), r * 0.84, r * 0.84)
        # 3 radios metálicos
        p.setBrush(QBrush(QColor("#C7C7CC")))
        for k in range(3):
            p.save()
            p.rotate(k * 120)
            p.drawRoundedRect(QRectF(-8, -r + 4, 16, r * 0.62), 4, 4)
            p.restore()
        # Centro
        cr = r * 0.42
        if with_art and self._pixmap and not self._pixmap.isNull():
            clip = QPainterPath(); clip.addEllipse(QRectF(-cr, -cr, cr * 2, cr * 2))
            p.save(); p.setClipPath(clip)
            sc = self._pixmap.scaled(int(cr * 2) + 2, int(cr * 2) + 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            p.drawPixmap(QRectF(-cr, -cr, cr * 2, cr * 2), sc, QRectF(0, 0, sc.width(), sc.height()))
            p.restore()
        else:
            p.setBrush(QBrush(QColor("#2C2C2E")))
            p.drawEllipse(QPointF(0, 0), cr, cr)
        p.setPen(QPen(QColor("#FFFFFF"), 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(0, 0), cr, cr)
        p.restore()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        # Cuerpo metálico oscuro
        p.setBrush(QBrush(QColor("#111114")))
        p.setPen(QPen(QColor("#2C2C2E"), 1.5))
        p.drawRoundedRect(QRectF(8, 12, 288, 266), 22, 22)
        # Cinta magnética entre bobinas
        p.setPen(QPen(QColor("#8C6239"), 2.6))
        p.drawLine(QPointF(68, 148), QPointF(152, 212))
        p.drawLine(QPointF(152, 212), QPointF(236, 148))
        # Cabezal
        p.setBrush(QBrush(QColor("#2C2C2E")))
        p.setPen(QPen(QColor("#8E8E93"), 1.0))
        p.drawRoundedRect(QRectF(132, 206, 40, 22), 5, 5)
        led = QColor("#1ED760") if self._is_playing else QColor("#FA2D48")
        p.setBrush(QBrush(led)); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(152, 246), 4.0, 4.0)
        # Dos bobinas
        self._draw_reel(p, 92, 114, 66, with_art=True)
        self._draw_reel(p, 212, 114, 66, with_art=False)
        p.end()


class KaraokeLabel(QLabel):
    """Etiqueta de letra estilo Apple Music.

    - Tipografía editorial grande, alineada a la izquierda y con jerarquía:
      la línea activa crece y se ilumina; las cercanas tienen profundidad
      media y las lejanas quedan atenuadas.
    - Revelado karaoke progresiva palabra a palabra / línea a línea (según
      el ajuste de línea real) con una base translúcida, igual que Apple Music.
    - Clic (o toque) en cualquier verso para saltar a ese segundo (seek).
    """

    clicked = pyqtSignal(float)

    @staticmethod
    def _parse_qcolor(value, fallback: QColor) -> QColor:
        if isinstance(value, QColor):
            return QColor(value)
        if isinstance(value, str):
            s = value.strip()
            m = re.match(r"rgba?\(([^)]+)\)", s.replace(" ", ""))
            if m:
                parts = [p for p in m.group(1).split(",") if p]
                try:
                    r, g, b = (int(float(parts[i])) for i in range(3))
                    a = int(float(parts[3]) * 255) if len(parts) > 3 else 255
                    return QColor(r, g, b, max(0, min(255, a)))
                except Exception:
                    return QColor(fallback)
            c = QColor(s)
            if c.isValid():
                return c
        return QColor(fallback)

    def __init__(self, text="", parent=None, timestamp: float = -1.0):
        super().__init__(text, parent)
        self.setObjectName("lyricLine")
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.setContentsMargins(2, 6, 2, 6)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self._timestamp = float(timestamp)
        self._progress = 0.0
        self._is_active = False
        self._distance = 99
        self._signed_distance = 99
        self._hovered = False
        self._font_state = None
        self._accent1 = QColor("#FFFFFF")
        self._accent2 = QColor("#FFFFFF")
        self._dim_color = QColor(154, 154, 162, 255)
        self._set_font_for_state(2, 1)
        self._update_interaction_cursor()

    # -- interacción / estados ------------------------------------------
    def _update_interaction_cursor(self):
        if self._timestamp >= 0:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._timestamp >= 0:
            self.clicked.emit(self._timestamp)
            event.accept()
            return
        super().mousePressEvent(event)

    def _set_font_for_state(self, state: int, direction: int):
        key = (state, direction)
        changed = key != self._font_state
        if changed:
            self._font_state = key
            f = QFont(self.font())
            if state == 0:
                f.setPixelSize(31); f.setWeight(QFont.Weight.Bold)
            elif state == 1:
                f.setPixelSize(25); f.setWeight(QFont.Weight.DemiBold)
            else:
                f.setPixelSize(21); f.setWeight(QFont.Weight.Medium)
            self.setFont(f)
            self.setProperty("current", state == 0)
            self.setProperty("near", state == 1)
            self.updateGeometry()
        return changed

    def set_distance(self, dist: int):
        """`dist` es la distancia con signo respecto a la línea activa
        (0 = activa, negativa = verso ya cantado, positiva = próximo verso).
        Por compatibilidad también acepta distancias absolutas."""
        signed = int(dist)
        d = abs(signed)
        state = 0 if d == 0 else (1 if d == 1 else 2)
        changed = signed != self._signed_distance
        self._signed_distance = signed
        self._distance = d
        font_changed = self._set_font_for_state(state, -1 if signed < 0 else 1)
        if changed or font_changed:
            self.update()
        return changed

    def set_active_progress(self, is_active, progress=0.0, accent1="#FFFFFF",
                            accent2="#E5E5EA", dim_color="rgba(154,154,162,0.75)"):
        new_progress = max(0.0, min(1.0, float(progress))) if is_active else 0.0
        c1 = self._parse_qcolor(accent1, QColor("#FFFFFF"))
        c2 = self._parse_qcolor(accent2 or accent1, c1)
        dm = self._parse_qcolor(dim_color, QColor(154, 154, 162, 220))
        changed = (
            self._is_active != bool(is_active)
            or abs(self._progress - new_progress) > 0.004
            or self._accent1 != c1
            or self._accent2 != c2
            or self._dim_color != dm
        )
        self._is_active = bool(is_active)
        self._progress = new_progress
        self._accent1 = c1
        self._accent2 = c2
        self._dim_color = dm
        if changed:
            self.update()

    # -- pintura ---------------------------------------------------------
    def _build_layout(self, width: float):
        layout = QTextLayout(self.text(), self.font())
        opt = QTextOption()
        opt.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        opt.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.setTextOption(opt)
        layout.beginLayout()
        y = 0.0
        lines = []
        while True:
            line = layout.createLine()
            if not line.isValid():
                break
            line.setLineWidth(max(1.0, width))
            line.setPosition(QPointF(0.0, y))
            y += line.height()
            lines.append(line)
        layout.endLayout()
        return layout, lines, y

    @staticmethod
    def _line_text(full_text: str, line) -> str:
        start = line.textStart()
        length = line.textLength()
        if start < 0 or length <= 0:
            return ""
        return full_text[start:start + length].rstrip("\n")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        painter.setFont(self.font())

        rect = self.contentsRect()
        if rect.width() <= 0 or rect.height() <= 0 or not self.text().strip():
            painter.end()
            return

        _, lines, total_h = self._build_layout(float(rect.width()))
        if not lines:
            painter.end()
            return

        top_y = rect.y() + max(0.0, (rect.height() - total_h) / 2.0)
        full_text = self.text()

        if not self._is_active:
            if self._timestamp < 0:
                base_alpha = 178         # letra plana (sin timestamps): legible
            elif self._distance == 1:
                base_alpha = 168
            elif self._signed_distance < 0:
                base_alpha = 88          # versos ya cantados: más apagados
            else:
                base_alpha = 112         # próximos versos
            if self._hovered:
                base_alpha = min(235, base_alpha + 58)
            col = QColor(self._dim_color)
            col.setAlpha(base_alpha)
            painter.setPen(col)
            for line in lines:
                text = self._line_text(full_text, line)
                if not text:
                    continue
                baseline = top_y + line.y() + line.ascent()
                painter.drawText(QPointF(rect.x() + line.x(), baseline), text)
            painter.end()
            return

        # Línea activa: base translúcida + revelado secuencial por líneas.
        base_col = QColor(self._accent1)
        base_col.setAlpha(86)
        painter.setPen(base_col)
        for line in lines:
            text = self._line_text(full_text, line)
            if not text:
                continue
            baseline = top_y + line.y() + line.ascent()
            painter.drawText(QPointF(rect.x() + line.x(), baseline), text)

        if self._progress > 0.0:
            widths = [max(0.0, line.naturalTextWidth()) for line in lines]
            total_w = sum(widths)
            remaining = total_w * self._progress
            if total_w <= 0.0:
                remaining = 0.0
            painter.save()
            for line, line_w in zip(lines, widths):
                if remaining <= 0.0:
                    break
                text = self._line_text(full_text, line)
                if not text or line_w <= 0.0:
                    continue
                frac = min(1.0, remaining / line_w)
                clip = QRectF(rect.x() + line.x(), top_y + line.y(),
                              max(1.0, line_w * frac), line.height() + 1.0)
                painter.setClipRect(clip)
                grad = QLinearGradient(float(rect.x() + line.x()), 0.0,
                                       float(rect.x() + line.x() + max(1.0, line_w)), 0.0)
                grad.setColorAt(0.0, QColor(self._accent1))
                grad.setColorAt(0.55, QColor(self._accent1))
                grad.setColorAt(1.0, QColor(self._accent2))
                painter.setPen(QPen(QBrush(grad), 1.0))
                baseline = top_y + line.y() + line.ascent()
                painter.drawText(QPointF(rect.x() + line.x(), baseline), text)
                remaining -= line_w
            painter.restore()
        painter.end()


class WaveformWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("waveform")
        self.setFixedHeight(32)
        self.phase = 0
        self._accent = QColor("#FFFFFF")
        self.timer = QTimer(self)
        self.timer.setInterval(80)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    def set_accent(self, color: QColor):
        self._accent = QColor(color) if color else QColor("#FFFFFF")
        self.update()

    def tick(self):
        self.phase = (self.phase + 1) % 1000
        self.update()

    def paintEvent(self, event):
        pa = QPainter(self)
        pa.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cy = h / 2
        bars = 39
        gap = 3.0
        bw = max(2.0, (w - gap * (bars - 1)) / bars)
        playing = False
        try:
            playing = self.window().p.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        except Exception:
            pass
        primary = QColor(self._accent)
        idle = QColor(255, 255, 255, 55)
        ph = self.phase * 0.16
        half = (bars - 1) / 2
        for i in range(bars):
            x = i * (bw + gap)
            d = abs(i - half) / half
            env = max(0.16, 1 - d * 0.85)
            wave = (0.44 + 0.56 * abs(math.sin(i * 0.65 + ph))) if playing else (0.26 + 0.22 * abs(math.sin(i * 0.55)))
            bh = max(3, h * env * wave)
            c = primary if (playing and i < bars * 0.62) else idle
            pa.setPen(QPen(c, bw, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            pa.drawLine(int(x + bw / 2), int(cy - bh / 2), int(x + bw / 2), int(cy + bh / 2))


class TrackListWidget(QListWidget):
    def startDrag(self, supportedActions):
        it = self.currentItem()
        if not it:
            return
        data = it.data(Qt.ItemDataRole.UserRole)
        mime = QMimeData()
        mime.setText("sakukelly:" + json.dumps(data, ensure_ascii=False))
        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.exec(Qt.DropAction.CopyAction)


class DropPlayerFrame(QFrame):
    dropped = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, e):
        md = e.mimeData()
        if md.hasUrls() or (md.hasText() and (md.text().startswith("sakukelly:") or md.text().startswith("rechord:"))):
            e.acceptProposedAction()
        else:
            e.ignore()

    def dropEvent(self, e):
        md = e.mimeData()
        if md.hasUrls():
            files = [u.toLocalFile() for u in md.urls() if u.isLocalFile()]
            if files:
                self.dropped.emit(("files", files))
                e.acceptProposedAction()
                return
        if md.hasText():
            txt = md.text()
            for prefix in ("sakukelly:", "rechord:"):
                if txt.startswith(prefix):
                    try:
                        self.dropped.emit(("item", json.loads(txt[len(prefix):])))
                        e.acceptProposedAction()
                        return
                    except Exception:
                        pass
        e.ignore()


class RechordPlayButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(68, 68)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._is_playing = False
        self._primary = QColor("#FFFFFF")
        self._on_primary = QColor("#000000")

    def set_theme_colors(self, accent_hex, accent2_hex):
        c = QColor(accent_hex)
        if c.isValid():
            self._primary = c
            lum = 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()
            self._on_primary = QColor("#050505") if lum > 150 else QColor("#FFFFFF")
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
            base = base.darker(118)
        elif self.underMouse():
            base = base.lighter(112)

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
        if self._is_playing:
            bar_w, bar_h, gap = 5.0, 20.0, 4.5
            y = center.y() - bar_h / 2.0
            p.drawRoundedRect(QRectF(center.x() - gap - bar_w, y, bar_w, bar_h), 2.0, 2.0)
            p.drawRoundedRect(QRectF(center.x() + gap, y, bar_w, bar_h), 2.0, 2.0)
        else:
            path = QPainterPath()
            path.moveTo(center.x() - 6.5, center.y() - 10.5)
            path.lineTo(center.x() + 11.0, center.y())
            path.lineTo(center.x() - 6.5, center.y() + 10.5)
            path.closeSubpath()
            p.fillPath(path, self._on_primary)
        p.end()


MaterialPlayButton = RechordPlayButton


class MiniFloatingPlayer(QDialog):
    """Mini reproductor compacto flotante (100% local, siempre visible)."""

    def __init__(self, main_win):
        super().__init__(main_win, Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        self.main_win = main_win
        self.setObjectName("miniPlayer")
        self.setWindowTitle("Sakukelly Music · Mini")
        self.setFixedSize(380, 118)
        self.setStyleSheet(mini_player_qss())
        lay = QHBoxLayout(self); lay.setContentsMargins(12, 12, 12, 12); lay.setSpacing(12)
        self.art = QLabel("♪"); self.art.setFixedSize(78, 78); self.art.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.art.setStyleSheet("background:#1C1C1E;border-radius:12px;font-size:24px;")
        lay.addWidget(self.art)
        col = QVBoxLayout(); col.setSpacing(4)
        self.title = QLabel("Nada reproduciéndose"); self.title.setStyleSheet("font-weight:700;font-size:13.5px;")
        self.title.setWordWrap(False)
        self.artist = QLabel("Biblioteca local"); self.artist.setStyleSheet("color:#9A9AA2;font-size:11.5px;")
        self.artist.setWordWrap(False)
        col.addWidget(self.title); col.addWidget(self.artist)
        ctr = QHBoxLayout(); ctr.setSpacing(6)
        self.prev_btn = QPushButton("⏮"); self.prev_btn.setToolTip("Anterior"); self.prev_btn.clicked.connect(main_win.prev)
        self.play_btn = QPushButton("▶"); self.play_btn.setToolTip("Reproducir / pausar"); self.play_btn.clicked.connect(main_win.toggle)
        self.next_btn = QPushButton("⏭"); self.next_btn.setToolTip("Siguiente"); self.next_btn.clicked.connect(main_win.next)
        for b in (self.prev_btn, self.play_btn, self.next_btn):
            b.setFixedHeight(32); ctr.addWidget(b)
        col.addLayout(ctr); lay.addLayout(col, 1)
        self.refresh()

    def refresh(self):
        cur = getattr(self.main_win, "local_current", None) or getattr(self.main_win, "stream_current", None) or {}
        self.title.setText(cur.get("title") or "Nada reproduciéndose")
        self.artist.setText(cur.get("artist") or "Biblioteca local")
        try:
            playing = self.main_win.p.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        except Exception:
            playing = False
        if hasattr(self, "play_btn"):
            self.play_btn.setText("⏸" if playing else "▶")
            self.play_btn.setToolTip("Pausar" if playing else "Reproducir")
