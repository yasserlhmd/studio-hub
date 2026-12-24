# Writing an Arabic line for a voice

A voice model reads the vowels it sees and guesses the ones it doesn't. Measured on the four narrators (Dec 2026, a phoneme model listening to the same script twice): plain text got about 37% of the vowels wrong, the same words with their vowels about 19%, and wrong letters went from 9% to 5%.

| Rule | Caption (`text`) | Voice (`say`) |
|---|---|---|
| Every short vowel, and a sukun where a letter has none | تعالوا العصر | تَعالَوا العَصِر |
| As the dialect says it: no case endings nobody says | باچر نفتح | باچِر نِفْتَح |
| **Long e and long o** (the words for house, day, donut as most dialects say them): NO mark on the letter before ي or و. A mark there turns it into another sound | البيت، اليوم، كيكة، الدونات | البيت، اليوم، كيكَة، الدونات |
| A letter the dialect says differently is written as it is said: ق said as g is گ | ذوقوا، قبل، قهوة | ذُوگُوا، گَبِل، گَهْوَة |
| A doubled letter gets its shadda and its vowel | جربوه | جَرِّبُوه |
| Words that run together in speech are written together | من الفرن، قبل لا، شنو ناطرين | مِلْفِرِن، گَبْلا، شْناطْرِين |
| "And" said as a short u gets a sukun: وَ is the grammar book's | دينار ونص | دِينار وْنُصّ |
| Numbers, prices and times as words | الساعة 5 | الساعَة خَمْس |
| Latin names and abbreviations in Arabic letters | عرض AI | عَرْض إيه آي |
| چ گ ڤ پ stay as they are; the script gives the voice a spelling it can say | گهوة | گَهْوَة |

- **A copy of the user's own voice is the exception:** it takes the accent from their recording and reads plain text well. Leave its lines unmarked, write numbers as words, and mark only a word it misread.
- The most common mistake is writing the grammar book's vowels on dialect words. Say each word aloud in the dialect first, then write what was said.
- When the user has recorded themselves (voice lab), their recording is the reference for how a word sounds. If they say the reading is wrong but not where, ask for one short recording of the same lines, compare it word by word, fix every `say` that differs, and save the words in `voice.notes`. The dialect examples here come from a Kuwaiti reading; other dialects differ, so go by how that brand's people speak.
- Keep ة as it is: ه is read as a breath.
- After ال leave a sun letter plain or marked, either works: the script fixes it.
- Same words in the same order. Only numbers and Latin words may grow ("1.5" becomes "واحِد ونُصّ").
- Which vowel a word takes: the user's corrections (`voice.notes`) first, then `../../scripting/references/dialect.md`. Not sure of a word? Pick a plainer one instead of guessing.
- After a correction ("it said it wrong"), fix that line's `say` only, regenerate, and save the word in `voice.notes` so it is right next time.
- What remains: a neutral accent, and now and then a doubled letter read lightly. The user's own reading is the way to a true local accent.
