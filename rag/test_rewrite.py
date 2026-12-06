"""Unit tests for rewrite.py (the plain-language second pass). Never calls a real model."""
import asyncio, json, os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rewrite


class FakeCall:
    """Stands in for rewrite._call; records calls and returns a reply (or raises)."""

    def __init__(self, reply=None, fn=None, exc=None):
        self.reply, self.fn, self.exc = reply, fn, exc
        self.calls = []

    async def __call__(self, system, text, label):
        self.calls.append((system, text, label))
        if self.exc:
            raise self.exc
        if self.fn:
            return self.fn(text)
        return self.reply


def run(text, label):
    return asyncio.run(rewrite.polish(text, label))


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setattr(rewrite, "MODE", "on")


def install(monkeypatch, fake):
    monkeypatch.setattr(rewrite, "_call", fake)
    return fake


def json_reply(mapping):
    """A _call stand-in that rewrites each requested field with mapping(old) -> new."""
    def fn(text):
        req = json.loads(text)
        return json.dumps({k: mapping(v) for k, v in req.items()})
    return fn


# ---------- keeps_facts ----------

def test_keeps_facts_comma_and_plain_number_match():
    assert rewrite.keeps_facts("Revenue was 1,200 million.", "Revenue was 1200 million dollars.")
    assert rewrite.keeps_facts("Revenue was 1200 million.", "Revenue was 1,200 million dollars.")


def test_keeps_facts_rejects_missing_number_short_and_empty():
    assert not rewrite.keeps_facts("ROIC is 12.5% and WACC 8%.", "ROIC is 12.5% and WACC is high.")
    assert not rewrite.keeps_facts("A long draft sentence with words.", "Short")
    assert not rewrite.keeps_facts("draft", "")
    assert not rewrite.keeps_facts("draft", "   \n ")


def test_keeps_facts_rejects_added_number():
    draft = "ROIC was 14.20% against a cost of capital of 8.10%, a clear spread."
    rewritten = "ROIC was 14.20%. The cost of capital was 8.10%. The spread is 6.10 points."
    assert not rewrite.keeps_facts(draft, rewritten)


def test_keeps_facts_accepts_added_list_numbers():
    draft = "ROIC was 14.20% against a cost of capital of 8.10%, a clear spread."
    rewritten = "1. ROIC was 14.20%.\n2. The cost of capital was 8.10%.\n3. The spread is clear."
    assert rewrite.keeps_facts(draft, rewritten)


def test_keeps_facts_list_number_limit_is_20():
    draft = "Margins held steady over the period we looked at in detail."
    assert rewrite.keeps_facts(draft, draft + "\n20. done")
    assert not rewrite.keeps_facts(draft, draft + "\n21. done")


def test_prose_rejected_when_number_added(monkeypatch, on):
    draft = "ROIC was 14.20% against a cost of capital of 8.10%, a clear spread."
    install(monkeypatch, FakeCall(reply="ROIC was 14.20%. The cost of capital was 8.10%. The spread is 6.10 points."))
    assert run(draft, "/ask") == draft


# ---------- off mode / unknown label ----------

def test_off_mode_is_noop_and_never_calls(monkeypatch):
    monkeypatch.setattr(rewrite, "MODE", "off")
    fake = install(monkeypatch, FakeCall(reply="REWRITTEN 42"))
    assert run("Answer with 42.", "/ask") == "Answer with 42."
    assert run('{"prompt": "Q 1"}', "/learn/quiz") == '{"prompt": "Q 1"}'
    assert fake.calls == []


def test_unknown_label_is_noop(monkeypatch, on):
    fake = install(monkeypatch, FakeCall(reply="Something else entirely 7"))
    assert run("Draft with 7.", "/not-a-route") == "Draft with 7."
    assert fake.calls == []


def test_blank_text_is_noop(monkeypatch, on):
    fake = install(monkeypatch, FakeCall(reply="x"))
    assert run("", "/ask") == ""
    assert run("   ", "/ask") == "   "
    assert fake.calls == []


# ---------- prose ----------

DRAFT = "The company earned a return on invested capital of 14.2% against a 9% cost of capital in 2024."


def test_prose_rewrite_accepted(monkeypatch, on):
    good = "In 2024 the company earned 14.2% on its invested capital. Its cost of capital was 9%."
    fake = install(monkeypatch, FakeCall(reply=good))
    assert run(DRAFT, "/ask") == good
    assert len(fake.calls) == 1
    system, text, label = fake.calls[0]
    assert system == rewrite.REWRITE_SYSTEM
    assert DRAFT in text and label == "/ask"


def test_prose_rejected_when_number_missing(monkeypatch, on):
    install(monkeypatch, FakeCall(reply="In 2024 the company earned 14.2% on its invested capital, above its cost."))
    assert run(DRAFT, "/explain") == DRAFT


def test_prose_rejected_when_too_short(monkeypatch, on):
    install(monkeypatch, FakeCall(reply="14.2% vs 9% in 2024."))
    assert run(DRAFT, "/ask") == DRAFT


def test_prose_rejected_when_empty(monkeypatch, on):
    install(monkeypatch, FakeCall(reply=""))
    assert run(DRAFT, "/ask") == DRAFT


