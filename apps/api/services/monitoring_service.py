import json
from pathlib import Path
from datetime import datetime


LOG_PATH = Path("data/api_events.json")


def log_event(event_type: str, details: dict):
    LOG_PATH.parent.mkdir(exist_ok=True)

    event = {
        "event_type": event_type,
        "details": details,
        "created_at": datetime.utcnow().isoformat(),
    }

    events = []

    if LOG_PATH.exists():
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            events = json.load(f)

    events.append(event)

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(events[-1000:], f, indent=2, ensure_ascii=False)


def load_events(limit: int = 100):
    if not LOG_PATH.exists():
        return []

    with open(LOG_PATH, "r", encoding="utf-8") as f:
        events = json.load(f)

    return events[-limit:]

def build_monitoring_summary() -> dict:
    events = load_events(limit=1000)

    summary = {
        "total_events": len(events),
        "query_answered": 0,
        "insights_generated": 0,
        "errors": 0,
        "recent_events": events[-10:],
    }

    for event in events:
        event_type = event.get("event_type")

        if event_type == "query_answered":
            summary["query_answered"] += 1

        if event_type == "insights_generated":
            summary["insights_generated"] += 1

        if "error" in event_type.lower():
            summary["errors"] += 1

    return summary
