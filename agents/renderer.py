"""
agents/renderer.py — Agent 3: HTML/CSS Mockup Renderer

AI designs the layout, then we inject the real product image
as a base64 data URL — no token limit issues.
"""

from openai import OpenAI
import base64
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

client = OpenAI(
    api_key=os.environ.get("NEBIUS_API_KEY"),
    base_url="https://api.studio.nebius.com/v1/",
)

RENDERER_SYSTEM_PROMPT = """You are an expert UI designer and frontend developer. 
You create beautiful, self-contained HTML/CSS mockups for marketing assets.
All styles must be inline or in a <style> tag — no external dependencies.
Use PRODUCT_IMAGE_PLACEHOLDER exactly where the product image should appear — 
we will replace it with the real image automatically.
Always respond with raw HTML only. No explanation, no markdown fences."""

BILLBOARD_PROMPT = """Create a billboard mockup in HTML/CSS.

Region: {region}
Headline: {headline}
Subheadline: {subheadline}
CTA: {cta}
Visual tone: {visual_tone}
Color palette: {color_palette}
Product: {product_name}

Requirements:
- Fixed size: 900px wide x 350px tall
- Use a rich gradient background inspired by the color palette
- Place an <img src="PRODUCT_IMAGE_PLACEHOLDER" style="..."> tag — position it on the right side, max 300px wide, height auto
- Large bold headline on the left
- Subheadline below headline
- CTA button bottom left
- Dark semi-transparent overlay behind text if needed for readability
- All CSS in a style tag
- No external resources

Return only the HTML, nothing else."""

WEB_PDP_PROMPT = """Create a product detail page (PDP) mockup in HTML/CSS.

Region: {region}
Headline: {headline}
Subheadline: {subheadline}
Body copy: {body_copy}
CTA: {cta}
Visual tone: {visual_tone}
Color palette: {color_palette}
Product: {product_name}

Requirements:
- Fixed width: 900px, height auto
- Two column layout: image on LEFT, copy on RIGHT
- Left column: place <img src="PRODUCT_IMAGE_PLACEHOLDER" style="width:100%; height:400px; object-fit:cover; border-radius:8px;">
- Right column: headline, subheadline, body copy, CTA button
- Warm background color inspired by the palette
- Premium e-commerce feel
- All CSS in a style tag
- No external resources

Return only the HTML, nothing else."""


def run(localized_copy: dict, brand_context: dict, image_bytes: bytes, image_type: str) -> dict:
    """
    Run Agent 3 for all regions.
    AI generates layout with placeholder, then we inject the real image.
    """
    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")
    image_data_url = f"data:{image_type};base64,{image_b64}"

    visual_tone = brand_context.get("visual_tone", "warm, authentic")
    color_palette = ", ".join(brand_context.get("color_palette", []))
    product_name = brand_context.get("product_name", "Product")

    results = {}

    for region, copy in localized_copy.items():
        region_mockups = {}

        billboard_response = client.chat.completions.create(
            model="Qwen/Qwen2.5-VL-72B-Instruct",
            max_tokens=1500,
            messages=[
                {"role": "system", "content": RENDERER_SYSTEM_PROMPT},
                {"role": "user", "content": BILLBOARD_PROMPT.format(
                    region=region,
                    headline=copy.get("headline", ""),
                    subheadline=copy.get("subheadline", ""),
                    cta=copy.get("cta", ""),
                    visual_tone=visual_tone,
                    color_palette=color_palette,
                    product_name=product_name,
                )},
            ],
        )
        raw = billboard_response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("html"):
                raw = raw[4:]
        region_mockups["billboard"] = raw.strip().replace("PRODUCT_IMAGE_PLACEHOLDER", image_data_url)

        pdp_response = client.chat.completions.create(
            model="Qwen/Qwen2.5-VL-72B-Instruct",
            max_tokens=1500,
            messages=[
                {"role": "system", "content": RENDERER_SYSTEM_PROMPT},
                {"role": "user", "content": WEB_PDP_PROMPT.format(
                    region=region,
                    headline=copy.get("headline", ""),
                    subheadline=copy.get("subheadline", ""),
                    body_copy=copy.get("body_copy", ""),
                    cta=copy.get("cta", ""),
                    visual_tone=visual_tone,
                    color_palette=color_palette,
                    product_name=product_name,
                )},
            ],
        )
        raw = pdp_response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("html"):
                raw = raw[4:]
        region_mockups["web_pdp"] = raw.strip().replace("PRODUCT_IMAGE_PLACEHOLDER", image_data_url)

        results[region] = region_mockups

    return results
