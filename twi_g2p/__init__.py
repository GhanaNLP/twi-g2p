"""
twi-g2p: Asante-Twi Grapheme-to-Phoneme Converter for TTS Training
====================================================================

Converts Twi text to phonemes compatible with neural TTS systems:
  - Piper TTS
  - VITS / VITS2
  - ESPnet / FastSpeech2
  - Raw IPA or X-SAMPA

Based on the Asante-Twi phone set defined in:
  "A phone set of Asante-Twi defined in IPA and X-SAMPA"
  Cho et al., Microsoft Language Development Center / University of Ghana

Quick start:
    from twi_g2p import TwiG2P

    g2p = TwiG2P(output_format="piper")
    print(g2p.convert("papa"))   # → {p a p a}
    print(g2p.convert("ɔkwantuni"))  # → {o k_w a n t u n i}
"""

from .converter import TwiG2P, OUTPUT_FORMATS
from .dataset import process_csv, process_hf_dataset, process_dataframe

__version__ = "0.1.0"
__author__ = "Twi G2P Contributors"
__all__ = [
    "TwiG2P",
    "OUTPUT_FORMATS",
    "process_csv",
    "process_hf_dataset",
    "process_dataframe",
]
