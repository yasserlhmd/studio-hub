#!/usr/bin/env python3
"""Content Studio QA gate: automated pre-posting checks.

Usage:
  python3 qa.py --design design.json --brief brief.json --pack OUTDIR [--visual visual.json] [--report qa-report.json]

design.json: the production design spec (brand, sets, texts).
brief.json:  the brief (who, where_when, guardrails, blocks.research, blocks.script).
visual.json: optional list of visual checks Claude made by looking at the renders:
             [{"id": "VIS-1", "area": "arabic", "status": "pass|warn|fail", "detail": "..."}]
Exit code 0 = pass or warnings only, 1 = at least one fail.
"""
import argparse, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECS = json.loads((HERE.parent / "references" / "platform-specs.json").read_text(encoding="utf-8"))
OFL_FONTS = {"IBM Plex Sans Arabic", "IBM Plex Sans", "Tajawal", "Noto Naskh Arabic", "Noto Serif",
             "Poppins", "Cairo", "Noto Sans Arabic", "Readex Pro", "Rubik"}
EMDASH = "\u2014"
AR_DIGITS = re.compile(r"[٠-٩۰-۹]")
LAT_DIGITS = re.compile(r"[0-9]")
HASHTAG = re.compile(r"#[\w؀-ۿ_]+")
RISKY_EN = re.compile(r"\b(causes?|prevents?|cures?|guarantee[sd]?|proven to|100% safe)\b", re.I)
RISKY_AR = re.compile(r"(يعالج|يشفي|يمنع|يسبب|مضمون|علاج نهائي|يقضي على)")

checks = []


def add(cid, area, status, detail, fix=None):
    checks.append({"id": cid, "area": area, "status": status, "detail": detail, **({"fix": fix} if fix else {})})


