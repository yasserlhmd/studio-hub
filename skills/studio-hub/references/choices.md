# Choices: show, suggest, learn

People do not know the names of styles, covers or voices, and should not have to. This page is the one rule for every skill that has something to choose.

## Ask, or decide?

The profile's `involve` says how this person likes to work: `ask` («شاورني»), `decide` («سوّ كل شي عني»), or an object per area, for example `{"all": "decide", "cover": "ask"}`. Areas: `style`, `cover`, `voice`, `music`, `colours`, `script`. Empty means it is not known yet: ask, and learn.

`../../director/scripts/director.py involve --lessons lessons.json --setting '<involve>' --area <area>` gives the `mode`:
- `ask`: show the choice as below, once, at the point where it matters. All open choices of one post go together in one message, never one after another.
- `decide`: pick the best fit yourself, say in one line what you picked, and go on. They can still say "show me others".

"Ask me", "do it all for me", "ask me about covers only", «شاورني», «سوّه عني» at any time: save it in the profile's `involve` and confirm in one line.

Always theirs, whatever the setting: what gets posted, spending money, agreeing to terms, using a real person's voice or face, and claims about health, prices or offers.

## How to show a choice

1. **Show it, on their own words.** A picture, a sound or the preview page, never a list of names. Styles: `animate.py preview` (Production Step 2e). Voices: `narrators.py preview`. Covers: two or three small pictures of this post's own cover. Colours: swatches.
2. **Two or three, best first.** Say which one you would take and why in a few words ("I'd take cut paper, because this is a story about food"). They fit the topic, not your own taste or the last post.
3. **Plain names** in their language, from the tool's own list, with what it looks like. No technical words.
4. **"You choose" is always there** as the last option.
5. No answer: go with the suggestion and say so.

## Learn from what they do

After each choice: `director.py lesson add --lessons lessons.json --kind involve --area <area> --choice picked|suggested|you_decide` (`picked` means something other than your suggestion). When `offer_to_stop_asking` is true, ask once: "You keep taking my pick for <area>. Shall I choose it from now on?" Yes saves `decide` for that area; no saves `keep_asking`, and it is never asked again. What they love or dislike goes in as a `prefer` or `ban` lesson. Never change the setting without their word.
