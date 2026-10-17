"""429 Survival Kit quick start. Requires: pip install openai
Env: OPENAI_BASE_URL, OPENAI_API_KEY, MODEL
"""
import os, random, time
from openai import OpenAI, RateLimitError

client = OpenAI(
    base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    api_key=os.environ["OPENAI_API_KEY"],
    max_retries=0,  # we handle retries ourselves
)

QUOTA_WORDS = ("insufficient_quota", "quota", "billing", "spend", "credit", "balance")
OVERLOAD_WORDS = ("overloaded", "capacity", "server is busy")

def classify_429(err: RateLimitError) -> str:
    """Return 'QUOTA', 'OVERLOAD' or 'RATE_LIMIT' for a 429 error."""
    body = (err.response.text or "").lower()
    if any(w in body for w in QUOTA_WORDS):
        return "QUOTA"
    if any(w in body for w in OVERLOAD_WORDS):
        return "OVERLOAD"
    return "RATE_LIMIT"

def with_retries(call, budget_s=60.0, base_s=1.0, cap_s=20.0):
    """Retry rate limits and overloads with full jitter inside a total time budget."""
    start, attempt = time.monotonic(), 0
    while True:
        try:
            return call()
        except RateLimitError as err:
            if classify_429(err) == "QUOTA":
                raise  # retrying a spend cap only burns time: alert a human
            retry_after = err.response.headers.get("retry-after", "")
            try:
                delay = float(retry_after)
            except ValueError:
                delay = random.uniform(0, min(cap_s, base_s * 2 ** attempt))  # full jitter
            if time.monotonic() - start + delay > budget_s:
                raise  # retry budget spent
            time.sleep(delay)
            attempt += 1

reply = with_retries(lambda: client.chat.completions.create(
    model=os.environ["MODEL"],  # any model ID your endpoint lists in GET /v1/models
    messages=[{"role": "user", "content": "Say hi in five words."}],
))
print(reply.choices[0].message.content)
