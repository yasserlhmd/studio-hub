# Memos: how the team talks

Like a shared office board: anyone posts a memo, the addressee picks it up at their next run, and the Director watches the board. Memos live in `memos/<id>` in the hub; the page's **Team** tab shows the ones that need the Owner.

```
memos/<id> = { "id", "brand", "from": "director | accounts | expert | ads | quality",
  "to": "director | accounts | expert | ads | quality | owner",
  "kind": "request | handoff | alert | report | decision",
  "subject": "<one line, plain words>", "body": "<three lines at most, with the numbers>",
  "links": { "brief": null, "post_url": null },
  "priority": "now | today | week",
  "options": [ "<tap option>", "..." ],          // only when to = owner and a choice is needed
  "status": "open | accepted | done | declined | answered",
  "answer": null, "answered_at": null,
  "created", "due": null }
```

## Rules

1. One memo per topic. Before writing, check for an open memo on the same topic and add to it instead.
2. Write to another head when the work is in their lane. Write to the Owner only under the attention rules below; route it through the Director, who batches.
3. The addressee sets `accepted` when it starts and `done` (or `declined` with a one-line reason) when it finishes.
4. `report` memos are the weekly summaries for the growth meeting; they never ask anything.
5. Keep at most 200 memos per profile; drop the oldest `done`, `declined` and `report` ones first.

## When the Owner's attention is needed (`to: owner`)

Only for:
- **Money:** any spend, test, budget change or scaling.
- **Going public:** posts, replies or messages not yet approved.
- **Risk:** a complaint that could spread, a sensitive message, platform policy trouble, a crisis.
- **A real choice:** two good options with different results (always give `options`, the recommended one first).
- **Facts only the Owner has:** prices, offers, dates, stock, what is true about the product.
- **Off track:** the goal metric behind plan for two weeks running.

Everything else the team settles itself. `now` items reach the Owner in the current chat; `today` and `week` items wait for the next check-in or the growth meeting.

## Examples

- Accounts to Expert, request: "People asked 5 times this week if the bakery delivers to Jahra. Content idea?"
- Expert to Ad Buyer, handoff: "Reel 'label in 30 seconds' saved at 2.4 times the median in 24 h. Boost candidate."
- Ad Buyer to Owner (through the Director), decision: "Test the reel for 3 days at 15 KWD total, stop if a follow costs more than 0.300 KWD?" options: ["Yes, run the test", "Make it 10 KWD", "Not now"].
