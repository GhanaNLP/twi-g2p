"""
examples/basic_usage.py
~~~~~~~~~~~~~~~~~~~~~~~
Demonstrates common usage patterns for the twi-g2p library.
"""

from twi_g2p import TwiG2P, process_csv

# ─────────────────────────────────────────────────────────────────────────────
# 1. Single word / sentence conversion
# ─────────────────────────────────────────────────────────────────────────────

print("=" * 60)
print("1. Single word conversion")
print("=" * 60)

words = ["papa", "osikani", "ɔkwantuni", "kyɛ", "nyansa", "nwoma", "butubutu"]

for fmt in ["piper", "vits", "espnet", "ipa", "xsampa"]:
    g2p = TwiG2P(output_format=fmt)
    print(f"\nFormat: {fmt}")
    for word in words[:4]:
        print(f"  {word:15s} → {g2p.convert(word)}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. Sentence conversion
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("2. Sentence conversion (Piper format)")
print("=" * 60)

g2p_piper = TwiG2P(output_format="piper", include_tones=True)

sentences = [
    "Atifi Mframa ne Owia gyee akyinnye",
    "ɔkwantuni bi a ɔde ntoma duruduru akata ne ho",
    "me da ase",
    "akwaaba",
]

for sent in sentences:
    phonemes = g2p_piper.convert(sent)
    print(f"\n  Input:    {sent}")
    print(f"  Phonemes: {phonemes}")

# ─────────────────────────────────────────────────────────────────────────────
# 3. Batch conversion
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("3. Batch conversion")
print("=" * 60)

g2p = TwiG2P(output_format="vits")
texts = ["papa", "mama", "ɔkwantuni", "nyansa"]
results = g2p.convert_batch(texts)
for text, result in zip(texts, results):
    print(f"  {text:15s} → {result}")

# ─────────────────────────────────────────────────────────────────────────────
# 4. Process a CSV file
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("4. Process CSV file")
print("=" * 60)

output_file = process_csv(
    input_path="sample_twi.csv",
    text_col="sentence",
    phoneme_col="phonemes_piper",
    output_format="piper",
    output_path="sample_twi_with_phonemes.csv",
)
print(f"  Output: {output_file}")

# ─────────────────────────────────────────────────────────────────────────────
# 5. Multiple formats in one CSV (for multi-model training)
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("5. Multiple format output")
print("=" * 60)

import csv

rows = [
    {"sentence": "papa", "english": "good"},
    {"sentence": "ɔkwantuni", "english": "traveler"},
    {"sentence": "nyansa", "english": "wisdom"},
]

converters = {
    "phonemes_piper":  TwiG2P(output_format="piper"),
    "phonemes_ipa":    TwiG2P(output_format="ipa"),
    "phonemes_xsampa": TwiG2P(output_format="xsampa"),
    "phonemes_vits":   TwiG2P(output_format="vits"),
}

for row in rows:
    print(f"\n  Word: {row['sentence']}")
    for col, g2p in converters.items():
        print(f"    {col:20s}: {g2p.convert(row['sentence'])}")

# ─────────────────────────────────────────────────────────────────────────────
# 6. HuggingFace dataset (dry run example — won't actually pull)
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("6. HuggingFace dataset (example — needs datasets installed)")
print("=" * 60)

print("""
  from twi_g2p import process_hf_dataset
  import os

  dataset = process_hf_dataset(
      repo_id="your-username/twi-tts-data",
      text_col="sentence",
      phoneme_col="phonemes",
      output_format="piper",
      hf_token=os.environ["HF_TOKEN"],
      push=True,                          # push processed dataset back
      push_repo_id="your-username/twi-tts-data-g2p",  # optional different repo
  )
  print(dataset)
""")

print("Done.")
