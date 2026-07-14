"""
Exercise 3: Structured output
====================================

What this teaches:
    Turning messy, human-shaped text into a typed, validated Python object
    in one API (Application Programming Interface) call, instead of
    parsing the model's free-text answer with regular expressions and
    hoping. You give Gemini a `response_schema` (a pydantic model) and
    `response_mime_type="application/json"`; the model is constrained to
    return JSON (JavaScript Object Notation) matching that shape, and
    pydantic validates it on the way back into your program.

How to run it:
    python phase-06-llm-apis-gemini/exercises/03_structured_output.py

What success looks like:
    - The messy invoice text below, printed once for reference.
    - A pretty-printed JSON object matching the Invoice schema: vendor,
      date, total, and a list of line items.
    - A final line: "All checks passed!"

If this fails:
    - GEMINI_API_KEY is not set -> this script prints setup instructions
      and exits cleanly (exit code 0) -- see phase-00-setup/LESSON.md,
      section 4.
    - HTTP (HyperText Transfer Protocol) 429 / "RESOURCE_EXHAUSTED" ->
      free-tier rate limit. Wait a minute and re-run. See
      https://ai.google.dev/gemini-api/docs/rate-limits
    - `pydantic.ValidationError` -> the model's JSON didn't match the
      Invoice schema. This is rare with `response_schema` set (that's the
      whole point of using it), but if it happens, print `response.text`
      raw and compare it against the Invoice model's fields below.
    - "model not found" for "gemini-2.5-flash" -> model names rotate;
      check https://ai.google.dev/gemini-api/docs/models and update
      MODEL_NAME.
"""

import os
import sys

from google import genai
from google.genai import types
from pydantic import BaseModel

MODEL_NAME = "gemini-2.5-flash"

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("GEMINI_API_KEY is not set.\n")
    print("This exercise needs a free Gemini API key to call the model.")
    print("Set it up once (see phase-00-setup/LESSON.md, section 4):")
    print('  1. Get a free key at https://aistudio.google.com')
    print('  2. In PowerShell:  setx GEMINI_API_KEY "your-key-here"')
    print("  3. Close and reopen your terminal, then re-run this script.")
    sys.exit(0)


# A deliberately messy, unstructured invoice -- the kind of text you'd get
# from an email body or an OCR (Optical Character Recognition) dump of a
# scanned PDF (Portable Document Format), not a clean form.
MESSY_INVOICE = """
Invoice from Northwind Office Supplies Co. -- billed 2026-03-14

Thanks for your order! Here's what you ordered and what it came to:
- 12 boxes of A4 paper @ $4.50 each
- 3 toner cartridges (HP compatible) @ $38.00 each
- 1 desk lamp @ $22.50

Grand total due: $180.50

Payment terms: net 30. Questions? reply to this email.
"""


class LineItem(BaseModel):
    """One line item on an invoice."""

    description: str
    quantity: float
    unit_price: float


class Invoice(BaseModel):
    """
    TODO 1: This model is missing two fields. Add them so it matches the
    invoice shape this exercise needs:
      - total: the invoice's grand total, as a float
      - line_items: a list of LineItem

    Hints:
      - `list[LineItem]` is valid Python 3.13 type syntax -- no need to
        import `List` from `typing`.
      - Field order doesn't matter to pydantic, but keeping `vendor`,
        `date`, `total`, `line_items` in that order will make the printed
        JSON easier to read against MESSY_INVOICE above.
    """

    vendor: str
    date: str


def extract_invoice(client: genai.Client, messy_text: str) -> Invoice:
    """
    TODO 2: Call `client.models.generate_content(...)` with:
      - model=MODEL_NAME
      - contents=messy_text
      - config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Invoice,
        )
    Then parse the JSON text Gemini returns into a validated `Invoice`
    instance using `Invoice.model_validate_json(response.text)`, and
    return it.

    Hints:
      - You don't need to write your own "extract the invoice fields"
        instructions in the prompt -- passing `response_schema=Invoice`
        is enough for Gemini to infer what's being asked, though adding a
        one-line instruction ("Extract this invoice's details.") doesn't
        hurt and can help on messier inputs than this one.
    """
    raise NotImplementedError(
        "TODO 2: call generate_content with response_schema=Invoice and "
        "parse response.text with Invoice.model_validate_json(...)"
    )


def _is_rate_limit_error(exc: Exception) -> bool:
    text = str(exc)
    return "429" in text or "RESOURCE_EXHAUSTED" in text


if __name__ == "__main__":
    print("=== Structured output: messy invoice -> validated Invoice ===\n")
    print("Input text:")
    print(MESSY_INVOICE)
    print()

    try:
        client = genai.Client()
        invoice = extract_invoice(client, MESSY_INVOICE)

        print("Extracted (validated) invoice:")
        print(invoice.model_dump_json(indent=2))
        print()

        assert isinstance(invoice, Invoice), "extract_invoice must return an Invoice instance"
        print("OK result is an Invoice instance")

        assert isinstance(invoice.total, float), (
            f"Expected invoice.total to be a float, got {type(invoice.total).__name__}"
        )
        print(f"OK invoice.total parses as a float: {invoice.total}")

        assert len(invoice.line_items) >= 1, "Expected at least one line item to be extracted"
        assert all(isinstance(item, LineItem) for item in invoice.line_items), (
            "Every entry in invoice.line_items must be a LineItem instance"
        )
        print(f"OK invoice.line_items has {len(invoice.line_items)} validated LineItem entries")

        print("\nAll checks passed!")

    except NotImplementedError:
        raise
    except Exception as exc:  # noqa: BLE001
        if _is_rate_limit_error(exc):
            print(
                "\nHit the free tier's rate limit (HTTP 429 / RESOURCE_EXHAUSTED).\n"
                "Wait a minute and re-run.\n"
                "See https://ai.google.dev/gemini-api/docs/rate-limits"
            )
            sys.exit(0)
        raise
