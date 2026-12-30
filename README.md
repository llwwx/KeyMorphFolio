<div align="center">

<img src="assets/banner.svg" alt="KeyMorphFolio · Six position markers illustrate the transpose from two rows to three" width="100%">

**Check checkpoint key renames, axis permutations, shapes and dtypes from metadata before touching model weights.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/KeyMorphFolio/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

A new output head may expect its input axis on the other side. Verify the rename and the intended axis order together before writing a conversion script.

## One minute · A renamed head also needs a transpose

The source `module.fc.weight` has shape [2,3]. Its destination `head.weight` expects [3,2]. Add `"permutations":{"module.fc.weight":[1,0]}` to describe the required transpose explicitly.

Run from the checkout with Python 3.11+. No install needed.

```bash
python keymorphfolio.py examples/transpose_head.json --json
```

[Input](examples/transpose_head.json) · [Full report](examples/transpose_head.report.json) · Exit `0` · `details.plan[0]`

```json
{"source": "module.fc.weight", "target": "head.weight", "permute": [1, 0]}
```

Each target axis names one zero-based source axis. List all axes exactly once, keyed by the original source name. Longest-prefix renaming and collision checks are unchanged. The resulting shape and dtype must both match. The plan records `permute` even for a square matrix. This checks declared metadata only and never opens a checkpoint.

<img src="assets/demo.svg" alt="transpose_head.json · KeyMorphFolio terminal output and exit 0" width="100%">

## Why KeyMorphFolio?

- Two prefixes map to one key.
- A renamed parameter changes shape.
- A target receives no source tensor.

<img src="assets/concept.svg" alt="Six position markers illustrate the transpose from two rows to three" width="100%">

The letters track **positions** through the transpose. `[1, 0]` exchanges the two axes while `float32` stays fixed. The report describes a plan without reading or writing any weights.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python keymorphfolio.py examples/clean.json
python -m pip install .
keymorphfolio examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
keymorphfolio examples/flagged.json
```

## How it works

Apply the longest matching literal prefix once. A key without a matching prefix keeps its name. Require a one-to-one match covering every source and target, with exact destination name, resulting shape and dtype. Collisions and missing or unused entries fail the check.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from keymorphfolio import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["target"]["head.weight"]["shape"][0] = 9
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "mapped": 0,
  "errors": 1,
  "unmapped_targets": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
keymorphfolio examples/clean.json --json > report.json
```

## Input and output

Nonempty `source` and `target` objects map tensor names to `shape` arrays of integers from 0 to 10¹² and nonempty `dtype` strings. In `rules` each `from` is a unique nonempty string. The replacement `to` may be empty to strip a prefix.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `source` | object (1) | object (2) |
| `target` | object (1) | object (1) |
| `rules` | array (2) | array (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `mapped` | `1` | `0` |
| `errors` | `0` | `1` |
| `unmapped_targets` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
keymorphfolio [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Include a trailing dot for a module boundary. For example, `head.` matches `head.weight` but leaves `header.weight` alone. The checker never guesses matches from shape, loads weights or modifies a checkpoint. Matching metadata cannot prove semantic equivalence.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
