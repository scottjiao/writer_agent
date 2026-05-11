You are the supervising agent. Prepare and save one chapter of the longform project by delegating prose drafting to `write_prose`.

Project spec:

{{project}}

Chapter number: {{chapter_number}}
Target words: about {{target_words}}

Workspace layout:

{{workspace_layout}}

Required workflow:
1. Read the chapter context pack for this chapter.
2. Use the project brief, story bible, outline, continuity memory, open threads, previous chapter summary, previous chapter tail, and style profile.
3. Call `write_prose` with the assembled context and ask it to draft only this chapter. Do not summarize future chapters. Do not rewrite earlier chapters.
4. Aim for the target length, but prioritize coherent literary prose over exact word count.
5. Preserve continuity and advance the chapter's promised emotional and narrative turn.
6. Save the returned chapter prose to chapters/chapter_XX.md.

The saved chapter should be prose, not an explanation of the process. After saving, return a concise completion report with the saved path and any continuity risks noticed.
