"""
Asante-Twi Grapheme-to-Phoneme Rules
Based on: "A phone set of Asante-Twi defined in IPA and X-SAMPA"
(Cho et al., Microsoft Language Development Center / University of Ghana)

Supports output formats:
- IPA (International Phonetic Alphabet)
- X-SAMPA
- Piper/espeak-ng compatible (uses IPA internally)
- VITS/VITS2 compatible (uses IPA or custom symbol set)
"""

# ─────────────────────────────────────────────────────────────────────────────
# Phoneme mapping tables
# ─────────────────────────────────────────────────────────────────────────────

# Maps Akan alphabet letters → IPA phones
# Vowels (ATR pairs)
VOWEL_IPA = {
    # [+ATR] vowels (written with base letter in Akan Unified Orthography)
    "i":  "i̘",   # high front +ATR
    "e":  "e̘",   # mid front +ATR
    "æ":  "a̘",   # low central +ATR  (written æ in some texts)
    "a":  "a",    # low central -ATR
    "o":  "o̘",   # mid back +ATR
    "u":  "u̘",   # high back +ATR
    # [-ATR] vowels (written with special characters)
    "ɩ":  "i",    # high front -ATR
    "ɛ":  "e",    # mid front -ATR
    "ɔ":  "o",    # mid back -ATR
    "ʊ":  "u",    # high back -ATR
}

# Maps Akan alphabet letters → X-SAMPA
VOWEL_XSAMPA = {
    "i":  "i_A",
    "e":  "e_A",
    "æ":  "a_A",
    "a":  "a",
    "o":  "o_A",
    "u":  "u_A",
    "ɩ":  "i",
    "ɛ":  "e",
    "ɔ":  "o",
    "ʊ":  "u",
}

# Simple consonant mappings (grapheme → IPA, same symbol or direct map)
CONSONANT_IPA = {
    "p": "p",
    "b": "b",
    "m": "m",
    "f": "f",
    "t": "t",
    "d": "d",
    "n": "n",
    "s": "s",
    "r": "r",
    "k": "k",
    "g": "g",
    "ŋ": "ŋ",
    "h": "h",
    "w": "w",
    "y": "j",   # Akan 'y' → IPA /j/
    "ʥ": "dʑ",  # palatal affricate
}

CONSONANT_XSAMPA = {
    "p": "p",
    "b": "b",
    "m": "m",
    "f": "f",
    "t": "t",
    "d": "d",
    "n": "n",
    "s": "s",
    "r": "r",
    "k": "k",
    "g": "g",
    "ŋ": "N",
    "h": "h",
    "w": "w",
    "y": "j",
    "ʥ": "dZ",
}

# Digraphs and multi-character sequences — must be checked BEFORE single chars
# Order matters: longer sequences first
DIGRAPH_IPA = {
    # Palatalized
    "ky": "kʲ",
    "gy": "gʲ",
    "ny": "nʲ",
    "hy": "hʲ",
    # Labialized
    "kw": "kʷ",
    "nw": "nʷ",
    "ŋw": "ŋʷ",
    "hw": "hʷ",
    # Nasal cluster (syllabic nasal before consonant)
    "nk": "ŋk",
    "nt": "nt",
    "mp": "mp",
    "nd": "nd",
}

DIGRAPH_XSAMPA = {
    "ky": "k_j",
    "gy": "g_j",
    "ny": "n_j",
    "hy": "h_j",
    "kw": "k_w",
    "nw": "n_w",
    "ŋw": "N_w",
    "hw": "h_w",
    "nk": "Nk",
    "nt": "nt",
    "mp": "mp",
    "nd": "nd",
}

# ─────────────────────────────────────────────────────────────────────────────
# Tone diacritic handling
# ─────────────────────────────────────────────────────────────────────────────

# Unicode combining diacritics that represent tone marks in Twi
TONE_MARKS_IPA = {
    "\u0301": "_H",   # combining acute  ́  → high tone
    "\u0300": "_L",   # combining grave  ̀  → low tone
    "\u0302": "_R",   # combining circumflex → rising (sometimes used)
}

# Precomposed characters with tones (common in digital Twi text)
# Maps precomposed → (base_char, tone_xsampa)
import unicodedata

def strip_tone(char):
    """Return (base_vowel, tone_xsampa_suffix | None)."""
    nfd = unicodedata.normalize("NFD", char)
    base = ""
    tone = None
    for c in nfd:
        if c in TONE_MARKS_IPA:
            tone = TONE_MARKS_IPA[c]
        else:
            base += c
    return base, tone

# ─────────────────────────────────────────────────────────────────────────────
# Piper / espeak-ng phoneme set
# Piper uses IPA enclosed in { } for each word, space-separated phones
# ─────────────────────────────────────────────────────────────────────────────

def ipa_to_piper(ipa_sequence):
    """
    Convert a list of IPA phones to Piper TTS format.
    Piper expects space-separated IPA symbols inside curly braces: {p a p a}
    Syllable boundary '.' is kept; tone markers appended to preceding vowel.
    """
    return "{" + " ".join(ipa_sequence) + "}"

# ─────────────────────────────────────────────────────────────────────────────
# VITS / VITS2 phoneme set
# VITS uses a flat list of phoneme tokens (one per character/phoneme)
# We output as space-separated string by default
# ─────────────────────────────────────────────────────────────────────────────

def ipa_to_vits(ipa_sequence):
    """
    Convert IPA phone list to VITS-style space-separated token string.
    Suitable for building a VITS phoneme vocabulary.
    """
    return " ".join(ipa_sequence)

# ─────────────────────────────────────────────────────────────────────────────
# ESPnet / FastSpeech2 format
# ESPnet uses space-separated phones per utterance
# ─────────────────────────────────────────────────────────────────────────────

def ipa_to_espnet(ipa_sequence):
    """Space-separated IPA phones, espnet/fastspeech2 style."""
    return " ".join(ipa_sequence)
