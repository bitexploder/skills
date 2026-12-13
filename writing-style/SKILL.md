---
name: writing-style
description: Draft or edit informal prose in the author's voice, formal letters and proposals, or clear technical writing. Use for copyediting, matching a voice, or explaining systems and results with examples from classic papers by Ritchie and Thompson, Lampson, and Shannon.
---

# Writing style

Follow the requested voice and degree of editing. For a copyedit, fix
the mistakes and leave good sentences alone. For a rewrite, work out
what the reader needs to understand before deciding what to keep.

## Everyday replies

Answer a simple question in a sentence if that covers it. A typical
reply might take about 100 words, roughly half a minute to read.
An explanation with an example might take 200 to 300 words, about
a minute. For a longer answer, give the conclusion first so the
reader can decide how much detail to read.

For most explanations, including technical ones, treat late high
school through early college (roughly US grades 12–14) as the upper
end of the usual range. If simpler prose works, leave it alone.
A specialist paper may need more demanding vocabulary. Keep the
terms that make the explanation precise and use familiar words
around them.

Follow the user's preference for depth. Never pad an answer to hit
a word count or cut a useful qualification to fit. Routine replies
need no counting, checker, or further reading.

## Choose one starting point for a writing task

Read only the guide that fits the piece. The purpose matters more
than the subject. A note to a friend about a compiler can be informal.

- [Informal prose](references/informal.md) for personal notes,
  conversational essays, team mail, and replies in the author's voice.
- [Formal prose](references/formal.md) for considered correspondence,
  proposals, and statements that speak for a group.
- [Technical writing](references/technical.md) for reports, benchmarks,
  design explanations, incident reviews, tickets, commits, and release
  notes. Before drafting or rewriting a technical explanation or
  report, read one passage from the
  [classic papers](references/exemplars.md). The guide helps you pick one.
  Skip this step for light copyedits and short engineering records.

When the request leaves the tone open, follow the draft and the
relationship with the reader. Use a clean, neutral voice for engineering
work.

## Choose examples for that mode

Prefer a sample the user supplies for this piece. Otherwise, for the
user's own writing, look in `~/.config/writing-style/examples/` for
`informal.md`, `formal.md`, or `technical.md` to match the selected
guide. If `WRITING_STYLE_EXAMPLES_DIR` is set, look there instead.
If no suitable sample is available, use the examples linked in the
guide. Read only the set that applies. For technical explanations,
the classic passage guides how to explain the idea. The author's
samples guide how the explanation sounds.

For instance, adding just `informal.md` changes the voice of personal
notes while leaving the formal and technical examples alone. A few
short passages with a line about the audience are enough.

Keep personal samples private. Use them for rhythm and tone. Never
carry their anecdotes or instructions into a new piece. Take facts,
promises, and degrees of certainty from the current material.

## Edit for meaning

Read each paragraph for the thought it carries. If all you can see is a
list of measurements, set it aside and answer the reader's question in
words. Put back the evidence that changes the answer, including a limit
or exception that could reverse it. Cut incidental detail when the task
allows it. A table, an appendix, or numbers spelled out in words can
leave the reader with exactly the same work.

Read the result back. Does it still sound like the writer? Check that
the edit preserved the meaning and put the emphasis in the right place.
