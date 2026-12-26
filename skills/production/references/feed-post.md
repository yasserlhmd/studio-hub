# The two-box post

Two feed posts, one above the other. The top box holds a real food photo. The box below holds a cartoon person. Something crosses between them, so people stop to see what happens. About 9 seconds, 1080x1920, with music, sounds and a voice. Free: `scripts/feed_post.py` and `scripts/toon.py` draw everything with Pillow and numpy; no browser, account or picture service.

## When to offer it

Restaurants, bakeries, cafes, home cooks, food products: whenever there is one good photo of one dish. Not for news, prices or offers: it works because it looks like an ordinary post.

## Make it

1. **Photo.** The user's own, one dish, the whole dish in the frame, on a plain background if they can. A transparent PNG is used as it is; otherwise the food is cut out (rembg, or an even background is removed). If neither works, the drip still runs over the whole photo; the climb asks for a cleaner photo.
2. **Idea.** `feed_post.py ideas --about "<the dish>"`, best fit first. Ask or decide by `../../studio-hub/references/choices.md`; show the two as `sheet` pictures of their own photo.
   - `drip`: the sauce melts down the food, leaves the photo and lands in the mouth below. Anything with a sauce.
   - `climb`: the person jumps, misses, climbs into the photo and takes a bite. Food you hold.
3. **Story.** `feed_post.py example --out story.json`, then fill in: `food`, `handle`, `avatar` (a small square picture; their first letter if empty), `caption` (2 to 4 words shown under the photo), `colors.accent` and `colors.top` from the brand, `wait` and `reaction`.
4. **Person.** `who`: `hair_style` short, long, curly, bald or hijab; `hair`, `skin`, `shirt`, `trousers`, `apron` ("" for none), `beard`. Match the shop's customers. An original character always: never a known one, a mascot or a real person's likeness.
5. **Look first.** `feed_post.py sheet story.json --out sheet.jpg` takes a few seconds: eight moments on one picture. Check that the sauce colour fits (`sauce`: chocolate, caramel, honey, cheese, tahini, cream, berry, pistachio, tomato or a colour), that it starts from the sauce and not from bare food (`from`: 0 is the top of the food, 1 its bottom), and that the drop meets the mouth.
6. **Render.** `feed_post.py render story.json --out post.mp4` (`--draft` for a fast half-size one). Under a minute.

## The voice

Two short lines. `wait` is said during the build-up, `reaction` right after the payoff. Write them as people really talk, in the profile's dialect, with the short vowels for a narrator (`../../voiceover/references/arabic-lines.md`); a `caption` keeps normal spelling. Voice: a narrator through `voice`, or a recording or the user's own copied voice through `{"audio": "file.wav"}`. The timing follows the length of the lines by itself. A machine voice writes `post.mp4.ai.json`: the post needs the AI label.

## What makes it work (do not undo these)

- Something moves in the first half second, big enough to see on a phone.
- The build-up is slow and the payoff comes once, about a second before the reaction is spoken. Faster feels cheap; earlier spoils the line.
- The movement is large: thick runs, a full climb. Small, late drips are missed.
- No price, no offer, no "order now", no logo at the end. The handle on the two posts is enough.
- Never silent.
- Change one thing per version when the user comments (speed, voice, hair, caption), and keep the rest.
