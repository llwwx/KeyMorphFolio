<div align="center">

<img src="assets/banner.zh-CN.svg" alt="KeyMorphFolio · 六个位置标记展示矩阵从两行转为三行的变化" width="100%">

**在读取权重前，根据元数据核对检查点键名映射、轴置换、形状和数据类型。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/KeyMorphFolio/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

新版输出头可能调整输入轴的位置。编写权重转换脚本前，可一次核对重命名和预期轴顺序。

## 一分钟上手 · 分类头改名时还需要转置

源键 `module.fc.weight` 的形状是 [2,3]，目标 `head.weight` 要求 [3,2]。加入 `"permutations":{"module.fc.weight":[1,0]}` 明确声明转置。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python keymorphfolio.py examples/transpose_head.json --json
```

[完整输入](examples/transpose_head.json) · [完整报告](examples/transpose_head.report.json) · 退出码 `0` · `details.plan[0]`

```json
{"source": "module.fc.weight", "target": "head.weight", "permute": [1, 0]}
```

按目标轴顺序填写从 0 开始的源轴编号，每个源轴恰好出现一次。映射以原始源键命名，保留最长前缀改名和冲突检查。置换后的形状及数据类型必须同时匹配。即使是方阵，计划也会保留明确给出的 `permute`。只检查声明的元数据，不打开检查点文件。

<img src="assets/demo.zh-CN.svg" alt="transpose_head.json 的终端结果及退出码 0" width="100%">

## 为什么用 KeyMorphFolio

- 两个前缀映射到同一键。
- 改名后参数形状不同。
- 目标缺少来源张量。

<img src="assets/concept.zh-CN.svg" alt="六个位置标记展示矩阵从两行转为三行的变化" width="100%">

字母仅表示**元素位置**。`[1, 0]` 交换两条轴，`float32` 类型保持不变。报告只描述计划，不读取或写入权重。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python keymorphfolio.py examples/clean.json
python -m pip install .
keymorphfolio examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
keymorphfolio examples/flagged.json
```

## 工作原理

每个键只替换一次最长匹配的字面前缀，未命中的键保留原名。全部来源和目标必须一一覆盖，目标名、变换后的形状和数据类型均需完全一致。发生冲突、目标缺失或来源未使用都会失败。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "mapped": 0,
  "errors": 1,
  "unmapped_targets": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
keymorphfolio examples/clean.json --json > report.json
```

## 输入与输出

非空对象 `source` 与 `target` 按张量名给出 `shape` 数组和非空字符串 `dtype`。形状各维为 0 至 10¹² 的整数。`rules` 中每个 `from` 都是唯一非空字符串。`to` 可为空字符串，表示删除前缀。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `source` | 对象 (1) | 对象 (2) |
| `target` | 对象 (1) | 对象 (1) |
| `rules` | 数组 (2) | 数组 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `mapped` | `1` | `0` |
| `errors` | `0` | `1` |
| `unmapped_targets` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
keymorphfolio [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

要限定模块边界，请在前缀末尾保留点号。例如 `head.` 匹配 `head.weight`，不会匹配 `header.weight`。工具不按形状猜测映射，不加载权重或修改检查点。元数据一致无法证明语义等价。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
