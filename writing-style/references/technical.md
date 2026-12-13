# Technical writing

## Start with one passage

Before drafting an explanation or report, open the link that fits
your question and read the passage under that heading. For a light
copyedit or a short engineering record, skip this step.

- **How does it work?** Ritchie and Thompson start with calls the
  programmer already knows in [Unix pipes](exemplars.md#unix-pipes).
  For a longer sequence, follow a session through
  [login and logout](exemplars.md#login-and-logout). Their account
  of [file permissions](exemplars.md#file-permissions) explains a
  rule before showing why it needs an exception.
- **What has to stay true?** Lampson shows how to check a
  [fallible shortcut](exemplars.md#hints) and traces a file from
  [one disk to another](exemplars.md#end-to-end-checks).
- **What does the number mean?** Feynman translates an estimate
  into [a schedule of flights](exemplars.md#risk-estimates).
- **What question are we answering?** Shannon
  [defines the problem](exemplars.md#scope) and puts a boundary on it.

Here is the turn in Lampson's argument about hints.

> Because a hint may be wrong, there must be a way to check its
> correctness before taking any unrecoverable action.

Borrow that question. If a shipping system suggests a saved address,
what checks it before the label prints? If the source doesn't say,
leave the question open. Keep the paper's subject and phrasing out
of the draft unless the reader asked about the paper itself.

## Explain the result

Start with the question the reader brought to the report. Give the
answer in ordinary language. Develop one thought per paragraph.
When one event leads to another, explain the connection in sentences.
Save lists for steps or items the reader needs to check individually.
Explain an unfamiliar term the first time it matters.

Even when the subject takes years to learn, the sentences can be
simple. Start by looking at the verbs. “The client initiates
retransmission of the packet after a timeout” can become “The client
retransmits the packet after a timeout.” The precise term is still there.

Use the [technical examples](../examples/technical.md) when no
custom sample applies. They show how the question determines which
measurements belong in the answer.

Keep the distinction between a failure and a missing result. Preserve
uncertainty that affects the decision. Don't invent a cause, a test
result, a deployment decision, or a promised fix to round out a draft.

## Decide what to keep

For a summary, omit measurements that won't change the reader's
understanding. Don't turn discarded detail into an automatic appendix.
If the reader needs to compare cases or the assignment requires the
full results, keep the exact figures together in one place. That might
be the original report, an attached dataset, or a compact table.
Explain the pattern in the text. Let the reader look up the values.
When editing for style alone, preserve all figures and test conditions.

A useful test is to cover the table. Can the reader still tell what
happened and where the conclusion stops? Then cover the paragraph.
What useful question can the table alone answer? If there isn't one,
cut the table unless the reader asked for it.

## Engineering records

In a bug report, give the shortest reproduction, the observed effect,
and the expected behavior. Keep commands and error text exact. In an
incident review, distinguish the action that restored service from
the evidence for the cause. Say what remains unknown.

In a commit, name the change in a short imperative subject and use
the body to explain why the previous behavior mattered. In release
notes, lead with any action users need to take. Drop the internal
history unless it changes that action.

## Read the draft once more

For substantial technical Markdown, run the read-only checker from
the skill directory, using the draft's absolute path.

```sh
uv run --script scripts/prose_check.py /path/to/draft.md
```

The length line counts prose words, gives the average number of
letters per word, and estimates reading time. It leaves out headings,
code, tables, and standalone numbers. The estimate uses
[238 words per minute](https://doi.org/10.1016/j.jml.2019.104047),
the average for adults reading English nonfiction silently.
Allow extra time for someone checking a calculation or learning a
new idea.

The [Flesch–Kincaid grade](https://support.microsoft.com/en-us/word/get-your-document-s-readability-and-level-statistics-in-microsoft-word)
estimates a US school grade from sentence length and syllables per
word. For most project writing, grades 9–12 are a rough guide.
Above that, try one pass for clarity. Look for a sentence that
makes the reader hold several ideas in mind. Can you put the main
verb earlier or explain the steps in order?

[Lampson traces a file from one disk to another](exemplars.md#end-to-end-checks)
so the reader can see where the data might change. The passage scores
around grade 14. The example earns its space because it shows why the
receiver still needs to check the file on disk. Stop when the
explanation is clear, even if the score stays high.

The reminders are editorial suggestions. Use them to find a passage
worth rereading. Keep necessary terms, thresholds, and comparisons.
Splitting a list of figures across sentences doesn't explain it.
Check the finished claims against the source, including what the
figures count and whose results they describe.
