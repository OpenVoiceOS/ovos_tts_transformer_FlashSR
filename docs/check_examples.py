"""Compare the documented names and values with the source. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = (ROOT / "ovos_tts_transformer_FlashSR" / "__init__.py").read_text()
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
README = (ROOT / "README.md").read_text()
PAGE = (ROOT / "docs" / "audio-processing.md").read_text()

nodes = list(ast.walk(ast.parse(PLUGIN)))
calls = [n for n in nodes if isinstance(n, ast.Call)]
methods = [n for n in calls if isinstance(n.func, ast.Attribute)]
keywords = {k.arg: ast.literal_eval(k.value) for n in calls for k in n.keywords
            if isinstance(k.value, (ast.Constant, ast.List))}
init = next(n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == "__init__")
defaults = dict(zip([a.arg for a in init.args.args][-len(init.args.defaults):],
                    [d.value for d in init.args.defaults]))
default_sr = next(n.args[1].value for n in methods
                  if n.func.attr == "get" and n.args[0].value == "sr")
skip_sr = next(n.comparators[0].value for n in nodes
               if isinstance(n, ast.Compare) and getattr(n.left, "id", None) == "sr")
old, new = next([a.value for a in n.args] for n in methods if n.func.attr == "replace")
run = next(n for n in methods if n.func.attr == "run")

(entry_point, target), = PROJECT["entry-points"]["opm.transformer.tts"].items()
module, class_name = target.split(":")


def rows(text, heading):
    section = text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    table = [line for line in section.splitlines() if line.startswith("|")][2:]
    cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in table]
    return [[cell.replace("`", "") for cell in row] for row in cells]


errors = []


def same(what, documented, source):
    print(f"{what}: documented {documented!r}, source {source!r}")
    if documented != source:
        errors.append(what)


same("fixed values", dict(rows(PAGE, "Fixed values")), {
    "Priority": str(defaults["priority"]),
    "Model repository on Hugging Face": keywords["repo_id"],
    "Model file in the repository": f"{keywords['subfolder']}/{keywords['filename']}",
    "ONNX Runtime providers, in order": ", ".join(keywords["providers"]),
    "Model input name": run.args[1].keys[0].value,
    "Model output name": run.args[0].elts[0].value,
    "Input sample rate when the context has no sr": str(default_sr),
    "Context sr that skips the file": str(skip_sr),
    "Sample rate of the model input": str(keywords["convert_rate"]),
    "Output sample rate": str(keywords["sample_rate"]),
    "Output sample width in bytes": str(keywords["sample_width"]),
})

paths = rows(PAGE, "Output path")
same("output paths", [out for _, out in paths], [src.replace(old, new) for src, _ in paths])

for name, text in (("README.md", README), ("audio-processing.md", PAGE)):
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        section = json.loads(block)["tts_transformers"]
        names = [k for k in section if k != "order"] + section.get("order", [])
        same(f"plugin names in {name}", sorted(set(names)), [entry_point])

same("install package", re.search(r"^uv pip install .* (\S+)$", README, re.M).group(1),
     PROJECT["name"].replace("_", "-"))
example = re.search(r"```python\n(.*?)```", README, re.S).group(1)
same("example import", re.search(r"^from (\S+) import (\S+)$", example, re.M).groups(),
     (module, class_name))
call = re.search(r'transform\("([^"]+)"\)', example).group(1)
same("example output", re.search(r"print\(path\)  # (\S+)", example).group(1),
     call.replace(old, new))
same("README priority", re.search(r"has priority `(\d+)`", README).group(1),
     str(defaults["priority"]))

print("FAIL: " + ", ".join(errors) if errors else "OK")
sys.exit(1 if errors else 0)
