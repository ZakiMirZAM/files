"""Second pass: rewrite an AI answer into clear, plain language (owner request 2026-11-13).

The research model (Opus 5.5 or Haiku 5.5, as the reader picks) does all the
research and reasoning. This pass gives its finished text to Opus 4.6 at low
effort, with NO tools, and asks only for clearer wording. Facts, figures,
formulas and structure stay; the language changes.

Local server only: on when RAG_REWRITE=on (set by start_local.ps1), off
everywhere else, so the public site keeps its old behaviour.

Never loses an answer. The draft is returned unchanged when the rewrite fails,
comes back empty or much shorter, or drops any number the draft had. For JSON
routes (flashcards, quizzes, grading, story) only the wording fields are
rewritten, and the JSON must come back with the same shape.
"""
from __future__ import annotations

import json
import os
import re

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    PermissionResultDeny,
    ResultMessage,
    TextBlock,
    query,
)

MODE = "on" if os.environ.get("RAG_REWRITE", "").strip().lower() == "on" else "off"
REWRITE_MODEL = "claude-opus-4-6"
REWRITE_EFFORT = "low"
# A rewrite shorter than this share of the draft is treated as a dropped section.
MIN_LENGTH_RATIO = 0.6
REWRITE_BUDGET_USD = 2.0

# Routes whose output is prose (markdown) and routes whose output is JSON.
PROSE_LABELS = {"/ask", "/explain", "/define", "/local/ask", "/local/tutor"}
JSON_LABELS = {"/learn/cards", "/learn/quiz", "/learn/grade", "/local/learn/cards",
               "/local/learn/quiz", "/story-inputs", "/story-answer"}
# JSON fields that hold wording a reader reads. Everything else (ids, indexes,
# scores, values, units, the reader's own quoted words, multiple-choice options)
# is never sent to the rewriter.
REWRITE_KEYS = {"front", "back", "prompt", "explanation", "feedback", "proof",
                "weakestLink", "counterStory", "riskFlags", "answer"}

REWRITE_SYSTEM = """\
You rewrite one finished answer from a stock-valuation learning app so that a learner can read it
easily. The research is already done and correct. Your only job is the language.

KEEP EXACTLY (never change, drop, round or add)
- Every number, percentage, ratio, currency amount, date, ticker and name. Copy each one character for
  character, with the same precision and unit.
- Every formula and every LaTeX block ($$ ... $$ and \\( ... \\)), character for character.
- Every table row and value. You may reword a table's text cells and headers, never its figures.
- Every fact, cause, caveat, limitation, opposing view and conclusion. Do not add new facts or opinions.
- Do not calculate anything. Never write a number that is not already in the draft, not even a
  difference or a total you could work out from it.
- The order of the reasoning: the answer first, then the support.
- A tutor message that ends with one question must still end with that one question.
- Every source tag such as [S:bcd], character for character, right after the sentence or bullet that
  carries its point. Never add, remove or merge a tag.

REWRITE
- Use short, common words a first-year finance student knows. Explain a technical term in plain words
  the first time it appears.
- One idea per sentence. Split long sentences. Mix short and longer sentences so the text does not
  sound mechanical.
- Use bullet points generously. Whenever the text gives two or more parallel points (causes, effects,
  conditions, steps, checks, examples, pros, cons, risks, signals), put each point in its own bullet.
  Turn a long paragraph that lists points into a short lead sentence and bullets. Keep a single chain
  of reasoning from cause to effect in short sentences.
- Say what happens and why, directly. Name the thing instead of writing "it" or "this" when the
  reference is unclear.
- Write "is", "are" and "has". Do not write "serves as", "represents" or "boasts".
- Remove corporate and machine-sounding phrasing: no "crucial", "pivotal", "key" as an adjective,
  "landscape", "robust", "delve", "underscore", "highlight" as a verb, "additionally", "it is
  important to note", "in order to", "leverage", "navigate", "testament", stacked hedges, or
  "not only X but also Y". No tacked-on "-ing" phrases such as ", highlighting its strength".
- No em dashes. Use a period, a comma or parentheses. Straight quotes only. No emoji. No headings
  unless the draft has them.
- No analogies or metaphors. No opening line such as "Here is" and no closing summary or pleasantry.
- Length: whatever clarity needs. Never cut content to be shorter. Do not pad.

OUTPUT
Return only the rewritten answer, in the same markdown the draft uses (pipe tables, bullet lists,
ordered lists, bold, italic, inline code, LaTeX). Nothing before it and nothing after it."""

REWRITE_JSON_SYSTEM = REWRITE_SYSTEM.replace(
    """OUTPUT
Return only the rewritten answer, in the same markdown the draft uses (pipe tables, bullet lists,
ordered lists, bold, italic, inline code, LaTeX). Nothing before it and nothing after it.""",
    """OUTPUT
The input is a JSON object whose values are separate pieces of text from one learning item set
(flashcard fronts and backs, quiz questions and explanations, feedback). Rewrite each value on its own
by the rules above, keeping any bullet structure inside it ("- " lines stay "- " lines). Return ONLY a
JSON object with exactly the same keys, each mapped to its rewritten text. No code fence, no comment.""",
)

_NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
# Source tags (rag/sources.py): letters only, so they never count as numbers.
_TAG_RE = re.compile(r"\[S:[a-z]{1,7}\]")


def _numbers(text: str) -> set[str]:
    """The numbers in a text, commas removed ("1,200" and "1200" count as one)."""
    return {n.replace(",", "") for n in _NUM_RE.findall(text or "")}


def _list_number(n: str) -> bool:
    """A small whole number, which a rewrite may add as list numbering ("1.", "2.")."""
    return n.isdigit() and int(n) <= 20


def keeps_facts(draft: str, rewritten: str) -> bool:
    """True when the rewrite is non-empty, not much shorter, keeps every number and
    every source tag of the draft, and adds no number or tag of its own (a figure the rewriter worked out
    itself never went through the calculator)."""
    if not rewritten or not rewritten.strip():
        return False
    if len(rewritten) < MIN_LENGTH_RATIO * len(draft):
        return False
    before, after = _numbers(draft), _numbers(rewritten)
    if not before <= after:
        return False
    if set(_TAG_RE.findall(draft)) != set(_TAG_RE.findall(rewritten)):
        return False
    return all(_list_number(n) for n in after - before)


async def _deny(tool_name, tool_input, context):
    return PermissionResultDeny(message="The rewrite pass has no tools.")


async def _stream(text: str):
    yield {"type": "user", "message": {"role": "user", "content": text}}


async def _call(system: str, text: str, label: str) -> str:
    options = ClaudeAgentOptions(
        model=REWRITE_MODEL,
        system_prompt=system,
        allowed_tools=[],
        disallowed_tools=["WebSearch", "WebFetch"],
        can_use_tool=_deny,
        max_turns=1,
        max_budget_usd=REWRITE_BUDGET_USD,
        effort=REWRITE_EFFORT,
        # Same isolation as server.options_for: no settings, CLAUDE.md, skills or hooks.
        setting_sources=[],
        strict_mcp_config=True,
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )
    parts: list[str] = []
    final = None
    async for msg in query(prompt=_stream(text), options=options):
        if isinstance(msg, AssistantMessage):
            parts.extend(b.text for b in msg.content if isinstance(b, TextBlock))
        elif isinstance(msg, ResultMessage):
            final = msg.result or final
            print(f"[{label} rewrite] model={REWRITE_MODEL} cost_usd={msg.total_cost_usd}", flush=True)
    return (final or "".join(parts)).strip()


def _find_json(text: str):
    """(value, start, end) of the first JSON object or array in a text, else None."""
    dec = json.JSONDecoder(strict=False)
    for i, ch in enumerate(text):
        if ch in "{[":
            try:
                value, end = dec.raw_decode(text, i)
                return value, i, end
            except ValueError:
                continue
    return None


def _collect(node, path, out):
    """Paths to the wording strings (under REWRITE_KEYS) inside a JSON value."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in REWRITE_KEYS and isinstance(v, str) and v.strip():
                out.append((path + (k,), v))
            elif k in REWRITE_KEYS and isinstance(v, list):
                for j, item in enumerate(v):
                    if isinstance(item, str) and item.strip():
                        out.append((path + (k, j), item))
            else:
                _collect(v, path + (k,), out)
    elif isinstance(node, list):
        for j, item in enumerate(node):
            _collect(item, path + (j,), out)


def _set(node, path, value):
    for step in path[:-1]:
        node = node[step]
    node[path[-1]] = value


async def _polish_json(text: str, label: str) -> str:
    found = _find_json(text)
    if not found:
        return text
    data, start, end = found
    fields: list = []
    _collect(data, (), fields)
    if not fields:
        return text
    request = {str(i): v for i, (_p, v) in enumerate(fields)}
    reply = await _call(REWRITE_JSON_SYSTEM, json.dumps(request, ensure_ascii=False), label)
    got = _find_json(reply)
    if not got or not isinstance(got[0], dict) or set(got[0]) != set(request):
        print(f"[{label} rewrite] JSON came back in another shape; draft kept", flush=True)
        return text
    kept = 0
    for i, (path, old) in enumerate(fields):
        new = got[0][str(i)]
        if isinstance(new, str) and keeps_facts(old, new):
            _set(data, path, new)
            kept += 1
    print(f"[{label} rewrite] {kept} of {len(fields)} fields rewritten", flush=True)
    return text[:start] + json.dumps(data, ensure_ascii=False) + text[end:]


async def polish(text: str, label: str) -> str:
    """The clearer text for one route's output, or `text` itself when off or unsafe."""
    if MODE != "on" or not text or not text.strip():
        return text
    try:
        if label in PROSE_LABELS:
            rewritten = await _call(REWRITE_SYSTEM, f"Rewrite this answer:\n\n{text}", label)
            if keeps_facts(text, rewritten):
                return rewritten
            print(f"[{label} rewrite] dropped a number or too short; draft kept", flush=True)
            return text
        if label in JSON_LABELS:
            return await _polish_json(text, label)
    except Exception as exc:  # noqa: BLE001 - a failed rewrite must never lose the answer
        print(f"[{label} rewrite] failed: {type(exc).__name__}: {exc}; draft kept", flush=True)
    return text
