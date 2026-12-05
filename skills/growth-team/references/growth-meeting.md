# Weekly growth meeting

Run weekly (as a scheduled task, if the Owner agreed) or when asked: "team meeting", "growth plan", "how are we doing", "اجتماع الفريق".

## Steps

1. Each head writes a `report` memo for the week, three lines each, numbers first:
   - **Accounts:** posted against goal, inbox answered and time to answer, account issues.
   - **Expert:** what worked and why (one lesson), the goal metric against plan, next week's plan in one line, occasions in the next 30 days with their prep-by dates, and the biggest competitor move of the week, if any.
   - **Ad Buyer:** spend against cap, cost per result against target, stop, keep or scale; boost candidates. Skip if paid is off.
   Run them as the three agents when available, otherwise in turn in the main chat.
2. The Director collects open memos to the Owner and settles anything the team can decide.
3. Save `reports/<brand-id>-<yyyy-mm-dd>` and show the **growth brief**:

```
<profile> · week of <date>
Goal: <metric> <now> / <target> (<on track | behind>)
Wins: <one line>
Accounts: <one line>
Expert: <one line>
Ads: <one line, or "paid off">
Decisions for you (at most 3, tap options)
```

4. Apply the Owner's answers: write `answer` on each memo and hand the work to the right head.

## `reports/<brand-id>-<date>`

```
{ "brand", "week_of", "goal": { "metric", "now", "target", "status" },
  "lines": { "accounts", "expert", "ads" }, "wins", "decisions": [ "<memo id>" ], "created" }
```

Never invent numbers: if a figure was not measured, write "not measured" and what would measure it.
