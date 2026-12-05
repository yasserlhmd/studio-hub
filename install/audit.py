#!/usr/bin/env python3
"""Static security and licence audit for Content Studio. Run from the repository root:  python3 install/audit.py

Checks every file users receive (skills/, install/, .claude-plugin/):
  - no secrets (API keys, tokens, private keys)
  - no risky Python (shell=True, eval/exec, pickle loads, yaml.load, os.system, TLS verify off)
  - no piped installers (curl ... | sh) and no plain-http downloads in code
  - every package in install/requirements.txt has its licence listed in docs/tools-and-licenses.md
Exit code 0 when clean.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHIPPED = ("skills", "agents", "install", ".claude-plugin")
CODE = {".py", ".js", ".sh", ".html"}
SELF = Path(__file__).resolve()

SECRETS = [
    (r"sk-[A-Za-z0-9_-]{20,}", "OpenAI/Anthropic-style key"),
    (r"sk-ant-[A-Za-z0-9_-]{20,}", "Anthropic key"),
    (r"hf_[A-Za-z0-9]{30,}", "Hugging Face token"),
    (r"gh[pousr]_[A-Za-z0-9]{30,}", "GitHub token"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"xox[abpr]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"AIza[0-9A-Za-z_-]{35}", "Google API key"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
]
RISKY_PY = [
    (r"shell\s*=\s*True", "subprocess with shell=True"),
    (r"(?<![\w.])eval\(", "eval()"),
    (r"(?<![\w.])exec\(", "exec()"),
    (r"pickle\.loads?\(", "pickle load"),
    (r"yaml\.load\((?![^)]*SafeLoader)", "yaml.load without SafeLoader"),
    (r"os\.system\(", "os.system()"),
    (r"verify\s*=\s*False", "TLS verification turned off"),
]
PIPE_SH = re.compile(r"(curl|wget)[^\n|]*\|\s*(sudo\s+)?(ba)?sh\b")
HTTP_FETCH = re.compile(r"""(urlopen|requests\.(get|post)|fetch|urlretrieve)\(\s*['"]http://(?!localhost|127\.0\.0\.1)""")


def files(root):
    for top in SHIPPED:
        base = root / top
        if base.exists():
            for f in base.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and f.resolve() != SELF:
                    yield f


def audit(root=ROOT):
    problems = []
    for f in files(root):
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        rel = f.relative_to(root)
        for pat, what in SECRETS:
            if re.search(pat, text):
                problems.append(f"{rel}: possible {what}")
        if f.suffix == ".py":
            for pat, what in RISKY_PY:
                if re.search(pat, text):
                    problems.append(f"{rel}: {what}")
        if f.suffix in CODE:
            if PIPE_SH.search(text):
                problems.append(f"{rel}: piped installer (curl | sh)")
            if HTTP_FETCH.search(text):
                problems.append(f"{rel}: download over plain http")
    req = root / "install/requirements.txt"
    lic = root / "docs/tools-and-licenses.md"
    if req.exists():
        doc = lic.read_text(encoding="utf-8").lower() if lic.exists() else ""
        for line in req.read_text(encoding="utf-8").splitlines():
            name = re.split(r"[\s<>=\[#]", line.strip(), maxsplit=1)[0]
            if name and not line.lstrip().startswith("#") and name != "pytest":
                if name.lower() not in doc and name.lower().replace("-", "_") not in doc and name.lower().replace("_", "-") not in doc:
                    problems.append(f"requirements: {name} is not listed in docs/tools-and-licenses.md")
    return problems


def main():
    problems = audit()
    for p in problems:
        print("FAIL:", p)
    print("audit: clean" if not problems else f"audit: {len(problems)} problem(s)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