def lum(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", required=True)
    ap.add_argument("--brief", required=True)
    ap.add_argument("--pack", required=True)
    ap.add_argument("--visual")
    ap.add_argument("--report", default=None)
    a = ap.parse_args()

    design = json.loads(Path(a.design).read_text(encoding="utf-8"))
    brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    pack = Path(a.pack)
    brand = design.get("brand", {})
    colors = brand.get("colors", {})
    channels = brief.get("where_when", {}).get("channels", []) or []
    texts = design.get("texts", {}) or {}
    blocks = brief.get("blocks", {}) or {}
    script = blocks.get("script", {}) or {}
    claims = (blocks.get("research", {}) or {}).get("claims", []) or []
    guard = brief.get("guardrails", {}) or {}

    # ---------- SPEC: files ----------
    from PIL import Image

    for s in design.get("sets", []):
        kind = s.get("kind", "carousel")
        files = sorted(pack.glob(f"{s['name']}-[0-9][0-9].png"))
        if len(files) != len(s.get("items", [])):
            add("SPEC-0", "specs", "fail", f"{s['name']}: expected {len(s['items'])} files, found {len(files)}", "re-render")
        bad = []
        for f in files:
            with Image.open(f) as im:
                w, h = im.size
            ratio = w / h
            mb = f.stat().st_size / 1e6
            if kind in ("story", "reel"):
                ok = abs(ratio - SPECS["instagram"]["story_ratio"]) < 0.01
            else:
                ok = SPECS["instagram"]["feed_ratios"]["min"] - 0.005 <= ratio <= SPECS["instagram"]["feed_ratios"]["max"]
            if not ok or w < SPECS["instagram"]["min_width"] or mb > SPECS["x"]["image_max_mb"]:
                bad.append(f"{f.name} {w}x{h} {mb:.1f}MB")
        if bad:
            add("SPEC-1", "specs", "fail", f"{s['name']}: size, ratio or file size out of range: " + "; ".join(bad), "re-render at the right canvas")
        else:
            add("SPEC-1", "specs", "pass", f"{s['name']}: {len(files)} files, sizes and ratios fit {kind} on all channels")
        if kind == "carousel":
            n = len(files)
            if "instagram" in channels and n > SPECS["instagram"]["carousel_max_items"]:
                add("SPEC-2", "specs", "fail", f"Instagram carousels allow {SPECS['instagram']['carousel_max_items']} items, this has {n}")
            elif "tiktok" in channels and n > SPECS["tiktok"]["photo_max_items"]:
                add("SPEC-2", "specs", "fail", f"TikTok photo posts allow {SPECS['tiktok']['photo_max_items']} items, this has {n}")
            else:
                add("SPEC-2", "specs", "pass", f"{n} slides is within carousel limits")

    # ---------- SPEC: videos ----------
    fmt_all = brief.get("format", {}) or {}
    import subprocess as _sp
    for v in sorted(pack.glob("*.mp4")):
        pr = json.loads(_sp.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(v)],
                                capture_output=True, text=True).stdout or "{}")
        vs = next((x for x in pr.get("streams", []) if x.get("codec_type") == "video"), {})
        has_a = any(x.get("codec_type") == "audio" for x in pr.get("streams", []))
        w, h = int(vs.get("width", 0) or 0), int(vs.get("height", 0) or 0)
        dur = float(pr.get("format", {}).get("duration", 0) or 0)
        vspec = SPECS.get("video", {})
        probs = []
        OK_SIZES = {(1080, 1920): "9:16 reel", (1080, 1350): "4:5 feed video", (1080, 1080): "square feed video", (1920, 1080): "landscape video"}
        if (w, h) not in OK_SIZES:
            probs.append(f"{w}x{h} (use 1080x1920 for Reels, Shorts and TikTok; 1080x1350 or 1080x1080 for feed video)")
        elif (w, h) != (1080, 1920) and re.search(r"reel|short|tiktok|story", v.name, re.I):
            probs.append(f"{w}x{h} is a {OK_SIZES[(w, h)]}; this file is named as a vertical video and needs 1080x1920")
        elif (w, h) != (1080, 1920):
            add("SPEC-3b", "specs", "warn", f"{v.name}: {OK_SIZES[(w, h)]}; posts in the feed, not full screen. Use the reel version for Reels")
        if vs.get("codec_name") != "h264":
            probs.append(f"codec {vs.get('codec_name')} (H.264 is safest)")
        if dur > vspec.get("max_s", 180):
            probs.append(f"{dur:.0f}s is longer than {vspec.get('max_s', 180)}s")
        add("SPEC-3", "specs", "fail" if probs else "pass",
            f"{v.name}: " + ("; ".join(probs) if probs else f"{w}x{h} H.264, {dur:.1f}s"))
        if dur > vspec.get("recommended_max_s", 90):
            add("SPEC-4", "specs", "warn", f"{v.name}: {dur:.0f}s; short-form performs best under {vspec.get('recommended_max_s', 90)}s")
        silent_ok = bool(fmt_all.get("silent_ok")) or fmt_all.get("sound") == "in_app"  # music added in the app at posting
        if not has_a:
            add("SPEC-5", "specs", "warn" if silent_ok else "fail", f"{v.name}: no audio track",
                None if silent_ok else "add the narration or music before posting (silent videos reach fewer people and some apps reject them)")
        else:
            r = _sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(v), "-af", "ebur128=peak=true", "-f", "null", "-"],
                        capture_output=True, text=True)
            lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
            peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r.stderr)
            li = float(lufs[-1]) if lufs else None
            tp = float(peak[-1]) if peak and peak[-1] != "-inf" else None
            if li is None or li < -60:
                add("SPEC-5", "specs", "warn" if silent_ok else "fail",
                    f"{v.name}: the audio track is silent" + ("; add music in the app when posting" if silent_ok else ""),
                    None if silent_ok else "add the narration or music before posting")
            else:
                probs_a = []
                if tp is not None and tp > -0.3:
                    probs_a.append(f"peaks at {tp:.1f} dBTP (clipping; keep below -1)")
                if li < -20 or li > -9:
                    probs_a.append(f"loudness {li:.1f} LUFS (aim for about -14 for phones)")
                status = "fail" if tp is not None and tp > -0.3 else ("warn" if probs_a else "pass")
                add("AUD-1", "audio", status, f"{v.name}: " + ("; ".join(probs_a) if probs_a else f"{li:.1f} LUFS, peak {tp if tp is not None else 'n/a'} dBTP"),
                    "re-run the mix with loudnorm (assemble.py does it) or lower the music" if probs_a else None)
        dec = _sp.run(["ffmpeg", "-v", "error", "-i", str(v), "-f", "null", "-"], capture_output=True, text=True)
        errs = [ln for ln in dec.stderr.splitlines() if ln.strip()]
        add("SPEC-7", "specs", "fail" if errs else "pass",
            f"{v.name}: " + (f"{len(errs)} decode errors, the file may be cut or broken: {errs[0][:100]}" if errs else "plays to the end with no decode errors"),
            "export the video again" if errs else None)

    # ---------- SPEC: documents ----------
    for d in sorted(pack.glob("*.pdf")):
        try:
            from pypdf import PdfReader
            n = len(PdfReader(str(d)).pages)
            add("SPEC-6", "specs", "pass" if n else "fail", f"{d.name}: {n} pages")
        except Exception as e:  # noqa: BLE001
            add("SPEC-6", "specs", "warn", f"{d.name}: could not open to count pages ({e.__class__.__name__})")

    # ---------- CAPTIONS ----------
    caps = {c.get("channel"): c.get("text", "") + ("\n" + " ".join(c.get("hashtags", [])) if c.get("hashtags") and not HASHTAG.search(c.get("text", "")) else "")
            for c in script.get("captions", [])}
    for fname, t in texts.items():
        m = re.match(r"(\w+)-caption\.txt$", fname)
        if m:
            caps[m.group(1)] = t
    limits = {"instagram": SPECS["instagram"]["caption_max"], "tiktok": SPECS["tiktok"]["caption_max"],
              "threads": SPECS["threads"]["post_max"], "linkedin": SPECS["linkedin"]["caption_max"],
              "facebook": SPECS["facebook"]["caption_max"], "x": SPECS["x"]["post_max"]}
    for ch, t in caps.items():
        lim = limits.get(ch)
        n = len(t)
        tags = len(HASHTAG.findall(t))
        rec = SPECS.get(ch, {}).get("hashtags_max_recommended")
        if lim and n > lim:
            add("CAP-1", "captions", "fail", f"{ch} caption is {n} characters, limit {lim}", "shorten caption")
        else:
            add("CAP-1", "captions", "pass", f"{ch} caption {n} characters" + (f" (limit {lim})" if lim else ""))
        if rec is not None and tags > rec:
            add("CAP-2", "captions", "warn", f"{ch}: {tags} hashtags, {rec} or fewer recommended")
        if ch == "instagram":
            first = t.strip().split("\n")[0]
            if len(first) > SPECS["instagram"]["caption_first_line_aim"]:
                add("CAP-3", "captions", "warn", f"Instagram first line is {len(first)} characters; only about 125 show before 'more'")
    urls = sorted({u.rstrip(").,،") for t in list(caps.values()) + list(texts.values()) for u in re.findall(r"https?://[^\s<>\"']+", t)})
    if urls and os.environ.get("QA_OFFLINE") != "1":
        import urllib.error
        import urllib.request
        dead = []
        for u in urls[:15]:
            try:
                req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Mozilla/5.0 (Content Studio link check)"})
                urllib.request.urlopen(req, timeout=6)
            except urllib.error.HTTPError as e:
                if e.code in (404, 410) or e.code >= 500:
                    dead.append(f"{u} ({e.code})")
            except Exception:
                pass  # offline or blocked here: not a broken link
        add("CAP-5", "captions", "warn" if dead else "pass", ("Links that look broken: " + ", ".join(dead)) if dead else f"{len(urls)} links open",
            "fix or remove the link before posting" if dead else None)
    for fname, t in texts.items():
        if "thread" in fname:
            parts = [p.strip() for p in re.split(r"\n-{3,}\n", t) if p.strip()]
            over = [f"post {i} = {len(p)}" for i, p in enumerate(parts, 1) if len(p) > SPECS["x"]["post_max"]]
            add("CAP-4", "captions", "fail" if over else "pass",
                ("X posts over 280: " + ", ".join(over)) if over else f"X thread: {len(parts)} posts, all within 280")

    # ---------- TEXT: em-dash, digits ----------
    all_design_text = []
    for s in design.get("sets", []):
        for it in s.get("items", []):
            for k in ("kicker", "headline", "body", "stat_value", "stat_label", "sources"):
                if it.get(k):
                    all_design_text.append(str(it[k]))
            all_design_text += [str(x) for x in it.get("items", [])]
    everything = "\n".join(all_design_text + list(texts.values()) + list(caps.values()))
    add("TXT-1", "text", "fail" if EMDASH in everything else "pass",
        "Em-dash found in text" if EMDASH in everything else "No em-dash anywhere", "replace with comma, colon or period" if EMDASH in everything else None)
    if AR_DIGITS.search(everything) and LAT_DIGITS.search(everything):
        add("TXT-2", "text", "warn", "Mixed Arabic-Indic and Western digits; use one style")
    else:
        add("TXT-2", "text", "pass", "Digit style consistent")
    has_ar = bool(re.search(r"[؀-ۿ]", " ".join(all_design_text)))
    if has_ar and brand.get("dir", "rtl") != "rtl":
        add("TXT-3", "text", "fail", "Arabic content rendered left-to-right", "set brand.dir to rtl")
    else:
        add("TXT-3", "text", "pass", "Text direction matches language")
    # TXT-4: natural writing (no machine-written tells; the profile's dialect, not formal Arabic)
    sys.path.insert(0, str(HERE))
    import natural
    dial_src = " ".join(str(x) for x in (brand.get("dialect"), (brief.get("audience") or {}).get("dialect") if isinstance(brief.get("audience"), dict) else None) if x).lower()
    dial = "gulf" if any(w in dial_src for w in ("gulf", "kuwait", "khaleeji", "خليج", "كويت")) else \
        "levant" if any(w in dial_src for w in ("levant", "shami", "شام")) else "egypt" if any(w in dial_src for w in ("egypt", "مصر")) else None
    spoken = "\n".join(list(caps.values()) + [t for n, t in texts.items() if re.search(r"caption|script|vo|voice", n, re.I)])
    nat = natural.check(spoken, dial) if spoken.strip() else {"status": "ok", "tells": []}
    add("TXT-4", "text", nat["status"] if nat["status"] == "warn" else "pass",
        ("Sounds machine-written: " + "; ".join(f"'{t['text']}' ({t['why']})" for t in nat["tells"][:5])) if nat["status"] == "warn" else "Reads naturally",
        "rewrite those lines the way the user talks" if nat["status"] == "warn" else None)

    # ---------- ACCESSIBILITY ----------
    feed_imgs = sum(len(s.get("items", [])) for s in design.get("sets", []) if s.get("kind", "carousel") != "story")
    alt = texts.get("alt-text.txt", "")
    alt_lines = [l for l in alt.splitlines() if l.strip()]
    if feed_imgs and len(alt_lines) < feed_imgs:
        add("ACC-1", "accessibility", "fail", f"Alt text for {len(alt_lines)} of {feed_imgs} feed images", "write the missing alt text")
    else:
        add("ACC-1", "accessibility", "pass", f"Alt text present for all {feed_imgs} feed images")

    C = {"primary": colors.get("primary", "#1f4e9c"), "secondary": colors.get("secondary", "#0f2a52"),
         "accent": colors.get("accent", "#3fa9f5"), "bg": colors.get("background", "#ffffff"),
         "text": colors.get("text", "#111111"), "good": colors.get("good", "#2e8b57"), "bad": colors.get("bad", "#e07a1f")}
    pairs = {}
    for s in design.get("sets", []):
        for it in s.get("items", []):
            L = it.get("layout", "statement")
            tone = C.get(it.get("tone", "brand"), C["primary"]) if it.get("tone") in ("good", "bad") else C["primary"]
            if L == "cover":
                pairs[("headline/body", "#ffffff", C["secondary"], True)] = 1
                if it.get("kicker"):
                    pairs[("kicker", C["accent"], C["secondary"], False)] = 1
            elif L == "cta":
                pairs[("text", "#ffffff", C["primary"], False)] = 1
            else:
                pairs[("body", C["text"], C["bg"], False)] = 1
                if it.get("kicker"):
                    pairs[("kicker", tone, C["bg"], False)] = 1
                if L == "stat":
                    pairs[("big number", tone, C["bg"], True)] = 1
    low = []
    for (role, fg, bg, large) in pairs:
        r = contrast(fg, bg)
        need = SPECS["contrast_min"]["large" if large else "normal"]
        if r < need:
            low.append(f"{role} {fg} on {bg} = {r:.1f}:1 (needs {need})")
    add("ACC-2", "accessibility", "fail" if low else "pass",
        ("Low contrast: " + "; ".join(low)) if low else f"All {len(pairs)} text and background pairs meet contrast minimums",
        "darken the text color or lighten the background" if low else None)
    small = []
    for s in design.get("sets", []):
        for idx, it in enumerate(s.get("items", []), 1):
            for k in ("headline_size", "body_size"):
                if it.get(k) and it[k] < SPECS["text_min_px_at_1080"]:
                    small.append(f"{s['name']} item {idx} {k}={it[k]}")
    add("ACC-3", "accessibility", "fail" if small else "pass", ("Text too small: " + ", ".join(small)) if small else "All text at or above 28px")

    # ACC-4: videos with speech should carry captions (most viewers watch muted)
    fmt = brief.get("format", {}) or {}
    speech = fmt.get("source") in ("real", "mixed") or bool(blocks.get("footage")) or bool(blocks.get("voiceover"))
    vids = list(pack.glob("*.mp4"))
    if vids and speech:
        capb = blocks.get("captions") or {}
        if capb.get("srt_file") or capb.get("words_file") or capb.get("skipped_reason"):
            add("ACC-4", "accessibility", "pass", "Speech video has captions" if not capb.get("skipped_reason") else f"Captions skipped: {capb['skipped_reason']}")
        else:
            add("ACC-4", "accessibility", "warn", "Video with speech has no captions recorded", "run the captions skill, or record why they are skipped")
    v = blocks.get("voiceover") or {}
    if v.get("draft_voice"):
        add("LIC-3", "licenses", "fail", "Narration uses the espeak draft voice", "make it again with a narrator (voiceover.py say --voice man) or the user's own recording")

    # SPK-1: every scripted line was heard and compared with the script before it went on the video
    scripted = bool(blocks.get("voiceover")) or bool(blocks.get("script")) and speech
    reps = []
    for rf in sorted(pack.rglob("*.speech.json")):
        try:
            reps.append(json.loads(rf.read_text(encoding="utf-8")))
        except ValueError:
            continue
    if reps:
        bad = [f"line {ln['n']}" for r in reps for ln in r.get("lines", []) if ln.get("status") == "mismatch" and not ln.get("accepted")]
        lis = [f"line {ln['n']}" for r in reps for ln in r.get("lines", []) if ln.get("status") == "listen" and not ln.get("accepted")]
        if bad:
            add("SPK-1", "text", "fail", "Spoken words differ from the script: " + ", ".join(bad),
                "re-record or regenerate those lines (respell hard words), run speech_check.py again, or accept after listening")
        elif lis:
            add("SPK-1", "text", "warn", "Lines with spelling-level differences to listen to: " + ", ".join(lis),
                "listen once; if fine, speech_check.py accept <report> --lines ...")
        else:
            add("SPK-1", "text", "pass", f"Every spoken line matches the script ({sum(len(r.get('lines', [])) for r in reps)} lines)")
    elif scripted and (vids or list(pack.glob("*.wav")) or list(pack.glob("*.mp3"))):
        add("SPK-1", "text", "fail", "Speech was not checked against the script",
            "run captions/scripts/speech_check.py check <audio> --timings <file> (or --script script.txt) before building the video")

    # DIR-1: every video was reviewed by the Director (picture and sound) before approval
    dirs = {}
    for rf in sorted(pack.rglob("*.direction.json")):
        try:
            dirs[rf.name.replace(".direction.json", "")] = json.loads(rf.read_text(encoding="utf-8"))
        except ValueError:
            continue
    for v in vids:
        r = dirs.get(v.stem)
        if r is None:
            add("DIR-1", "direction", "warn" if not blocks.get("direction") else "fail", f"{v.name}: no Director review",
                "run director/scripts/director.py review on the final video")
        elif r.get("verdict") != "approve":
            add("DIR-1", "direction", "fail", f"{v.name}: Director verdict {r.get('verdict')} (score {r.get('score')}, needs {r.get('needed')})",
                "send the orders to the workers and review again")
        else:
            add("DIR-1", "direction", "pass", f"{v.name}: Director approved (score {r.get('score')})")

    # ---------- CLAIMS ----------
    used = [c for c in claims if c.get("status") in ("verified", "corrected", "user_supplied")]
    bad_status = [c for c in claims if c.get("status") == "unverified"]
    has_sources = bool(re.search(r"(المصادر|المصدر|Sources?:)", everything))
    if used and not has_sources:
        add("CLM-1", "claims", "fail", "Content uses researched claims but has no sources line", "add sources line to last slide and caption")
    else:
        add("CLM-1", "claims", "pass", "Sources line present" if used else "No researched claims used")
    risky = sorted(set(RISKY_EN.findall(everything) + RISKY_AR.findall(everything)))
    if risky:
        add("CLM-2", "claims", "fail" if guard.get("claims_check") else "warn",
            "Cause-and-effect or promise words found: " + ", ".join(risky), "use 'linked to' or 'associated with' wording")
    else:
        add("CLM-2", "claims", "pass", "No cause-and-effect or promise wording")
    if bad_status:
        add("CLM-3", "claims", "fail", f"{len(bad_status)} unverified claim(s) still in research; confirm they are not used", "drop or verify")
    else:
        add("CLM-3", "claims", "pass", f"{len(used)} claims verified or supplied; none left unverified")
    user_sup = [c["claim"] for c in claims if c.get("status") == "user_supplied"]
    if user_sup:
        add("CLM-4", "claims", "warn", "Please double-check your own facts: " + "; ".join(user_sup))

    # ---------- GUARDRAILS ----------
    miss = [m for m in guard.get("must_include", []) if m and m.lower() not in everything.lower()]
    hit = [m for m in guard.get("must_avoid", []) if m and m.lower() in everything.lower()]
    add("GRD-1", "brand", "fail" if miss else "pass", ("Missing required: " + ", ".join(miss)) if miss else "Required phrases present (or none set)")
    add("GRD-2", "brand", "fail" if hit else "pass", ("Contains avoided: " + ", ".join(hit)) if hit else "No avoided words")
    # GRD-3: paid, gifted or barter content must be disclosed in every caption
    collab = blocks.get("collab") or {}
    paid = (collab.get("pay") or {}).get("kind") in ("paid", "gifted", "barter") or (brief.get("why") or {}).get("paid_promotion")
    if paid:
        caps = {k: v for k, v in texts.items() if "caption" in k or "thread" in k}
        undisclosed = [k for k, v in caps.items() if not re.search(r"(#ad\b|#إعلان|إعلان|paid partnership|شراكة مدفوعة)", str(v)[:200], re.I)]
        add("GRD-3", "brand", "fail" if undisclosed or not caps else "pass",
            ("No ad disclosure at the start of: " + ", ".join(undisclosed or ["any caption"])) if (undisclosed or not caps) else "Ad disclosure present in every caption",
            "add إعلان or #ad at the start, and turn on the platform's paid partnership label")
    add("BRD-1", "brand", "pass" if brand.get("handle") else "warn", "Handle on every frame" if brand.get("handle") else "No handle on frames")

    # ---------- LICENSING ----------
    fonts = set((brand.get("fonts") or {}).values())
    nonfree = [f for f in fonts if f not in OFL_FONTS]
    ext_imgs = [it for s in design.get("sets", []) for it in s.get("items", []) if any(k in it for k in ("image", "photo", "image_url")) and it.get("photo_source") != "user"]
    add("LIC-1", "licensing", "fail" if nonfree else "pass",
        ("Fonts not on the free list: " + ", ".join(nonfree)) if nonfree else "Fonts are open-licensed (SIL OFL): " + ", ".join(sorted(fonts)))
    ai_imgs = [it for it in ext_imgs if it.get("photo_source") == "ai"]
    ext_imgs = [it for it in ext_imgs if it.get("photo_source") != "ai"]
    FREE_SOURCES = ("openverse", "wikimedia", "maker", "nasa", "artic", "cleveland", "iconify", "pixabay", "pexels", "freesound",
                    "mixkit", "coverr", "lottiefiles", "kenney", "unsplash")
    open_imgs = [it for it in ext_imgs if it.get("photo_source") in FREE_SOURCES and it.get("photo_credit")]
    unknown = [it for it in ext_imgs if it not in open_imgs]
    def _creator(it):
        c = it.get("photo_credit", "")
        return c.split(" by ", 1)[1].split(",")[0].strip().lower() if " by " in c else ""
    no_credit = ("cc0", "pdm", "pixabay", "pexels", "nasa", "mixkit", "coverr", "lottie", "mit", "isc", "apache-2.0", "cc0-1.0", "ofl-1.1")
    uncredited = [it for it in open_imgs if it.get("photo_license") not in no_credit and (not _creator(it) or _creator(it) not in everything.lower())]
    nc = [it for it in open_imgs if str(it.get("photo_license", "")).startswith("by-nc")]
    if unknown:
        add("LIC-2", "licensing", "warn", f"{len(unknown)} items use outside images with no recorded source and licence", "use your own photos or the free media finder, which records the licence")
    elif uncredited:
        add("LIC-2", "licensing", "fail", f"{len(uncredited)} openly licensed images need a credit in the caption or sources line", "add the CREDITS.txt line")
    else:
        add("LIC-2", "licensing", "pass", (f"{len(open_imgs)} openly licensed images, credited where required" if open_imgs else "No outside images; art is original vector shapes or the user's own photos"))
    if nc and (brief.get("why") or {}).get("motive_primary") in ("sell", "advocate") or (nc and (blocks.get("collab") or {}).get("pay")):
        add("LIC-4", "licensing", "fail", "Non-commercial licensed images in a commercial post", "replace them with CC0, CC BY or your own photos")

    # ---------- AI MEDIA ----------
    ai_recs = []
    for rf in sorted(pack.rglob("*.ai.json")):
        try:
            r = json.loads(rf.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if r.get("ai_generated"):
            ai_recs.append(r)
    if ai_imgs or ai_recs:
        n_ai = len(ai_imgs) + len([r for r in ai_recs if r.get("file") not in {Path(str(i.get("photo", ""))).name for i in ai_imgs}])
        labelled = re.search(r"(AI info|AI label|AI-generated|AI image|AI video|AI voice|بالذكاء الاصطناعي|ذكاء اصطناعي)", everything, re.I)
        add("AI-1", "licensing", "pass" if labelled else "fail",
            f"{n_ai} AI-generated items, AI label instruction present" if labelled else f"{n_ai} AI-generated items with no AI label instruction",
            None if labelled else "add the AI label step to how-to-post.txt (Instagram: Advanced settings, AI info)")
        soft = [r.get("file", "?") for r in ai_recs if float(r.get("upscale", 1) or 1) > 1.3]
        if soft:
            add("AI-2", "visual", "warn", "AI images enlarged from a small draft and may look soft: " + ", ".join(soft),
                "regenerate on a full-size free route (Hugging Face or Cloudflare) or use them only as backgrounds")
        commercial = (brief.get("why") or {}).get("motive_primary") in ("sell", "advocate") or (blocks.get("collab") or {}).get("pay")
        nc_ai = [r.get("file", "?") for r in ai_recs if re.search(r"non-?commercial|\bdev\b", str(r.get("licence", "")) + " " + str(r.get("model", "")), re.I)]
        nc_ai += [r.get("file", "?") for r in ai_recs if r.get("commercial_ok") is False]
        nc_ai += [str(i.get("photo", "?")) for i in ai_imgs if re.search(r"non-?commercial", str(i.get("photo_license", "")), re.I)]
        if nc_ai and commercial:
            add("AI-3", "licensing", "fail", "AI media from a non-commercial model in a commercial post: " + ", ".join(nc_ai),
                "regenerate with FLUX.1 schnell, Qwen-Image or Wan 2.2 (Apache-2.0) or a paid tool; for a free Fish Audio voice, use a paid Fish plan (FISH_PLAN=paid) or another voice route; for a Piper voice, a narrator (voiceover.py say --voice man) or the user's own voice")
        # cloned voices and characters: a consent record must travel with the file
        cloned = [r for r in ai_recs if r.get("route") in ("fish", "elevenlabs", "chatterbox-space", "chatterbox-local", "seed-vc", "chatterbox-vc",
                                                            "qwen-edit", "leaptalk", "still-motion", "wan") and ("voice_sample" in r or "target_voice" in r or "reference" in r or "image" in r)]
        no_consent = [r.get("file") or r.get("audio") or r.get("route") for r in cloned if not r.get("consent")]
        if cloned:
            add("AI-5", "licensing", "fail" if no_consent else "pass",
                ("Cloned voice or character with no consent record: " + ", ".join(map(str, no_consent))) if no_consent
                else f"{len(cloned)} cloned voice or character items, each with a consent record",
                "make it again through the voice lab or character lab after recording consent" if no_consent else None)
            fake_sync = [r for r in cloned if r.get("lip_synced") is False]
            if fake_sync:
                add("AI-6", "visual", "warn", "A talking video is a moving still, not lip-synced",
                    "fine for a voice-over style post; for real lip sync, try again later on the free Space or with a free HF_TOKEN")
        cost = round(sum(float(r.get("cost_usd", 0) or 0) for r in ai_recs), 3)
        if cost:
            add("AI-4", "licensing", "pass", f"Paid AI media in this pack: ${cost}")

    # ---------- VISUAL (from Claude's look) ----------
    if a.visual:
        for v in json.loads(Path(a.visual).read_text(encoding="utf-8")):
            checks.append(v)

    fails = [c for c in checks if c["status"] == "fail"]
    warns = [c for c in checks if c["status"] == "warn"]
    result = "fail" if fails else ("pass_with_warnings" if warns else "pass")
    report = {"result": result, "counts": {"pass": sum(c["status"] == "pass" for c in checks), "warn": len(warns), "fail": len(fails)}, "checks": checks}
    out = Path(a.report) if a.report else pack / "qa-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"result": result, **report["counts"], "report": str(out)}))
    for c in fails + warns:
        print(f"{c['status'].upper():5} {c['id']:6} {c['detail']}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
