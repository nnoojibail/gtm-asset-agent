"""
app.py — GTM Asset Agent
Phase 0: UI shell with all inputs wired, ready for agent integration.
"""

import streamlit as st
from PIL import Image
import io
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from memory.brand_memory import load_brand, list_brands

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="GTM Asset Agent",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Styles ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Base */
  [data-testid="stAppViewContainer"] {
    background: #0f0f13;
    color: #f0ede8;
  }
  [data-testid="stSidebar"] {
    background: #16161d;
    border-right: 1px solid #2a2a35;
  }

  /* Typography */
  h1, h2, h3 { font-family: 'Georgia', serif; letter-spacing: -0.02em; }
  .brand-eyebrow {
    font-size: 11px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #7c6af7;
    font-family: monospace;
    margin-bottom: 4px;
  }
  .app-title {
    font-size: 2.2rem;
    font-weight: 700;
    color: #f0ede8;
    margin: 0 0 6px 0;
    line-height: 1.1;
  }
  .app-subtitle {
    font-size: 0.95rem;
    color: #888;
    margin-bottom: 32px;
  }

  /* Input panels */
  .input-panel {
    background: #16161d;
    border: 1px solid #2a2a35;
    border-radius: 10px;
    padding: 24px;
    margin-bottom: 16px;
  }
  .panel-label {
    font-size: 11px;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #7c6af7;
    font-family: monospace;
    margin-bottom: 12px;
  }

  /* Region pills */
  .region-row { display: flex; gap: 8px; flex-wrap: wrap; }

  /* Status badge */
  .status-idle {
    display: inline-block;
    background: #1e1e2a;
    border: 1px solid #2a2a35;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 12px;
    color: #666;
    font-family: monospace;
  }
  .status-running {
    display: inline-block;
    background: #1a1a2e;
    border: 1px solid #7c6af7;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 12px;
    color: #7c6af7;
    font-family: monospace;
  }

  /* Output tabs */
  [data-testid="stTab"] { font-family: monospace; font-size: 13px; }

  /* Hide Streamlit branding */
  #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "brand_context": None,       # Output of Agent 1
        "localized_copy": {},        # Output of Agent 2, keyed by region
        "mockups": {},               # Output of Agent 3, keyed by region+format
        "agent_status": "idle",      # idle | running | awaiting_approval | done
        "uploaded_image_bytes": None,
        "approved": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="brand-eyebrow">GTM Asset Agent</div>', unsafe_allow_html=True)
    st.markdown("### Brand Memory")

    known_brands = list_brands()
    if known_brands:
        st.markdown(f"**{len(known_brands)} brand(s) in memory:**")
        for b in known_brands:
            from memory.brand_memory import list_campaigns, load_campaign
            campaigns = list_campaigns(b)
            if campaigns:
                st.markdown(f"**{b}**")
                for c in campaigns:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        if st.button(f"📁 {c}", key=f"load_{b}_{c}"):
                            campaign_data = load_campaign(b, c)
                            if campaign_data:
                                st.session_state.brand_context = campaign_data["brand_context"]
                                st.session_state.localized_copy = campaign_data["localized_copy"]
                                st.session_state.mockups = campaign_data["mockups"]
                                st.session_state.approved = True
                                st.session_state.agent_status = "done"
                                st.rerun()
                    with col2:
                        if st.button("🗑️", key=f"del_{b}_{c}"):
                            from memory.brand_memory import delete_campaign
                            delete_campaign(b, c)
                            st.rerun()
            else:
                st.markdown(f"- `{b}` — no campaigns yet")
    else:
        st.markdown("*No brands saved yet.*")
    st.divider()
    st.markdown("### How it works")
    st.markdown("""
1. Upload your product image  
2. Enter your copy & brand name  
3. Select target regions  
4. Agent analyzes, localizes & renders  
5. Review & approve outputs  
""")


# ── Main layout ───────────────────────────────────────────────────────────────
st.markdown('<div class="brand-eyebrow">Creative Intelligence</div>', unsafe_allow_html=True)
st.markdown('<h1 class="app-title">GTM Asset Agent</h1>', unsafe_allow_html=True)
st.markdown('<p class="app-subtitle">Drop an image + copy. Get billboard and web mockups in every market, culturally adapted.</p>', unsafe_allow_html=True)

# Two-column input layout
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="panel-label">01 — Product Image</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your product image here",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed",
    )
    if uploaded_file:
        img_bytes = uploaded_file.read()
        st.session_state.uploaded_image_bytes = img_bytes
        image = Image.open(io.BytesIO(img_bytes))
        st.image(image, use_container_width=True)

