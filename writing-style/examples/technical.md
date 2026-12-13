# Technical examples

These examples draw on the lab's Qwen and Flash-Next benchmark
reports. Use the facts from the current assignment.

## Write the finding before choosing figures

Suppose the reader asks whether Qwen took longer when it failed.
Here are the notes for one benchmark.

```text
Terminal-Bench, graded attempts, medians
Passed   8.3 min    39k output tokens
Failed  27.9 min   144k output tokens
```

The other benchmark changes the answer.

> On Terminal-Bench, the median time for failed attempts was more
> than triple the median for successful ones. On DeepSWE, the two
> medians were about the same.

Leave out the token counts. The measurements alone can't tell us
why a run failed or whether stopping it early would have helped.

If the reader wants the actual time spent on a typical Terminal-Bench
attempt, replace the first sentence with this one.

> The median time was 28 minutes for failed attempts and 8 minutes
> for successful ones.

Keep one version. Giving both times, their ratio, the token counts,
and a table of the same observations leaves the reader to do the edit.

## Explain the mechanism

> When a coding agent sends the model a compiler error, it often
> includes the whole conversation so far. A few new lines can
> follow thousands the model has already read.
>
> The server keeps a prefix cache. It saves the computations for
> the start of the conversation so it can resume where the text
> changes. Across both benchmarks, the server reused cached results
> for about 97% of the input tokens.

Stop before the percentage if the reader only wants to understand
the mechanism. Keep it if they ask how often the cache helped. The
share of tokens reused tells us little about the time saved.

## Protect the conclusion

> Qwen solved one more graded DeepSWE task than Flash-Next. The
> runs used different coding agents, so we can't tell how much of
> that difference came from the models.

When the question is about scoring, the denominator matters more
than the ranking.

> Qwen solved 65 of the 89 Terminal-Bench tasks. Two other tasks
> went ungraded because the verifier couldn't download a required
> package. Excluding them raises the reported success rate without
> adding a single solution.
