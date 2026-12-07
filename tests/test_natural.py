import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "qa" / "scripts"))
sys.path.insert(0, str(ROOT / "install"))
import natural as N  # noqa: E402
import route as R  # noqa: E402


def test_english_tells():
    r = N.check("In today's fast-paced world, let's dive in and unlock your potential. It's not just food, it's a lifestyle.")
    whys = " ".join(t["why"] for t in r["tells"])
    assert r["status"] == "warn" and "empty opener" in whys and "frame" in whys and "hype verb" in whys
    assert N.check("We cooked lentils tonight. Cheap, filling, done in 20 minutes.")["status"] == "ok"


def test_arabic_tells_and_dialect():
    r = N.check("في عالمنا المتسارع، تجدر الإشارة إلى أن الأكل النباتي ليس مجرد أكل بل أسلوب حياة.")
    assert r["status"] == "warn" and len(r["tells"]) >= 3
    formal = "سوف نتحدث اليوم عن هذه الوجبة التي أحبها جدا لكن لماذا هي مفيدة"
    assert any("dialect" in t["why"] for t in N.check(formal, "gulf")["tells"])
    kuwaiti = "اليوم بسوي لكم فطور وايد سهل، شنو رايكم؟ هذي الوصفة اللي نبيها الحين"
    assert N.check(kuwaiti, "gulf")["status"] == "ok"


def test_chain_has_new_doers():
    jobs = {j["id"]: j for j in R.load()["jobs"]}
    inv = R.inventory({})
    inv["skills"] = ["last30days", "diagram-design"]
    assert R.route(jobs["trend_signals"], inv)["use"]["id"] == "last30days"
    assert R.route(jobs["diagram"], inv)["use"]["id"] == "diagram_design"
    inv["skills"] = []
    assert R.route(jobs["diagram"], inv)["use"]["id"] == "render_svg"
