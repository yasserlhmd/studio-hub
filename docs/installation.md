# Installation and setup

Two levels. Most people only need Level 1.

| Level | What you get | Time |
|---|---|---|
| **1. Plugin in Claude** | Everything: briefs, scripts, designs, videos, captions, Studio Hub. Claude runs the tools in its own workspace. | 2 minutes |
| **2. Tools on your computer (optional)** | The same video, caption, voice and cutout tools on your own machine. Useful for large videos, offline work, or when a model can't download in Claude's workspace. | 10 to 20 minutes |

## Level 1: install the plugin in Claude

**You need:**
- A Claude account with **artifacts** turned on (Settings, then Capabilities). The Studio Hub is an artifact page.
- **Code execution** turned on, so Claude can render images and videos.
- A web search tool, for research and trends.

**Steps:**
1. Download `content-studio.plugin` from the latest release on GitHub. If someone sent you the file, use that.
2. Open the file in Claude (drag it into a chat, or open it from the desktop app) and press **Accept** on the plugin card.
3. Check it worked: start a new chat and type `/`. You should see skills such as `onboarding`, `intake` and `studio-hub`.
4. Say **"set up my brand"** and answer the three short rounds. Claude creates your Studio Hub.
5. **Claude checks your setup for you.** Before the questions, it looks at what your Claude already has (connectors, plugins, tools). It installs the free pieces in its own workspace by itself, never adds a second tool for a job that's already covered, and shows you at most three things worth adding, each with one tap or a step-by-step guide. The list stays on the Studio Hub (Profiles tab, "Your setup"). Say **"check my setup"** any time. The hard parts, like switching Instagram to a professional account, are in [Tutorial 12](tutorials/12-connect-your-accounts.md).

**Starting with nothing connected is fine.** You can make and design everything from day one. Posting uses a post pack and a reminder, and results come from screenshots, until you connect accounts.

**If Claude says a download is blocked:** some tools download free models or media the first time (speech model, voices, cutout model, free photos). On a paid plan you can allow these sites in Claude's settings (Settings, then Capabilities, allowed domains): `huggingface.co` (speech model and voices), `api.openverse.org` and `commons.wikimedia.org` (free photos and sounds). On Team or Enterprise plans an admin sets this. Or use Level 2 below.

**Updating:** install the new `.plugin` file the same way. The next time you say "open my studio", the Studio Hub page updates itself and keeps all your data.

**Removing:** remove the plugin from Claude's plugin settings. Your Studio Hub page and its data stay in your artifacts until you delete them.

## Level 2: tools on your computer (optional)

### 1. Install Python and FFmpeg

| System | Python 3.10+ | FFmpeg |
|---|---|---|
| Arch / CachyOS | `sudo pacman -S python python-pip` | `sudo pacman -S ffmpeg` |
| Debian / Ubuntu | `sudo apt install python3 python3-venv python3-pip` | `sudo apt install ffmpeg` |
| Fedora | `sudo dnf install python3 python3-pip` | `sudo dnf install ffmpeg` |
| macOS | `brew install python` | `brew install ffmpeg` |
| Windows | `winget install Python.Python.3.12` | `winget install Gyan.FFmpeg` |

On Windows, open a new terminal after installing so the commands are found.

### 2. Get the plugin folder

Clone the repository, or unzip the `.plugin` file (it is a zip) into a folder, then open a terminal in that folder.

### 3. Make a private Python environment (recommended)

```bash
python3 -m venv ~/.content-studio
source ~/.content-studio/bin/activate        # Windows: %USERPROFILE%\.content-studio\Scripts\activate
```

### 4. Install and check

```bash
python3 install/check.py --install           # installs the free packages and the Chromium browser
python3 install/check.py --models            # optional: downloads the speech model, cutout model, voices and fonts once
python3 install/check.py                     # shows what is ready
```

Download sizes on first use:
- speech model `small`: about 500 MB (`medium`, better for dialects: about 1.5 GB)
- cutout model: about 180 MB
- each voice: about 60 MB

### 5. Try the tools

```bash
# captions on a video, in your brand accent colour
python3 skills/captions/scripts/captions.py all my-video.mp4 --lang ar --style karaoke --accent "#E8A33D" --out my-video.captioned.mp4

# shorts from a long recording: transcribe, then cut the moments you choose
python3 skills/clipper/scripts/clip.py plan episode.mp4 --lang ar --out work/
python3 skills/clipper/scripts/clip.py cut episode.mp4 --clips work/clips.json --words work/transcript.json --out clips/

# clean product photo on your brand colour
python3 skills/production/scripts/cutout.py cake.jpg --out cut --bg "#F4EFE6" --shadow

# narration from lines
python3 skills/voiceover/scripts/voiceover.py say --text "مرحبا بكم" --out vo.wav
```

Every script explains itself with `--help`.

### Let Claude use your computer (desktop app)

In the Claude desktop app you can connect a folder on your computer to a conversation (the **+** menu, then **Add folder**). Claude can then read your videos from that folder and write the results back, so large files never need uploading.

## Check everything works (for contributors)

```bash
pip install pytest
pytest -q
```

## Problems?

See [Troubleshooting](troubleshooting.md).
