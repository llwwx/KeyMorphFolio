# KeyMorphFolio

**Plan a collision-free checkpoint key migration without deserializing weights.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Apply explicit prefix substitutions using longest matching prefix, then check exact target name, shape and dtype; never guess based on shape. Detect collisions, missing targets and unused sources.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
keymorphfolio examples/clean.json
keymorphfolio examples/flagged.json --json
```

Or run without installing: `python keymorphfolio.py examples/clean.json`.

## Input contract

source and target: mapping key to {shape:[nonnegative ints],dtype:str}; rules: {from,to} prefix strings (one transformation only). Target coverage and source usage both required. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from keymorphfolio import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
mapped: 1
errors: 0
unmapped_targets: 0
exit: 0
```
### Flagged fixture

```text
mapped: 0
errors: 1
unmapped_targets: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Metadata only; no checkpoint loading or mutation. Prefix rules are literal strings (include a dot for module boundaries). Does not prove semantic equivalence.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
