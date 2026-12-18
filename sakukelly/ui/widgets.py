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
    QColor, QPainter, QPainterPath, QPen, QBrush,
    QLinearGradient, QRadialGradient, QConicalGradient, QDrag, QPixmap, QImage,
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
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setObjectName("lyricLine")
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._progress = 0.0
        self._is_active = False
        self._accent1 = "#FFFFFF"
        self._accent2 = "#D1D1D6"
        self._dim_color = QColor(200, 200, 210, 145)

    def set_active_progress(self, is_active, progress=0.0, accent1="#FFFFFF", accent2="#D1D1D6", dim_color="rgba(200,200,210,0.58)"):
        changed = (self._is_active != is_active or abs(self._progress - progress) > 0.012)
        self._is_active = is_active
        self._progress = max(0.0, min(1.0, progress)) if is_active else 0.0
        self._accent1 = accent1
        self._accent2 = accent2
        if isinstance(dim_color, QColor):
            self._dim_color = dim_color
        elif isinstance(dim_color, str):
            m = re.search(r"rgba\((\d+),(\d+),(\d+),([\d.]+)\)", dim_color.replace(" ", ""))
            if m:
                self._dim_color = QColor(int(m.group(1)), int(m.group(2)), int(m.group(3)), int(float(m.group(4)) * 255))
            else:
                self._dim_color = QColor(200, 200, 210, 145)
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
        painter.setFont(self.font())
        painter.setPen(self._dim_color)
        painter.drawText(rect, text_flags, self.text())
        if self._progress > 0.0:
            fill_w = max(1, int(rect.width() * self._progress))
            painter.setClipRect(QRect(rect.x(), rect.y(), fill_w, rect.height()))
            grad = QLinearGradient(float(rect.x()), 0.0, float(rect.x() + rect.width()), 0.0)
            grad.setColorAt(0.0, QColor(self._accent1 or "#FFFFFF"))
            grad.setColorAt(1.0, QColor(self._accent2 or "#D1D1D6"))
            painter.setPen(QPen(QBrush(grad), 1.0))
            painter.drawText(rect, text_flags, self.text())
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
        self.setFixedSize(360, 118)
        self.setStyleSheet(mini_player_qss())
        lay = QHBoxLayout(self); lay.setContentsMargins(12, 12, 12, 12); lay.setSpacing(12)
        self.art = QLabel("♪"); self.art.setFixedSize(78, 78); self.art.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.art.setStyleSheet("background:#1C1C1E;border-radius:12px;font-size:24px;")
        lay.addWidget(self.art)
        col = QVBoxLayout(); col.setSpacing(4)
        self.title = QLabel("Nada reproduciéndose"); self.title.setStyleSheet("font-weight:700;font-size:13.5px;")
        self.artist = QLabel("Biblioteca local"); self.artist.setStyleSheet("color:#9A9AA2;font-size:11.5px;")
        col.addWidget(self.title); col.addWidget(self.artist)
        ctr = QHBoxLayout(); ctr.setSpacing(6)
        bp = QPushButton("⏮"); bp.clicked.connect(main_win.prev)
        bt = QPushButton("⏯"); bt.clicked.connect(main_win.toggle)
        bn = QPushButton("⏭"); bn.clicked.connect(main_win.next)
        for b in (bp, bt, bn):
            b.setFixedHeight(32); ctr.addWidget(b)
        col.addLayout(ctr); lay.addLayout(col, 1)
        self.refresh()

    def refresh(self):
        cur = getattr(self.main_win, "local_current", None) or {}
        self.title.setText(cur.get("title") or "Nada reproduciéndose")
        self.artist.setText(cur.get("artist") or "Biblioteca local")
