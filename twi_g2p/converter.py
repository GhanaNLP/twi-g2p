"""
twi_g2p.converter
~~~~~~~~~~~~~~~~~
Core Grapheme-to-Phoneme converter for Asante-Twi.

Converts Twi text (graphemes) to phoneme sequences suitable for training
neural TTS models (Piper, VITS, VITS2, ESPnet, FastSpeech2, etc.).

Usage:
    from twi_g2p import TwiG2P

    g2p = TwiG2P(output_format="piper")
    print(g2p.convert("papa"))
    # → {p a p a}
"""

import re
import unicodedata
from typing import List, Tuple, Optional

from .phoneme_rules import (
    VOWEL_IPA, VOWEL_XSAMPA,
    CONSONANT_IPA, CONSONANT_XSAMPA,
    DIGRAPH_IPA, DIGRAPH_XSAMPA,
    TONE_MARKS_IPA,
    strip_tone,
    ipa_to_piper, ipa_to_vits, ipa_to_espnet,
)

# Supported output formats
OUTPUT_FORMATS = {
    "ipa":     "Raw IPA string",
    "xsampa":  "X-SAMPA string",
    "piper":   "Piper TTS format: {p h o n e s}",
    "vits":    "VITS/VITS2 space-separated tokens",
    "espnet":  "ESPnet / FastSpeech2 space-separated phones",
}

# Characters to silently skip (punctuation that has no phonemic value)
SKIP_CHARS = set(' \t\n\r')
PUNCTUATION = set('.,;:!?()[]{}"\'-–—…')


