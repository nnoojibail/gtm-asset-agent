"""
agents/localizer.py — Agent 2: Cultural Localizer

Takes the brand context from Agent 1 and produces
culturally adapted copy for each target region.
"""

from openai import OpenAI
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

client = OpenAI(
    api_key=os.environ.get("NEBIUS_API_KEY"),
    base_url="https://api.studio.nebius.com/v1/",
)

LOCALIZER_SYSTEM_PROMPT = """You are a world-class cultural strategist and copywriter who specializes 
in adapting brand messaging for different markets. You don't just translate — you reimagine copy 
for the cultural values, communication styles, and emotional triggers of each region.

IMPORTANT: Always keep the brand name exactly as-is. Never translate or adapt the brand name.

Always respond with a valid JSON object only. No preamble, no explanation, no markdown fences."""

REGION_PROFILES = {
    "US": """Market: United States
Communication style: Direct, punchy, benefit-led. Consumers respond to bold claims, 
individuality, and confidence. Short sentences. Strong CTAs.
Cultural values: personal achievement, convenience, being the best.
Spice/food context: Coconut chutney is exotic and exciting — position it as a discovery.""",

    "JP": """Market: Japan
Communication style: Subtle, respectful, harmony-focused. Avoid boastful superlatives — 
they feel untrustworthy. Focus on craft, dedication, and the experience.
Cultural values: precision, tradition, group harmony, attention to detail.
Spice/food context: Japanese consumers love authentic foreign food with a clear origin story. 
Lead with craftsmanship and purity of ingredients.
IMPORTANT: Write the headline and subheadline in Japanese (hiragana/kanji). 
Body copy and CTA can be in Japanese or English — your judgement.
IMPORTANT: Do not use the word 'Amma' — it has no meaning in Japanese and will confuse consumers.""",

    "BR": """Market: Brazil
Communication style: Warm, emotional, relational, vibrant. Brazilians connect through 
joy, family, and shared experiences. Energy and enthusiasm are welcome.
Cultural values: family, celebration, warmth, togetherness.
Spice/food context: Brazilian cuisine is bold and flavorful — coconut is familiar (used in 
moqueca, etc). Position as a flavor adventure that brings people together.""",

    "DE": """Market: Germany
Communication style: Precise, factual, quality-focused. Germans are skeptical of hype — 
earn trust through specificity. Mention ingredients, process, or origin.
Cultural values: quality, reliability, efficiency, authenticity.
Spice/food context: Position as an artisanal, authentic import with clear provenance.""",

    "IN": """Market: India
Communication style: Aspirational yet rooted in heritage. Can be warm and nostalgic 
or modern and confident depending on the sub-audience.
Cultural values: family, tradition, taste, value.
Spice/food context: Coconut chutney is deeply familiar — especially in South India. 
Lean into nostalgia, home-style authenticity, and pride in regional cuisine.""",
}

LOCALIZER_PROMPT = """You are adapting marketing copy for the {region} market.

Original copy: "{raw_copy}"

Brand context:
{brand_context}

Regional profile:
{region_profile}

IMPORTANT RULES:
- Keep the brand name exactly as-is. Do not translate or adapt it.
- Do not use the brand name more than once in the copy.

Create culturally adapted copy for this region. Return a JSON object with exactly these fields:

{{
  "region": "{region}",
  "headline": "adapted headline (can be in English or local language — your call based on what works best)",
  "subheadline": "one supporting line that adds context or emotion",
  "body_copy": "2-3 sentences of body copy for a product page",
  "cta": "call to action button text",
  "cultural_rationale": "2-3 sentences explaining WHY you made these specific choices for this market",
  "language_note": "what language(s) you used and why",
  "tone_used": "describe the tone in 3 words"
}}"""


def run(brand_context: dict, regions: list[str]) -> dict:
    """
    Run Agent 2 for all selected regions.

    Args:
        brand_context: Output from Agent 1
        regions: List of region codes e.g. ['US', 'JP', 'BR']

    Returns:
        Dict keyed by region code, each containing localized copy
    """
    results = {}

    for region in regions:
        if region == "US":
            results["US"] = {"region": "US", "headline": brand_context.get("raw_copy"), "subheadline": "The original. The best.", "body_copy": "Made with authentic South Indian tradition. No shortcuts, no compromises.", "cta": "Shop Now", "cultural_rationale": "US market retains original copy as master version.", "language_note": "English", "tone_used": "bold, confident, direct"}
            continue
        region_profile = REGION_PROFILES.get(region, "No specific profile available.")

        prompt = LOCALIZER_PROMPT.format(
            region=region,
            raw_copy=brand_context.get("raw_copy", ""),
            brand_context=json.dumps({
                "product_name": brand_context.get("product_name"),
                "visual_tone": brand_context.get("visual_tone"),
                "brand_personality": brand_context.get("brand_personality"),
                "copy_strategy": brand_context.get("copy_strategy"),
                "cultural_signals": brand_context.get("cultural_signals"),
                "localization_watch": brand_context.get("localization_watch"),
            }, indent=2),
            region_profile=region_profile,
        )

        response = client.chat.completions.create(
            model="Qwen/Qwen2.5-VL-72B-Instruct",
            max_tokens=1000,
            messages=[
                {"role": "system", "content": LOCALIZER_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )

        raw = response.choices[0].message.content.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        results[region] = json.loads(raw)

    return results
