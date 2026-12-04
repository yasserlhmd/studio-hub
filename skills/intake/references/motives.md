# Motives

One primary motive, one optional secondary. Infer from the request, show it on the brief card, let the user correct it with one tap.

| Motive | Arabic chip | Signals in the request | Success metric | Default CTA (EN / AR) | Best-fit formats | Motive extras to fill |
|---|---|---|---|---|---|---|
| teach | تعليم | explain, how to, tips, myths, guide, لماذا, كيف, نصائح | saves + shares | Save this / احفظ البوست | carousel, short_video explainer, pdf_guide, thread | none (key_message strongly wanted) |
| sell | بيع | offer, price, discount, new product, order, عرض, خصم, اطلب | clicks + orders + DMs | Order now / اطلب الحين | product_ad, short_video, story, image | sell: offer, price, valid_until, how_to_buy |
| inform | إعلان | announce, update, hours, closed, alert, تنبيه, إعلان | reach + views | Know this / خلك على اطلاع | image, story, text, memo pdf | none (what changed, from when) |
| inspire | إلهام | my story, journey, motivation, quote, قصتي, تحفيز | shares + follows | Follow for more / تابعنا | talking_head, quote_card, short_video | none |
| engage | تفاعل | ask, poll, which one, your opinion, رأيكم, تصويت | comments + votes | Comment below / علقوا | story poll, text, image question | engage: question |
| advocate | توعية | campaign, awareness day, cause, حملة, توعية, يوم عالمي | reach + shares + pledges | Share it / انشروا | multi-post series, short_video, carousel | advocate: campaign, dates |
| present | عرض تقديمي | presentation, deck, report, meeting, committee, عرض, تقرير, اجتماع | approval / decision | none | deck, pdf, doc | present: audience, date, file_type |

## Rules

- Present is the only private motive: destination = private, no channels, no slot. The brief ends at status delivered.
- If two motives fit, the one closest to money or a deadline is primary (sell > present > advocate > inform > teach > engage > inspire), the other is secondary.
- Secondary motive only changes the ending (CTA) and one QA emphasis, never the format.
- claims_check = true whenever the topic touches health, nutrition, safety, medicine, finance, law, or a price.
