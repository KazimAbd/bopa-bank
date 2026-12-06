import json, subprocess, pathlib, sys
S = json.loads(pathlib.Path("script.json").read_text(encoding="utf-8"))
for k, t in S:
    out = pathlib.Path("aud") / f"{k}.wav"
    if out.exists() and out.stat().st_size > 10000:
        continue
    r = subprocess.run(["curl", "-s", "-m", "900", "-o", str(out), "-F", f"text={t}", "-F", "language=Azerbaijani",
                        "-F", "speed=0.95", "-F", "num_step=16", "http://127.0.0.1:3900/generate"])
    print(k, out.stat().st_size if out.exists() else 0, flush=True)