def test_prose_rejected_when_call_raises(monkeypatch, on):
    install(monkeypatch, FakeCall(exc=RuntimeError("model down")))
    assert run(DRAFT, "/local/tutor") == DRAFT


# ---------- JSON: quiz ----------

QUIZ = {
    "questions": [
        {
            "id": "q1",
            "prompt": "What does a 15% ROIC against a 10% WACC tell you about the firm?",
            "choices": ["It creates value", "It destroys value", "Nothing at all"],
            "answer": 0,
            "explanation": "Each dollar reinvested earns 15% while capital costs 10%, so value is created.",
        }
    ]
}


def test_json_quiz_prompt_and_explanation_rewritten_rest_untouched(monkeypatch, on):
    fake = install(monkeypatch, FakeCall(fn=json_reply(lambda v: "PLAIN: " + v)))
    text = json.dumps(QUIZ)
    out = json.loads(run(text, "/learn/quiz"))
    q, orig = out["questions"][0], QUIZ["questions"][0]
    assert q["prompt"] == "PLAIN: " + orig["prompt"]
    assert q["explanation"] == "PLAIN: " + orig["explanation"]
    assert q["choices"] == orig["choices"]
    assert q["answer"] == 0 and q["id"] == "q1"
    # Only the two wording fields went to the model; choices never did.
    sent = json.loads(fake.calls[0][1])
    assert set(sent.values()) == {orig["prompt"], orig["explanation"]}
    assert fake.calls[0][0] == rewrite.REWRITE_JSON_SYSTEM


def test_json_reply_missing_key_keeps_draft(monkeypatch, on):
    def fn(text):
        req = json.loads(text)
        req.pop("1")
        return json.dumps({k: "PLAIN: " + v for k, v in req.items()})
    install(monkeypatch, FakeCall(fn=fn))
    text = json.dumps(QUIZ)
    assert run(text, "/learn/quiz") == text


def test_json_reply_not_json_keeps_draft(monkeypatch, on):
    install(monkeypatch, FakeCall(reply="I could not do that."))
    text = json.dumps(QUIZ)
    assert run(text, "/learn/quiz") == text


def test_json_field_dropping_number_keeps_only_that_field(monkeypatch, on):
    def mapping(v):
        if v.startswith("What does"):
            return "What does a high ROIC against a lower WACC tell you about the firm, in plain words?"
        return "PLAIN: " + v
    install(monkeypatch, FakeCall(fn=json_reply(mapping)))
    out = json.loads(run(json.dumps(QUIZ), "/learn/quiz"))
    q, orig = out["questions"][0], QUIZ["questions"][0]
    assert q["prompt"] == orig["prompt"]
    assert q["explanation"] == "PLAIN: " + orig["explanation"]


def test_json_call_raises_keeps_draft(monkeypatch, on):
    install(monkeypatch, FakeCall(exc=ValueError("boom")))
    text = json.dumps(QUIZ)
    assert run(text, "/learn/quiz") == text


# ---------- JSON: story inputs ----------

STORY = {
    "inputs": [
        {
            "key": "revenueGrowth",
            "value": 0.08,
            "unit": "%",
            "type": "growth",
            "tags": ["story", "growth"],
            "storyQuote": "I think sales grow 8% a year as stores open.",
            "proof": "Store count grew 6% a year over 5 years and same-store sales added 2%.",
        }
    ],
    "riskFlags": ["Margins fell 3 points in 2023.", "Debt rose to 2.1x EBITDA."],
}


def test_story_inputs_proof_rewritten_quote_and_value_untouched(monkeypatch, on):
    fake = install(monkeypatch, FakeCall(fn=json_reply(lambda v: "PLAIN: " + v)))
    out = json.loads(run(json.dumps(STORY), "/story-inputs"))
    item, orig = out["inputs"][0], STORY["inputs"][0]
    assert item["proof"] == "PLAIN: " + orig["proof"]
    for k in ("storyQuote", "value", "unit", "type", "tags", "key"):
        assert item[k] == orig[k]
    assert out["riskFlags"] == ["PLAIN: " + s for s in STORY["riskFlags"]]
    sent = set(json.loads(fake.calls[0][1]).values())
    assert orig["storyQuote"] not in sent
    assert "%" not in sent and "story" not in sent


# ---------- JSON embedded in prose ----------

def test_prose_around_json_is_kept(monkeypatch, on):
    install(monkeypatch, FakeCall(fn=json_reply(lambda v: "PLAIN: " + v)))
    body = {"cards": [{"front": "What is a 10% margin?", "back": "Profit of 10 cents per 1 dollar of sales."}]}
    text = "Here are your cards:\n" + json.dumps(body) + "\nGood luck."
    out = run(text, "/learn/cards")
    assert out.startswith("Here are your cards:\n")
    assert out.endswith("\nGood luck.")
    inner = json.loads(out[len("Here are your cards:\n"):-len("\nGood luck.")])
    assert inner["cards"][0]["front"] == "PLAIN: What is a 10% margin?"
    assert inner["cards"][0]["back"] == "PLAIN: Profit of 10 cents per 1 dollar of sales."


def test_json_without_rewrite_fields_never_calls(monkeypatch, on):
    fake = install(monkeypatch, FakeCall(reply="{}"))
    text = json.dumps({"score": 3, "choices": ["a", "b"]})
    assert run(text, "/learn/grade") == text
    assert fake.calls == []