class TwiG2P:
    """
    Grapheme-to-Phoneme converter for Asante-Twi.

    Parameters
    ----------
    output_format : str
        One of 'ipa', 'xsampa', 'piper', 'vits', 'espnet'.
        Default: 'piper'
    include_tones : bool
        Whether to include tone markers in output. Default: True
    syllable_boundary : bool
        Whether to insert syllable boundary markers '.'. Default: False
        (set True for piper/espnet to improve prosody)
    word_boundary : str or None
        Token to insert between words. Default: None (no boundary token).
        Use ' ' or '#' for VITS-style boundaries.
    """

    def __init__(
        self,
        output_format: str = "piper",
        include_tones: bool = True,
        syllable_boundary: bool = False,
        word_boundary: Optional[str] = None,
    ):
        if output_format not in OUTPUT_FORMATS:
            raise ValueError(
                f"Unknown output_format '{output_format}'. "
                f"Choose from: {list(OUTPUT_FORMATS.keys())}"
            )
        self.output_format = output_format
        self.include_tones = include_tones
        self.syllable_boundary = syllable_boundary
        self.word_boundary = word_boundary

        # Select phoneme tables based on output format
        if output_format == "xsampa":
            self._vowel_map = VOWEL_XSAMPA
            self._consonant_map = CONSONANT_XSAMPA
            self._digraph_map = DIGRAPH_XSAMPA
        else:
            # IPA is the base for piper/vits/espnet too
            self._vowel_map = VOWEL_IPA
            self._consonant_map = CONSONANT_IPA
            self._digraph_map = DIGRAPH_IPA

    # ─────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────

    def convert(self, text: str) -> str:
        """
        Convert a Twi text string to phonemes.

        Parameters
        ----------
        text : str
            Input Twi text (sentence or word).

        Returns
        -------
        str
            Phoneme string in the chosen output format.
        """
        if not isinstance(text, str) or not text.strip():
            return ""

        words = self._tokenize(text)
        converted_words = []

        for word in words:
            if not word.strip():
                continue
            phones = self._word_to_phones(word)
            if not phones:
                continue
            converted_words.append(phones)

        if not converted_words:
            return ""

        # Join words
        if self.word_boundary is not None:
            joined = f" {self.word_boundary} ".join(converted_words)
        else:
            joined = " ".join(converted_words)

        return joined

    def convert_batch(self, texts: List[str]) -> List[str]:
        """Convert a list of Twi texts to phonemes."""
        return [self.convert(t) for t in texts]

    def phones_for_word(self, word: str) -> List[str]:
        """
        Return the raw list of IPA (or X-SAMPA) phone tokens for a single word.
        Useful for building vocabulary files.
        """
        return self._graphemes_to_phone_list(word.lower().strip())

    # ─────────────────────────────────────────────────────────────────────
    # Internal helpers
    # ─────────────────────────────────────────────────────────────────────

    def _tokenize(self, text: str) -> List[str]:
        """Split text into word tokens, preserving Twi special characters."""
        # Split on whitespace; strip punctuation from edges of tokens
        raw_tokens = text.split()
        tokens = []
        for tok in raw_tokens:
            # Strip leading/trailing punctuation
            tok = tok.strip("".join(PUNCTUATION))
            if tok:
                tokens.append(tok)
        return tokens

    def _word_to_phones(self, word: str) -> str:
        """Convert a single word to its phoneme string in the target format."""
        phone_list = self._graphemes_to_phone_list(word.lower())

        if not phone_list:
            return ""

        if self.output_format == "piper":
            return ipa_to_piper(phone_list)
        elif self.output_format == "vits":
            return ipa_to_vits(phone_list)
        elif self.output_format == "espnet":
            return ipa_to_espnet(phone_list)
        else:
            # ipa or xsampa: return joined string
            return "".join(phone_list)

    def _graphemes_to_phone_list(self, word: str) -> List[str]:
        """
        Core G2P: convert a lowercase Twi word to a list of phone tokens.

        Strategy:
        1. Normalize unicode (NFC for Akan special chars).
        2. Scan left-to-right; try digraphs first, then single chars.
        3. Handle tone diacritics by appending tone marker to preceding vowel.
        4. Syllabic nasals before consonants get their own slot.
        """
        # NFC normalization keeps composed special chars like ɛ, ɔ, ɩ, ʊ intact
        word = unicodedata.normalize("NFC", word)

        phones: List[str] = []
        i = 0
        n = len(word)

        while i < n:
            # ── Try 3-char digraphs (e.g. ŋw could be 2 chars in NFC) ───────
            if i + 2 <= n:
                tri = word[i:i+2]
                if tri in self._digraph_map:
                    phones.append(self._digraph_map[tri])
                    i += 2
                    continue

            # ── Try 2-char digraphs ──────────────────────────────────────────
            if i + 1 < n:
                bi = word[i:i+2]
                if bi in self._digraph_map:
                    phones.append(self._digraph_map[bi])
                    i += 2
                    continue

            # ── Single character ─────────────────────────────────────────────
            ch = word[i]

            # Skip spaces and punctuation
            if ch in SKIP_CHARS or ch in PUNCTUATION:
                if self.syllable_boundary and phones and phones[-1] != ".":
                    phones.append(".")
                i += 1
                continue

            # Handle tone diacritics on vowel characters
            base, tone = strip_tone(ch)

            if base in self._vowel_map:
                phone = self._vowel_map[base]
                if self.include_tones and tone:
                    phone = phone + tone
                phones.append(phone)

            elif base in self._consonant_map:
                phones.append(self._consonant_map[base])

            elif ch == ".":
                # Explicit syllable boundary in text
                if self.syllable_boundary:
                    phones.append(".")

            else:
                # Unknown character — keep as-is with a warning marker
                # (allows graceful degradation for unseen chars)
                phones.append(ch)

            i += 1

        # ── Post-processing ─────────────────────────────────────────────────
        # Identify syllabic nasals: word-initial 'm' or 'n' before consonant
        phones = self._handle_syllabic_nasals(phones)

        return phones

    def _handle_syllabic_nasals(self, phones: List[str]) -> List[str]:
        """
        In Asante-Twi, a nasal consonant at the start of a word (or syllable)
        that is immediately followed by another consonant is syllabic.
        We mark syllabic nasals with a syllabicity diacritic (IPA: ̩ )
        or leave plain for simpler TTS models.
        """
        # Simple heuristic: word-initial nasal before consonant cluster
        NASALS = {"m", "n", "ŋ", "m", "n"}
        ALL_VOWELS = set(self._vowel_map.values()) | set(VOWEL_IPA.values())

        result = []
        for idx, ph in enumerate(phones):
            # If this phone is a nasal and the next is NOT a vowel → syllabic
            if ph in NASALS and idx + 1 < len(phones):
                next_ph = phones[idx + 1]
                is_vowel = any(next_ph.startswith(v) for v in ALL_VOWELS)
                if not is_vowel:
                    # Syllabic nasal — append syllabicity marker for IPA
                    if self.output_format not in ("xsampa",):
                        result.append(ph + "\u0329")  # combining vertical line below
                    else:
                        result.append(ph + "=")  # X-SAMPA syllabic marker
                    continue
            result.append(ph)
        return result
