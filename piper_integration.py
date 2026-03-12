"""
examples/piper_integration.py
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
How to prepare a Twi dataset specifically for training a Piper TTS voice.

Piper training expects a CSV (or similar) with columns:
    audio_file | text | phonemes

Where phonemes are IPA tokens wrapped in curly braces: {p a p a}

See: https://github.com/rhasspy/piper/blob/master/TRAINING.md
"""

import csv
import os
from pathlib import Path
from twi_g2p import TwiG2P, process_csv

# ─── Step 1: convert your dataset CSV ────────────────────────────────────────

# Assuming your dataset looks like:
# audio_file,text
# twi_0001.wav,papa
# twi_0002.wav,ɔkwantuni

process_csv(
    input_path="your_twi_dataset.csv",
    text_col="text",               # column with Twi sentences
    phoneme_col="phonemes",        # will be added
    output_format="piper",         # {p h o n e s}
    output_path="piper_ready.csv",
    include_tones=True,
    syllable_boundary=False,       # Piper handles prosody; keep False
)

# ─── Step 2: build the phoneme config for Piper ──────────────────────────────
# Piper needs a config.json with the phoneme set.
# Extract your inventory:

import json
from twi_g2p import TwiG2P

g2p = TwiG2P(output_format="piper")

# All Asante-Twi phones used in IPA mode
ASANTE_TWI_PHONES_IPA = [
    # Vowels [+ATR]
    "i̘", "e̘", "a̘", "o̘", "u̘",
    # Vowels [-ATR]
    "i", "e", "a", "o", "u",
    # Consonants
    "p", "b", "m", "f", "t", "d", "n", "s", "r", "k", "g", "ŋ", "h",
    # Palatalized
    "kʲ", "gʲ", "nʲ", "hʲ",
    # Labialized
    "kʷ", "nʷ", "ŋʷ", "hʷ",
    # Approximants
    "j", "w",
    # Tone markers (if used)
    "_H", "_L",
    # Syllable boundary
    ".",
    # Special tokens
    "_", "~",  # padding/silence
]

# Piper phoneme_id_map: phone → integer ID (0 = pad)
phoneme_id_map = {"_": [0]}
for idx, phone in enumerate(ASANTE_TWI_PHONES_IPA, start=1):
    phoneme_id_map[phone] = [idx]

piper_config_snippet = {
    "phoneme_type": "espeak",
    "espeak": {
        "voice": "tw"  # Twi espeak voice code if available
    },
    "phoneme_id_map": phoneme_id_map,
    "language": {
        "code": "tw",
        "family": "akan",
        "region": "GH",
        "name_native": "Twi",
        "name_english": "Twi",
        "country_english": "Ghana",
    }
}

print("Piper phoneme_id_map snippet:")
print(json.dumps(piper_config_snippet, ensure_ascii=False, indent=2)[:500])
print("...")
print("\nSave this as part of your Piper config.json")
