#!/usr/bin/env python3
"""Iran geoblock tracker: which Iranian websites refuse visitors from outside Iran?

Each run opens every URL in sites.json once from two vantage points:
  * "tehran":  a server inside Iran (Iranian IP), reached over SSH; only curl runs there,
               nothing is installed or written on it.
  * "germany": the machine this script runs on (a datacenter outside Iran).
One light GET of the home or login page per site (no login, no forms), sites spaced a few
seconds apart. Sites where the two sides disagree, or both fail, are tried once more after a
pause. A site is called "blocked" only when Tehran loads it both times and the foreign side
fails both times.

Outputs (paths come from config.json):
  data_dir/geoblock.json, geoblock.csv, geoblock-history.csv (appended each run)
  history_dir/<date>.json (full raw result of the run)
  rendered HTML pages from templates/ (optional, see "pages" in config.json)

Python 3.8+ standard library only. License: MIT.
"""
import base64
import csv
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit, urlunsplit

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = json.load(open(os.environ.get("GEOBLOCK_CONFIG", os.path.join(HERE, "config.json")), encoding="utf-8"))

# ---------------------------------------------------------------- probing

def compose(urls, gap):
    """probe.sh + the list as a here-document, so the remote side needs no files."""
    script = open(os.path.join(HERE, "probe.sh"), encoding="utf-8").read().rstrip()
    assert script.endswith("done")
    body = "".join(f"{i}\t{u}\n" for i, u in urls)
    return f"GAP={int(gap)}\n{script} <<'__LIST__'\n{body}__LIST__\n"


def run_probe(cmd, urls, gap):
    env = dict(os.environ, GAP=str(gap))
    p = subprocess.run(cmd, input=compose(urls, gap), capture_output=True, text=True, env=env,
                       timeout=60 + len(urls) * (gap + 30))
    out = {}
    for line in p.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 5 or parts[0] != "R":
            continue
        _, sid, rc, w, b64 = parts
        try:
            w = json.loads(w) if w else {}
        except ValueError:
            w = {}
        try:
            body = base64.b64decode(b64).decode("utf-8", "ignore")
        except Exception:
            body = ""
        out[sid] = analyse(int(rc or 0), w, body)
    for sid, _ in urls:  # a vantage point that dropped out (ssh failure) → mark it
        out.setdefault(sid, {"state": "no_data", "http": 0, "time_s": None, "final_url": "",
                             "title": "", "error": "no result (vantage point unreachable)", "sig": []})
    return out, p.returncode


def both(urls, gap):
    res = {}

    def go(name, cmd):
        res[name] = run_probe(cmd, urls, gap)
    t = [threading.Thread(target=go, args=("tehran", CONFIG["tehran_cmd"])),
         threading.Thread(target=go, args=("germany", CONFIG["foreign_cmd"]))]
    for x in t:
        x.start()
    for x in t:
        x.join()
    return res["tehran"][0], res["germany"][0], res["tehran"][1], res["germany"][1]

# ---------------------------------------------------------------- analysis

# Phrases seen on "not from your country / turn off your VPN" pages and WAF rejections.
# They only count when they appear on the foreign side and NOT on the Tehran copy of the page.
BLOCK_SIGNS = [
    "the requested url was rejected", "request rejected", "access denied", "access to this page",
    "not available in your country", "not available in your region", "outside of iran", "outside iran",
    "خارج از کشور", "فیلترشکن", "vpn خود را خاموش", "دسترسی شما", "دسترسی غیرمجاز", "دسترسی غیر مجاز",
    "مجاز نیست", "ip شما", "آی‌پی شما", "آی پی شما", "your ip", "forbidden",
]
CURL_ERR = {6: "dns", 7: "refused", 28: "timeout", 35: "tls", 52: "empty_reply", 56: "reset",
            47: "too_many_redirects", 16: "http2", 92: "http2", 18: "partial"}


def title_of(body):
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
    if not m:
        return ""
    return re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()[:140]


