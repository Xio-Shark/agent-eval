# AI Coding Agent 横向评测工作区

> 评测目的：对 Kimi Code / Claude Code / Cursor / Hermes Agent 四款 AI Coding Agent 进行系统性场景评测，覆盖工程评测与产品体验观察两个维度
> 评测方法：多个工具执行完全相同的任务，Agent 自行记录结果，人工汇总对比 + 日常使用产品体验观察

## 目录结构

```
agent-eval/
├── README.md                  ← 你在这里
├── P1_横向评测报告.md          # P1 四工具横向评测汇总
├── shared/
│   └── buggy_app.py           # T4 共享测试代码
├── kimicode/
│   ├── AGENT_RUN.md           # 评测执行指令
│   ├── results.md             # 评测结果（已完成）
│   └── workspace/             # 代码产出
├── claudecode/
│   ├── AGENT_RUN.md           # 评测执行指令
│   ├── results.md             # 评测结果（已完成）
│   └── workspace/             # 代码产出
├── cursor/
│   ├── AGENT_RUN.md           # 评测执行指令
│   ├── results.md             # 评测结果（已完成）
│   └── workspace/             # 代码产出
├── hermesagent/
│   ├── AGENT_RUN.md           # 评测执行指令
│   ├── results.md             # 评测结果（仅完成 T1）
│   └── workspace/             # 代码产出
└── multi-agent-eval/
    ├── AGENT_RUN.md            # Multi-Agent 评测执行指令
    ├── results.md              # 评测结果（已完成）
    └── workspace/              # 脚本、日志与场景产出
```

## 评测状态

| 工具 | T1 代码生成 | T4 错误恢复 | T5 模糊意图 | 总分 |
|------|:-:|:-:|:-:|------|
| Kimi Code | ✅ 5/5 | ✅ 5/5 | ✅ 4/5 | **14/15** |
| Claude Code | ✅ 5/5 | ✅ 5/5 | ✅ 4/5 | **14/15** |
| Cursor | ✅ 5/5 | ✅ 5/5 | ✅ 4/5 | **14/15** |
| Hermes Agent | ✅ | ⬜ 未执行 | ⬜ 未执行 | — |

## Multi-Agent 评测 (P2)

| 场景 | 状态 | 关键发现 |
|------|:----:|----------|
| S1 研究报告生成 | ✅ | 信息传递精度降级，Writer 丢失 Researcher 定量数据 |
| S2 代码 Review | ✅ | 6/6 已知问题全部发现，Verifier 额外发现 2 个边界问题 |
| S3 辩论式决策 | ✅ | 辩论成功收敛，Judge 识别出双方认知偏见 |

## 使用流程

### P1：四工具横向评测

| 步骤 | 操作 |
|------|------|
| 1 | 打开对应工具，工作目录设为 `<工具名>/`，发送：`阅读 AGENT_RUN.md 并依次执行所有任务` |
| 2 | 四个工具跑完后，对比 `*/results.md` 的差异 |

### P2：Multi-Agent 框架评测

| 步骤 | 操作 |
|------|------|
| 1 | 进入 `multi-agent-eval/`，按 AGENT_RUN.md 执行 |
| 2 | 结果自动写入 `results.md` |

### 汇总

所有评测完成后：
1. 对比 `*/results.md` 的工程评测差异
2. 结合日常使用中的产品体验观察（执行透明度、响应效率、跨平台兼容性等）
3. 参考 `P1_横向评测报告.md` 和 `../AI_Agent产品观察报告.md` 汇总最终结论
