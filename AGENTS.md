# ovos_tts_transformer_FlashSR

An OpenVoiceOS TTS transformer plugin.
It upsamples synthesized speech to 48 kHz with the FlashSR ONNX model before playback.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_transformer_FlashSR/__init__.py` | the plugin class `FlashSRTTSTransformer`, all of the logic |
| `ovos_tts_transformer_FlashSR/version.py` | the version, written by the release workflows |
| `pyproject.toml` | package metadata, dependencies and the `opm.transformer.tts` entry point `ovos-tts-transformer-FlashSR` |
| `test/test_packaging.py` | the installed version and the entry point |
| `docs/` | user documentation, with `docs/check_examples.py` |
| `.github/workflows/` | build and tests, PR labels and releases |

The repository has no lint configuration.

## Checks

`.github/workflows/build_tests.yml` calls the `build-tests.yml` workflow of `OpenVoiceOS/gh-automations`.
That workflow builds the package with `uv build`, installs the wheel and runs `pytest test -v`.
It allows prereleases.

For a local run, use a virtual environment of this clone:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow . pytest
.venv/bin/pytest test -v
```

The documentation check reads the source as text. It uses only the Python standard library:

```bash
python3 docs/check_examples.py
```

## Rules

- `test/test_packaging.py` requires that the installed version equals `__version__`, and that the entry point loads `FlashSRTTSTransformer`.
- Do not edit `version.py`. `release_workflow.yml` and `publish_stable.yml` set it.
- `pyproject.toml` reads the version from `ovos_tts_transformer_FlashSR.version.__version__`.
- Open pull requests against `dev`. `release_workflow.yml` runs when a pull request to `dev` merges, and makes an alpha release.
- Use conventional commit titles. `conventional-label.yaml` labels each pull request from its title.
- When you change the entry point, a fixed value or the output path, update `docs/` and run the documentation check.
