"""
twi_g2p.cli
~~~~~~~~~~~
Command-line interface for the Twi G2P toolkit.

Commands
--------
  twi-g2p convert  TEXT          Convert a Twi text string to phonemes
  twi-g2p process  FILE.csv      Add phonemes column to a CSV file
  twi-g2p hf       REPO_ID       Process a HuggingFace dataset
  twi-g2p vocab    FILE.csv      Extract phoneme vocabulary from a dataset

Examples
--------
  twi-g2p convert "papa" --format piper
  twi-g2p convert "ɛwʊɔ" --format xsampa --no-tones

  twi-g2p process data.csv --text-col sentence --format piper
  twi-g2p process data.csv --output out.csv --format vits

  twi-g2p hf username/twi-tts-data --text-col sentence --format piper --push
  twi-g2p hf username/twi-tts-data --token hf_xxx --push-to username/twi-tts-g2p

  twi-g2p vocab data.csv --text-col sentence --format piper
"""

import sys
import os
import logging
import argparse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def cmd_convert(args):
    from .converter import TwiG2P
    g2p = TwiG2P(
        output_format=args.format,
        include_tones=not args.no_tones,
        syllable_boundary=args.syllable_boundary,
    )
    result = g2p.convert(args.text)
    print(result)


def cmd_process(args):
    from .dataset import process_csv
    out = process_csv(
        input_path=args.input,
        text_col=args.text_col,
        phoneme_col=args.phoneme_col,
        output_format=args.format,
        output_path=args.output,
        delimiter="\t" if args.tsv else ",",
        include_tones=not args.no_tones,
        syllable_boundary=args.syllable_boundary,
    )
    print(f"Output written to: {out}")


def cmd_hf(args):
    from .dataset import process_hf_dataset
    token = args.token or os.environ.get("HF_TOKEN")
    ds = process_hf_dataset(
        repo_id=args.repo_id,
        text_col=args.text_col,
        phoneme_col=args.phoneme_col,
        output_format=args.format,
        split=args.split or None,
        hf_token=token,
        push=args.push,
        push_repo_id=args.push_to or None,
        include_tones=not args.no_tones,
        syllable_boundary=args.syllable_boundary,
        num_proc=args.num_proc,
    )
    print("Processing complete.")
    if not args.push:
        print("  (Pass --push to upload back to HuggingFace)")


def cmd_vocab(args):
    """Extract the unique phoneme inventory from a processed dataset."""
    from .converter import TwiG2P
    import csv

    g2p = TwiG2P(
        output_format=args.format,
        include_tones=not args.no_tones,
    )

    phoneme_set = set()
    with open(args.input, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = row.get(args.text_col, "")
            if text:
                phones = g2p.phones_for_word(text)
                phoneme_set.update(phones)

    sorted_phones = sorted(phoneme_set)
    print(f"Phoneme inventory ({len(sorted_phones)} symbols):")
    for ph in sorted_phones:
        print(f"  {ph}")

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            for ph in sorted_phones:
                f.write(ph + "\n")
        print(f"\nVocabulary saved to: {args.output}")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="twi-g2p",
        description="Asante-Twi Grapheme-to-Phoneme Converter for TTS training",
    )
    parser.add_argument(
        "--version", action="version", version="twi-g2p 0.1.0"
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # ── convert ──────────────────────────────────────────────────────────────
    p_conv = sub.add_parser("convert", help="Convert a Twi text string")
    p_conv.add_argument("text", help="Twi text to convert")
    p_conv.add_argument(
        "--format", "-f", default="piper",
        choices=["ipa", "xsampa", "piper", "vits", "espnet"],
        help="Output phoneme format (default: piper)",
    )
    p_conv.add_argument("--no-tones", action="store_true", help="Strip tone markers")
    p_conv.add_argument("--syllable-boundary", action="store_true",
                        help="Insert syllable boundary markers")
    p_conv.set_defaults(func=cmd_convert)

    # ── process ──────────────────────────────────────────────────────────────
    p_proc = sub.add_parser("process", help="Add phonemes column to a CSV file")
    p_proc.add_argument("input", help="Input CSV/TSV file path")
    p_proc.add_argument("--output", "-o", default=None,
                        help="Output file path (default: input_phonemes.csv)")
    p_proc.add_argument("--text-col", default="sentence",
                        help="Column name with Twi text (default: sentence)")
    p_proc.add_argument("--phoneme-col", default="phonemes",
                        help="Name for new phonemes column (default: phonemes)")
    p_proc.add_argument(
        "--format", "-f", default="piper",
        choices=["ipa", "xsampa", "piper", "vits", "espnet"],
    )
    p_proc.add_argument("--tsv", action="store_true", help="Input is TSV (tab-separated)")
    p_proc.add_argument("--no-tones", action="store_true")
    p_proc.add_argument("--syllable-boundary", action="store_true")
    p_proc.set_defaults(func=cmd_process)

    # ── hf ───────────────────────────────────────────────────────────────────
    p_hf = sub.add_parser("hf", help="Process a HuggingFace dataset")
    p_hf.add_argument("repo_id", help="HuggingFace dataset repo (e.g. user/dataset)")
    p_hf.add_argument("--text-col", default="sentence")
    p_hf.add_argument("--phoneme-col", default="phonemes")
    p_hf.add_argument(
        "--format", "-f", default="piper",
        choices=["ipa", "xsampa", "piper", "vits", "espnet"],
    )
    p_hf.add_argument("--split", default=None,
                      help="Specific split to process (e.g. train). Default: all")
    p_hf.add_argument("--token", default=None,
                      help="HuggingFace token (or set HF_TOKEN env var)")
    p_hf.add_argument("--push", action="store_true",
                      help="Push processed dataset back to HuggingFace")
    p_hf.add_argument("--push-to", default=None,
                      help="Target repo for push (defaults to repo_id)")
    p_hf.add_argument("--num-proc", type=int, default=1,
                      help="Parallel workers for dataset mapping (default: 1)")
    p_hf.add_argument("--no-tones", action="store_true")
    p_hf.add_argument("--syllable-boundary", action="store_true")
    p_hf.set_defaults(func=cmd_hf)

    # ── vocab ─────────────────────────────────────────────────────────────────
    p_voc = sub.add_parser("vocab", help="Extract phoneme vocabulary from a CSV")
    p_voc.add_argument("input", help="Input CSV file")
    p_voc.add_argument("--text-col", default="sentence")
    p_voc.add_argument("--output", "-o", default=None,
                       help="Save vocabulary to file (one phone per line)")
    p_voc.add_argument(
        "--format", "-f", default="piper",
        choices=["ipa", "xsampa", "piper", "vits", "espnet"],
    )
    p_voc.add_argument("--no-tones", action="store_true")
    p_voc.set_defaults(func=cmd_vocab)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
