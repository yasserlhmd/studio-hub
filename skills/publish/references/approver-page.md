# Approver page (optional, for brands with an external approver)

A small page the approver opens on their phone to approve or ask for changes. It holds only the posts waiting for that brand's approval: never the Studio Hub, other profiles or other briefs.

## Create it (once per brand, only when the user wants it)

Offer it once, when a brand with `approval.required` first reaches approval: "Want a page your approver can tap yes on, instead of sending them messages?" If no, keep the message route in SKILL.md step 3.

1. Read `assets/approval.html` from this skill's folder. Publish it unchanged as a new artifact titled `Approvals: <brand name>` with icon `check`.
2. Declare exactly: `{"db": {"rules": [{"path": "requests", "read": "view", "write": "admin"}, {"path": "decisions", "read": "view", "write": "interact"}]}, "user": {}}`
3. Save the slug on the brand: `brands/<id>.approval.page` (update, do not replace the brand).
4. Tell the user in two lines: open the page, tap Share, add the approver as a **Contributor** (Claude cannot share pages). Approvers outside the user's organization join as invited guests.

## Send a post for approval

Write `requests/<brief-id>` on the approver page with `db_write`:
`{"brand": "<brand name>", "title": "<one-line topic>", "caption": "<main caption>", "slot": "<iso>", "channels": ["instagram"], "images": ["<https or /_blob/ url>", ...], "created": "<iso>"}`
Images: upload the preview slides or the cover frame to the approver page as assets and use their `/_blob/` urls (at most 12). Set `blocks.approval.external = "requested"` and `blocks.approval.page_request = "<brief-id>"` on the brief.

## Read the answer

On "continue", on a scheduled run, or when the user asks, read `decisions/<brief-id>` with `db_get`:
- `approved`: set `blocks.approval.external = "approved"` with `external_at`. The user's own approval is still needed unless autopilot posting is on for this profile.
- `changes`: set `blocks.approval.external = "changes_requested"` and `blocks.approval.changes_requested` to the approver's note, and route it as in step 3 (words to scripting, look to production). After the fix, write the request again with the same id and delete the old decision so the approver sees it as new.

Never write an approval or a change request into `decisions/` yourself. If a post is cancelled, set `withdrawn: true` on its request instead of deleting it.
