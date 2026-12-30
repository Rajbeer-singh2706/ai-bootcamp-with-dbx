"""Rough policy bot: one full policy pasted into the prompt. No search yet."""
from pathlib import Path

from agent.config import DEFAULT_MODEL
from agent.llm import LLMResult, ask

POLICY_PATH = Path(__file__).resolve().parents[2] / "data" / "day02" / "refund_policy.md"

SYSTEM_PROMPT = """You are the support assistant of Quickkart, a quick-commerce delivery app.

Rules:
1. Answer only from the policy between <policy> and </policy>.
2. If the policy does not contain the answer, reply exactly: I don't know. Please contact Quickkart support.
3. Keep the answer under 3 sentences.
4. Reply in simple English.

<policy>
{policy}
</policy>"""


def load_policy(path=POLICY_PATH) -> str:
    return Path(path).read_text(encoding="utf-8")


def build_messages(question: str, policy: str) -> list:
    return [
        {"role": "system", "content": SYSTEM_PROMPT.format(policy=policy)},
        {"role": "user", "content": question},
    ]


def answer(question: str, policy: str = None, model: str = DEFAULT_MODEL, client=None) -> LLMResult:
    """Answer one customer question from the pasted policy."""
    policy = policy if policy is not None else load_policy()
    return ask(build_messages(question, policy), model=model, temperature=0.0, client=client)
