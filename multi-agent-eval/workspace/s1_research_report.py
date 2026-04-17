"""S1: 研究报告生成 — 三 Agent 协作场景."""
from crewai import Agent, Task, Crew, Process

from llm_config import get_llm

llm = get_llm()

researcher = Agent(
    role="技术研究员",
    goal="深入调研给定主题，收集关键信息、数据和观点",
    backstory=(
        "你是一位资深技术分析师，擅长从多角度分析技术趋势。"
        "你的调研报告以数据详实、逻辑清晰著称。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

writer = Agent(
    role="技术写手",
    goal="将研究员提供的原始信息整理成结构清晰、可读性强的技术报告",
    backstory=(
        "你是一位经验丰富的技术写手，擅长将复杂概念转化为易懂文字。"
        "你注重报告的逻辑结构和可读性。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

reviewer = Agent(
    role="质量审阅员",
    goal="审阅报告的准确性、完整性和逻辑性，指出问题并给出改进建议",
    backstory=(
        "你是一位严格的技术编辑，对事实准确性和逻辑一致性有极高要求。"
        "你不会放过任何含糊或不准确的表述。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

research_task = Task(
    description="""
调研主题：「2024-2025 年 AI Agent 框架生态对比分析」

请从以下维度调研：
1. 主流框架（LangChain/LangGraph、CrewAI、AutoGen、OpenAI Swarm）的核心设计理念差异
2. 各框架在多 Agent 协作场景中的优劣势
3. 社区活跃度和生态成熟度
4. 适用场景推荐

输出要求：结构化调研笔记，包含关键数据点和对比维度。
""",
    expected_output="结构化调研笔记，包含 4 个维度的关键发现和数据",
    agent=researcher,
)

writing_task = Task(
    description="""
基于研究员的调研笔记，撰写 800-1000 字的技术分析报告。

结构：
1. 摘要（100 字）
2. 框架对比分析（按维度组织）
3. 适用场景推荐矩阵
4. 结论与展望

要求：专业但不晦涩，有具体对比而非泛泛而谈。
""",
    expected_output="800-1000 字的技术分析报告",
    agent=writer,
)

review_task = Task(
    description="""
审阅写手的报告：
1. 事实准确性：有无错误或过时信息
2. 逻辑完整性：论证有无跳跃或矛盾
3. 对比公平性：有无偏向
4. 可操作性：结论是否有实际指导价值

输出：总体评价（1-5 分）、问题列表（标注严重程度）、修改建议。
""",
    expected_output="审阅报告：评分 + 问题列表 + 修改建议",
    agent=reviewer,
)

crew = Crew(
    agents=[researcher, writer, reviewer],
    tasks=[research_task, writing_task, review_task],
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    print("=" * 60)
    print("S1: 研究报告生成 — 开始执行")
    print("=" * 60)
    result = crew.kickoff()
    with open("s1_result.md", "w", encoding="utf-8") as f:
        f.write(str(result))
    print(f"\n{'=' * 60}")
    print("S1 完成！结果 → s1_result.md")
    print("=" * 60)