with col_right:
    st.markdown('<div class="panel-label">02 — Campaign Details</div>', unsafe_allow_html=True)

    brand_name = st.text_input(
        "Brand name",
        placeholder="e.g. Luma Sports",
        help="Used to load and save brand voice memory",
    )

    campaign_name = st.text_input(
        "Campaign name",
        placeholder="e.g. Summer 2025 Launch",
    )

    raw_copy = st.text_area(
        "Your copy",
        placeholder="e.g. Run faster. Live lighter. The new Luma Air — engineered for everything.",
        height=120,
    )

    st.markdown('<div class="panel-label" style="margin-top:20px">03 — Target Regions</div>', unsafe_allow_html=True)

    REGIONS = {
        "🇺🇸 United States": "US",
        "🇯🇵 Japan": "JP",
        "🇧🇷 Brazil": "BR",
        "🇩🇪 Germany": "DE",
        "🇮🇳 India": "IN",
    }

    selected_regions = []
    region_cols = st.columns(len(REGIONS))
    for i, (label, code) in enumerate(REGIONS.items()):
        with region_cols[i]:
            if st.checkbox(label.split(" ")[0], value=(code in ["US", "JP", "BR"]), key=f"region_{code}"):
                selected_regions.append(code)

    # Show full names of selected
    if selected_regions:
        names = [k for k, v in REGIONS.items() if v in selected_regions]
        st.caption(f"Selected: {', '.join(names)}")


# ── Run button + validation ───────────────────────────────────────────────────
st.divider()

run_col, status_col = st.columns([1, 3])

with run_col:
    run_disabled = not (
        st.session_state.uploaded_image_bytes
        and brand_name.strip()
        and raw_copy.strip()
        and selected_regions
    )
    run_clicked = st.button(
        "Generate Assets →",
        disabled=run_disabled,
        use_container_width=True,
        type="primary",
    )

with status_col:
    status = st.session_state.agent_status
    if status == "idle":
        st.markdown('<span class="status-idle">● idle — ready to run</span>', unsafe_allow_html=True)
    elif status == "running":
        st.markdown('<span class="status-running">◈ agent running…</span>', unsafe_allow_html=True)
    elif status == "awaiting_approval":
        st.markdown('<span class="status-running">◎ awaiting your approval</span>', unsafe_allow_html=True)
    elif status == "done":
        st.markdown('<span class="status-idle">✓ complete</span>', unsafe_allow_html=True)

if run_disabled and not st.session_state.uploaded_image_bytes:
    st.caption("Upload an image, fill in brand name + copy, and select at least one region to continue.")


# ── Output area (populated by agents in Phase 1+) ────────────────────────────
if run_clicked:
    st.session_state.agent_status = "running"
    st.session_state.brand_context = None
    st.session_state.localized_copy = {}
    st.session_state.mockups = {}
    st.session_state.approved = False

    # Detect image MIME type from filename
    fname = uploaded_file.name.lower()
    if fname.endswith(".png"):
        img_mime = "image/png"
    elif fname.endswith((".jpg", ".jpeg")):
        img_mime = "image/jpeg"
    elif fname.endswith(".webp"):
        img_mime = "image/webp"
    else:
        img_mime = "image/png"

    # ── Agent 1: Image & Copy Analysis ───────────────────────────────────────
    with st.spinner("Agent 1 — Analyzing image and copy…"):
        try:
            from agents.analyst import run as run_analyst
            brand_context = run_analyst(
                image_bytes=st.session_state.uploaded_image_bytes,
                image_type=img_mime,
                raw_copy=raw_copy.strip(),
                brand_name=brand_name.strip(),
            )
            st.session_state.brand_context = brand_context
            st.success("✓ Brand analysis complete")
        except Exception as e:
            st.error(f"Agent 1 failed: {e}")
            st.session_state.agent_status = "idle"
            st.stop()

    # ── Agent 2: Cultural Localization ───────────────────────────────────────
    with st.spinner("Agent 2 — Localizing copy for each region…"):
        try:
            from agents.localizer import run as run_localizer
            localized_copy = run_localizer(
                brand_context=st.session_state.brand_context,
                regions=selected_regions,
            )
            st.session_state.localized_copy = localized_copy
            st.success("✓ Localization complete")
        except Exception as e:
            st.error(f"Agent 2 failed: {e}")
            st.session_state.agent_status = "idle"
            st.stop()


    # ── Agent 3: HTML Mockup Renderer ───────────────────────────────────────
    

    st.session_state.agent_status = "awaiting_approval" if st.session_state.brand_context else "idle"

