# writer-agent

A writing-focused agent application built on top of `agent-loop`.

The first version is a compact writing workflow:

1. Turn a writing brief into a structured outline.
2. Draft each section separately.
3. Critique the full draft.
4. Revise into a final Markdown document.

## Setup

From this folder:

```powershell
pip install -e "../agent_loop[openai]"
pip install -e ".[dev]"
$env:OPENAI_API_KEY = "your-key"
```

## Run The Example

```powershell
python examples/blog_post.py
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
    ├── workflow.py           # Writing workflow orchestration
    ├── models.py             # Brief, outline, draft data objects
    ├── prompts/              # Prompt templates for each writing phase
    ├── skills/               # Prompt-only skills loaded by agent-loop
    └── tools/                # Local tools exposed to the agent
```

## Development Notes

Keep `agent_loop` as the reusable harness. This repository should contain only writing-specific prompts, tools, workflows, examples, and product decisions.
