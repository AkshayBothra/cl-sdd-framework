"""Test helper: a fake coding agent. Behaviour chosen by FAKE_AGENT_MODE."""
import json
import os
import sys
import time

mode = os.environ.get("FAKE_AGENT_MODE", "ok")
prompt = sys.stdin.read()

if mode == "spawn_sleep":
    import subprocess
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    with open(os.environ["FAKE_AGENT_PIDFILE"], "w") as fh:
        fh.write(str(child.pid))
    time.sleep(30)
elif mode == "sleep":
    time.sleep(30)
elif mode == "fail":
    sys.stderr.write("fake agent failure\n")
    sys.exit(3)
elif mode == "badjson":
    print("this is not json")
elif mode in ("ok", "error"):
    for path, content in json.loads(os.environ.get("FAKE_AGENT_WRITE", "{}")).items():
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
    if os.environ.get("FAKE_AGENT_RECORD_BASE_URL"):
        import urllib.request
        base = os.environ.get("CL_SDD_BASE_URL", "")
        try:
            with urllib.request.urlopen(base + "/health", timeout=3) as r:
                health = r.status
        except Exception as exc:
            health = f"ERR {exc}"
        os.makedirs("verification", exist_ok=True)
        with open("verification/report.md", "w", encoding="utf-8") as fh:
            fh.write(f"# R\n\nbase_url={base}\nhealth={health}\n"
                     f"prompt_has_url={bool(base) and base in prompt}\n\n**Verdict:** Pass\n")
    echo = os.environ.get("FAKE_AGENT_ECHO_ENV", "")
    print(json.dumps({
        "type": "result",
        "is_error": mode == "error",
        "result": f"done:{len(prompt)}:{echo}",
        "total_cost_usd": 0.12,
        "duration_ms": 3400,
        "session_id": "abc",
        "argv": sys.argv[1:],
    }))