if st.session_state.brand_context or st.session_state.mockups:
    st.divider()
    st.markdown("### Output")

    tab_labels = ["📋 Brand Analysis"]
    for r in st.session_state.localized_copy.keys():
        region_emoji = {"US": "🇺🇸", "JP": "🇯🇵", "BR": "🇧🇷", "DE": "🇩🇪", "IN": "🇮🇳"}.get(r, "🌍")
        tab_labels.append(f"{region_emoji} {r}")
    tab_labels.append("✅ Approve & Save")

    output_tabs = st.tabs(tab_labels)

    with output_tabs[0]:
        ctx = st.session_state.brand_context
        if ctx:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Product**")
                st.markdown(f"`{ctx.get('product_name', '—')}`")
                st.markdown(f"*{ctx.get('product_category', '')}*")

                st.markdown("**Visual Tone**")
                st.markdown(ctx.get('visual_tone', '—'))

                st.markdown("**Color Palette**")
                for c in ctx.get('color_palette', []):
                    st.markdown(f"- {c}")

                st.markdown("**Copy Register**")
                st.markdown(ctx.get('copy_register', '—'))

                st.markdown("**Copy Strategy**")
                st.markdown(ctx.get('copy_strategy', '—'))

            with col2:
                st.markdown("**Brand Personality**")
                for p in ctx.get('brand_personality', []):
                    st.markdown(f"- {p}")

                st.markdown("**Cultural Signals Detected**")
                for s in ctx.get('cultural_signals', []):
                    st.markdown(f"- {s}")

                st.markdown("**⚠️ Localization Watch**")
                for w in ctx.get('localization_watch', []):
                    st.markdown(f"- {w}")

                st.markdown("**Format Tone Guidance**")
                tones = ctx.get('suggested_tone_per_format', {})
                st.markdown(f"*Billboard:* {tones.get('billboard', '—')}")
                st.markdown(f"*Web PDP:* {tones.get('web_pdp', '—')}")

            with st.expander("Raw JSON"):
                st.json(ctx)
        else:
            st.caption("Brand analysis will appear here after running.")

    # Localization tabs (Phase 2 — populated later)
    for i, region_code in enumerate(st.session_state.localized_copy.keys()):
        with output_tabs[i + 1]:
            data = st.session_state.localized_copy[region_code]
            st.markdown(f"**Headline:** {data.get('headline', '—')}")
            st.markdown(f"**Subheadline:** {data.get('subheadline', '—')}")
            st.markdown(f"**Body:** {data.get('body_copy', '—')}")
            st.markdown(f"**CTA:** {data.get('cta', '—')}")
            st.markdown(f"**Cultural rationale:** {data.get('cultural_rationale', '—')}")

            # Mockup tabs per region
            if region_code in st.session_state.mockups:
                m = st.session_state.mockups[region_code]
                m_tabs = st.tabs(["📋 Billboard", "🖥️ Web PDP"])
                with m_tabs[0]:
                    st.components.v1.html(m.get("billboard", ""), height=400, scrolling=True)
                with m_tabs[1]:
                    st.components.v1.html(m.get("web_pdp", ""), height=600, scrolling=True)

    # Approve & Save tab
    with output_tabs[-1]:
        if st.session_state.brand_context and not st.session_state.approved:
            st.markdown("Review the outputs above, then approve to save brand voice to memory.")
            campaign_to_save = st.text_input("Campaign name to save", value="Launch 2025", key="save_campaign")
    with output_tabs[-1]:
        if st.session_state.brand_context and not st.session_state.approved:
            st.markdown("Review the outputs above, then approve to render mockups and save brand voice.")
            if st.button("✅ Approve copy & render mockups", type="primary"):
                img_mime = "image/png"
                with st.spinner("Agent 3 — Rendering mockups…"):
                    try:
                        from agents.renderer import run as run_renderer
                        mockups = run_renderer(
                            localized_copy=st.session_state.localized_copy,
                            brand_context=st.session_state.brand_context,
                            image_bytes=st.session_state.uploaded_image_bytes,
                            image_type=img_mime,
                        )
                        st.session_state.mockups = mockups
                        from memory.brand_memory import save_brand
                        ctx = st.session_state.brand_context
                        save_brand(brand_name.strip(), {
                            "tone": ", ".join(ctx.get("brand_personality", [])),
                            "visual_tone": ctx.get("visual_tone"),
                            "copy_register": ctx.get("copy_register"),
                            "campaign_name": campaign_name,
                            "cultural_signals": ctx.get("cultural_signals", []),
                        })
                        from memory.brand_memory import save_campaign
                        save_campaign(brand_name.strip(), campaign_name, ctx, st.session_state.localized_copy, st.session_state.mockups)
                        st.session_state.approved = True
                        st.session_state.agent_status = "done"
                        st.success("✓ Mockups rendered and brand voice saved!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Agent 3 failed: {e}")
        elif st.session_state.approved:
            st.success("✓ Already approved and saved.")
