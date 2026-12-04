# Tutorial 3: captions from speech

![Four caption styles: karaoke, bold box, clean and Arabic](../images/tut-03.jpg)

Most people watch with the sound off. Captions keep them watching.

## Steps

1. **Send a video with speech** and say "add captions" («حط ترجمة على الفيديو»). Videos made in Tutorial 2 get captions automatically.
2. **Claude transcribes it** with a free offline speech model (faster-whisper). The first time, the model downloads once, about 500 MB.
3. **Fix names.** Claude checks the words against your script and brand names and fixes misheard ones. If it isn't sure about a word, it asks you (at most 5 words).
4. **Pick a style,** or let Claude pick from your brand:
   - **Karaoke:** each word lights up in your accent colour as it's spoken. Best for reels with one speaker.
   - **Bold:** text on a box in your brand colour. Best for busy footage.
   - **Clean:** white text with an outline. Best for long videos and LinkedIn.
5. **Check the result.** You get the captioned video and an `.srt` file (upload it on YouTube or LinkedIn as a separate captions file).

## Good to know

- Arabic captions read right to left, and English names inside an Arabic sentence stay in the right order.
- Captions sit above the bottom 20% of the frame so the app's buttons don't cover them.
- If the speech model can't download where Claude is running, Claude tells you. You can run the step on your own computer, or send an SRT from your phone editor.
