"""Backend DSP (ecualizador) vía PipeWire/PulseAudio + LADSPA."""
import shutil, subprocess
from pathlib import Path

class DSPBackend:
    """Ecualización DSP real mediante PipeWire/PulseAudio.
    Crea un sink virtual LADSPA y enruta Sakukelly hacia él cuando el sistema
    dispone de module-ladspa-sink y del plugin mbeq_1197.so.
    """
    def __init__(self):
        self.module_id=None
        self.sink_name="sakukelly_eq"
        self.available=False
        self.pactl=shutil.which("pactl")
        self.plugin=self._find_plugin()
        self.available=bool(self.pactl and self.plugin)

    def _find_plugin(self):
        candidates=[
            "/usr/lib/ladspa/mbeq_1197.so",
            "/usr/lib/x86_64-linux-gnu/ladspa/mbeq_1197.so",
            "/usr/lib/aarch64-linux-gnu/ladspa/mbeq_1197.so",
        ]
        return next((x for x in candidates if Path(x).exists()), None)

    def _run(self,*args):
        try:
            return subprocess.run([self.pactl,*args],capture_output=True,text=True,timeout=4)
        except Exception:
            return None

    def unload(self):
        if self.module_id:
            self._run("unload-module",str(self.module_id))
            self.module_id=None

    def apply(self, bands):
        if not self.available:
            return False, "DSP no disponible"
        self.unload()
        # mbeq usa 15 bandas. Interpolamos las 8 del mockup a sus centros.
        src=[60,150,400,1000,2400,6000,12000,16000]
        dst=[50,100,156,220,311,440,622,880,1250,1750,2500,3500,5000,10000,20000]
        def interp(x):
            if x<=src[0]: return bands[0]
            if x>=src[-1]: return bands[-1]
            for i in range(len(src)-1):
                if src[i]<=x<=src[i+1]:
                    a=(x-src[i])/(src[i+1]-src[i])
                    return bands[i]*(1-a)+bands[i+1]*a
            return 0
        # LADSPA mbeq recibe ganancias lineales aproximadas por banda.
        vals=[10**(interp(x)/20.0) for x in dst]
        control=",".join(f"{v:.4f}" for v in vals)
        default_sink=self._run("get-default-sink")
        master=default_sink.stdout.strip() if default_sink and default_sink.returncode==0 else ""
        args=["load-module","module-ladspa-sink",
              f"sink_name={self.sink_name}",
              f"plugin={Path(self.plugin).stem}",
              "label=mbeq",
              f"control={control}"]
        if master: args.append(f"master={master}")
        r=self._run(*args)
        if not r or r.returncode!=0:
            return False, (r.stderr.strip() if r else "No se pudo cargar LADSPA")
        self.module_id=r.stdout.strip()
        return True, self.sink_name


class SkipSilenceProcessor:
    """Detector y procesador de salto de silencios (Skip Silence).

    Permite omitir automáticamente zonas mudas o pausas muertas al inicio o
    final de las pistas de audio para una reproducción fluida y continua.
    """
    def __init__(self, enabled=False, threshold_db=-50.0):
        self.enabled = bool(enabled)
        self.threshold_db = float(threshold_db)
        self._cache = {}  # path -> start_ms

    def detect_leading_silence(self, file_path):
        """Detecta la posición en ms donde comienza el audio audible usando ffmpeg."""
        if not self.enabled:
            return 0
        path_str = str(file_path)
        if path_str in self._cache:
            return self._cache[path_str]

        ffmpeg = shutil.which("ffmpeg") or "/usr/bin/ffmpeg"
        if not Path(path_str).exists() or not shutil.which("ffmpeg"):
            return 0

        cmd = [
            ffmpeg, "-hide_banner", "-i", path_str,
            "-af", f"silencedetect=noise={self.threshold_db}dB:d=0.3",
            "-t", "15",  # Solo analizar los primeros 15s para ser instantáneo
            "-f", "null", "-"
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
            # Buscar silence_end: 1.234
            import re
            m = re.search(r"silence_end:\s*([0-9.]+)", res.stderr or "")
            if m:
                silence_end_sec = float(m.group(1))
                ms = int(silence_end_sec * 1000)
                self._cache[path_str] = ms
                return ms
        except Exception:
            pass
        self._cache[path_str] = 0
        return 0


class TempoPitchProcessor:
    """Controlador de Tempo (velocidad) y Tono (Pitch).

    - Tempo (v6.6.0): Rango 0.5x a 2.0x, aplicado directamente al motor de audio.
    - Pitch (v1.1): Estructura y hueco arquitectónico en el pipeline preparado
      para la futura integración con librerías nativas de pitch-shifting (rubberband).
    """
    def __init__(self, default_tempo=1.0):
        self._tempo = max(0.5, min(2.0, float(default_tempo)))
        self._pitch = 0.0  # semitonos (-12 a +12)

    @property
    def tempo(self):
        return self._tempo

    def set_tempo(self, rate):
        """Establece la velocidad de reproducción entre 0.5x y 2.0x."""
        self._tempo = max(0.5, min(2.0, round(float(rate), 2)))
        return self._tempo

    @property
    def pitch(self):
        return self._pitch

    def set_pitch(self, semitones):
        """Hueco arquitectónico en el pipeline para Tono / Pitch shift.
        Reservado oficialmente para la versión v1.1.
        """
        self._pitch = max(-12.0, min(12.0, float(semitones)))
        # TODO (v1.1): Enrutar hacia módulo de escalado LADSPA pitch o plugin rubberband
        return self._pitch


