"""
twi_g2p.dataset
~~~~~~~~~~~~~~~
Dataset processing utilities for adding Twi phoneme columns to:
  - Local CSV / TSV files
  - Hugging Face datasets (pull → add phonemes → push back)

Usage (CLI):
    twi-g2p process --input data.csv --text-col sentence --format piper

Usage (Python):
    from twi_g2p.dataset import process_csv, process_hf_dataset

    # Local CSV
    process_csv("data.csv", text_col="sentence", output_format="piper")

    # HuggingFace
    process_hf_dataset(
        repo_id="my-org/twi-tts",
        text_col="sentence",
        output_format="piper",
        hf_token="hf_...",
        push=True,
    )
"""

import os
import sys
import csv
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# CSV / TSV processing
# ─────────────────────────────────────────────────────────────────────────────

def process_csv(
    input_path: str,
    text_col: str = "sentence",
    phoneme_col: str = "phonemes",
    output_format: str = "piper",
    output_path: Optional[str] = None,
    delimiter: str = ",",
    include_tones: bool = True,
    syllable_boundary: bool = False,
    batch_size: int = 1000,
    **g2p_kwargs,
) -> str:
    """
    Read a CSV file, add a phoneme column, and write to output.

    Parameters
    ----------
    input_path : str
        Path to input CSV/TSV file.
    text_col : str
        Name of the column containing Twi text. Default: 'sentence'
    phoneme_col : str
        Name for the new phonemes column. Default: 'phonemes'
    output_format : str
        Phoneme output format: 'ipa', 'xsampa', 'piper', 'vits', 'espnet'.
    output_path : str, optional
        Output CSV path. Defaults to input_path with '_phonemes' suffix.
    delimiter : str
        CSV delimiter. Default: ','
    include_tones : bool
        Include tone markers. Default: True
    syllable_boundary : bool
        Insert syllable boundaries. Default: False
    batch_size : int
        Rows to process per batch (for progress logging). Default: 1000

    Returns
    -------
    str
        Path to the output file.
    """
    from .converter import TwiG2P

    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if output_path is None:
        output_path = input_path.parent / (input_path.stem + "_phonemes" + input_path.suffix)
    output_path = Path(output_path)

    g2p = TwiG2P(
        output_format=output_format,
        include_tones=include_tones,
        syllable_boundary=syllable_boundary,
        **g2p_kwargs,
    )

    logger.info(f"Processing CSV: {input_path}")
    logger.info(f"Text column: '{text_col}' | Phoneme column: '{phoneme_col}'")
    logger.info(f"Output format: {output_format}")

    with open(input_path, "r", encoding="utf-8", newline="") as infile, \
         open(output_path, "w", encoding="utf-8", newline="") as outfile:

        reader = csv.DictReader(infile, delimiter=delimiter)

        if text_col not in (reader.fieldnames or []):
            raise ValueError(
                f"Column '{text_col}' not found in CSV. "
                f"Available columns: {reader.fieldnames}"
            )

        # Add phoneme column to fieldnames
        fieldnames = list(reader.fieldnames) + [phoneme_col]
        writer = csv.DictWriter(outfile, fieldnames=fieldnames, delimiter=delimiter)
        writer.writeheader()

        total = 0
        for i, row in enumerate(reader, 1):
            text = row.get(text_col, "")
            row[phoneme_col] = g2p.convert(text) if text else ""
            writer.writerow(row)
            total = i
            if i % batch_size == 0:
                logger.info(f"  Processed {i} rows...")

    logger.info(f"Done. {total} rows processed → {output_path}")
    return str(output_path)


# ─────────────────────────────────────────────────────────────────────────────
# Hugging Face dataset processing
# ─────────────────────────────────────────────────────────────────────────────

