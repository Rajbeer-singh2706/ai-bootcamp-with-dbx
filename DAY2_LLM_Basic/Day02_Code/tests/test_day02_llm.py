"""Offline tests: they use a fake client, so they need no workspace and cost nothing."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent import compare, llm, policy_bot  # noqa: E402


class FakeClient:
    def __init__(self, content="Within 24 hours.", chunks=None):
        self.requests = []
        self.content = content
        self.chunks = chunks or []
        self.chat = NS(completions=NS(create=self.create))

    def create(self, **request):
        self.requests.append(request)
        if request.get("stream"):
            return iter([NS(choices=[NS(delta=NS(content=c))]) for c in self.chunks] + [NS(choices=[])])
        words = sum(len(m["content"].split()) for m in request["messages"])
        return NS(
            choices=[NS(message=NS(content=self.content), finish_reason="stop")],
            usage=NS(prompt_tokens=words + 10, completion_tokens=5),
        )


def test_extract_text_handles_both_shapes():
    blocks = [
        {"type": "reasoning", "summary": [{"type": "summary_text", "text": "thinking"}]},
        {"type": "text", "text": "24 hours"},
    ]
    assert llm.extract_text(" 24 hours ") == "24 hours"
    assert llm.extract_text(blocks) == "24 hours"
    assert llm.extract_text(None) == ""


def test_cost_uses_both_rates():
    assert llm.cost_usd("gpt-oss-20b", 1_000_000, 0) == pytest.approx(0.07)
    assert llm.cost_usd("gpt-oss-20b", 0, 1_000_000) == pytest.approx(0.30002)


def test_reasoning_effort_only_for_reasoning_models():
    client = FakeClient()
    llm.ask("hi", model="gemma-12b", client=client)
    llm.ask("hi", model="gpt-oss-20b", client=client)
    assert "reasoning_effort" not in client.requests[0]
    assert client.requests[1]["reasoning_effort"] == "low"


def test_count_tokens_removes_formatting_tokens():
    assert llm.count_tokens("one two three", client=FakeClient()) == 3


def test_streaming_keeps_spaces_and_skips_empty_chunks():
    out = llm.ask_stream("hi", client=FakeClient(chunks=["", "24", " ", "hours", None]))
    assert out["text"] == "24 hours"
    assert out["first_text_s"] is not None


def test_policy_is_in_the_system_message():
    system, user = policy_bot.build_messages("How long?", policy_bot.load_policy())
    assert "QK-REF-01" in system["content"]
    assert user == {"role": "user", "content": "How long?"}


def test_is_correct_matches_whole_words():
    assert compare.is_correct("Within 24 hours.", ["24"])
    assert not compare.is_correct("Within 24 hours.", ["2"])
    assert not compare.is_correct("It is not needed", ["no"])
    assert compare.is_correct("I don\u2019t know. Please contact support.", ["i don't know"])


def test_failed_call_is_counted_and_blocks_the_model():
    class Broken(FakeClient):
        def create(self, **request):
            raise RuntimeError("rate limit")

    q = [{"id": "Q1", "question": "x", "must_include": ["24"]}]
    s = compare.summarize(compare.run_comparison(["gemma-12b"], q, "policy", client=Broken()))
    assert s[0]["failed_calls"] == 1
    assert compare.pick_model(s, min_correct=0, max_latency_s=9) is None


def test_pick_model_takes_cheapest_that_passes():
    def s(model, correct, latency, usd):
        return dict(model=model, correct=correct, failed_calls=0, avg_latency_s=latency,
                    usd_per_1000_questions=usd)

    summary = [s("cheap-wrong", 4, 1, 0.01), s("good", 8, 2, 0.05), s("costly", 8, 1, 0.2)]
    assert compare.pick_model(summary, 7, 5) == "good"


def test_available_models_skips_missing():
    assert llm.available_models({"databricks-gpt-oss-20b"}, client=FakeClient()) == ["gpt-oss-20b"]


def test_available_models_skips_retired():
    class Retired(FakeClient):
        def create(self, **request):
            if "gemma" in request["model"]:
                raise RuntimeError("This endpoint is deprecated")
            return super().create(**request)

    names = {cfg["endpoint"] for cfg in llm.MODELS.values()}
    assert llm.available_models(names, client=Retired()) == ["gpt-oss-20b", "gpt-oss-120b"]


def test_question_file_is_valid():
    qs = json.loads((ROOT / "data/day02/test_questions.json").read_text(encoding="utf-8"))
    assert len(qs) == 8 and all(q["must_include"] for q in qs)
