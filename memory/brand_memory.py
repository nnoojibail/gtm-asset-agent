"""
memory/brand_memory.py
Handles reading and writing brand voice profiles to a local JSON store.
"""

import json
import os
from datetime import datetime

MEMORY_PATH = os.path.join(os.path.dirname(__file__), "brand_memory.json")


def load_all() -> dict:
    """Load the full memory store. Returns empty dict if file doesn't exist."""
    if not os.path.exists(MEMORY_PATH):
        return {}
    with open(MEMORY_PATH, "r") as f:
        return json.load(f)


def load_brand(brand_name: str) -> dict | None:
    """Load a specific brand's profile. Returns None if not found."""
    store = load_all()
    return store.get(brand_name.lower().strip())


def save_brand(brand_name: str, profile: dict) -> None:
    """
    Save or update a brand profile.
    Merges with existing data rather than overwriting.
    """
    store = load_all()
    key = brand_name.lower().strip()

    existing = store.get(key, {})
    existing.update(profile)
    existing["last_updated"] = datetime.utcnow().isoformat()

    # Append to past_campaigns list without duplicating
    new_campaign = profile.get("campaign_name")
    if new_campaign:
        past = existing.get("past_campaigns", [])
        if new_campaign not in past:
            past.append(new_campaign)
        existing["past_campaigns"] = past

    store[key] = existing

    with open(MEMORY_PATH, "w") as f:
        json.dump(store, f, indent=2)


def list_brands() -> list[str]:
    """Return all known brand names in memory."""
    return list(load_all().keys())


def delete_brand(brand_name: str) -> bool:
    """Remove a brand profile. Returns True if deleted, False if not found."""
    store = load_all()
    key = brand_name.lower().strip()
    if key not in store:
        return False
    del store[key]
    with open(MEMORY_PATH, "w") as f:
        json.dump(store, f, indent=2)
    return True


def save_campaign(brand_name: str, campaign_name: str, brand_context: dict, localized_copy: dict, mockups: dict) -> None:
    """Save a full campaign including copy and mockups."""
    store = load_all()
    key = brand_name.lower().strip()
    
    if key not in store:
        store[key] = {"past_campaigns": []}
    
    campaigns = store[key].get("campaigns", {})
    campaigns[campaign_name] = {
        "brand_context": brand_context,
        "localized_copy": localized_copy,
        "mockups": mockups,
        "saved_at": datetime.utcnow().isoformat(),
    }
    store[key]["campaigns"] = campaigns
    
    if campaign_name not in store[key].get("past_campaigns", []):
        store[key].setdefault("past_campaigns", []).append(campaign_name)
    
    store[key]["last_updated"] = datetime.utcnow().isoformat()
    
    with open(MEMORY_PATH, "w") as f:
        json.dump(store, f, indent=2)


def load_campaign(brand_name: str, campaign_name: str) -> dict | None:
    """Load a specific saved campaign."""
    store = load_all()
    key = brand_name.lower().strip()
    return store.get(key, {}).get("campaigns", {}).get(campaign_name)


def list_campaigns(brand_name: str) -> list[str]:
    """List all saved campaigns for a brand."""
    store = load_all()
    key = brand_name.lower().strip()
    return list(store.get(key, {}).get("campaigns", {}).keys())


def delete_campaign(brand_name: str, campaign_name: str) -> bool:
    """Delete a specific campaign from a brand."""
    store = load_all()
    key = brand_name.lower().strip()
    if key not in store:
        return False
    campaigns = store[key].get("campaigns", {})
    if campaign_name not in campaigns:
        return False
    del campaigns[campaign_name]
    store[key]["campaigns"] = campaigns
    if campaign_name in store[key].get("past_campaigns", []):
        store[key]["past_campaigns"].remove(campaign_name)
    with open(MEMORY_PATH, "w") as f:
        import json
        json.dump(store, f, indent=2)
    return True
