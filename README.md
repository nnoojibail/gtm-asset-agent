# GTM Asset Agent

> Drop a product image + copy → get culturally adapted billboard and web mockups for every target market.

Built for the Mastering Agentic AI Bootcamp, Week 3 — The Gen Academy.

---

## What it does

Three specialized agents + one orchestrator:

| Agent | Job |
|---|---|
| **Agent 1 — Analyst** | Reads the image + copy → extracts brand context (tone, audience, visual style) |
| **Agent 2 — Localizer** | Adapts copy per region with cultural intelligence (not just translation) |
| **Human-in-the-loop gate** | Pipeline pauses after Agents 1 and 2 so the user can review all localized copy before rendering. Write actions (rendering, saving to memory) require human approval — reads are autonomous. |
| **Agent 3 — Renderer** | Generates billboard + web HTML/CSS mockups per region |
| **Orchestrator** | Sequences the pipeline, handles errors, manages human approval gate |

Memory: brand voice profiles persist across sessions in `memory/brand_memory.json`.

---

## Setup

```bash
# 1. Clone / download the project
cd gtm-asset-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .env.example .env
# Edit .env and paste your Anthropic API key

# 4. Run
streamlit run app.py
```

---

## Project structure

```
gtm-asset-agent/
├── app.py                    # Streamlit UI + orchestrator
├── requirements.txt
├── .env.example
├── agents/
│   ├── analyst.py            # Agent 1 — image + copy analysis (Phase 1)
│   ├── localizer.py          # Agent 2 — cultural localization (Phase 2)
│   └── renderer.py           # Agent 3 — HTML/CSS mockup generation (Phase 3)
├── memory/
│   ├── brand_memory.py       # JSON read/write for brand voice profiles
│   └── brand_memory.json     # Auto-created on first save
└── outputs/                  # Saved mockup HTML files
```

---

## Build phases

- [x] **Phase 0** — Project scaffold + Streamlit UI shell
- [ ] **Phase 1** — Agent 1: image vision analysis → brand context object
- [ ] **Phase 2** — Agent 2: cultural localization per region
- [ ] **Phase 3** — Agent 3: HTML/CSS mockup renderer
- [ ] **Phase 4** — Orchestrator: wire all agents, parallel region calls
- [ ] **Phase 5** — Memory: brand voice save/load + human approval gate
- [ ] **Phase 6** — Error handling, retry logic, demo polish

---

## Agent framework (one-liner)

> My agent helps a GTM or marketing professional transform a product image + copy into a localized, multi-format creative asset suite in a web app, replacing the 3–5 days of manual handoffs between copywriters, translators, and designers it takes today. It analyzes the image, adapts the copy for each region's cultural context, and renders billboard and web HTML/CSS mockups autonomously using 4 tools, hands off to a human for final approval before saving, and I'll know it works when a user can go from one image + one line of copy to 3 region-specific, 2-format mockups in under 5 minutes.

---

## Regions supported

| Code | Region | Localization approach |
|---|---|---|
| US | United States | Punchy, benefit-led, direct CTA |
| JP | Japan | High information density, formal tone, group/harmony emphasis |
| BR | Brazil | Warm, relational, vibrant energy, aspirational |
| DE | Germany | Precise, engineering-quality framing, understated |
| IN | India | Value + aspiration balance, family/community resonance |
