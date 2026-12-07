#!/usr/bin/env python3
"""Natural writing check: finds the tells that make captions and scripts sound machine-written.

  python natural.py caption.txt [script.txt ...] [--dialect gulf|levant|egypt|msa] [--json]

Arabic and English. It flags stock phrases, empty openers and closers, "not just X, it's Y" frames,
lists of three adjectives, hype words, emoji bullets, and, for a dialect profile, formal Arabic where the
profile speaks a dialect. It suggests, it never rewrites: the writer fixes the line in the user's voice.
Adapted from the approach of the open-source Humanizer skill (MIT) and widened for Arabic.
"""
import argparse
import json
import re
import sys
from pathlib import Path

EN = [
    (r"\bdelv(e|es|ing)\b", "'delve': say 'look at' or cut"),
    (r"\btapestry\b|\btestament to\b|\bbeacon of\b", "stock imagery"),
    (r"\bin today'?s (fast[- ]paced|digital|modern) world\b", "empty opener"),
    (r"\b(unlock|unleash|elevate|supercharge|harness) (the|your)\b", "hype verb"),
    (r"\bgame[- ]?changer\b|\bseamless(ly)?\b|\brevolutioni[sz]e\b|\bcutting[- ]edge\b", "hype word"),
    (r"\b(moreover|furthermore|additionally|in conclusion|in summary)\b", "essay connector, not speech"),
    (r"\b(let'?s dive in|without further ado|here'?s the thing|buckle up)\b", "stock opener"),
    (r"\bever wondered\b", "stock question opener"),
    (r"\bit'?s not (just|only|merely) [^.?!\n]{1,60}[,;] it'?s\b", "'not just X, it's Y' frame"),
    (r"\b(navigate|embark on) (the|your|a) (journey|landscape|world)\b", "stock journey image"),
    (r"\b\w+, \w+(,)? and \w+ (experience|solution|way)\b", "list of three before a noun"),
]
AR = [
    (r"في عالمنا (المتسارع|اليوم|الحديث)|في ظل التطور", "افتتاحية فاضية"),
    (r"لا يخفى على أحد|مما لا شك فيه|غني عن القول", "عبارة محفوظة"),
    (r"تجدر الإشارة|ومن الجدير بالذكر|علاوة على ذلك|بالإضافة إلى ذلك|وفي الختام|خلاصة القول", "رابط مقالات، مو كلام"),
    (r"(انطلق|ابدأ) (في )?رحلت|رحلتك نحو|رحلة (النجاح|التغيير)", "صورة الرحلة المستهلكة"),
    (r"اكتشف (سر|أسرار)|لن تصدق|سر لا يعرفه", "إثارة مبالغة"),
    (r"ليس مجرد [^.؟!\n]{1,40} بل", "قالب «ليس مجرد... بل»"),
    (r"يعد من أهم|يعتبر من أبرز|يلعب دورا (كبيرا|محوريا)", "صياغة تقارير"),
    (r"في هذا (المقال|المنشور) (سوف|سن)", "افتتاحية مقال"),
]
EMOJI_BULLET = re.compile(r"^\s*[\U0001F300-\U0001FAFF✅✔➡⭐]\s", re.M)
MSA = re.compile(r"(?<!\w)(سوف|لماذا|ماذا|هذه|الذي|التي|لكن|جدا|أيضا|كيف حالك|الآن)(?!\w)")
DIALECT = {
    "gulf": re.compile(r"(?<!\w)(شنو|ليش|وايد|هذي|اللي|جذي|يبي|نبي|شلون|الحين|بعد|زين|مب|مو|عشان)(?!\w)"),
    "levant": re.compile(r"(?<!\w)(شو|ليش|كتير|هاي|اللي|هيك|بدي|منيح|هلق|مش)(?!\w)"),
    "egypt": re.compile(r"(?<!\w)(إيه|ليه|أوي|دي|اللي|كده|عايز|دلوقتي|مش)(?!\w)"),
}


def check(text, dialect=None):
    tells = []
    for pat, why in EN:
        for m in re.finditer(pat, text, re.I):
            tells.append({"text": m.group(0), "why": why})
    for pat, why in AR:
        for m in re.finditer(pat, text):
            tells.append({"text": m.group(0), "why": why})
    bullets = EMOJI_BULLET.findall(text)
    if len(bullets) >= 3:
        tells.append({"text": f"{len(bullets)} emoji bullets", "why": "list made of emoji bullets looks generated"})
    out = {"tells": tells}
    if dialect in DIALECT:
        msa, dia = len(MSA.findall(text)), len(DIALECT[dialect].findall(text))
        out["dialect"] = {"formal_words": msa, "dialect_words": dia}
        if msa >= 3 and msa > dia:
            tells.append({"text": f"{msa} formal words, {dia} dialect words", "why": "formal Arabic in a dialect profile; say it the way the user talks"})
    out["status"] = "warn" if len(tells) >= 2 or any("dialect" in t["why"] for t in tells) else "ok"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--dialect", choices=sorted(DIALECT) + ["msa"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = {f: check(Path(f).read_text(encoding="utf-8"), a.dialect) for f in a.files}
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for f, r in res.items():
            print(f"{f}: {r['status']}")
            for t in r["tells"]:
                print(f"  - {t['text']}: {t['why']}")
    return 1 if any(r["status"] == "warn" for r in res.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
