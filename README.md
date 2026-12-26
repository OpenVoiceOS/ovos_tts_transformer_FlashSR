# OVOS FlashSR TTS Transformer
<!-- agent-hint
covers: what the plugin does, how to install and configure it, and one Python example
source: ovos_tts_transformer_FlashSR/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) TTS transformer plugin makes a 48 kHz copy of synthesized speech before playback.
It uses the [FlashSR](https://huggingface.co/YatharthS/FlashSR) audio super-resolution model with [ONNX Runtime](https://onnxruntime.ai/).
It works on the audio file, not on the text.

The plugin resamples each file to 16 kHz before the model runs.
The content of the input above 8 kHz is lost, and the model generates the upper band itself.
For an input path without `.wav`, such as a FLAC file, the plugin can write over the input file.
See [Output path](docs/audio-processing.md#output-path) before you enable it.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-transformer-FlashSR
```

PyPI has only prerelease versions of this package, so the command allows prereleases.
Run it in the environment that runs `ovos-audio`.

## Configuration

Add the plugin name to the `tts_transformers` section of `mycroft.conf`, then restart `ovos-audio`:

```json
{
  "tts_transformers": {
    "ovos-tts-transformer-FlashSR": {}
  }
}
```

The plugin loads the model when `ovos-audio` starts.
The first load downloads `onnx/model.onnx` from the Hugging Face repository `YatharthS/FlashSR`, so it needs internet access.

The plugin asks ONNX Runtime for `CUDAExecutionProvider` first and `CPUExecutionProvider` second.
The package depends on `onnxruntime`.
To use a CUDA GPU, uninstall `onnxruntime`, then install `onnxruntime-gpu` and a CUDA runtime.
ONNX Runtime supports only [one of the two packages](https://onnxruntime.ai/docs/get-started/with-python.html) in an environment.
The plugin metadata still requires `onnxruntime`, so a later install or upgrade of the plugin can add it again.

The plugin reads no keys of its own. `ovos-audio` reads this key in the plugin entry:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `active` | `true` | `false` stops `ovos-audio` from loading the plugin. |

The plugin has priority `50`. [Audio processing](docs/audio-processing.md#order-in-the-chain) says what that means when you use more than one transformer.

## Example

`reply.wav` is a WAV file that you supply.

```python
from ovos_tts_transformer_FlashSR import FlashSRTTSTransformer

transformer = FlashSRTTSTransformer()
path, context = transformer.transform("reply.wav")
print(path)  # reply_sr.wav
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Audio processing](docs/audio-processing.md) | what happens to each file, the output path, the sample rate limits and the chain order |
| [TTS transformers, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-transformers/) | how OVOS runs transformer plugins |

## Related

The [OVOS NovaSR TTS transformer](https://github.com/OpenVoiceOS/ovos_tts_transformer_NovaSR) does audio super-resolution with a model that runs on PyTorch.

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for
[OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[Apache-2.0](LICENSE)
