# twi-g2p 🇬🇭

**Asante-Twi Grapheme-to-Phoneme Converter for TTS Training**

Convert written Twi text to phoneme sequences compatible with modern neural TTS systems — including [Piper](https://github.com/rhasspy/piper), [VITS/VITS2](https://github.com/jaywalnut310/vits), [ESPnet](https://github.com/espnet/espnet), and more.

Built on the Asante-Twi phone set defined in IPA and X-SAMPA from:
> Cho et al., *"A phone set of Asante-Twi defined in IPA and X-SAMPA"*, Microsoft Language Development Center / University of Ghana.

---

## Features

- 🔤 **Full Asante-Twi phoneme support** — vowels (±ATR), consonants, palatalized & labialized digraphs, approximants, tone marks
- 🎙️ **Multiple TTS output formats** — Piper `{p a p a}`, VITS space-tokens, ESPnet, raw IPA, X-SAMPA
- 📄 **CSV/TSV processing** — add a `phonemes` column to any dataset file
- 🤗 **HuggingFace Datasets integration** — pull a dataset, add phonemes, push back
- 🐼 **Pandas & Polars support** — process DataFrames directly
- ⌨️ **CLI** — `twi-g2p convert`, `twi-g2p process`, `twi-g2p hf`, `twi-g2p vocab`

---

## Installation

```bash
# Core (no extra dependencies)
pip install twi-g2p

# With HuggingFace support
pip install "twi-g2p[hf]"

# With pandas support
pip install "twi-g2p[pandas]"

# Everything
pip install "twi-g2p[all]"
```

Or install from source:

```bash
git clone https://github.com/your-org/twi-g2p
cd twi-g2p
pip install -e ".[all]"
```

---

## Quick Start

### Python API

```python
from twi_g2p import TwiG2P

# Piper-compatible output
g2p = TwiG2P(output_format="piper")
print(g2p.convert("papa"))
# → {p a p a}

print(g2p.convert("ɔkwantuni"))
# → {o k_w a n t u n i}  (traveler)

print(g2p.convert("Atifi Mframa ne Owia"))
# → {a t i f i} {m f r a m a} {n e̘} {o̘ w i̘ a}
```

```python
# VITS / VITS2 style
g2p = TwiG2P(output_format="vits")
print(g2p.convert("papa"))
# → p a p a

# Raw IPA
g2p = TwiG2P(output_format="ipa")
print(g2p.convert("kyɛ"))
# → kʲe  (give)

# X-SAMPA
g2p = TwiG2P(output_format="xsampa")
print(g2p.convert("kyɛ"))
# → k_je
```

### Process a CSV file

```python
from twi_g2p import process_csv

process_csv(
    input_path="twi_dataset.csv",
    text_col="sentence",           # column with Twi text
    phoneme_col="phonemes",        # new column to add
    output_format="piper",
    output_path="twi_dataset_g2p.csv",
)
```

Input (`twi_dataset.csv`):

| id  | sentence        | audio_file    |
|-----|-----------------|---------------|
| 1   | papa            | 0001.wav      |
| 2   | ɔkwantuni       | 0002.wav      |
| 3   | me da ase       | 0003.wav      |

Output (`twi_dataset_g2p.csv`):

| id  | sentence        | audio_file    | phonemes                        |
|-----|-----------------|---------------|---------------------------------|
| 1   | papa            | 0001.wav      | {p a p a}                       |
| 2   | ɔkwantuni       | 0002.wav      | {o kʷ a n t u n i}             |
| 3   | me da ase       | 0003.wav      | {m e̘} {d a} {a s e̘}          |

### HuggingFace Datasets

```python
from twi_g2p import process_hf_dataset
import os

# Pull dataset → add phonemes → push back
dataset = process_hf_dataset(
    repo_id="your-username/twi-tts-dataset",
    text_col="sentence",
    phoneme_col="phonemes",
    output_format="piper",
    hf_token=os.environ["HF_TOKEN"],
    push=True,
    # push_repo_id="your-username/twi-tts-dataset-g2p",  # optional different repo
)
```

Using a private dataset:

```python
dataset = process_hf_dataset(
    repo_id="your-org/private-twi-dataset",
    text_col="text",
    output_format="vits",
    split="train",                          # process only the train split
    hf_token="hf_your_token_here",
    push=False,                             # just process, don't push
)
print(dataset)
```

---

## CLI

### Convert a single text

```bash
twi-g2p convert "papa" --format piper
# → {p a p a}

twi-g2p convert "ɔkwantuni" --format ipa
# → okʷantuni

twi-g2p convert "kyɛ" --format xsampa
# → k_je

twi-g2p convert "me da ase" --format vits --no-tones
# → m e d a a s e
```

### Process a CSV file

```bash
# Basic usage
twi-g2p process data.csv --text-col sentence --format piper

# Custom output file and column name
twi-g2p process data.csv \
    --text-col text \
    --phoneme-col piper_phones \
    --format piper \
    --output data_with_phones.csv

# TSV file
twi-g2p process data.tsv --tsv --format vits

# Without tone markers
twi-g2p process data.csv --no-tones --format piper
```

### Process a HuggingFace dataset

```bash
# Process and push back (token from env var)
export HF_TOKEN=hf_your_token_here
twi-g2p hf username/twi-tts-data --format piper --push

# Process specific split, push to a different repo
twi-g2p hf username/twi-tts-data \
    --split train \
    --format vits \
    --token hf_your_token \
    --push \
    --push-to username/twi-tts-data-g2p

# Just process, no push
twi-g2p hf username/twi-tts-data --format ipa
```

### Extract phoneme vocabulary

```bash
# Print vocabulary to stdout
twi-g2p vocab data.csv --text-col sentence

# Save to file (one phone per line, for VITS phoneme_list.txt)
twi-g2p vocab data.csv --output phones.txt --format piper
```

---

## Output Formats

| Format   | Description                                       | Use With                    |
|----------|---------------------------------------------------|-----------------------------|
| `piper`  | `{p a p a}` — IPA tokens in curly braces          | Piper TTS                   |
| `vits`   | `p a p a` — space-separated IPA tokens            | VITS, VITS2, NaturalSpeech2 |
| `espnet` | `p a p a` — space-separated (same as vits)        | ESPnet, FastSpeech2         |
| `ipa`    | `papa` — concatenated IPA string                  | Custom preprocessing        |
| `xsampa` | X-SAMPA string                                    | Festival, legacy systems    |

---

## Phoneme Inventory

Based on Cho et al.'s Asante-Twi phone set:

### Vowels (ATR pairs)

| Akan Spelling | IPA [+ATR] | IPA [-ATR] | X-SAMPA [+ATR] | X-SAMPA [-ATR] |
|---------------|------------|------------|-----------------|-----------------|
| i / ɩ         | i̘         | i          | i_A             | i               |
| e / ɛ         | e̘         | e          | e_A             | e               |
| æ / a         | a̘         | a          | a_A             | a               |
| o / ɔ         | o̘         | o          | o_A             | o               |
| u / ʊ         | u̘         | u          | u_A             | u               |

### Consonants

| Category     | Grapheme(s)          | IPA          | X-SAMPA    |
|--------------|----------------------|--------------|------------|
| Stops        | p, b, t, d, k, g     | p, b, t, d, k, g | same   |
| Nasals       | m, n, ŋ              | m, n, ŋ      | m, n, N    |
| Fricatives   | f, s, h              | f, s, h      | same       |
| Liquid       | r                    | r            | r          |
| Approx.      | y, w                 | j, w         | j, w       |
| Palatalized  | ky, gy, ny, hy       | kʲ, gʲ, nʲ, hʲ | k_j, g_j, n_j, h_j |
| Labialized   | kw, nw, ŋw, hw       | kʷ, nʷ, ŋʷ, hʷ | k_w, n_w, N_w, h_w |

### Tones

| Tone  | Mark | IPA | X-SAMPA |
|-------|------|-----|---------|
| High  | ˊ    | ˊ   | _H      |
| Low   | ˋ    | ˋ   | _L      |

---

## Pandas / Polars DataFrame

```python
import pandas as pd
from twi_g2p import process_dataframe

df = pd.read_csv("data.csv")
df = process_dataframe(df, text_col="sentence", output_format="piper")
print(df[["sentence", "phonemes"]].head())
```

---

## Integration with Piper Training

Piper TTS uses IPA phonemes in the format `{token1 token2 ...}` per word.

```python
from twi_g2p import process_csv

# 1. Add phonemes to your dataset
process_csv(
    "recordings_metadata.csv",
    text_col="text",
    phoneme_col="phonemes",
    output_format="piper",
)

# 2. Extract vocabulary for config.json
# twi-g2p vocab recordings_metadata.csv --output phones.txt
```

See `examples/piper_integration.py` for a complete guide.

---

## Integration with VITS / VITS2

VITS expects a `phoneme_list.txt` and space-separated phone sequences:

```bash
# Get phoneme inventory
twi-g2p vocab data.csv --format vits --output phoneme_list.txt

# Process dataset
twi-g2p process data.csv --format vits --text-col text --phoneme-col phones
```

---

## Linguistic Background

Asante-Twi is a dialect of the Akan language spoken by ~10 million people in Ghana and Côte d'Ivoire. Key phonological features handled by this library:

- **Advanced Tongue Root (ATR)**: Akan has 10 vowels in 5 ATR pairs (±ATR). The ±ATR distinction is phonemic and critical for correct TTS output.
- **Palatalized consonants**: `ky, gy, ny, hy` → IPA `kʲ, gʲ, nʲ, hʲ`
- **Labialized consonants**: `kw, nw, ŋw, hw` → IPA `kʷ, nʷ, ŋʷ, hʷ`
- **Syllabic nasals**: Word-initial `m/n` before consonant clusters are syllabic
- **Tones**: Akan is a tone language with High `/ˊ/` and Low `/ˋ/` contrasting tones

---

## Contributing

Contributions welcome! Areas for improvement:

1. **Tone mark detection** — extend precomposed character coverage
2. **Lexicon support** — add a pronunciation dictionary for common words
3. **Phonological rules** — vowel harmony, nasal assimilation, downstep
4. **Evaluation** — compare against native speaker transcriptions
5. **Other Akan dialects** — Fante, Akuapem

```bash
git clone https://github.com/your-org/twi-g2p
cd twi-g2p
pip install -e ".[dev]"
pytest tests/
```

---

## Citation

If you use this library in research, please cite:

```bibtex
@inproceedings{cho2015asantetwi,
  title     = {A phone set of Asante-Twi defined in IPA and X-SAMPA},
  author    = {Cho, Hyong Sil and Akuamoah, Gifty and Baldewijns, Daan and
               Candeias, Sara and Chesi, Cristiano and Agyekum, Kofi and
               Sales Dias, Miguel},
  year      = {2015},
  institution = {Microsoft Language Development Center / University of Ghana},
}
```

---

## License

MIT License — see [LICENSE](LICENSE).

---

## Acknowledgements

Phone set based on the work of Cho et al. at Microsoft Language Development Center (Lisbon) and the University of Ghana (Accra). Developed in the context of building the first text-to-speech system for the Akan language.
