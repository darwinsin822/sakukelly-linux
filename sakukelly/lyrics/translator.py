"""Traductor de letras offline para Sakukelly impulsado por Argos Translate.

Carga perezosa (lazy loading): no importa ni carga modelos neuronales hasta
que el usuario solicite explícitamente traducir una letra.
Preserva con exactitud matemática las marcas de tiempo LRC [mm:ss.xx] para
mantener la sincronización del karaoke intacta.
"""
import re

_ARGOS_CHECKED = False
_ARGOS_AVAILABLE = False
_ARGOS_MODULE = None


def is_argos_available():
    """Comprueba de forma rápida si argostranslate está instalado."""
    global _ARGOS_CHECKED, _ARGOS_AVAILABLE
    if not _ARGOS_CHECKED:
        try:
            import argostranslate
            _ARGOS_AVAILABLE = True
        except ImportError:
            _ARGOS_AVAILABLE = False
        _ARGOS_CHECKED = True
    return _ARGOS_AVAILABLE


class ArgosLyricsTranslator:
    """Gestor de traducción offline de letras sincronizadas."""

    def __init__(self, from_code="en", to_code="es"):
        self.from_code = from_code
        self.to_code = to_code
        self._translation_cache = {}  # text_hash -> translated_text
        self._engine = None

    def _ensure_engine(self):
        """Inicializa el motor de Argos Translate solo bajo demanda (lazy load)."""
        if self._engine:
            return self._engine

        if not is_argos_available():
            raise RuntimeError("Argos Translate no está instalado. Instálalo con 'pip install argostranslate'.")

        import argostranslate.translate
        installed_langs = argostranslate.translate.get_installed_languages()
        from_lang = next((l for l in installed_langs if l.code == self.from_code), None)
        to_lang = next((l for l in installed_langs if l.code == self.to_code), None)

        if not from_lang or not to_lang:
            # Si no hay paquete específico de pares, intentar búsqueda inversa o genérica
            return None

        self._engine = from_lang.get_translation(to_lang)
        return self._engine

    def is_available(self):
        """Comprueba si el motor de traducción está disponible."""
        return is_argos_available()

    def translate_phrase(self, text):
        """Traduce una frase o verso individual."""
        clean = (text or "").strip()
        if not clean or clean in ("♪", "♫", "---"):
            return clean

        if clean in self._translation_cache:
            return self._translation_cache[clean]

        try:
            engine = self._ensure_engine()
            if not engine:
                # Motor de respaldo o sin paquete instalado
                return clean
            translated = engine.translate(clean)
            self._translation_cache[clean] = translated
            return translated
        except Exception:
            return clean

    def translate_lrc_lines(self, parsed_lines, bilingual=False):
        """Traduce una lista ordenada de tuplas (timestamp_sec, texto).
        Preserva exactamente el timestamp_sec de cada verso.
        """
        if not parsed_lines:
            return []

        out = []
        for ts, line in parsed_lines:
            if line in ("♪", "♫", ""):
                out.append((ts, line))
                continue
            translated = self.translate_phrase(line)
            if bilingual and translated != line:
                result_text = f"{line}\n({translated})"
            else:
                result_text = translated
            out.append((ts, result_text))
        return out

    def translate_plain_text(self, text, bilingual=False):
        """Traduce una letra sin sincronización, verso a verso."""
        if not text:
            return ""
        out = []
        for line in text.splitlines():
            if not line.strip():
                out.append(line)
                continue
            translated = self.translate_phrase(line)
            if bilingual and translated != line and translated:
                out.append(f"{line}  —  {translated}")
            else:
                out.append(translated or line)
        return "\n".join(out)

    def translate_lrc_text(self, lrc_text, bilingual=False):
        """Traduce una cadena en formato .lrc completo preservando todos los tags [mm:ss.xx]."""
        if not lrc_text:
            return ""

        tag_re = re.compile(r"(\[\d{1,3}:\d{2}(?:[.:]\d{1,3})?\])")
        translated_lines = []

        for line in lrc_text.splitlines():
            tags = tag_re.findall(line)
            if not tags:
                translated_lines.append(line)
                continue
            content = tag_re.sub("", line).strip()
            translated = self.translate_phrase(content)
            tag_prefix = "".join(tags)
            if bilingual and translated != content:
                translated_lines.append(f"{tag_prefix} {content} / {translated}")
            else:
                translated_lines.append(f"{tag_prefix} {translated}")

        return "\n".join(translated_lines)


_TRANSLATOR_INSTANCE = None


def get_lyrics_translator(from_code="en", to_code="es"):
    """Devuelve una instancia compartida del traductor de letras."""
    global _TRANSLATOR_INSTANCE
    if (
        _TRANSLATOR_INSTANCE is None
        or _TRANSLATOR_INSTANCE.from_code != from_code
        or _TRANSLATOR_INSTANCE.to_code != to_code
    ):
        _TRANSLATOR_INSTANCE = ArgosLyricsTranslator(from_code, to_code)
    return _TRANSLATOR_INSTANCE

