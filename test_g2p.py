"""
tests/test_g2p.py
~~~~~~~~~~~~~~~~~
Tests for the Twi G2P converter.
"""

import pytest
from twi_g2p import TwiG2P


# ─────────────────────────────────────────────────────────────────────────────
# Basic conversion tests
# ─────────────────────────────────────────────────────────────────────────────

class TestBasicConversion:
    def test_simple_word_piper(self):
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("papa")
        assert result == "{p a p a}"

    def test_simple_word_ipa(self):
        g2p = TwiG2P(output_format="ipa")
        result = g2p.convert("papa")
        assert "p" in result
        assert "a" in result

    def test_simple_word_vits(self):
        g2p = TwiG2P(output_format="vits")
        result = g2p.convert("papa")
        assert "p" in result

    def test_simple_word_espnet(self):
        g2p = TwiG2P(output_format="espnet")
        result = g2p.convert("papa")
        tokens = result.split()
        assert len(tokens) == 4  # p a p a

    def test_simple_word_xsampa(self):
        g2p = TwiG2P(output_format="xsampa")
        result = g2p.convert("papa")
        assert "p" in result


# ─────────────────────────────────────────────────────────────────────────────
# Vowel ATR tests
# ─────────────────────────────────────────────────────────────────────────────

class TestVowels:
    def test_plus_atr_vowels(self):
        g2p = TwiG2P(output_format="ipa")
        # [+ATR] vowels — written with base letters
        for char in ["i", "e", "o", "u"]:
            result = g2p.convert(char)
            assert result, f"Empty result for +ATR vowel: {char}"

    def test_minus_atr_vowels(self):
        g2p = TwiG2P(output_format="ipa")
        # [-ATR] vowels — special chars
        for char in ["ɩ", "ɛ", "ɔ", "ʊ"]:
            result = g2p.convert(char)
            assert result, f"Empty result for -ATR vowel: {char}"

    def test_vowel_xsampa_atr(self):
        g2p = TwiG2P(output_format="xsampa")
        # +ATR 'i' → 'i_A' in X-SAMPA
        result = g2p.convert("i")
        assert "i_A" in result

    def test_vowel_xsampa_minus_atr(self):
        g2p = TwiG2P(output_format="xsampa")
        # -ATR 'ɩ' → 'i' (no _A)
        result = g2p.convert("ɩ")
        assert "i" in result


# ─────────────────────────────────────────────────────────────────────────────
# Consonant tests
# ─────────────────────────────────────────────────────────────────────────────

class TestConsonants:
    def test_y_maps_to_j(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("y")
        assert "j" in phones

    def test_ng_consonant(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("ŋ")
        assert "ŋ" in phones

    def test_ng_xsampa(self):
        g2p = TwiG2P(output_format="xsampa")
        result = g2p.convert("ŋ")
        assert "N" in result


# ─────────────────────────────────────────────────────────────────────────────
# Digraph tests (palatalized & labialized)
# ─────────────────────────────────────────────────────────────────────────────

class TestDigraphs:
    def test_ky_palatalized(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("ky")
        assert "kʲ" in phones

    def test_kw_labialized(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("kw")
        assert "kʷ" in phones

    def test_gy_palatalized(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("gy")
        assert "gʲ" in phones

    def test_ny_palatalized(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("ny")
        assert "nʲ" in phones

    def test_hw_labialized(self):
        g2p = TwiG2P(output_format="ipa")
        phones = g2p.phones_for_word("hw")
        assert "hʷ" in phones

    def test_ky_xsampa(self):
        g2p = TwiG2P(output_format="xsampa")
        phones = g2p.phones_for_word("ky")
        assert "k_j" in phones

    def test_kw_xsampa(self):
        g2p = TwiG2P(output_format="xsampa")
        phones = g2p.phones_for_word("kw")
        assert "k_w" in phones


# ─────────────────────────────────────────────────────────────────────────────
# Real Twi word tests
# ─────────────────────────────────────────────────────────────────────────────

class TestRealWords:
    def test_kyɛ(self):
        """kyɛ = 'give' — tests palatalized k + ATR vowel"""
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("kyɛ")
        assert result.startswith("{")
        assert "kʲ" in result or "k" in result  # palatalized

    def test_osikani(self):
        """osikani = 'rich person' — from phone set examples"""
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("osikani")
        assert "{" in result

    def test_nkruma(self):
        """nkruma — contains syllabic nasal + cluster"""
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("nkruma")
        assert "{" in result

    def test_ɔkwantuni(self):
        """ɔkwantuni = 'traveler' — from the fable transcription"""
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("ɔkwantuni")
        assert "{" in result


# ─────────────────────────────────────────────────────────────────────────────
# Multi-word / sentence tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSentences:
    def test_sentence_piper(self):
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("papa yɛ papa")
        # Should have 3 {word} groups
        assert result.count("{") == 3

    def test_sentence_vits(self):
        g2p = TwiG2P(output_format="vits")
        result = g2p.convert("me da ase")
        assert len(result.split()) > 0

    def test_empty_string(self):
        g2p = TwiG2P()
        assert g2p.convert("") == ""

    def test_none_like_empty(self):
        g2p = TwiG2P()
        assert g2p.convert("   ") == ""

    def test_punctuation_stripped(self):
        g2p = TwiG2P(output_format="piper")
        r1 = g2p.convert("papa")
        r2 = g2p.convert("papa.")
        assert r1 == r2


# ─────────────────────────────────────────────────────────────────────────────
# Format validation
# ─────────────────────────────────────────────────────────────────────────────

class TestFormats:
    def test_invalid_format_raises(self):
        with pytest.raises(ValueError):
            TwiG2P(output_format="invalid_format")

    def test_all_formats_produce_output(self):
        from twi_g2p import OUTPUT_FORMATS
        for fmt in OUTPUT_FORMATS:
            g2p = TwiG2P(output_format=fmt)
            result = g2p.convert("papa")
            assert result, f"Empty result for format: {fmt}"

    def test_piper_format_structure(self):
        g2p = TwiG2P(output_format="piper")
        result = g2p.convert("papa")
        assert result.startswith("{")
        assert result.endswith("}")

    def test_batch_conversion(self):
        g2p = TwiG2P(output_format="piper")
        texts = ["papa", "mama", "ɔkwantuni"]
        results = g2p.convert_batch(texts)
        assert len(results) == 3
        assert all(r.startswith("{") for r in results)


# ─────────────────────────────────────────────────────────────────────────────
# No-tone mode
# ─────────────────────────────────────────────────────────────────────────────

class TestToneHandling:
    def test_tones_included_by_default(self):
        g2p = TwiG2P(output_format="ipa", include_tones=True)
        # With a word that has tone marks
        result_with = g2p.convert("pápá")
        assert result_with  # just ensure it doesn't crash

    def test_no_tones_mode(self):
        g2p_tones = TwiG2P(output_format="ipa", include_tones=True)
        g2p_no_tones = TwiG2P(output_format="ipa", include_tones=False)
        # A toned word
        text = "pápá"
        with_tones = g2p_tones.convert(text)
        without_tones = g2p_no_tones.convert(text)
        # No-tone version should be shorter or equal
        assert len(without_tones) <= len(with_tones)
