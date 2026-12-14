"""Render a self-contained HTML report. All message text is escaped."""

from datetime import datetime
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ICONS = {
    "deadline": '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
    "invite": '<rect x="3" y="5" width="18" height="16" rx="3"/>'
              '<path d="M7 3v4m10-4v4M3 10h18m-12 5 2 2 4-4"/>',
    "forwarding": '<path d="M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM12 8v4m0 4h.01"/>',
    "unclear": '<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 4 3l-1 1v1m0 3h.01"/>',
}
LABELS = {"deadline": "Deadline", "invite": "Invitation", "forwarding": "Forwarding request",
          "unclear": "Needs context"}


def row(message, item):
    kind = item["kind"]
    when = item["when"] or "No action taken"
    return f"""<details>
  <summary>
    <span class="icon"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[kind]}</svg></span>
    <span class="copy">
      <strong>{escape(item["subject"])}</strong>
      <span>{escape(item["summary"])}</span>
    </span>
    <span class="timing"><span class="eyebrow">{LABELS[kind]}</span>{escape(when)}</span>
    <span class="arrow" aria-hidden="true"></span>
  </summary>
  <div class="source">
    <b>{escape(message["sender"])}</b> &lt;{escape(message["address"])}&gt;
    <p>{escape(message["body"])}</p>
  </div>
</details>"""


def render(inbox, brief):
    messages = {m["id"]: m for m in inbox["messages"]}
    stamp = datetime.fromisoformat(brief["as_of"])
    offset = stamp.strftime("%z")
    date = f"{stamp:%A}, {stamp.day} {stamp:%B %Y}"
    clock = f"{stamp:%H:%M} UTC{offset[:3]}:{offset[3:]}"
    sections = []
    for name in ("Primary", "Review"):
        group = [item for item in brief["items"] if item["section"] == name]
        cards = "\n".join(row(messages[item["id"]], item) for item in group)
        sections.append(f"""<section class="{name.lower()}">
  <h2>{name} <span>{len(group)}</span></h2>
  <div class="cards">{cards or '<p class="empty">Nothing here.</p>'}</div>
</section>""")

    css = (ROOT / "report.css").read_text(encoding="utf-8")
    landscape = (ROOT / "sunrise.svg").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Morning brief · Offline demo</title>
<style>{css}</style>
</head>
<body>
<main>
  <header>
    <div class="intro">
      <div class="eyebrow mode">Offline demo</div>
      <h1>Morning brief</h1>
      <time datetime="{stamp.isoformat()}">{date} <span>·</span> {clock}</time>
    </div>
    {landscape}
  </header>
  {"".join(sections)}
  <footer>
    <span>Expand any row to read the fictional email.</span>
    <span>Read-only · No mail sent or moved</span>
  </footer>
</main>
</body>
</html>
"""
