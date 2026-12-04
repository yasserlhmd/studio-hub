# Scoring ideas

Score each idea 1 to 5 on five criteria, multiply by the weight, sum to a total out of 100.

| Criterion | Weight | 5 means | 1 means |
|---|---|---|---|
| fit | 6 | Squarely inside a brand pillar, matches tone and audience, serves the brief's motive | Off-brand or wrong audience |
| timeliness | 5 | Tied to a moment or news item in the next 7 days | No reason it should be now (evergreen ideas score 3) |
| novelty | 4 | No similar topic or angle in the brand's last 60 days, fills a pillar gap | Repeats a recent brief |
| ease | 3 | Animated or simple real shot, quick effort, no new filming | Needs premium effort, new locations or people |
| proof | 2 | Every claim backed by a reputable source found, or no claims at all | Claims with weak or no sources (drop the idea instead of scoring 1 if it is a health or safety claim) |

Total = (fit x 6 + timeliness x 5 + novelty x 4 + ease x 3 + proof x 2), max 100.

Adjustments:
- +10 if past metrics or lessons show this pillar or format performed above the brand's average.
- -10 if the same format was used in the brand's last 3 briefs.
- +5 if the idea's hook uses a style in `stats/<brand-id>.hook_styles.winning`; -5 if it uses one in `weak` (do not drop it: a weak style can still be tested on purpose).
- If the brief's deadline is under 48 hours away, double the ease weight.

Tie-break: higher fit, then higher timeliness.

Show the user words, never numbers: score 80 and up "strong", 60 to 79 "good", below 60 is not shown unless the user asks for more.
