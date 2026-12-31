"""One small wrapper for every model call in the project.

Every call returns the answer together with tokens, latency and cost,
so these numbers are visible from the first day.
"""
import time
from dataclasses import dataclass

from agent.config import DBU_PRICE_USD, DEFAULT_MODEL, MODELS

_client = None


def get_client():
    """Create the client once. In a notebook it signs in as you, so no token is needed."""
    global _client
    if _client is None:
        from databricks_openai import DatabricksOpenAI

        _client = DatabricksOpenAI(timeout=60, max_retries=3)
    return _client


@dataclass
class LLMResult:
    model: str
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    cost_usd: float
    finish_reason: str


def extract_text(content) -> str:
    """Return only the answer text.

    Gemma returns a string. GPT OSS returns a list with a reasoning block
    and a text block, so we keep the text block.
    """
    if content is None:
        return ""
    if isinstance(content, str):
        return content.strip()
    parts = []
    for block in content:
        if not isinstance(block, dict):
            block = block.model_dump()
        if block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "".join(parts).strip()


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Cost of one call at list price."""
    rate = MODELS[model]
    dbus = (
        input_tokens * rate["input_dbu"] + output_tokens * rate["output_dbu"]
    ) / 1_000_000
    return dbus * DBU_PRICE_USD


def build_request(messages, model, temperature, max_tokens) -> dict:
    """Build the request once, so normal and streaming calls send the same thing."""
    request = {
        "model": MODELS[model]["endpoint"],
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if MODELS[model]["reasoning"]:
        # Less hidden thinking: faster and cheaper for simple questions.
        request["reasoning_effort"] = "low"
    return request


def ask(messages, model=DEFAULT_MODEL, temperature=0.0, max_tokens=500, client=None) -> LLMResult:
    """Send messages to a model and return the answer with its numbers."""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    client = client or get_client()

    start = time.perf_counter()
    response = client.chat.completions.create(
        **build_request(messages, model, temperature, max_tokens)
    )
    latency = time.perf_counter() - start

    choice = response.choices[0]
    usage = response.usage
    return LLMResult(
        model=model,
        text=extract_text(choice.message.content),
        input_tokens=usage.prompt_tokens,
        output_tokens=usage.completion_tokens,
        latency_s=round(latency, 2),
        cost_usd=cost_usd(model, usage.prompt_tokens, usage.completion_tokens),
        finish_reason=choice.finish_reason or "",
    )


def ask_stream(prompt, model=DEFAULT_MODEL, max_tokens=300, client=None) -> dict:
    """Print the answer as it arrives and measure the time to the first text."""
    client = client or get_client()
    messages = [{"role": "user", "content": prompt}]

    start = time.perf_counter()
    first_text_at = None
    pieces = []
    stream = client.chat.completions.create(
        **build_request(messages, model, 0.0, max_tokens), stream=True
    )
    for chunk in stream:
        if not chunk.choices:
            continue
        content = chunk.choices[0].delta.content
        # Do not strip here: a chunk can be a single space.
        piece = content if isinstance(content, str) else extract_text(content)
        if piece:
            if first_text_at is None:
                first_text_at = time.perf_counter() - start
            pieces.append(piece)
            print(piece, end="", flush=True)
    print()
    return {
        "text": "".join(pieces),
        "first_text_s": round(first_text_at, 2) if first_text_at is not None else None,
        "total_s": round(time.perf_counter() - start, 2),
    }


def count_tokens(text: str, model=DEFAULT_MODEL, client=None) -> int:
    """Count the tokens in a text by asking the model itself.

    Each request also carries a few formatting tokens. We send a one-letter
    message first and subtract it, so the result can be off by a token or two.
    """
    baseline = ask("a", model=model, max_tokens=1, client=client).input_tokens - 1
    return ask(text, model=model, max_tokens=1, client=client).input_tokens - baseline


def available_models(client_names=None, client=None) -> list:
    """Return the project models that answer a test call in this workspace.

    A retired model can stay in the endpoint list, so the name alone is not
    enough. We send one very short message to each model and skip the failures.
    """
    if client_names is None:
        from databricks.sdk import WorkspaceClient

        client_names = {e.name for e in WorkspaceClient().serving_endpoints.list()}

    working = []
    for name, cfg in MODELS.items():
        if cfg["endpoint"] not in client_names:
            print(f"Skipped {name}: {cfg['endpoint']} is not in this workspace")
            continue
        try:
            ask("Hi", model=name, max_tokens=10, client=client)
            working.append(name)
        except Exception as e:
            print(f"Skipped {name}: {str(e)[:200]}")
    return working
