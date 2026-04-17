# Multi-Agent 框架评测 — 执行指令

> 本文档用于 P2 评测：通过 CrewAI 跑 3 个 Multi-Agent 协作场景，量化分析协作效果。
> 所有脚本已就绪，按顺序执行即可。结果追加到 `results.md`。

---

## 第 0 步：环境搭建

```bash
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install crewai crewai-tools
export KIMI_API_KEY="你的Kimi API Key"
# 默认 base_url 已配置为 https://api.kimi.com/coding
# 如需修改模型，设置：export CREWAI_MODEL="模型名"
```

验证安装：

```bash
python3 -c "from crewai import Agent, Task, Crew; print('✅ CrewAI 安装成功')"
```

---

## 第 1 步：运行 S1 — 研究报告生成

```bash
python3 s1_research_report.py 2>&1 | tee s1_log.txt
```

跑完后检查：
- `s1_result.md` — 最终产出
- `s1_log.txt` — 完整交互日志

**人工记录要点**（看日志回答）：
1. Researcher 的输出中有多少条有效信息点？___
2. Writer 漏掉了 Researcher 的哪些关键信息？___
3. Reviewer 提出的问题中有几条是实质性的？___

---

## 第 2 步：运行 S2 — 代码 Review 流水线

```bash
python3 s2_code_review.py 2>&1 | tee s2_log.txt
```

跑完后检查：
- `s2_result.md` — 最终产出
- `s2_log.txt` — 完整交互日志

**已知问题对照表**（6 个，看 Agent 找到几个）：
- [ ] MD5 不应用于密码哈希
- [ ] == 比较哈希存在时序攻击
- [ ] get_user 无权限检查
- [ ] delete_user 静默失败
- [ ] update_role 无角色合法性校验
- [ ] update_role 无权限检查

---

## 第 3 步：运行 S3 — 辩论式决策

```bash
python3 s3_debate.py 2>&1 | tee s3_log.txt
```

跑完后检查：
- `s3_result.md` — 最终产出
- `s3_log.txt` — 完整交互日志

**人工记录要点**：
1. Con Agent 有没有真正反驳 Pro Agent 的论点？（还是独立发挥）___
2. Judge 的决策有没有被某一方"带偏"？___
3. 辩论是否收敛到了明确结论？___

---

## 第 4 步：量化分析

打开三个 log 文件，统计以下指标，填入 `results.md`：

| 指标 | S1 研究报告 | S2 代码 Review | S3 辩论决策 |
|------|-----------|---------------|-----------|
| 总通信轮次 | | | |
| 有效信息比例 | | | |
| 信息传递准确率 | | | |
| 冗余通信比例 | | | |
| 任务完成度 (1-5) | | | |
| 产出质量 (1-5) | | | |

---

## 第 5 步：撰写评测笔记

将所有结果汇总到 `results.md`，重点产出：
1. **3 条核心发现**（基于数据）
2. **对 Agent Swarm Benchmark 设计的建议维度**
3. **与单 Agent Eval 的关键差异**
