# Free stock photos, video, sounds and icons

When the brief needs a picture, clip, sound or icon the user does not have (and filming or their own photo is not practical), search free sources (all of them and their licences: `references/free-sources.md`):
`python3 scripts/media_find.py search "<what, in English>" --kind image|video|audio|icon --source auto --min-width 1080 --out found.json`
- No key needed: Openverse, Wikimedia Commons, NASA, the Art Institute of Chicago and Cleveland Museum of Art (public-domain art), Iconify (open-source icons). Pixabay, Pexels and Freesound join automatically when the user has set a free key (`media_find.py sources` shows which are ready).
- Show the user up to 6 options with creator and licence, then `media_find.py get found.json --pick 2,5 --dir media/` (writes CREDITS.txt). In the design spec set `photo_source` (the source name), `photo_license` and `photo_credit`; put the credit in the caption or sources line when `credit_required` is true. A pick with a `rights_note` (for example NASA footage made by a company) is not used in sell posts.
- Hand-picked sources without an API (Mixkit, Coverr, LottieFiles, Kenney): give the user the site link and the search words; when they send the file, record its source and licence the same way.
- Only CC0, public domain, CC BY, CC BY-SA, the Pixabay and Pexels licences, NASA media and permissive icon licences are used by default; non-commercial licences only for personal accounts with `--allow-nc`.
- If the sources cannot be reached from where Claude runs, say so in one line and run the search in a connector sandbox with internet, or give the user the search links.
- Music: prefer the platform's own library at posting time; `--kind audio` finds CC0 or CC BY sounds for edits.
- Grade stock clips and photos with the piece's look (Step 2d) so they match the user's own footage.
