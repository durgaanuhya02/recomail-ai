import json
import re
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from .config import (
    LLM_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL,
    GEMINI_API_KEY, GEMINI_MODEL, SEGMENT_TONE,
    GROQ_API_KEY, GROQ_MODEL,
)
from .models import CustomerRow, GeneratedEmail


def _build_prompt(customer: CustomerRow) -> str:
    tone = SEGMENT_TONE.get(customer.segment, "friendly")
    products = [p.strip() for p in customer.purchase_history.split(",") if p.strip()]
    product_list = ", ".join(products)

    return f"""You are a retail email marketing specialist. Generate a personalized product recommendation email for the following customer.

Customer Details:
- Name: {customer.name}
- Segment: {customer.segment}
- Past Purchases: {product_list}
- Tone to use: {tone}

Instructions:
1. Write a compelling subject line (max 60 characters).
2. Write a personalized email body that:
   - Opens with a warm, segment-appropriate greeting using the customer's first name
   - References at least one of their past purchases naturally
   - Recommends 2-3 complementary or upgraded products with brief highlights
   - Uses a {tone} tone throughout
3. Write a strong call-to-action (CTA) sentence (e.g., "Shop now and save 20%!").

Respond ONLY with valid JSON in this exact format (no markdown, no extra text):
{{
  "subject": "...",
  "body": "...",
  "cta": "..."
}}"""


def _parse_llm_json(raw: str) -> dict:
    """Extract JSON from LLM response, handling markdown code fences."""
    raw = raw.strip()
    # Strip markdown code fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


# ── OpenAI ──────────────────────────────────────────────────────────────────

async def _call_openai(prompt: str) -> dict:
    from openai import AsyncOpenAI, APIError, RateLimitError

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((RateLimitError, APIError)),
        reraise=True,
    )
    async def _inner():
        client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=600,
        )
        return _parse_llm_json(response.choices[0].message.content)

    return await _inner()


# ── Gemini ───────────────────────────────────────────────────────────────────

async def _call_gemini(prompt: str) -> dict:
    from google import genai
    from google.genai import types

    async def _inner():
        client = genai.Client(api_key=GEMINI_API_KEY)
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.8,
                    max_output_tokens=600,
                ),
            )
        )
        return _parse_llm_json(response.text)

    def _parse_retry_delay(exc: Exception) -> float:
        """Extract retryDelay seconds from a Gemini 429 error string."""
        match = re.search(r"'retryDelay':\s*'(\d+)s'", str(exc))
        if match:
            return float(match.group(1)) + 2  # add 2s buffer
        return 30.0  # safe default

    last_exc = None
    for attempt in range(4):
        try:
            return await _inner()
        except Exception as e:
            last_exc = e
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                wait = _parse_retry_delay(e)
            else:
                wait = [2, 4, 8, 16][attempt]
            await asyncio.sleep(wait)
    raise last_exc


# ── Groq ─────────────────────────────────────────────────────────────────────

async def _call_groq(prompt: str) -> dict:
    from groq import AsyncGroq

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def _inner():
        client = AsyncGroq(api_key=GROQ_API_KEY)
        response = await client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=600,
        )
        return _parse_llm_json(response.choices[0].message.content)

    return await _inner()


# ── Public interface ─────────────────────────────────────────────────────────

async def generate_email(customer: CustomerRow, provider: str | None = None) -> GeneratedEmail:
    """Generate a personalized email for one customer. Returns GeneratedEmail."""
    used_provider = (provider or LLM_PROVIDER).lower()
    prompt = _build_prompt(customer)

    try:
        if used_provider == "gemini":
            data = await _call_gemini(prompt)
        elif used_provider == "groq":
            data = await _call_groq(prompt)
        else:
            data = await _call_openai(prompt)

        return GeneratedEmail(
            customer_id=customer.customer_id,
            email_address=customer.email,
            name=customer.name,
            segment=customer.segment,
            subject=data.get("subject", ""),
            body=data.get("body", ""),
            cta=data.get("cta", ""),
        )
    except Exception as exc:
        return GeneratedEmail(
            customer_id=customer.customer_id,
            email_address=customer.email,
            name=customer.name,
            segment=customer.segment,
            subject="",
            body="",
            cta="",
            error=str(exc),
        )
