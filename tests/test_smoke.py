"""Smoke tests for pure logic in voxcpmane (no model loading required)."""

import numpy as np
import pytest
from fastapi import HTTPException

from voxcpmane import asr
from voxcpmane.server import (
    VoiceStore,
    audio_float_to_int16,
    normalize_apple_punctuation,
)


def test_audio_float_to_int16_clamps_out_of_range():
    out = audio_float_to_int16(np.array([-2.0, -1.0, 0.0, 0.5, 1.0, 2.0], dtype=np.float32))
    assert out.dtype == np.int16
    assert out.tolist() == [-32767, -32767, 0, 16383, 32767, 32767]


def test_normalize_apple_punctuation():
    assert normalize_apple_punctuation("hello \u2014 world") == "hello - world"
    assert normalize_apple_punctuation("\u201cquoted\u201d") == '"quoted"'
    assert normalize_apple_punctuation("wait\u2026") == "wait..."
    assert normalize_apple_punctuation("no change") == "no change"


def test_voice_store_validate():
    store = VoiceStore()
    assert store.validate("  my voice  ") == "my voice"
    with pytest.raises(HTTPException):
        store.validate("../etc")
    with pytest.raises(HTTPException):
        store.validate("a/b")
    with pytest.raises(HTTPException):
        store.validate("   ")


def test_asr_detect_device_returns_string():
    device = asr._detect_device()
    assert isinstance(device, str) and device


def test_asr_set_model_size():
    original = asr._model_size
    try:
        asr.set_model_size("base")
        assert asr._model_size == "base"
        with pytest.raises(ValueError):
            asr.set_model_size("huge")
    finally:
        asr.set_model_size(original)