def process_hf_dataset(
    repo_id: str,
    text_col: str = "sentence",
    phoneme_col: str = "phonemes",
    output_format: str = "piper",
    split: Optional[str] = None,
    hf_token: Optional[str] = None,
    push: bool = False,
    push_repo_id: Optional[str] = None,
    include_tones: bool = True,
    syllable_boundary: bool = False,
    num_proc: int = 1,
    batch_size: int = 1000,
    **g2p_kwargs,
):
    """
    Load a Hugging Face dataset, add a phoneme column, optionally push back.

    Parameters
    ----------
    repo_id : str
        HuggingFace dataset repo ID (e.g. 'username/twi-tts-data').
    text_col : str
        Name of the text column. Default: 'sentence'
    phoneme_col : str
        Name for the new phonemes column. Default: 'phonemes'
    output_format : str
        Phoneme output format: 'ipa', 'xsampa', 'piper', 'vits', 'espnet'.
    split : str, optional
        Dataset split to process (e.g. 'train'). None = process all splits.
    hf_token : str, optional
        Hugging Face API token (needed for private repos or pushing).
        Can also be set via HF_TOKEN environment variable.
    push : bool
        If True, push processed dataset back to HuggingFace. Default: False
    push_repo_id : str, optional
        Repo to push to. Defaults to repo_id.
    include_tones : bool
        Include tone markers. Default: True
    syllable_boundary : bool
        Insert syllable boundaries. Default: False
    num_proc : int
        Number of processes for parallel mapping. Default: 1

    Returns
    -------
    datasets.DatasetDict or datasets.Dataset
        The processed dataset.
    """
    try:
        from datasets import load_dataset, DatasetDict
    except ImportError:
        raise ImportError(
            "The 'datasets' package is required for HuggingFace support.\n"
            "Install it with: pip install datasets"
        )

    from .converter import TwiG2P

    # Resolve token
    token = hf_token or os.environ.get("HF_TOKEN")
    if token:
        logger.info("HuggingFace token provided.")

    logger.info(f"Loading dataset: {repo_id}" + (f" (split={split})" if split else ""))
    dataset = load_dataset(repo_id, split=split, token=token)

    g2p = TwiG2P(
        output_format=output_format,
        include_tones=include_tones,
        syllable_boundary=syllable_boundary,
        **g2p_kwargs,
    )

    def _add_phonemes(batch):
        texts = batch[text_col]
        batch[phoneme_col] = g2p.convert_batch(texts)
        return batch

    logger.info(f"Adding '{phoneme_col}' column (format={output_format})...")

    if isinstance(dataset, DatasetDict):
        # Process each split
        for split_name in dataset:
            if text_col not in dataset[split_name].column_names:
                raise ValueError(
                    f"Column '{text_col}' not found in split '{split_name}'. "
                    f"Available: {dataset[split_name].column_names}"
                )
            dataset[split_name] = dataset[split_name].map(
                _add_phonemes,
                batched=True,
                batch_size=batch_size,
                num_proc=num_proc,
                desc=f"G2P [{split_name}]",
            )
    else:
        if text_col not in dataset.column_names:
            raise ValueError(
                f"Column '{text_col}' not found. "
                f"Available: {dataset.column_names}"
            )
        dataset = dataset.map(
            _add_phonemes,
            batched=True,
            batch_size=batch_size,
            num_proc=num_proc,
            desc="G2P",
        )

    if push:
        target = push_repo_id or repo_id
        logger.info(f"Pushing dataset to: {target}")
        dataset.push_to_hub(target, token=token)
        logger.info("Push complete.")

    return dataset


# ─────────────────────────────────────────────────────────────────────────────
# DataFrame helper (pandas / polars)
# ─────────────────────────────────────────────────────────────────────────────

def process_dataframe(
    df,
    text_col: str = "sentence",
    phoneme_col: str = "phonemes",
    output_format: str = "piper",
    include_tones: bool = True,
    syllable_boundary: bool = False,
    **g2p_kwargs,
):
    """
    Add a phoneme column to a pandas or polars DataFrame.

    Parameters
    ----------
    df : pandas.DataFrame or polars.DataFrame
        Input dataframe.
    text_col : str
        Text column name.
    phoneme_col : str
        New phonemes column name.
    output_format : str
        Phoneme output format.

    Returns
    -------
    DataFrame with phoneme column added.
    """
    from .converter import TwiG2P

    g2p = TwiG2P(
        output_format=output_format,
        include_tones=include_tones,
        syllable_boundary=syllable_boundary,
        **g2p_kwargs,
    )

    # Support both pandas and polars
    try:
        import pandas as pd
        if isinstance(df, pd.DataFrame):
            df[phoneme_col] = df[text_col].fillna("").apply(g2p.convert)
            return df
    except ImportError:
        pass

    try:
        import polars as pl
        if isinstance(df, pl.DataFrame):
            phonemes = [g2p.convert(t or "") for t in df[text_col].to_list()]
            return df.with_columns(pl.Series(phoneme_col, phonemes))
    except ImportError:
        pass

    raise TypeError(
        "df must be a pandas.DataFrame or polars.DataFrame. "
        "Make sure pandas or polars is installed."
    )
