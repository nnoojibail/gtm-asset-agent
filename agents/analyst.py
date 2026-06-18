"""
agents/analyst.py — Agent 1: Image & Copy Analyst

Takes the uploaded image bytes + raw copy + brand name.
Returns a structured brand_context dict that all downstream agents use.
Also checks memory for existing brand voice and merges it in.
"""

from openai import OpenAI
import base64
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from memory.brand_memory import load_brand

# Nebius uses the OpenAI SDK with their base URL
client = OpenAI(
    api_key=os.environ.get("NEBIUS_API_KEY"),
    base_url="https://api.studio.nebius.com/v1/",
)

ANALYST_SYSTEM_PROMPT = """You are a senior brand strategist and creative director with deep expertise in 
global marketing. Your job is to analyze a product image and copy, then extract a structured brand context 
that will guide cultural localization and creative asset generation across multiple markets.

Be specific and observant. Notice visual details, implied cultural signals, color psychology, 
and the emotional register of the copy. Your output will be used by other AI agents — be precise.

Always respond with a valid JSON object only. No preamble, no explanation, no markdown fences."""

ANALYST_PROMPT = """Analyze this product image and the copy provided. Extract a structured brand context.

Copy: "{copy}"
Brand name: "{brand}"

Return a JSON object with exactly these fields:

{{
  "product_category": "what type of product this is",
  "product_name": "your best guess at the specific product name",
  "visual_tone": "2-3 adjectives describing the mood and aesthetic of the image",
  "color_palette": ["list of 3-5 dominant colors you observe, described in plain English"],
  "setting": "describe the scene/environment in the image",
  "cultural_signals": ["list any cultural markers, artifacts, or regional signals you detect in the image"],
  "implied_audience": "who this product seems to be made for",
  "copy_register": "what tone/register the copy uses (e.g. confident, warm, humorous, premium)",
  "copy_strategy": "what the copy is trying to do — what emotion or idea it leads with",
  "brand_personality": ["3-5 adjectives that describe the brand personality implied by image + copy together"],
  "visual_hierarchy_notes": "what the image draws the eye to first, second, third",
  "localization_watch": ["list 2-4 specific elements that may need cultural adaptation — things that could land differently in different markets"],
  "suggested_tone_per_format": {{
    "billboard": "what tone/approach works for large-format outdoor",
    "web_pdp": "what tone/approach works for a product detail page"
  }}
}}"""


def run(image_bytes: bytes, image_type: str, raw_copy: str, brand_name: str) -> dict:
    """
    Run Agent 1 analysis.

    Args:
        image_bytes: Raw image bytes
        image_type: MIME type e.g. 'image/png'
        raw_copy: The marketing copy the user entered
        brand_name: Brand name (used to load memory)

    Returns:
        brand_context dict
    """
    # Load existing brand memory if available
    existing_memory = load_brand(brand_name)
    memory_note = ""
    if existing_memory:
        memory_note = f"\n\nExisting brand memory found:\n{json.dumps(existing_memory, indent=2)}\nIncorporate this brand voice context into your analysis."

    # Resize image to reduce token usage
    from PIL import Image
    import io
    img = Image.open(io.BytesIO(image_bytes))
    img.thumbnail((200, 200))
    img = img.convert("RGB")
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=40)
    image_bytes = buffer.getvalue()
    image_type = "image/jpeg"
    print(f"DEBUG image size after resize: {len(image_bytes)} bytes")

    # Encode image to base64
    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")

    # Build the prompt
    user_prompt = ANALYST_PROMPT.format(
        copy=raw_copy,
        brand=brand_name,
    ) + memory_note

    # Call Nebius vision model
    response = client.chat.completions.create(
        model="Qwen/Qwen2.5-VL-72B-Instruct",
        max_tokens=800,
        messages=[
            {"role": "system", "content": ANALYST_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{image_type};base64,{image_b64}"},
                    },
                    {"type": "text", "text": user_prompt},
                ],
            },
        ],
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown fences if model added them
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    brand_context = json.loads(raw)

    # Attach metadata
    brand_context["brand_name"] = brand_name
    brand_context["raw_copy"] = raw_copy
    brand_context["had_prior_memory"] = existing_memory is not None

    return brand_context
