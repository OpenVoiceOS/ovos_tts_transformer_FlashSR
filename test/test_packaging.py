from importlib.metadata import entry_points, version

from ovos_tts_transformer_FlashSR import FlashSRTTSTransformer
from ovos_tts_transformer_FlashSR.version import __version__


def test_installed_version():
    assert version("ovos_tts_transformer_FlashSR") == __version__


def test_entry_point():
    (entry_point,) = entry_points(group="opm.transformer.tts",
                                  name="ovos-tts-transformer-FlashSR")
    assert entry_point.load() is FlashSRTTSTransformer
