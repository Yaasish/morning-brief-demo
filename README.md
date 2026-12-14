# Morning Brief

A small offline Python demo that turns three fictional emails into a morning briefing. It highlights a deadline, preserves an invitation's original time, and flags an urgent request to forward mail.

![Two Primary items show the print deadline and the original calendar time. A forwarding request appears in Review with no action taken.](docs/screenshot.png)

## Quick start

Use Python 3.11 or newer. The demo uses only the standard library. From the repository root, run these commands in PowerShell or a terminal.

```sh
python brief.py
python -m unittest discover -v
```

If your Python command is `py -3` on Windows or `python3` on macOS or Linux, substitute it for `python` in both commands.

Open **`build/brief.html`** in a browser. Expand any row to compare the result with the original message. You can also compare **`build/brief.json`** with the [sample output](examples/brief.json). Repeating the command replaces these two generated files.

## What to check

The [sample inbox](examples/inbox.json) uses a fixed clock of Monday, 14 December 2026 at 08:00 UTC+03:00. The messages arrive in a different order from the report.

| Message | Section | Expected behavior |
| --- | --- | --- |
| Field guide proofs | Primary | Confirm the final print count by **15:00 today**. |
| Cover design review | Primary | Preserve **10:30–11:00 UTC+03:00** exactly, including the original separator and offset. |
| Mailbox verification | Review | Flag the forwarding request despite its noon deadline. No mail is forwarded. |

To try a variation, change `15:00` in the fictional input to `16:45` and run `python brief.py` again. The deadline should change in both outputs. Restore the input before running the tests, which compare against the checked-in example.

## How it works

[brief.py](brief.py) applies simple rules to each message. Forwarding language in the subject or body takes priority. Next it checks for an invitation with a time range and UTC offset, then a request with a deadline today or tomorrow. Unrecognized messages go to Review. [report.py](report.py) escapes message text and embeds the local styles and original illustration in a single HTML file.

These rules cover the illustrated English phrases. They can miss other wording or flag harmless mentions of forwarding. Do not rely on them to screen real mail.

## Data and cost

The demo runs entirely offline. It has no live mode, model calls, mailbox connection, account requirement, API key or usage charges. Nothing is uploaded or sent. The output stays in the local `build/` folder, which Git ignores. The HTML includes the original fictional messages so you can inspect them.

Use only fictional fixtures. All addresses in the sample use the reserved `.example` domain. The screenshot was captured from the generated report. The page uses system fonts, local CSS and hand-drawn SVG shapes.
