#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "textstat>=0.7.4",
#   "wordfreq>=3.1.1",
# ]
# ///
"""Lightweight, read-only readability and jargon checker for technical Markdown.

Read paragraphs across soft wraps. Exclude code and tables from prose scores,
but check whether a paragraph repeats the figures in a neighboring table.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import textstat
from wordfreq import zipf_frequency

SKILL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_VOCAB = SKILL_DIR / "references" / "vocab.txt"
# Average adult silent reading rate for English nonfiction (Brysbaert, 2019).
# https://doi.org/10.1016/j.jml.2019.104047
READING_WPM = 238

URL_RE = re.compile(r"https?://\S+|file://\S+")
INLINE_CODE_RE = re.compile(r"`[^`]+`")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
TABLE_RULE_RE = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)+\|?")
ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9'_-]*")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
ACRONYM_RE = re.compile(r"\b[A-Z][A-Z0-9]{1,5}s?\b")
NUMBER_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_-])[+-]?\d+(?:[.,]\d+)*(?:%|x|X|K|M|B|ms|us|ns|s|GB|GiB|MB|MiB|KB|KiB|TB|TiB)?(?![A-Za-z0-9_-])"
)
PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:[a-z]+ly\s+)?[a-z]+(?:ed|en)\b",
    re.IGNORECASE,
)
FILLER_RE = re.compile(
    r"\b(?:it is (?:important|worth) (?:to note|noting) that|in this section,? we|at the end of the day|"
    r"going forward|blazing(?:ly)? fast|seamless(?:ly)?|game[- ]changer|groundbreaking|"
    r"leverage(?:s|d|ing)?|utiliz(?:e|es|ed|ing)|delve(?:s|d|ing)?|tapestry|future[- ]proof|"
    r"state[- ]of[- ]the[- ]art|next[- ]gen(?:eration)?)\b",
    re.IGNORECASE,
)
VAGUE_QUAL_RE = re.compile(
    r"\b(?:significantly|substantially|dramatically|minimally|negligible|massive|huge|"
    r"very fast|very slow|high throughput|low latency|low overhead|small footprint|much faster|much slower)\b",
    re.IGNORECASE,
)

IGNORE_ACRONYMS = {
    "A", "I", "AM", "PM", "US", "UK", "EU", "OK", "NO", "OR", "TO", "IN", "ON", "OF",
    "AT", "BY", "IS", "IT", "AS", "IF", "VS", "II", "III", "IV", "VI", "VII", "VIII",
    "IX", "XI", "XII", "GB", "MB", "KB", "TB", "MS", "NS", "HZ", "KHZ", "MHZ", "GHZ",
    "ID", "IDS", "PASS", "WARN", "FAIL", "TODO", "NOTE", "TIP", "CAUTION", "WARNING",
    "IMPORTANT", "UTC", "OFF", "ALL", "MAX", "MIN",
}


def load_vocab(paths: list[Path]) -> tuple[set[str], set[str]]:
    exact: set[str] = set()
    lower: set[str] = set()
    for p in paths:
        if not p.is_file():
            continue
        for raw in p.read_text(encoding="utf-8").splitlines():
            term = raw.strip()
            if not term or term.startswith("#"):
                continue
            exact.add(term)
            lower.add(term.lower())
    return exact, lower


def inline_figure(match: re.Match[str]) -> str:
    """Keep figures typeset in monospace without counting digits in code."""
    content = match[0][1:-1].strip()
    return content if NUMBER_TOKEN_RE.fullmatch(content) else " "


def extract_blocks(markdown_text: str) -> list[tuple[int, str, str]]:
    """Group soft wraps by paragraph. Keep the starting line for diagnostics."""
    lines = [line.strip() for line in markdown_text.splitlines()]
    groups: list[tuple[int, str, list[str]]] = []
    fence = ""
    previous = ""
    for i, line in enumerate(lines):
        quote = line.startswith(">")
        line = line.removeprefix(">").strip()
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = ""
            continue
        marker = re.match(r"(```+|~~~+)", line)
        if marker or line.startswith("#") or re.fullmatch(r"[-*_]{3,}", line):
            fence = marker[0] if marker else ""
            groups.append((i + 1, "break", []))
            previous = ""
            continue
        if not line:
            previous = ""
            continue
        # A delimiter row also identifies Markdown tables without outer pipes.
        next_line = lines[i + 1].removeprefix(">").strip() if i + 1 < len(lines) else ""
        if "|" in line and (previous == "table" or TABLE_RULE_RE.fullmatch(next_line)):
            kind = "table"
        else:
            kind = "quote" if quote else "prose"
            if ITEM_RE.match(line):
                previous = ""
                line = ITEM_RE.sub("", line)
        if kind != previous:
            groups.append((i + 1, kind, []))
        groups[-1][2].append(line)
        previous = kind

    blocks = []
    for start, kind, parts in groups:
        text = MD_LINK_RE.sub(r"\1", " ".join(parts))
        text = INLINE_CODE_RE.sub(inline_figure, text)
        text = URL_RE.sub("", text).replace("’", "'")
        text = re.sub(r"[*_~]+", "", text)
        blocks.append((start, kind, " ".join(text.split())))
    return blocks


def repeated_figures(blocks: list[tuple[int, str, str]]) -> list[dict[str, Any]]:
    """Flag a likely recital of a table, allowing a headline comparison."""
    reminders = []
    for left, right in zip(blocks, blocks[1:]):
        table, prose = (left, right) if left[1] == "table" else (right, left)
        if table[1] != "table" or prose[1] not in ("prose", "quote"):
            continue
        shared = set(NUMBER_TOKEN_RE.findall(table[2])) & set(NUMBER_TOKEN_RE.findall(prose[2]))
        if len(shared) >= 3:
            reminders.append({
                "line": prose[0],
                "kind": "table-overlap",
                "message": f"Paragraph and table at L{table[0]} share {len(shared)} figures. "
                           "Explain the pattern once and keep only the detail readers need to look up.",
            })
    return reminders


def split_sentences(text: str) -> list[str]:
    protected = re.sub(r"\b(e\.g|i\.e|vs|Dr|Mr|Ms|Prof|Fig|No|et al)\.", r"\1<DOT>", text)
    return [s.replace("<DOT>", ".").strip() for s in SENTENCE_SPLIT_RE.split(protected) if s.strip()]


def is_allowlisted(word: str, vocab_exact: set[str], vocab_lower: set[str]) -> bool:
    if word in vocab_exact or word.lower() in vocab_lower:
        return True
    base = re.sub(r"('s|s)$", "", word.lower())
    if base and base in vocab_lower:
        return True
    if "-" in word or "_" in word:
        parts = [p for p in re.split(r"[-_]+", word) if p and not p.isdigit()]
        if parts and all(p.lower() in vocab_lower or zipf_frequency(p.lower(), "en") >= 2.75 for p in parts):
            return True
    return False


def defined_acronyms(full_text: str) -> set[str]:
    defined: set[str] = set()
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9 -]{3,80}\(([A-Z][A-Z0-9]{1,5})s?\)", full_text):
        defined.add(m.group(1))
    for m in re.finditer(r"\b([A-Z][A-Z0-9]{1,5})s?\s*\([A-Za-z][A-Za-z0-9 -]{3,80}\)", full_text):
        defined.add(m.group(1))
    return defined


def analyze(markdown_text: str, vocab_paths: list[Path]) -> dict[str, Any]:
    vocab_exact, vocab_lower = load_vocab(vocab_paths)
    blocks = extract_blocks(markdown_text)
    prose_lines = [(ln, text) for ln, kind, text in blocks if kind in ("prose", "quote") and text]
    full_text = "\n".join(t for _, t in prose_lines)
    defined = defined_acronyms(full_text)

    reminders = repeated_figures(blocks)
    flagged = {r["line"] for r in reminders}
    sentences: list[tuple[int, str]] = []
    for ln, paragraph in prose_lines:
        parts = split_sentences(paragraph)
        sentences.extend((ln, s) for s in parts)
        # A recital split across short sentences can pass every sentence check.
        if ln not in flagged and len(NUMBER_TOKEN_RE.findall(paragraph)) >= 5:
            if all(len(NUMBER_TOKEN_RE.findall(s)) < 3 for s in parts):
                reminders.append({
                    "line": ln,
                    "kind": "paragraph-numbers",
                    "message": "Several sentences list figures. State the finding and cut any incidental detail.",
                })

    words = WORD_RE.findall(full_text)
    word_count = len(words)
    # Descriptive only. Neither document length nor word size affects status.
    letters = sum(char.isalpha() for word in words for char in word)
    avg_word_letters = round(letters / word_count, 1) if word_count else None
    reading_seconds = max(1, round(60 * word_count / READING_WPM)) if word_count else 0
    sent_count = len(sentences)
    sent_lengths = [len(WORD_RE.findall(s)) for _, s in sentences]
    avg_sent = round(sum(sent_lengths) / sent_count, 1) if sent_count else 0.0
    long_sents = [(ln, n) for (ln, _), n in zip(sentences, sent_lengths) if n > 28]
    long_pct = round(100.0 * len(long_sents) / sent_count, 1) if sent_count else 0.0

    fk_grade = round(float(textstat.flesch_kincaid_grade(full_text)), 1) if word_count >= 35 else None
    gunning_fog = round(float(textstat.gunning_fog(full_text)), 1) if word_count >= 35 else None

    # De-Jargonizer Zipf profile (Rakedzon et al. 2017 bands mapped to wordfreq)
    common = mid = domain = rare = 0
    rare_counts: Counter[str] = Counter()
    for _, line_text in prose_lines:
        for w in WORD_RE.findall(line_text):
            if len(w) <= 2 or any(ch.isdigit() for ch in w):
                continue
            if is_allowlisted(w, vocab_exact, vocab_lower):
                domain += 1
                continue
            if w.isupper() and len(w) <= 6:
                continue
            z = zipf_frequency(w.lower(), "en")
            if z >= 4.05:
                common += 1
            elif z >= 2.75:
                mid += 1
            else:
                if w[0].isupper() and not line_text.startswith(w):
                    domain += 1
                    continue
                rare += 1
                rare_counts[w.lower()] += 1

    lex_total = max(1, common + mid + domain + rare)
    mid_pct = 100.0 * mid / lex_total
    rare_pct = round(100.0 * rare / lex_total, 1)
    domain_pct = round(100.0 * domain / lex_total, 1)
    dejargonizer = round(max(0.0, 100.0 - 0.5 * mid_pct - 1.0 * rare_pct), 1)

    # Inline numbers, undefined acronyms, passive agency, filler, and unanchored qualifiers
    nums_total = 0
    passive_sents = 0

    for ln, s in sentences:
        nums = NUMBER_TOKEN_RE.findall(s)
        nums_total += len(nums)
        if len(nums) >= 3:
            reminders.append({
                "line": ln,
                "kind": "numbers",
                "message": f"Sentence has {len(nums)} figures. Which ones change the answer? Keep required comparisons intact.",
            })
        if PASSIVE_RE.search(s):
            passive_sents += 1
        for m in FILLER_RE.finditer(s):
            reminders.append({
                "line": ln,
                "kind": "filler",
                "message": f"Cut filler/hype '{m.group(0)}' and state the concrete fact.",
            })
        # Flag vague qualitative claims only when the sentence has no concrete number/bound
        if not nums:
            qm = VAGUE_QUAL_RE.search(s)
            if qm:
                reminders.append({
                    "line": ln,
                    "kind": "anchor",
                    "message": f"Check '{qm.group(0)}' against the evidence. Cut the qualifier if it adds nothing.",
                })

    for ln, n in long_sents:
        if n >= 34:
            reminders.append({
                "line": ln,
                "kind": "sentence-length",
                "message": f"Sentence is {n} words; consider splitting into two direct sentences.",
            })

    undefined_acrs: dict[str, int] = {}
    for ln, line_text in prose_lines:
        for m in ACRONYM_RE.finditer(line_text):
            tok = m.group(0)
            base = tok[:-1] if tok.endswith("s") and len(tok) > 2 else tok
            if base in IGNORE_ACRONYMS or base in vocab_exact or base.lower() in vocab_lower or base in defined:
                continue
            undefined_acrs.setdefault(base, ln)

    for acr, ln in list(undefined_acrs.items())[:5]:
        reminders.append({
            "line": ln,
            "kind": "acronym",
            "message": f"Acronym '{acr}' appears without a first-use definition (define before abstracting, or add to vocab).",
        })

    nums_per_sent = round(nums_total / sent_count, 2) if sent_count else 0.0
    passive_pct = round(100.0 * passive_sents / sent_count, 1) if sent_count else 0.0

    # Grade estimates share inputs. Use one editorial prompt, outside the status.
    reading_note = None
    if fk_grade is not None and fk_grade > 12:
        reading_note = (
            "Project writing usually aims for grades 9–12. Try one pass for clarity. "
            "Keep precise terms and leave clear sentences alone."
        )

    advisories: list[str] = []
    if avg_sent > 24.0:
        advisories.append(f"avg sentence {avg_sent}w (target <= 22w)")
    if rare_pct > 7.0:
        advisories.append(f"unallowlisted rare jargon {rare_pct}% (target <= 7%)")
    if nums_per_sent > 1.5:
        advisories.append(f"inline numbers/sentence {nums_per_sent} (target <= 1.0)")
    if passive_pct > 20.0:
        advisories.append(f"passive-voice sentences {passive_pct}% (target <= 15%)")

    status = "PASS"
    if len(advisories) >= 2 or any(r["kind"] == "filler" for r in reminders):
        status = "REVIEW" if len(advisories) >= 3 else "WARN"
    elif advisories or reminders:
        status = "WARN"

    reminders.sort(key=lambda r: (r["line"], r["kind"]))
    return {
        "status": status,
        "words": word_count,
        "avg_word_letters": avg_word_letters,
        "estimated_reading_seconds": reading_seconds,
        "reading_wpm": READING_WPM,
        "reading_note": reading_note,
        "sentences": sent_count,
        "fk_grade": fk_grade,
        "gunning_fog": gunning_fog,
        "avg_sentence_words": avg_sent,
        "long_sentences_pct": long_pct,
        "passive_sentences_pct": passive_pct,
        "dejargonizer_score": dejargonizer,
        "unallowlisted_rare_pct": rare_pct,
        "domain_terms_pct": domain_pct,
        "top_rare_words": [w for w, _ in rare_counts.most_common(6)],
        "numbers_per_sentence": nums_per_sent,
        "undefined_acronyms": sorted(undefined_acrs.keys()),
        "advisories": advisories,
        "reminders": reminders,
    }


def reading_time(seconds: int) -> str:
    """Round the prose estimate for display without implying stopwatch precision."""
    if seconds == 0:
        return "no prose to time"
    if seconds < 5:
        return "under 5 sec"
    step = 5 if seconds < 60 else 15
    minutes, seconds = divmod(round(seconds / step) * step, 60)
    if not minutes:
        return f"~{seconds} sec"
    return f"~{minutes} min" + (f" {seconds} sec" if seconds else "")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only readability and jargon check for technical Markdown."
    )
    parser.add_argument("file", type=Path, help="Markdown file to check")
    parser.add_argument("--vocab", type=Path, action="append", default=[], help="Extra allowlist file(s)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print JSON output")
    parser.add_argument("--max-reminders", type=int, default=10, help="Max line reminders to show")
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 2

    res = analyze(args.file.read_text(encoding="utf-8"), [DEFAULT_VOCAB, *args.vocab])
    if args.as_json:
        print(json.dumps(res, indent=2))
        return 0

    fk = res["fk_grade"] if res["fk_grade"] is not None else "n/a"
    fog = res["gunning_fog"] if res["gunning_fog"] is not None else "n/a"
    size = res["avg_word_letters"] if res["avg_word_letters"] is not None else "n/a"
    print(f"Prose Check: {args.file} -> {res['status']}")
    print(
        f"  Length: {res['words']:,} prose words | {size} letters/word | "
        f"Reading time: {reading_time(res['estimated_reading_seconds'])}"
    )
    print(
        f"  Metrics: {res['sentences']} sentences | Flesch-Kincaid grade {fk}, Fog {fog}, "
        f"avgSent={res['avg_sentence_words']}w, passive={res['passive_sentences_pct']}% | "
        f"DeJargon={res['dejargonizer_score']} (rare={res['unallowlisted_rare_pct']}%, domain={res['domain_terms_pct']}%) | "
        f"nums/s={res['numbers_per_sentence']}"
    )
    if res["reading_note"]:
        print(f"  Reading level: {res['reading_note']}")
    if res["top_rare_words"]:
        print(f"  Rare words (non-vocab): {', '.join(res['top_rare_words'])}")
    if res["advisories"]:
        print(f"  Metric targets exceeded: {'; '.join(res['advisories'])}")
    shown = res["reminders"][: args.max_reminders]
    if shown:
        print(f"  Reminders ({len(shown)} of {len(res['reminders'])}):")
        for r in shown:
            print(f"    L{r['line']} [{r['kind']}] {r['message']}")
    else:
        print("  Reminders: none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
