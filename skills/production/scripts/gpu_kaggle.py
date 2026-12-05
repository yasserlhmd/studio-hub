#!/usr/bin/env python3
"""Run the heavy AI jobs on a free Kaggle GPU (about 30 GPU hours a week, no card).

Why: the free Hugging Face Space allowance is a few GPU minutes a day, and most computers have
no graphics card. Kaggle gives every phone-verified account a free T4 or P100 GPU for up to
12 hours a session. This script packs your inputs as a private Kaggle dataset, pushes a private
notebook that does the job on the GPU, waits, and downloads the result.

One-time setup (on your computer, not in chat):
  1. Make a Kaggle account and verify your phone number (needed for GPU and internet).
  2. kaggle.com > Settings > API > Create New Token. Keep the file safe.
  3. pip install kaggle, then put the two values in environment variables:
     KAGGLE_API_TOKEN (new KGAT_ token) plus KAGGLE_USERNAME, or the legacy KAGGLE_USERNAME and KAGGLE_KEY / kaggle.json.

Jobs
  asr      AUDIO [--lang ar] [--text-model cohere]   large Whisper words (+ optional dialect text)
  say      TEXT_FILE --voice REF.wav [--lang ar]     cloned voice (Chatterbox Multilingual, MIT)
  convert  SOURCE.wav --voice REF.wav                same words, new voice (Seed-VC, GPL-3.0)
  talk     FACE.mp4 --audio SPEECH.wav               lip sync a face video to speech (LatentSync 1.5, Apache-2.0)
  image    REF.png --prompt "..."                    the same person in a new picture (FLUX.2 klein 4B, Apache-2.0)

  python gpu_kaggle.py asr talk.mp4 --lang ar --out work/asr
  python gpu_kaggle.py say script.txt --voice me.wav --lang ar --out work/say
  python gpu_kaggle.py status

Phone route (no computer, no kaggle tool): when Kaggle is connected in a connector (for example
Composio's kaggle), print the notebook code with inputs fetched from public links and push it through
the connector:  python gpu_kaggle.py emit asr --url input=https://... --param lang=ar
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

DATASET = "content-studio-inputs"
GPU_SHAPE = "NvidiaTeslaT4"


class Unavailable(RuntimeError):
    pass


def username():
    u = os.environ.get("KAGGLE_USERNAME")
    if u:
        return u
    cfg = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle")) / "kaggle.json"
    if cfg.exists():
        try:
            return json.loads(cfg.read_text()).get("username")
        except ValueError:
            pass
    return None


def has_token():
    """New-style Kaggle API token (KGAT_...): KAGGLE_API_TOKEN or ~/.kaggle/access_token."""
    if os.environ.get("KAGGLE_API_TOKEN"):
        return True
    return (Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle")) / "access_token").exists()


def ready():
    """Whether this computer can use Kaggle: the tool is installed and an account is set up."""
    if not shutil.which("kaggle"):
        return False, "the kaggle tool is not installed (pip install -U kaggle)"
    if has_token() and not username():
        return False, "API token found; also set KAGGLE_USERNAME (your Kaggle user name, not secret)"
    if not username():
        return False, "no Kaggle account set up (KAGGLE_API_TOKEN and KAGGLE_USERNAME, or legacy kaggle.json)"
    return True, "ok"


# ---------------------------------------------------------------- the notebook code for each job
COMMON = r'''
import json, os, subprocess, sys, glob
IN = glob.glob("/kaggle/input/*")[0] if glob.glob("/kaggle/input/*") else "/kaggle/input"
OUT = "/kaggle/working"
JOB = json.load(open(os.path.join(IN, "job.json")))
def pip(*a): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a], check=True)
def done(**kw):
    json.dump(dict(JOB, **kw), open(os.path.join(OUT, "result.json"), "w"), ensure_ascii=False, indent=1)
'''

JOBS = {
    "asr": r'''
pip("faster-whisper==1.2.1")
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cuda", compute_type="float16")
src = os.path.join(IN, JOB["input"])
lang = None if JOB.get("lang") in (None, "", "auto") else JOB["lang"]
segs, info = m.transcribe(src, language=lang, word_timestamps=True, vad_filter=True, beam_size=5,
                          initial_prompt=JOB.get("prompt") or None)
out = {"language": info.language, "duration": info.duration, "model": "kaggle:large-v3", "engine": "kaggle", "segments": []}
for s in segs:
    out["segments"].append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(),
        "words": [{"start": round(w.start, 3), "end": round(w.end, 3), "word": w.word.strip(), "p": round(w.probability, 3)}
                  for w in (s.words or []) if w.word.strip()]})
json.dump(out, open(os.path.join(OUT, "words.json"), "w"), ensure_ascii=False, indent=1)
text_note = None
if JOB.get("text_model") == "cohere":
    # Cohere Transcribe Arabic (Apache-2.0) writes dialect text more faithfully but gives no timings.
    # Its text is used as the script and Whisper gives the timing (captions.py script step).
    try:
        pip("transformers>=4.56", "accelerate", "librosa")
        from transformers import pipeline
        asr = pipeline("automatic-speech-recognition", model="CohereLabs/cohere-transcribe-arabic-07-2026",
                       device=0, trust_remote_code=True)
        txt = asr(src, chunk_length_s=30)["text"]
        open(os.path.join(OUT, "text.txt"), "w").write(txt.strip())
    except Exception as e:
        text_note = f"dialect text model failed: {e}"
done(status="ok", note=text_note)
''',
    "say": r'''
pip("chatterbox-tts")
import torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
m = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
ref = os.path.join(IN, JOB["voice"])
parts = JOB["lines"]
import torch
wavs = []
for i, line in enumerate(parts):
    w = m.generate(line, language_id=JOB.get("lang", "ar"), audio_prompt_path=ref)
    wavs.append(w)
    wavs.append(torch.zeros(1, int(m.sr * 0.25)))
torchaudio.save(os.path.join(OUT, "say.wav"), torch.cat(wavs, dim=1), m.sr)
done(status="ok", lines=len(parts))
''',
    "convert": r'''
subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/Plachta/Seed-VC", "/kaggle/seedvc"], check=True)
pip("-r", "/kaggle/seedvc/requirements.txt")
src = os.path.join(IN, JOB["input"]); ref = os.path.join(IN, JOB["voice"])
subprocess.run([sys.executable, "inference.py", "--source", src, "--target", ref, "--output", OUT,
                "--diffusion-steps", "30", "--length-adjust", "1.0", "--inference-cfg-rate", "0.7",
                "--f0-condition", "False", "--fp16", "True"], cwd="/kaggle/seedvc", check=True)
wav = sorted(glob.glob(os.path.join(OUT, "*.wav")), key=os.path.getmtime)[-1]
os.replace(wav, os.path.join(OUT, "convert.wav"))
done(status="ok")
''',
    "talk": r'''
subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/bytedance/LatentSync", "/kaggle/ls"], check=True)
pip("-r", "/kaggle/ls/requirements.txt")
pip("huggingface_hub")
from huggingface_hub import hf_hub_download
for f in ("latentsync_unet.pt", "whisper/tiny.pt"):
    hf_hub_download("ByteDance/LatentSync-1.5", f, local_dir="/kaggle/ls/checkpoints")
cfg = next(c for c in ("configs/unet/stage2.yaml", "configs/unet/second_stage.yaml") if os.path.exists("/kaggle/ls/" + c))
subprocess.run([sys.executable, "-m", "scripts.inference", "--unet_config_path", cfg,
                "--inference_ckpt_path", "checkpoints/latentsync_unet.pt", "--inference_steps", "20", "--guidance_scale", "1.5",
                "--video_path", os.path.join(IN, JOB["input"]), "--audio_path", os.path.join(IN, JOB["audio"]),
                "--video_out_path", os.path.join(OUT, "talk.mp4")], cwd="/kaggle/ls", check=True)
done(status="ok")
''',
    "image": r'''
pip("git+https://github.com/huggingface/diffusers.git", "transformers", "accelerate", "sentencepiece")
import torch
from diffusers import Flux2KleinPipeline
from diffusers.utils import load_image
pipe = Flux2KleinPipeline.from_pretrained("black-forest-labs/FLUX.2-klein-4B", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()
ref = load_image(os.path.join(IN, JOB["input"]))
for i in range(int(JOB.get("count", 1))):
    img = pipe(image=[ref], prompt=JOB["prompt"], height=int(JOB.get("height", 1344)), width=int(JOB.get("width", 768)),
               generator=torch.Generator("cpu").manual_seed(int(JOB.get("seed", 0)) + i)).images[0]
    img.save(os.path.join(OUT, f"image{i}.png"))
done(status="ok")
''',
}

LICENCE = {"asr": "faster-whisper MIT, Whisper MIT, Cohere Transcribe Arabic Apache-2.0",
           "say": "Chatterbox Multilingual MIT", "convert": "Seed-VC GPL-3.0",
           "talk": "LatentSync Apache-2.0", "image": "FLUX.2 klein 4B Apache-2.0"}


def build(job, files, params, user, workdir):
    """Write the dataset folder and the notebook folder for a job. Returns (data_dir, code_dir, kernel_id)."""
    if job not in JOBS:
        raise ValueError(f"unknown job {job}")
    wd = Path(workdir)
    data, code = wd / "data", wd / "code"
    data.mkdir(parents=True, exist_ok=True)
    code.mkdir(parents=True, exist_ok=True)
    names = {}
    for key, f in files.items():
        f = Path(f)
        name = f"{key}{f.suffix.lower()}"
        shutil.copy(f, data / name)
        names[key] = name
    (data / "job.json").write_text(json.dumps(dict(params, job=job, **names), ensure_ascii=False, indent=1))
    (data / "dataset-metadata.json").write_text(json.dumps(
        {"title": DATASET, "id": f"{user}/{DATASET}", "licenses": [{"name": "CC0-1.0"}]}, indent=1))
    kid = f"{user}/content-studio-{job}"
    (code / "run.py").write_text(COMMON + JOBS[job])
    (code / "kernel-metadata.json").write_text(json.dumps({
        "id": kid, "title": f"content-studio-{job}", "code_file": "run.py", "language": "python",
        "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
        "machine_shape": GPU_SHAPE, "dataset_sources": [f"{user}/{DATASET}"],
    }, indent=1))
    return data, code, kid


URL_PREFIX = r'''
import json, os, subprocess, sys, urllib.request
IN = "/kaggle/working/in"; OUT = "/kaggle/working"
os.makedirs(IN, exist_ok=True)
JOB = json.loads(%r)
for key, url in JOB.pop("_urls").items():
    name = key + os.path.splitext(url.split("?")[0])[1].lower()
    req = urllib.request.Request(url, headers={"User-Agent": "content-studio"})
    open(os.path.join(IN, name), "wb").write(urllib.request.urlopen(req, timeout=300).read())
    JOB[key] = name
def pip(*a): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a], check=True)
def done(**kw):
    json.dump(dict(JOB, **kw), open(os.path.join(OUT, "result.json"), "w"), ensure_ascii=False, indent=1)
import glob
'''


def kernel_from_urls(job, urls, params, user="me"):
    """Notebook code and push metadata for the connector route: inputs come from public links
    (for example a link an earlier Space returned), so no dataset upload is needed."""
    if job not in JOBS:
        raise ValueError(f"unknown job {job}")
    bad = [k for k, u in urls.items() if not str(u).startswith("https://")]
    if bad:
        raise ValueError(f"inputs must be https links: {bad}")
    code = URL_PREFIX % json.dumps(dict(params, job=job, _urls=urls), ensure_ascii=False) + JOBS[job]
    meta = {"slug": f"{user}/content-studio-{job}", "newTitle": f"content-studio-{job}", "text": code,
            "language": "python", "kernelType": "script", "isPrivate": True, "enableGpu": True,
            "enableInternet": True, "datasetDataSources": [], "competitionDataSources": [], "kernelDataSources": []}
    return code, meta


def _run(cmd, runner=None):
    r = (runner or subprocess.run)(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise Unavailable(f"{' '.join(cmd[:3])} failed: {(r.stderr or r.stdout)[-400:]}")
    return r.stdout


def upload_inputs(data_dir, user, runner=None):
    """A private dataset, versioned on every run so old inputs are not kept as separate datasets."""
    try:
        _run(["kaggle", "datasets", "version", "-p", str(data_dir), "-m", "content studio job", "-r", "zip"], runner)
    except Unavailable:
        _run(["kaggle", "datasets", "create", "-p", str(data_dir), "-r", "zip"], runner)
    for _ in range(60):  # Kaggle needs a moment before a notebook can read a new version
        st = _run(["kaggle", "datasets", "status", f"{user}/{DATASET}"], runner).strip().lower()
        if "ready" in st:
            return
        time.sleep(5)


def wait(kid, runner=None, timeout=4 * 3600, every=30, sleep=time.sleep):
    t0 = time.time()
    while True:
        st = _run(["kaggle", "kernels", "status", kid], runner).lower()
        if "complete" in st:
            return "complete"
        if "error" in st or "cancel" in st:
            raise Unavailable(f"the Kaggle run stopped: {st.strip()[-200:]} (open kaggle.com/code/{kid} to see the log)")
        if time.time() - t0 > timeout:
            raise Unavailable("the Kaggle run is taking too long; check it on kaggle.com")
        sleep(every)


def run_job(job, files, params, out, runner=None, sleep=time.sleep):
    ok, why = ready() if runner is None else (True, "ok")
    if not ok:
        raise Unavailable(why)
    user = username() or "me"
    work = Path(tempfile.mkdtemp(prefix=f"cs-kaggle-{job}-"))
    data, code, kid = build(job, files, params, user, work)
    upload_inputs(data, user, runner)
    _run(["kaggle", "kernels", "push", "-p", str(code)], runner)
    wait(kid, runner, sleep=sleep)
    Path(out).mkdir(parents=True, exist_ok=True)
    _run(["kaggle", "kernels", "output", kid, "-p", str(out)], runner)
    res = Path(out) / "result.json"
    info = json.loads(res.read_text()) if res.exists() else {"status": "unknown"}
    info.update(kernel=f"https://www.kaggle.com/code/{kid}", licence=LICENCE[job])
    return info


def split_lines(text, limit=280):
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.!?؟\n])\s+", text.strip()):
        if cur and len(cur) + len(sent) + 1 > limit:
            parts.append(cur)
            cur = sent
        else:
            cur = f"{cur} {sent}".strip()
    if cur:
        parts.append(cur)
    return parts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("asr"); a.add_argument("media"); a.add_argument("--lang", default="auto")
    a.add_argument("--text-model", choices=["none", "cohere"], default="none"); a.add_argument("--prompt")
    a.add_argument("--out", required=True)
    s = sub.add_parser("say"); s.add_argument("text"); s.add_argument("--voice", required=True)
    s.add_argument("--lang", default="ar"); s.add_argument("--out", required=True)
    c = sub.add_parser("convert"); c.add_argument("source"); c.add_argument("--voice", required=True)
    c.add_argument("--out", required=True)
    t = sub.add_parser("talk"); t.add_argument("face"); t.add_argument("--audio", required=True); t.add_argument("--out", required=True)
    i = sub.add_parser("image"); i.add_argument("ref"); i.add_argument("--prompt", required=True)
    i.add_argument("--count", type=int, default=1); i.add_argument("--out", required=True)
    sub.add_parser("status")
    e = sub.add_parser("emit", help="print the push body for the connector route")
    e.add_argument("job", choices=sorted(JOBS)); e.add_argument("--url", action="append", default=[], help="key=https://...")
    e.add_argument("--param", action="append", default=[], help="key=value"); e.add_argument("--user", default="me")
    x = ap.parse_args()
    if x.cmd == "emit":
        urls = dict(u.split("=", 1) for u in x.url)
        params = dict(p.split("=", 1) for p in x.param)
        if "lines" in params:
            params["lines"] = split_lines(params["lines"])
        print(json.dumps(kernel_from_urls(x.job, urls, params, x.user)[1], ensure_ascii=False))
        return
    try:
        if x.cmd == "status":
            ok, why = ready()
            print(json.dumps({"ready": ok, "detail": why, "user": username()}))
            return
        if x.cmd == "asr":
            info = run_job("asr", {"input": x.media}, {"lang": x.lang, "text_model": x.text_model, "prompt": x.prompt}, x.out)
        elif x.cmd == "say":
            info = run_job("say", {"voice": x.voice}, {"lang": x.lang, "lines": split_lines(Path(x.text).read_text())}, x.out)
        elif x.cmd == "talk":
            info = run_job("talk", {"input": x.face, "audio": x.audio}, {}, x.out)
        elif x.cmd == "image":
            info = run_job("image", {"input": x.ref}, {"prompt": x.prompt, "count": x.count}, x.out)
        else:
            info = run_job("convert", {"input": x.source, "voice": x.voice}, {}, x.out)
        print(json.dumps(info, ensure_ascii=False))
    except Unavailable as e:
        sys.exit(f"Kaggle GPU not available: {e}")


if __name__ == "__main__":
    main()
