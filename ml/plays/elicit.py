#!/usr/bin/env python3
"""Ask Claude models for genre probabilities on the 36 plays (PLAN_v2, DATASHEET-llm).

    python ml/plays/elicit.py                 # every (prompt, model, ask) not yet on disk
    python ml/plays/elicit.py --only judge haiku 1

Each call is a fresh `claude -p` in an empty temporary directory, with no tools, no MCP, no
settings and a neutral system prompt, so no project file or memory reaches the model. Responses
are kept verbatim, read-only, in data/raw/llm/; a response already there is never asked again.
"""

import argparse
import hashlib
import json
import pathlib
import subprocess
import tempfile
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
PROMPTS = HERE / "prompts"
OUT = HERE / "data" / "raw" / "llm"
MODELS = ("haiku", "sonnet", "opus")
ASKS = (1, 2, 3)
SYSTEM = "You are a helpful assistant."


def ask(prompt, model, k):
    dest = OUT / f"{prompt}-{model}-{k}.json"
    if dest.exists():
        return False
    text = (PROMPTS / f"{prompt}.txt").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as clean:
        r = subprocess.run(["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config",
                            "--setting-sources", "", "--system-prompt", SYSTEM, "--output-format", "json",
                            text], cwd=clean, capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        raise SystemExit(f"{dest.name}: claude exited {r.returncode}: {r.stderr[:500]}")
    json.loads(r.stdout)  # the CLI's envelope must parse; the model's answer inside is checked by llm.py
    OUT.mkdir(parents=True, exist_ok=True)
    dest.write_text(r.stdout)
    dest.chmod(0o444)
    man_path = OUT / "MANIFEST.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"files": {}}
    man["files"][dest.name] = {
        "prompt": f"prompts/{prompt}.txt",
        "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "model_alias": model, "ask": k,
        "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        "pulled": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    if man_path.exists():
        man_path.chmod(0o644)
    man_path.write_text(json.dumps(man, indent=2) + "\n")
    man_path.chmod(0o444)
    print(f"asked {dest.name}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs=3, metavar=("PROMPT", "MODEL", "ASK"))
    a = ap.parse_args()
    if a.only:
        ask(a.only[0], a.only[1], int(a.only[2]))
        return
    for prompt in ("judge", "genre"):
        for model in MODELS:
            for k in ASKS:
                ask(prompt, model, k)


if __name__ == "__main__":
    main()
