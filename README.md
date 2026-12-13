# Skills

## [writing-style](writing-style/SKILL.md)

When you read an email from a friend, you can usually hear them
saying it. You ought to be able to hear them just as clearly after
an agent has fixed the commas.

Ask a large model to write a paragraph in the style of *The Economist*
and it'll often get pretty close. Ask it to write like you and it has
considerably less to go on.

`writing-style` helps you keep your voice and cut down on AI slop.
Give your agent a few passages you've written and point out what you
like about them. “See how quickly this gets to the point?” is useful.
So is “I know that’s a sentence fragment. Leave it alone.”

You can use different samples for [informal notes](writing-style/references/informal.md),
[formal letters](writing-style/references/formal.md), and
[technical reports](writing-style/references/technical.md).

### What the classic papers get right

Take the paragraph on [Unix pipes](writing-style/references/exemplars.md#unix-pipes).
Ritchie and Thompson start with two calls the reader already knows,
`read` and `write`. By the end of the paragraph you can see why a
program that reads a file can just as easily read the output of
another program.

For a technical explanation, the skill asks the agent to read one
of the [original passages](writing-style/references/exemplars.md)
before it starts. Lampson shows [when a shortcut is safe](writing-style/references/exemplars.md#hints).
Shannon [sets the scope of a problem](writing-style/references/exemplars.md#scope)
in a few sentences.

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

The [prose checker](writing-style/scripts/prose_check.py) shows the
word count, average word length, and roughly how long the prose takes
to read. A hundred words is about half a minute. That's useful to know
when you're writing a quick reply. It's a lousy reason to cut the
example that makes the answer clear.

The checker also flags things worth a second look, including paragraphs
that repeat the figures in a nearby table. It leaves the file alone.
Run it from the repository root with [uv](https://docs.astral.sh/uv/).

```sh
uv run --script writing-style/scripts/prose_check.py draft.md
```
