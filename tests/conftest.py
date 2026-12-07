import os
os.environ.setdefault("QA_OFFLINE", "1")  # no link checks against the internet in tests
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("captions", "clipper", "voiceover", "production", "qa", "analytics", "repurpose", "shotlist", "product-ad", "ai-media", "setup", "inspiration", "voice-lab", "character-lab", "growth-team"):
    sys.path.insert(0, str(ROOT / "skills" / sub / "scripts"))

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")


def make_video(path, w=1080, h=1920, dur=4, audio=True):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=#2a5c45:s={w}x{h}:d={dur}"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=f=300:d={dur}", "-shortest", "-c:a", "aac"]
    cmd += ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(path)]
    subprocess.run(cmd, check=True)
    return path


def words_doc(items):
    return {"language": "ar", "segments": [{"start": items[0][1], "end": items[-1][2], "text": " ".join(i[0] for i in items),
                                            "words": [{"word": w, "start": s, "end": e, "p": 0.9} for w, s, e in items]}]}
