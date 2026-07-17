# 官方发文深度解读系统 / Official Document Insight Crew

[中文](#中文) | [English](#english)

---

## 中文

基于 [CrewAI](https://www.crewai.com/) 的多智能体流水线，对官方发文做话语拆解、情绪画像、潜台词挖掘，并输出可支撑决策的 Markdown 洞察报告。

### 架构

**4 Agents + 4 Sequential Tasks**（顺序执行，后序任务可引用前序结果）：

| Agent | 职责 |
| --- | --- |
| 话语体系解码专家 | 拆解高频词、新增/罕见表述、缺席惯用语、弹性措辞 |
| 情绪与风向感知专家 | 整体基调 + 五维度评分 + 对各主体态度 |
| 战略情报挖掘分析师 | 推断未明说事实，强制附原文依据与置信度 |
| 决策参考报告主笔 | 整合前三步，输出分级结论与后续观察建议 |

设计原则：

- 专家优于通才（Specialists over Generalists）
- 单一目标任务（Single Purpose, Single Output）
- 强制原文引用，防止过度解读（Anti-Hallucination）

### 环境要求

- Python >= 3.11
- [OpenRouter](https://openrouter.ai/) API Key

### 快速开始

#### 1. 安装依赖

推荐使用 [uv](https://github.com/astral-sh/uv)：

```bash
uv sync
```

或使用 pip：

```bash
pip install -e .
```

#### 2. 配置环境变量

复制示例文件并填入密钥：

```bash
cp .env.example .env
```

| 变量 | 说明 |
| --- | --- |
| `OPENROUTER_API_KEY` | 必填，在 [OpenRouter Keys](https://openrouter.ai/keys) 创建 |
| `OPENROUTER_MODEL` | 可选，默认 `openrouter/openai/gpt-4o`；格式为 `openrouter/<provider>/<model>` |

#### 3. 运行

```bash
uv run python main.py
```

或：

```bash
python main.py
```

### 输入格式

程序会提示一次性粘贴全部内容，另起一行输入 `END` 结束。

**仅发文：**

```text
（粘贴官方发文全文）
END
```

**带背景信息：**

```text
（背景说明，如发文时间、发布机构、关联政策等）
---
（粘贴官方发文全文）
END
```

背景与正文之间用单独一行的 `---` 分隔；无背景时可直接粘贴发文。

### 输出

- 终端打印最终 Markdown 报告
- 同时写入当前目录下的 `result.md`

报告结构大致为：

1. 核心结论
2. 官方态度与情绪画像
3. 话语体系关键信号
4. 暗藏的事实与推论（分置信度）
5. 后续观察建议

历史样例可参考 `result/` 目录。

### 项目结构

```text
official-doc-insight/
├── main.py          # Crew / Agent / Task 定义与入口
├── pyproject.toml   # 依赖与项目元数据
├── .env.example     # 环境变量模板
├── result/          # 历史解读样例（可选）
└── README.md
```

---

## English

A multi-agent pipeline built with [CrewAI](https://www.crewai.com/) that deconstructs official documents—discourse analysis, sentiment profiling, and subtext mining—and produces decision-ready Markdown insight reports.

### Architecture

**4 Agents + 4 Sequential Tasks** (run in order; later tasks can reference earlier outputs):

| Agent | Responsibility |
| --- | --- |
| Discourse System Decoder | Extract high-frequency terms, new/rare phrasing, absent stock phrases, and elastic wording |
| Sentiment & Trend Sensor | Overall tone + five-dimension scores + attitudes toward each subject |
| Strategic Intelligence Analyst | Infer unspoken facts, with mandatory source quotes and confidence levels |
| Decision Brief Lead Writer | Synthesize the first three steps into tiered conclusions and follow-up watchpoints |

Design principles:

- Specialists over Generalists
- Single Purpose, Single Output
- Mandatory source citations to reduce over-interpretation (Anti-Hallucination)

### Requirements

- Python >= 3.11
- [OpenRouter](https://openrouter.ai/) API Key

### Quick Start

#### 1. Install dependencies

Recommended: [uv](https://github.com/astral-sh/uv):

```bash
uv sync
```

Or with pip:

```bash
pip install -e .
```

#### 2. Configure environment variables

Copy the example file and fill in your keys:

```bash
cp .env.example .env
```

| Variable | Description |
| --- | --- |
| `OPENROUTER_API_KEY` | Required. Create one at [OpenRouter Keys](https://openrouter.ai/keys) |
| `OPENROUTER_MODEL` | Optional. Default `openrouter/openai/gpt-4o`; format `openrouter/<provider>/<model>` |

#### 3. Run

```bash
uv run python main.py
```

Or:

```bash
python main.py
```

### Input Format

The program prompts you to paste all content at once, then type `END` on a new line to finish.

**Document only:**

```text
(paste the full official document)
END
```

**With background context:**

```text
(background notes, e.g. publish date, issuing body, related policies)
---
(paste the full official document)
END
```

Separate background and body with a single-line `---`. If there is no background, paste the document directly.

### Output

- Prints the final Markdown report to the terminal
- Also writes `result.md` in the current directory

Typical report structure:

1. Core conclusions
2. Official stance and sentiment profile
3. Key discourse signals
4. Hidden facts and inferences (by confidence)
5. Follow-up observation suggestions

See the `result/` directory for historical samples.

### Project Structure

```text
official-doc-insight/
├── main.py          # Crew / Agent / Task definitions and entrypoint
├── pyproject.toml   # Dependencies and project metadata
├── .env.example     # Environment variable template
├── result/          # Historical interpretation samples (optional)
└── README.md
```