def clean_url(u):
    """Public output never carries query strings or fragments (session ids, tokens)."""
    try:
        s = urlsplit(u)
        return urlunsplit((s.scheme, s.netloc, s.path, "", ""))
    except Exception:
        return ""


def analyse(rc, w, body):
    code = int(w.get("http_code") or w.get("response_code") or 0)
    low = body.lower()
    sig = [s for s in BLOCK_SIGNS if s in low]
    r = {"http": code, "time_s": round(float(w.get("time_total") or 0), 2),
         "final_url": clean_url(w.get("url_effective") or ""), "title": title_of(body),
         "error": (w.get("errormsg") or "")[:160], "sig": sig, "rc": rc,
         "connect_s": round(float(w.get("time_connect") or 0), 2)}
    # a page that arrived and was then cut (reset / HTTP2 stream error) still counts as reached
    if rc in (16, 18, 56, 92) and 200 <= code < 400 and int(w.get("size_download") or 0) > 0:
        rc = 0
    if rc == 0 and code:
        if code in (403, 451):
            r["state"] = f"http_{code}"
        elif code >= 500:
            r["state"] = "http_5xx"
        else:
            r["state"] = "ok"
    else:
        kind = CURL_ERR.get(rc, f"curl_{rc}")
        if kind == "timeout" and not r["connect_s"]:
            kind = "timeout_connect"
        r["state"] = kind
    return r


def geo_page(t, g):
    """Foreign side got a normal status but the page is a 'not from abroad' page."""
    if g["state"] != "ok" or t["state"] != "ok":
        return False
    extra = [s for s in g["sig"] if s not in t["sig"]]
    return bool(extra) and g["title"] != t["title"]


def verdict(t, g):
    if t["state"] == "ok" and g["state"] == "ok":
        return "blocked" if geo_page(t, g) else "open"
    if g["state"] == "ok":
        return "open"           # reachable from abroad; Tehran side had a problem
    if t["state"] == "ok":
        return "blocked"        # candidate; confirmed by the retry pass
    return "unknown"


def foreign_error(t, g):
    if g["state"] == "ok" and geo_page(t, g):
        return "geo_page"
    return g["state"]

# ---------------------------------------------------------------- run

