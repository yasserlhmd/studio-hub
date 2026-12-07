import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "director" / "scripts"))
import director as D  # noqa: E402
import viral as V  # noqa: E402


def test_demo_is_strong_and_weak_piece_gets_fixes():
    assert V.score(V.DEMO)["grade"] == "strong"
    weak = {"beats": [{"t": 0, "text": "So today I'm going to show you my morning routine and what I eat", "speech": False, "face": False},
                      {"t": 20, "text": "That's it, thanks for watching"}], "emotion": "calm", "comment": "Thoughts?"}
    r = V.score(weak, "instagram", "reel")
    areas = {f["area"] for f in r["fixes"]}
    assert r["grade"] == "weak" and {"hook", "share", "emotion", "retention", "comment", "replay"} <= areas


def test_arabic_hook_and_carousel_rules():
    doc = {"share": {"who": "صديق ما يفطر", "why": "practical"}, "save": "checklist", "comment": "أي وحدة تاكلها أكثر؟",
           "emotion": "curiosity", "beats": [{"text": "فطورك أبطأ من ما تتوقع"}] + [{"text": f"خطوة {i}"} for i in range(8)]}
    r = V.score(doc, "instagram", "carousel")
    assert r["grade"] == "strong", r["fixes"]
    doc2 = copy.deepcopy(doc)
    doc2["beats"] = doc2["beats"][:5]
    doc2["save"] = None
    fixes = {f["area"] for f in V.score(doc2, "instagram", "carousel")["fixes"]}
    assert {"format", "save"} <= fixes
    assert V.score({"beats": [{"text": "اليوم راح أوريكم روتيني"}]})["fixes"][0]["area"] == "hook"


def test_director_treatment_has_palette_arc_and_judges_rhythm_and_viral():
    t = D.treatment({"idea": "luxury bakery"})
    assert t["emotion"]["target"] == "awe" and t["emotion"]["palette"]["music"] and len(t["arc"]) == 6
    m = {"duration": 20.0, "has_audio": True, "cuts": [2.0 * i for i in range(1, 10)], "freezes": [],
         "audio": {"lufs": -14.0, "peak": -2.0, "silences": []}}
    whats = " ".join(i["what"] for i in D.judge(m, t, speech={"lines": []}, viral={"score": 40, "fixes": [{"fix": "add a share reason"}]}))
    assert "same length" in whats and "viral scorecard 40/100" in whats
