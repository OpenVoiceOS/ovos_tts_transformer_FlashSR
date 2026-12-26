# Audio processing
<!-- agent-hint
covers: the steps of transform(), the output path, the sample rate limits, errors and the chain order
source: ovos_tts_transformer_FlashSR/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This page says what the plugin does to an audio file, and what that means for your voice.

## Steps

```mermaid
flowchart TD
    A[Audio file from the chain] --> B{"context 'sr' is 48000?"}
    B -- yes --> C[Return the input path]
    B -- no --> D[Read the file as mono, resample to 16 kHz]
    D --> E[FlashSR makes a 48 kHz signal]
    E --> F[Write a 16-bit mono WAV file]
    F --> G[Return the output path]
```

1. `transform(wav_file, context)` reads `sr` from the message context. When the key is absent, the value is `16000`.
2. When the value is `48000`, the plugin returns the input path and does nothing.
3. `AudioData.from_file` of `ovos-plugin-manager` reads the file as mono. It reads WAV, AIFF and FLAC.
4. The plugin resamples the signal to 16 kHz and gives it to the model.
5. The model returns a signal that the plugin treats as 48 kHz audio.
6. The plugin writes that signal to the output path and returns that path with the context.

The plugin runs the model each time, also when the output file exists.

## Fixed values

No configuration key changes these values.

| Value | Setting |
| :--- | :--- |
| Priority | `50` |
| Model repository on Hugging Face | `YatharthS/FlashSR` |
| Model file in the repository | `onnx/model.onnx` |
| ONNX Runtime providers, in order | `CUDAExecutionProvider`, `CPUExecutionProvider` |
| Model input name | `audio_values` |
| Model output name | `reconstruction` |
| Input sample rate when the context has no `sr` | `16000` |
| Context `sr` that skips the file | `48000` |
| Sample rate of the model input | `16000` |
| Output sample rate | `48000` |
| Output sample width in bytes | `2` |

## Output path

The plugin replaces each `.wav` in the input path with `_sr.wav`:

| Input path | Output path |
| :--- | :--- |
| `reply.wav` | `reply_sr.wav` |
| `chime.flac` | `chime.flac` |

The match is case-sensitive.
For a path without `.wav`, the output path is the input path.
When the plugin can read such a file, it writes WAV data over the input file.
This applies to a FLAC or AIFF file, and to a WAV file with another extension, such as `.WAV`.
To read FLAC, `ovos-plugin-manager` needs the `flac` program.

The plugin cannot read an MP3 or OGG file, so that file plays without a change.

`ovos-audio` also runs the chain on sounds that a client queues with `ovos.audio.queue`.
`ovos-audio` 1.2.0 uses the topic `mycroft.audio.queue` for this.
Before you enable this plugin, keep a copy of each sound file that does not have the lowercase `.wav` extension.

`ovos-audio` does not run the chain on a reply that a client requests as base64 audio.

## Sample rate

The plugin does not use the sample rate of the file to decide what to do.
It skips a file only when the message context has `"sr": 48000`, and `ovos-audio` does not set this key.

- The plugin processes a voice that is already 48 kHz.
- The model gets a 16 kHz signal, so the content of the input above 8 kHz is lost.
- This also applies to a 22.05 kHz or 24 kHz voice.
- The output replaces that band with content that the model generates.

## Errors

When the model does not load, `ovos-audio` logs the error and runs without the plugin.
When `transform()` raises an error, `ovos-audio` logs it and plays the file that the plugin received.

## Order in the chain

The plugin has priority `50`. It reads no `priority` key from the configuration.

| `ovos-audio` release | Which priority runs first | `order` list |
| :--- | :--- | :--- |
| 2.1.1a2 and later | the lowest | replaces the priorities |
| before 2.1.1a2, for example 1.2.0 | the highest | not read |

An `order` list is a list of plugin names in the `tts_transformers` section.
A plugin that is not in the list does not run:

```json
{
  "tts_transformers": {
    "order": ["ovos-tts-transformer-FlashSR"],
    "ovos-tts-transformer-FlashSR": {}
  }
}
```

---
[← Prev](index.md) · [Home](index.md)
