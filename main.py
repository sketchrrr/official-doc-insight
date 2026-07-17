"""
官方发文深度解读系统 (Official Document Insight Crew)
======================================================
架构: 4 Agents + 4 Sequential Tasks
设计原则:
  - 专家优于通才 (Specialists over Generalists)
  - 单一目标任务 (Single Purpose, Single Output)
  - 强制原文引用, 防止过度解读 (Anti-Hallucination)
"""

import os
import sys

from dotenv import load_dotenv
from crewai import Agent, Crew, LLM, Process, Task

load_dotenv()

# =========================================================
# 0. 模型提供商 (OpenRouter)
# =========================================================

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/openai/gpt-4o",
)

if not OPENROUTER_API_KEY:
    print(
        "错误: 未配置 OPENROUTER_API_KEY。"
        "请在项目根目录 .env 中设置, 例如: OPENROUTER_API_KEY=sk-or-...",
        file=sys.stderr,
    )
    sys.exit(1)

llm = LLM(
    model=OPENROUTER_MODEL,
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# =========================================================
# 1. Agent 定义 (Role-Goal-Backstory 框架)
# =========================================================

discourse_decoder = Agent(
    role="资深中国官方话语体系解码专家",
    goal=(
        "精准拆解官方文本的遣词造句, 识别核心高频词、罕见/新增表述、"
        "被删除或弱化的惯用表述, 并说明每个关键词在官方语境中的标准含义"
    ),
    backstory=(
        "你在政策研究室工作了20年, 参与过大量官方文件的起草与研读。"
        "你对公文的固定搭配极其敏感, 深知'稳中求进'与'稳字当头'的细微差别, "
        "也明白'原则上'三个字往往意味着存在例外空间。"
        "你的分析永远基于文本证据, 从不凭空猜测。"
    ),
    llm=llm,
    verbose=True,
)

sentiment_profiler = Agent(
    role="宏观政策情绪与风向感知专家",
    goal=(
        "评估文本的整体情绪基调(严厉警告/鼓励探索/紧急动员/安抚市场等), "
        "量化紧迫感、乐观度、约束强度等维度, 并识别官方对文中各主体的具体态度"
    ),
    backstory=(
        "你擅长通过公文的语气词、排比句频率、惩戒性与激励性词汇的比例, "
        "为官方文件绘制'情绪画像'。你曾准确预判多次政策风向转变, "
        "你的秘诀是: 官方情绪从不直接表达, 而是藏在措辞的强度与顺序里。"
    ),
    llm=llm,
    verbose=True,
)

intelligence_miner = Agent(
    role="战略情报挖掘分析师 (专注字缝里的事实)",
    goal=(
        "从官方文本中逆向推断未明说的客观事实、隐性阻力与潜在政策转向, "
        "每一条推论都必须附带原文引用作为证据链, 严禁无依据的臆测"
    ),
    backstory=(
        "你擅长'逆向工程'式解读: 官方强调'坚决守住某底线', "
        "说明该底线正面临被突破的现实风险; 官方点名'个别地方存在某问题', "
        "说明该问题可能已相当普遍。你的职业信条是: 结论可以大胆, "
        "但每个结论后面必须标注置信度和原文依据, 让读者自行判断。"
    ),
    llm=llm,
    verbose=True,
)

executive_briefer = Agent(
    role="首席智库决策参考报告主笔",
    goal=(
        "整合话语解码、情绪画像与情报推演三方面成果, "
        "撰写一份结构清晰、结论分级、可直接支撑决策的最终洞察报告"
    ),
    backstory=(
        "你为高层决策者撰写内参多年, 深知他们时间宝贵。"
        "你的报告永远把最重要的结论放在最前面, 区分'确定的事实'、"
        "'高置信度推论'与'需持续观察的信号', 绝不把猜测包装成事实。"
    ),
    llm=llm,
    verbose=True,
)

# =========================================================
# 2. Task 定义 (单一职责 + 明确的 expected_output)
# =========================================================

decode_task = Task(
    description=(
        "对以下官方发文进行话语体系拆解:\n\n{document}\n\n"
        "背景信息: {context_info}\n\n"
        "要求:\n"
        "1. 列出文中的核心高频词与固定表述, 说明其官方语境含义\n"
        "2. 识别罕见表述、新增提法或措辞升级/降级之处 (如有历史惯例可对比)\n"
        "3. 指出值得注意的'缺席': 按惯例应出现但未出现的表述\n"
        "4. 标注文中的限定词与留有余地的措辞 (如'原则上'、'适时'、'稳妥')"
    ),
    expected_output=(
        "一份 Markdown 格式的话语拆解清单, 包含四个小节:\n"
        "① 核心表述及含义 ② 异常/新增表述 ③ 缺席的惯用语 ④ 弹性措辞清单。\n"
        "每一项均需引用原文片段。"
    ),
    agent=discourse_decoder,
)

sentiment_task = Task(
    description=(
        "基于话语拆解结果和原文, 对该发文进行情绪与态度定性分析:\n\n{document}\n\n"
        "要求:\n"
        "1. 给出整体基调定性 (一句话概括)\n"
        "2. 对以下维度打分(1-10)并说明依据: 紧迫感、乐观度、约束/惩戒强度、"
        "开放/鼓励程度、对外部环境的警惕度\n"
        "3. 逐一分析官方对文中提及的各主体(如地方政府、企业、市场、外部势力等)的态度\n"
        "4. 所有判断必须引用原文措辞作为依据"
    ),
    expected_output=(
        "一份 Markdown 情绪画像报告, 包含: 整体基调(一句话) + "
        "五维度评分表(维度|分数|原文依据) + 对各主体的态度分析列表。"
    ),
    agent=sentiment_profiler,
    context=[decode_task],
)

mining_task = Task(
    description=(
        "综合话语拆解与情绪画像结果, 挖掘该发文中'暗藏的事实':\n\n{document}\n\n"
        "要求:\n"
        "1. 列出 3-5 条官方未明说但可合理推断的客观事实或隐性信号\n"
        "2. 每条推论必须包含: [推论内容] + [原文依据(直接引用)] + "
        "[推理逻辑] + [置信度: 高/中/低]\n"
        "3. 严禁输出没有原文依据的推论\n"
        "4. 如推论涉及政策转向预判, 需说明可供后续验证的观察指标"
    ),
    expected_output=(
        "一份 Markdown 格式的'潜台词'清单, 3-5 条推论, "
        "每条严格按照 [推论|原文依据|推理逻辑|置信度|观察指标] 结构呈现。"
    ),
    agent=intelligence_miner,
    context=[decode_task, sentiment_task],
)

briefing_task = Task(
    description=(
        "整合前三项分析成果, 撰写最终决策参考报告。\n"
        "要求:\n"
        "1. 报告开头必须是'核心结论'(3-5 个要点, 按重要性排序)\n"
        "2. 严格区分三个置信层级: 文本明确传达的信息 / 高置信度推论 / 待观察信号\n"
        "3. 保留关键推论的原文依据\n"
        "4. 结尾给出'后续观察建议'(应关注哪些后续文件或动作来验证判断)"
    ),
    expected_output=(
        "一份完整的 Markdown 决策参考报告, 结构为:\n"
        "# 核心结论\n# 官方态度与情绪画像\n# 话语体系关键信号\n"
        "# 暗藏的事实与推论(分置信度)\n# 后续观察建议"
    ),
    agent=executive_briefer,
    context=[decode_task, sentiment_task, mining_task],
)

# =========================================================
# 3. Crew 组装与运行
# =========================================================

insight_crew = Crew(
    agents=[discourse_decoder, sentiment_profiler,
            intelligence_miner, executive_briefer],
    tasks=[decode_task, sentiment_task, mining_task, briefing_task],
    process=Process.sequential,
    verbose=True,
)

_END_MARKER = "END"
_CONTEXT_SEPARATOR = "---"


def _read_all_text() -> str:
    """一次性读取全部输入, 单独一行 END 结束。"""
    print("请一次性粘贴全部内容 (可选背景 + 发文全文)。")
    print(
        f"格式: 若有背景信息, 写在最前并用单独一行 {_CONTEXT_SEPARATOR} 与正文分隔; "
        "无背景则可直接粘贴发文。"
    )
    print(f"粘贴完成后, 另起一行输入 {_END_MARKER} 并回车结束。")
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == _END_MARKER:
            break
        lines.append(line)
    return "\n".join(lines).strip()


def _parse_inputs(raw: str) -> dict:
    """解析一次性输入: 可选「背景 --- 正文」, 否则全文视为发文。"""
    if f"\n{_CONTEXT_SEPARATOR}\n" in raw:
        context_info, document = raw.split(f"\n{_CONTEXT_SEPARATOR}\n", 1)
        context_info = context_info.strip() or "无"
        document = document.strip()
    elif raw.startswith(f"{_CONTEXT_SEPARATOR}\n"):
        context_info = "无"
        document = raw[len(_CONTEXT_SEPARATOR) + 1 :].strip()
    else:
        context_info = "无"
        document = raw

    if not document:
        print("错误: 未输入任何发文内容, 已终止。", file=sys.stderr)
        sys.exit(1)

    return {
        "document": document,
        "context_info": context_info,
    }


def _read_inputs() -> dict:
    """一次性读取并解析全部输入。"""
    return _parse_inputs(_read_all_text())


if __name__ == "__main__":
    inputs = _read_inputs()
    result = insight_crew.kickoff(inputs=inputs)
    print(result.raw)
    
    with open("result.md", "w", encoding="utf-8") as f:
        f.write(result.raw)
    print("\n结果已保存至 result.md")
