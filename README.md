# writer-agent

A file-system-first longform literary writing agent built on top of `agent-loop`.

The architecture is intentionally simple: one supervising agent manages tools, files, planning, and memory; a dedicated prose-writing LLM is exposed to that agent as the `write_prose` subagent tool. Generic conversation compaction lives in `agent_loop`, not in this app.

## Setup

From this folder:

```powershell
pip install -e ".\agent_loop[openai]"
pip install -e ".[dev]"
$env:OPENAI_API_KEY = "your-key"
```

## Configuration

`configs\agent.json` has three important sections:

| Section | Purpose |
| --- | --- |
| `model` | Supervising agent model for planning, tool use, file workflow, and decisions. |
| `writer_subagent` | LLM behind the `write_prose` tool for prose drafting and style-focused rewriting. |
| `compaction` | Generic `agent_loop` context compaction settings for long agent runs. |

This replaces the old director/drafter/compressor harness. Project memory remains explicit workspace files.

## Workspace Layout

The file tools create and maintain this project workspace:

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

Put admired writing samples under `writing_workspace\style\examples\`. The supervising agent should extract reusable style traits, not copy phrasing, scenes, or characters.

## Run

```powershell
writer-agent "Initialize a 20 chapter novel workspace, create the outline, learn style examples, and draft chapter 1."
```

Or run the example:

```powershell
python examples\longform_novel.py
```

## Project Layout

```text
writer_agent/
├── agent_loop/                 # Reusable generic agent loop, subagent tools, compaction harness
├── configs/                    # App-level agent configuration
├── examples/                   # Runnable scripts
├── tests/                      # Fast local tests
└── writer_agent/
    ├── main.py                 # Factory for assembling the supervising Agent
    ├── models.py               # Longform project data object
    ├── prompts/                # System and subagent prompts
    ├── skills/                 # Prompt-only writing workflow guidance
    └── tools/                  # Writing workspace tools
```

`agent_loop` must stay reusable. Writing-specific prompts, workspace conventions, and product decisions belong in `writer_agent`.
