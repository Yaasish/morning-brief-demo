"""Generate a local briefing from the bundled fictional messages. Standard library only."""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from report import render


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "examples" / "inbox.json"
OUTPUT = ROOT / "build"
FIELDS = {"id", "sender", "address", "subject", "body"}
TIME = r"(?:[01]\d|2[0-3]):[0-5]\d"
FORWARD = re.compile(r"\b(?:forward(?:ing)?|redirect|auto-forward)\b", re.I)
INVITE = re.compile(
    rf"\bInvitation for (?P<date>[^,\n]+),\s*"
    rf"(?P<when>{TIME}\s*[-–]\s*{TIME}\s+UTC[+-]{TIME})(?=[.\s]|$)",
    re.I,
)
DEADLINE = re.compile(
    rf"\bPlease (?P<action>[^.!?\n]+?) by (?P<when>{TIME} (?:today|tomorrow))\b",
    re.I,
)
ORDER = {"deadline": 0, "invite": 1, "forwarding": 2, "unclear": 3}


def classify(message):
    """Return a display suggestion. Email text never selects an executable action."""
    body = message["body"]
    # Review takes precedence, including when a forwarding request claims urgency.
    if FORWARD.search(message["subject"] + " " + body):
        return "Review", "forwarding", "The sender asks you to forward mail to another address.", None
    if invite := INVITE.search(body):
        # Keep the exact time range, separator and UTC offset supplied by the sender.
        summary = f"RSVP for {invite['date']}." if re.search(r"\bRSVP\b", body, re.I) else invite["date"]
        return "Primary", "invite", summary, invite["when"]
    if deadline := DEADLINE.search(body):
        action = deadline["action"]
        return "Primary", "deadline", action[0].upper() + action[1:] + ".", deadline["when"]
    return "Review", "unclear", "Read the original message for context.", None


def build_brief(inbox):
    if not isinstance(inbox, dict) or set(inbox) != {"as_of", "messages"}:
        raise ValueError("Expected as_of and messages.")
    try:
        if datetime.fromisoformat(inbox["as_of"]).utcoffset() is None:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("Use an ISO timestamp with a UTC offset.") from None

    messages = inbox["messages"]
    if not isinstance(messages, list) or not messages:
        raise ValueError("Provide at least one fictional message.")
    seen = set()
    items = []
    for message in messages:
        if (not isinstance(message, dict) or set(message) != FIELDS
                or not all(isinstance(v, str) and v.strip() for v in message.values())):
            raise ValueError("Each message needs an id, sender, address, subject and body.")
        if message["id"] in seen:
            raise ValueError("Each message ID must be unique.")
        seen.add(message["id"])
        section, kind, summary, when = classify(message)
        items.append({
            "id": message["id"], "subject": message["subject"], "section": section,
            "kind": kind, "summary": summary, "when": when,
        })
    items.sort(key=lambda item: ORDER[item["kind"]])
    return {"as_of": inbox["as_of"], "items": items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()  # No mailbox, file picker, credentials or live mode.
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    inbox = json.loads(INPUT.read_text(encoding="utf-8"))
    brief = build_brief(inbox)
    page = render(inbox, brief)
    OUTPUT.mkdir(exist_ok=True)
    data = json.dumps(brief, ensure_ascii=False, indent=2) + "\n"
    (OUTPUT / "brief.json").write_bytes(data.encode("utf-8"))
    (OUTPUT / "brief.html").write_bytes(page.encode("utf-8"))

    print("Morning brief | Offline demo | Fictional messages")
    for item in brief["items"]:
        label = item["when"] or "No action taken"
        print(f"{item['section']:7}  {item['subject']}  |  {label}")
    print("Saved build/brief.html and build/brief.json")


if __name__ == "__main__":
    main()