def main():
    sites = json.load(open(os.path.join(HERE, "sites.json"), encoding="utf-8"))
    gap = CONFIG.get("gap_seconds", 3)
    started = dt.datetime.now(dt.timezone.utc)
    urls = [(s["id"], s["url"]) for s in sites]
    T, G, trc, grc = both(urls, gap)
    if all(v["state"] == "no_data" for v in T.values()):
        print("Tehran vantage point unreachable; nothing written", file=sys.stderr)
        sys.exit(2)
    first = {s["id"]: verdict(T[s["id"]], G[s["id"]]) for s in sites}
    again = [(s["id"], s["url"]) for s in sites
             if first[s["id"]] in ("blocked", "unknown") or T[s["id"]]["state"] != "ok"]
    T2 = G2 = {}
    if again:
        time.sleep(CONFIG.get("retry_pause_seconds", 90))
        T2, G2, _, _ = both(again, gap)
    finished = dt.datetime.now(dt.timezone.utc)

    rows = []
    for s in sites:
        sid = s["id"]
        t, g = T[sid], G[sid]
        v = first[sid]
        retried = sid in T2
        if retried:
            t2, g2 = T2[sid], G2[sid]
            v2 = verdict(t2, g2)
            if v == "blocked" and v2 == "blocked":
                v = "blocked"
            elif v == "blocked":
                # Tehran failed on the retry, or the foreign side loaded it: not proven
                v = "open" if g2["state"] == "ok" and not geo_page(t2, g2) else "unknown"
            elif v == "unknown":
                v = v2 if v2 != "blocked" else "unknown"   # a block must be seen twice
            # report the retry's numbers when it gave a clearer picture
            if v != "unknown" and v2 == v:
                t, g = t2, g2
        rows.append({
            "id": sid, "name_fa": s["name_fa"], "name_en": s["name_en"], "category": s["category"],
            "url": s["url"], "kind": s.get("kind", "site"), "verdict": v,
            "foreign_error": foreign_error(t, g) if v == "blocked" else "",
            "retried": retried,
            "tehran": {k: t[k] for k in ("state", "http", "time_s", "final_url")},
            "germany": {k: g[k] for k in ("state", "http", "time_s", "final_url")},
            "_titles": {"tehran": t["title"], "germany": g["title"]},
        })

    total = len(rows)
    cnt = {k: sum(1 for r in rows if r["verdict"] == k) for k in ("open", "blocked", "unknown")}
    by_cat = {}
    for r in rows:
        c = by_cat.setdefault(r["category"], {"total": 0, "open": 0, "blocked": 0, "unknown": 0})
        c["total"] += 1
        c[r["verdict"]] += 1
    data = {
        "name": "Iran geoblock tracker",
        "description": "Which Iranian websites refuse visitors with a non-Iranian IP address. "
                       "Weekly test from a server in Tehran and a server in Germany.",
        "license": "CC BY 4.0",
        "source": "https://irnebula.com/en/blog/geoblock",
        "run_started_utc": started.isoformat(timespec="seconds"),
        "run_finished_utc": finished.isoformat(timespec="seconds"),
        "vantage_points": {
            "tehran": "Server in a Tehran datacenter (Iranian IP address)",
            "germany": "Server in a German datacenter (non-Iranian IP address)",
        },
        "method": "One GET of the listed page per site from each side (curl, browser User-Agent, "
                  "15 s limit, redirects followed, no login). Sites with a disagreement or failure are "
                  "tried once more after a pause. 'blocked' = loads from Tehran both times and fails "
                  "from Germany both times.",
        "summary": {"total": total, **cnt,
                    "by_category": by_cat},
        "sites": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows],
    }
    os.makedirs(CONFIG["data_dir"], exist_ok=True)
    os.makedirs(CONFIG["history_dir"], exist_ok=True)
    stamp = started.strftime("%Y-%m-%d")
    raw = dict(data, sites=rows, raw_first={"tehran": T, "germany": G},
               raw_retry={"tehran": T2, "germany": G2}, ssh_rc={"tehran": trc, "germany": grc})
    with open(os.path.join(CONFIG["history_dir"], f"{stamp}.json"), "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=1)
    tmp = os.path.join(CONFIG["data_dir"], "geoblock.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(CONFIG["data_dir"], "geoblock.json"))

    cols = ["tested_utc", "id", "name_en", "name_fa", "category", "url", "verdict", "foreign_error",
            "tehran_state", "tehran_http", "tehran_time_s", "germany_state", "germany_http",
            "germany_time_s", "retried"]
    tmp = os.path.join(CONFIG["data_dir"], "geoblock.csv.tmp")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([data["run_started_utc"], r["id"], r["name_en"], r["name_fa"], r["category"], r["url"],
                        r["verdict"], r["foreign_error"], r["tehran"]["state"], r["tehran"]["http"],
                        r["tehran"]["time_s"], r["germany"]["state"], r["germany"]["http"],
                        r["germany"]["time_s"], int(r["retried"])])
    os.replace(tmp, os.path.join(CONFIG["data_dir"], "geoblock.csv"))

    hist = os.path.join(CONFIG["data_dir"], "geoblock-history.csv")
    new = not os.path.exists(hist)
    with open(hist, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date_utc", "id", "verdict", "tehran_state", "germany_state"])
        for r in rows:
            w.writerow([stamp, r["id"], r["verdict"], r["tehran"]["state"], r["germany"]["state"]])

    if CONFIG.get("pages"):
        import render
        render.render_all(data, CONFIG["pages"], hist)
    print(json.dumps(data["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
