# Viral science: what the research says, and what the plugin does with it

Plain summary for the Director, scripting and production. Every rule here is checked by `scripts/viral.py` or `director.py review`. Sources are listed at the end. Value first: a hook must be paid off, emotions must be honest, and nothing is made to mislead.

## 1. What the platforms reward (December 2026)

- **Instagram:** watch time ranks first. For reaching people who do not follow you, sends by DM weigh more than likes; for followers, likes weigh slightly more. Saves and replays count, and original content is favoured.
- **TikTok:** completion and rewatches lead, followed by shares, saves and comments. A small test audience decides whether a video is shown to a bigger group.
- **What the plugin does:** every piece names who a viewer would send it to and why (`share`). Endings lead back to the start, so people replay. Carousels carry a reason to save.

## 2. The first seconds

- **The opening seconds predict most of a short's result.** Creators' tests show the swipe-away decision happens in the first two or three seconds.
- **What works in the open:**
  - Openings that speak to "you", start mid-action and promise a payoff hold more viewers than diary-style openings ("I fixed...").
  - So do openings that drop throat-clearing ("Today I'm going to show you...") and do not give the answer away in the first line.
- **Speech and people:** brand data on Facebook Reels shows human speech and a visible person in the first three seconds raise retention at 3, 10 and 30 seconds, and make people turn the sound on.
- **What the plugin does:** viral.py checks the hook's length, its opener, "you" or something concrete, speech within 3 seconds and a face early.

## 3. Emotion and sharing

- **Arousal decides sharing.** In Berger and Milkman's study of New York Times articles, content that raised high-arousal feelings travelled more:
  - **travelled more:** awe, anger, anxiety and amusement;
  - **travelled less:** low-arousal feelings such as sadness;
  - positive content spread more than negative overall.
- **Flips and peaks:**
  - Shifts in emotion across a narrative raise engagement.
  - Viewers remember an experience mostly by its peak and its end. Ads with the emotional peak at the end were recalled best.
- **What the plugin does:**
  - The plugin targets awe, amusement, surprise, curiosity or inspiration. It never aims for anger or anxiety on purpose; content-first ethics come before reach.
  - Each piece gets one emotional turn, and the peak goes in the last third.

## 4. Curiosity

- **Curiosity comes from a gap** between what we know and what we want to know (Loewenstein). It engages the brain's reward system and helps memory.
- **What the plugin does:** an open loop early, re-hooks every 5 to 8 seconds, and a real payoff. A gap that is never closed teaches the audience to stop trusting the hook.

## 5. Picture, cuts and rhythm

- **Cuts hide in natural attention breaks.** Continuity editing places cuts where attention briefly drops, so the cuts go unnoticed.
- **Shots have shortened.** Average shot length in films fell to about four seconds.
- **Rhythm matters, not just speed.** Shot lengths vary in a 1/f pattern that matches how human attention fluctuates over time.
- **What the plugin does:** the Director checks shot length against the bar and comparable videos, warns when every shot has the same length, and asks for long, short, short, long.

## 6. Sound and music

- **Tempo and key:**
  - Tempo mostly moves arousal; major or minor key mostly moves valence.
  - EEG work on music videos found audio features lead the emotional response.
- **Sound by platform:**
  - On TikTok, 88% of users called sound essential, and audio ads made people stop and look more.
  - On Instagram and Facebook, fewer than half keep the sound on.
- **What the plugin does:**
  - Each target feeling has a music, motion, colour and sound plan (`director.py` EMOTION).
  - Captions are always on for Instagram, Facebook and LinkedIn.
  - Sound design leads on TikTok and YouTube.
  - Every sound effect must be tied to an action.

## 7. Faces and gaze

- **In eye-tracking studies, faces pull attention.** A face looking toward the text or product moves attention there and improves memory for the message. A face looking at the camera holds attention on the face itself.
- **What the plugin does:** covers and first frames use a face looking toward the headline or product when the message matters most.

## 8. Carousels

- **Slide 1 and length:**
  - Slide 1 carries most of a carousel's engagement.
  - Carousels with 8 to 10 slides do best; engagement dips between 4 and 7 slides.
  - A slide that tells people to swipe helps.
- **What earns saves:** slides worth a screenshot, such as templates, checklists, numbers and steps.
- **What the plugin does:** viral.py checks the slide count, a slide 1 readable in a glance, and a reason to save.

## 9. Habit, honestly

- **The Hook Model** (Eyal) runs trigger, action, variable reward, investment.
- **What the plugin does:** series get a fixed slot, an easy episode, a different surprise each time, and a way for the audience to shape the next episode. No fake cliffhangers.

## 10. The first hour

- **Conversation counts:**
  - Two-way conversation is a ranking signal.
  - Early engagement decides whether a post is shown more widely.
- **What the plugin does:** it pins a specific question as the first comment and drafts quick replies for approval. It suggests a trial reel for a risky experiment on Instagram.

## Sources

- Instagram ranking signals: Buffer, "How the Instagram Algorithm Works" (Oct 2026); Sprout Social; Later; SocialPilot (Mosseri quotes, 2025 and 2026).
- TikTok ranking: Hootsuite, "How the TikTok algorithm works in 2026"; Sendible; eClincher.
- First seconds: Emplifi, "What keeps viewers watching Facebook Reels?" (Mar 2026); creator hook tests (HookConfessions, Dev.to "Hook Engineering", 2026).
- Emotion and virality: Berger and Milkman, "What Makes Online Content Viral?", Journal of Marketing Research 49(2), 2012.
- Emotional flips: Ghasemi, Astvansh and Sepehri, Journal of the Academy of Marketing Science, 2026.
- Peak-end in video ads: Unruly, Affectiva and Richard Shotton (via WARC and MediaPost).
- Curiosity: Kang, Hsu, Krajbich, Loewenstein et al., "The Wick in the Candle of Learning", Psychological Science, 2009; Golman and Loewenstein on information gaps.
- Editing and attention: Smith, "An Attentional Theory of Continuity Editing" (2005); Cutting et al. (Cornell) on shot length and 1/f.
- Music and emotion: tempo and tonality studies (University of Minnesota thesis; Frontiers in Psychology 2018; an EEG tempo study, 2025); EEG of music videos (2026).
- Sound on TikTok: Kantar for TikTok; voices.com sound-on survey.
- Faces and gaze: Sajjacholapunt and Ball, Frontiers in Psychology, 2014; Palcu, Sudkamp and Florack, 2017.
- Carousels: Search Engine Journal (study of about 3 million carousels); Publer.
- Habit: Nir Eyal, "Hooked" (2014).
