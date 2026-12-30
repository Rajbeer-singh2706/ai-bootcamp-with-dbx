"""Run the same questions on several models and choose one with numbers."""
import re

from agent.policy_bot import answer


def is_correct(text: str, must_include: list) -> bool:
    """Rough check: every expected word or number must appear in the answer.

    Whole words only, so "2" does not match "24" and "no" does not match "not".
    Day 12 replaces this with a proper evaluation.
    """
    text = text.lower().replace("\u2019", "'")
    return all(
        re.search(rf"(?<!\w){re.escape(word.lower())}(?!\w)", text) for word in must_include
    )


def run_comparison(models: list, questions: list, policy: str, client=None) -> list:
    """Return one row per model and question. A failed call becomes a wrong answer."""
    rows = []
    for model in models:
        for q in questions:
            row = {"model": model, "id": q["id"], "question": q["question"]}
            try:
                r = answer(q["question"], policy=policy, model=model, client=client)
                row.update(
                    answer=r.text,
                    correct=is_correct(r.text, q["must_include"]),
                    input_tokens=r.input_tokens,
                    output_tokens=r.output_tokens,
                    latency_s=r.latency_s,
                    cost_usd=r.cost_usd,
                    error="",
                )
            except Exception as e:  # keep going, and show the error in the table
                row.update(answer="", correct=False, input_tokens=0, output_tokens=0,
                           latency_s=0.0, cost_usd=0.0, error=str(e)[:200])
            rows.append(row)
    return rows


def summarize(rows: list) -> list:
    """Return one scorecard row per model. Averages use successful calls only."""
    summary = []
    for model in dict.fromkeys(r["model"] for r in rows):
        mine = [r for r in rows if r["model"] == model]
        ok = [r for r in mine if not r["error"]]
        n = len(ok) or 1
        summary.append({
            "model": model,
            "correct": sum(r["correct"] for r in mine),
            "total": len(mine),
            "failed_calls": len(mine) - len(ok),
            "avg_latency_s": round(sum(r["latency_s"] for r in ok) / n, 2),
            "avg_output_tokens": round(sum(r["output_tokens"] for r in ok) / n),
            "usd_per_1000_questions": round(1000 * sum(r["cost_usd"] for r in ok) / n, 4),
        })
    return summary


def pick_model(summary: list, min_correct: int, max_latency_s: float):
    """Cheapest model that is accurate enough and fast enough, or None."""
    passing = [
        s for s in summary
        if s["failed_calls"] == 0
        and s["correct"] >= min_correct
        and s["avg_latency_s"] <= max_latency_s
    ]
    return min(passing, key=lambda s: s["usd_per_1000_questions"])["model"] if passing else None
