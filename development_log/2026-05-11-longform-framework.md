# 2026-05-11 长篇文学写作 Agent 框架改造

## 当前结论

三模型协作的旧写法已经改掉。现在不再用 `director/drafter/compressor` 三个完整 Agent 轮流调度，也不保留旧短文 `WriterWorkflow` / `ArticleWorkflow` 兼容层。

新的设计更接近 coding agent 的标准形态：

1. `writer_agent` 只有一个 supervising agent。
2. 写作 LLM 被封装成 `write_prose` subagent tool。
3. 主 agent 负责读写文件、规划、上下文组装、保存章节、维护项目记忆。
4. 通用 conversation compaction harness 放在 `agent_loop`，不写在 `writer_agent` 里。
5. 项目级压缩和总结仍然显式写入 `writing_workspace/memory/`，不藏在 chat context。

## 通用 agent_loop 能力

`agent_loop` 新增两类通用能力：

- `SubagentToolProvider`：把任意 LLM 以工具形式暴露给 supervising agent。
- `ContextCompactor` / `CompactionConfig`：当对话历史超过阈值时，用注入的 LLM 总结旧消息，并保留最近消息。

这两者都不包含小说、章节、写作等业务概念。

## writer_agent 当前架构

`configs/agent.json` 使用：

- `model`：主 agent，负责规划、工具调用和流程控制。
- `writer_subagent`：`write_prose` 工具背后的写作 LLM。
- `compaction`：agent_loop 的通用上下文压缩配置。

长篇项目默认工作区：

```text
writing_workspace/
├── project/
│   ├── brief.md
│   ├── bible.md
│   └── outline.md
├── chapters/
│   ├── chapter_01.md
│   └── chapter_20.md
├── memory/
│   ├── continuity.md
│   ├── open_threads.md
│   └── chapter_XX_summary.md
└── style/
    ├── style_profile.md
    └── examples/
```

章节循环：

```text
读取项目状态 -> 读取章节上下文包 -> 调 write_prose -> 保存章节 -> 总结章节 -> 更新 continuity/open_threads/summary -> 下一章
```

## 已删除

- 旧短文 `WriterWorkflow` / `ArticleWorkflow`
- `LongformAgents` 三 Agent role bundle
- `create_writer_agent_bundle`
- `WritingBrief`、`WritingOutline`、`DraftDocument` 等短文数据对象
- 旧短文 prompt：outline、section draft、critique、revise、brief interview
- `examples/blog_post.py`

## 后续留白

1. 给文件工作区工具补更完整的单元测试。
2. 把 `continuity.md`、`open_threads.md`、`chapter_XX_summary.md` 固定成更结构化的 Markdown 模板。
3. 升级 `get_chapter_context`，加入摘要索引、人物相关检索、伏笔检索和最近章节尾部策略。
4. 给项目级记忆实现更明确的追加、合并、过期、冲突标记规则。
5. 做一次真实 2 章小项目试跑，检查 `write_prose` 工具边界、上下文传递和项目记忆质量。
