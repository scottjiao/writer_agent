# writer-agent

A file-system-first literary writing agent built on top of `agent-loop`.

The current framework is aimed at longform fiction: for example, 20 chapters of roughly 3000 words each. The important design choice is that durable state lives in the workspace, not in the transient chat context.

The longform loop is:

1. Initialize a writing workspace.
2. Maintain a brief, story bible, and chapter outline.
3. Learn a style profile from user-provided examples.
4. Draft exactly one chapter at a time.
5. Save the chapter to disk.
6. Compress the chapter into durable memory.
7. Update continuity and open threads before moving to the next chapter.

## Setup

From this folder:

```powershell
pip install -e "../agent_loop[openai]"
pip install -e ".[dev]"
$env:OPENAI_API_KEY = "your-key"
```

## Model Roles

`configs/agent.json` supports separate model slots:

- `director`: planning, project structure, next-step decisions
- `drafter`: prose generation and chapter writing
- `compressor`: cheap long-context work such as summaries, memory updates, and style-profile extraction

This lets you pair a strong reasoning model with a model whose prose you prefer, while using a cheaper long-context model for compression.

## Workspace Layout

The longform tools create and maintain this project workspace:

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

Put writing you admire under `writing_workspace/style/examples/`. The compressor model should extract named craft traits such as prose rhythm, logic, voice, characterization, narrative distance, and description style. It should not copy phrasing, scenes, or characters.

## Run Examples

```powershell
python examples/blog_post.py
```

Longform skeleton:

```powershell
python examples/longform_novel.py
```

Or use the console command after editable install:

```powershell
writer-agent "How small teams should use AI writing tools" --audience "startup founders" --output outputs/ai-writing.md
```

## Project Layout

```text
writer_agent/
├── configs/                  # App-level agent configuration
├── examples/                 # Runnable scripts
├── tests/                    # Fast local tests
└── writer_agent/
    ├── main.py               # Factory for assembling the base Agent
    ├── workflow.py           # Thin article workflow and longform harness
    ├── models.py             # Brief, outline, draft data objects
    ├── prompts/              # Prompt templates for each writing phase
    ├── skills/               # Prompt-only skills loaded by agent-loop
    └── tools/                # Local tools exposed to the agent
```

## Development Notes

Keep `agent_loop` as the reusable harness. This repository should contain only writing-specific prompts, tools, workflows, examples, and product decisions.

The Python harness should stay thin. If behavior can be expressed as a tool contract, skill instruction, or prompt template, prefer that over adding orchestration logic.
