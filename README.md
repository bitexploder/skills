# Skills

## [writing-style](writing-style/SKILL.md)

I kept asking agents to clean up paragraphs full of numbers. I'd get
the same paragraph back. With a table.

Did the agent spend more time on tasks it failed? On Terminal-Bench,
the median failed run took more than three times as long as the
median successful one. On DeepSWE, the two took about the same time.

That's what I was looking for. I can get the numbers out of the table.

[Technical writing](writing-style/references/technical.md) is mostly
about getting that distinction right. There's also a guide for
[formal prose](writing-style/references/formal.md) and one for
[informal prose](writing-style/references/informal.md). For a
copyedit, I want the typos fixed and the missing commas put back in.
I'd still like to recognize the person who wrote it.

### Install

Clone the repo and link the `writing-style` directory into your
agent's skills directory. Here's how to do that for Codex.

```sh
git clone https://github.com/bitexploder/skills.git
cd skills
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/writing-style" "$HOME/.agents/skills/writing-style"
```

For Antigravity, use `~/.gemini/config/skills/` as the destination.

### Use your own examples

The skill comes with [examples](writing-style/examples). You can
give the agent a sample with a particular request or keep a few
passages in `~/.config/writing-style/examples/informal.md`. A line
about who you were writing to helps. A reply to one person reads
differently from a letter to the whole team.

The other files are `formal.md` and `technical.md`. Add whichever
ones you want. The rest keep their defaults. Set
`WRITING_STYLE_EXAMPLES_DIR` to point the agent at another directory.
I keep my samples outside the checkout.

### Check a draft

The [prose checker](writing-style/scripts/prose_check.py) flags
things worth a second look, including paragraphs that repeat the
figures in a nearby table. It leaves the file alone. Run it from
the repository root with [uv](https://docs.astral.sh/uv/).

```sh
uv run --script writing-style/scripts/prose_check.py draft.md
```
