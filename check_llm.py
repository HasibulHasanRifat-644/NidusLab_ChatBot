"""Diagnose LLM connection problems, one step at a time.

Run from the repo root (venv active):
    python check_llm.py

It checks: (1) the .env values, (2) that the server's name resolves (DNS),
(3) that an HTTPS request reaches the server and the key is accepted,
(4) one tiny chat call. It prints the real underlying error at each step.
"""
import os
import socket
import sys
from urllib.parse import urlparse

from dotenv import load_dotenv


def show_chain(exc):
    """Print an exception and everything that caused it (the useful detail is usually at the bottom)."""
    depth = 0
    while exc is not None and depth < 6:
        print(f"    {'  ' * depth}{type(exc).__name__}: {exc}")
        exc = exc.__cause__ or exc.__context__
        depth += 1


def main():
    found = load_dotenv()
    print(f"[1] .env file found: {found}")
    key, base, model = os.getenv("LLM_API_KEY", ""), os.getenv("LLM_BASE_URL", ""), os.getenv("LLM_MODEL", "")
    print(f"    LLM_BASE_URL = {base!r}")
    print(f"    LLM_MODEL    = {model!r}")
    print(f"    LLM_API_KEY  = {'(empty)' if not key else key[:4] + '...' + f' ({len(key)} characters)'}")
    for name in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
        if os.getenv(name):
            print(f"    note: proxy setting {name} = {os.getenv(name)!r}")
    problems = []
    for name, v in (("LLM_BASE_URL", base), ("LLM_MODEL", model), ("LLM_API_KEY", key)):
        if not v:
            problems.append(f"{name} is empty")
        elif v != v.strip() or v[0] in "\"'" or v[-1] in "\"'":
            problems.append(f"{name} has spaces or quote marks around it; remove them")
    if base and not base.startswith("https://"):
        problems.append("LLM_BASE_URL must start with https://")
    if problems:
        print("    PROBLEMS: " + "; ".join(problems))
        sys.exit("Fix .env and run again.")

    host = urlparse(base.strip()).hostname
    print(f"\n[2] DNS lookup for {host!r}")
    try:
        ip = socket.getaddrinfo(host, 443)[0][4][0]
        print(f"    OK -> {ip}")
    except Exception as exc:
        show_chain(exc)
        print("    WARNING: name lookup failed. Either the name in LLM_BASE_URL is misspelled, this computer "
              "has no internet / DNS, or it uses a proxy (then step 3 may still work). Continuing.")

    import httpx
    url = base.rstrip("/") + "/models"
    print(f"\n[3] HTTPS request to {url}")
    try:
        r = httpx.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=20)
        print(f"    HTTP status {r.status_code}")
        if r.status_code == 200:
            try:
                ids = [m.get("id", "") for m in r.json().get("data", [])]
                print(f"    {len(ids)} models listed. Your LLM_MODEL listed: "
                      f"{any(model == i or i.endswith('/' + model) for i in ids)}")
                if ids:
                    print("    first few: " + ", ".join(ids[:8]))
            except Exception:
                print("    (could not read the model list; that is fine)")
        elif r.status_code in (401, 403):
            print("    The server was reached but rejected the key (or the key lacks access).")
        else:
            print(f"    Body: {r.text[:300]}")
    except Exception as exc:
        show_chain(exc)
        sys.exit("HTTPS failed: see the bottom line above (SSL certificate, firewall, antivirus, proxy, VPN).")

    print(f"\n[4] One tiny chat call with model {model!r}")
    try:
        from openai import OpenAI
        client = OpenAI(api_key=key, base_url=base, timeout=60)
        resp = client.chat.completions.create(
            model=model, temperature=0,
            messages=[{"role": "user", "content": "Reply with exactly: OK"}])
        print(f"    Reply: {resp.choices[0].message.content!r}")
        print("\nAll checks passed. The chatbot can reach the LLM.")
    except Exception as exc:
        show_chain(exc)
        sys.exit("Chat call failed: see the error above (model name, rate limit, or access).")


if __name__ == "__main__":
    main()
