# 🔬 Methodology

> How the [Iran Geoblock Tracker](README.md) decides whether an Iranian site refuses foreign IP addresses. Back to the [README](README.md) · live table: [English](https://irnebula.com/en/blog/geoblock) · [فارسی](https://irnebula.com/blog/geoblock)

**Contents:** [Vantage points](#-vantage-points) · [Request](#-request) · [Classifying one side](#%EF%B8%8F-classifying-one-side) · [Verdict](#%EF%B8%8F-verdict) · [Choosing the sites](#-choosing-the-sites) · [Limitations](#%EF%B8%8F-limitations)

## 📍 Vantage points

| name | where | address |
|---|---|---|
| `tehran` | a VPS in a Tehran datacenter | Iranian IPv4 |
| `germany` | a VPS in a German datacenter (Hetzner) | non-Iranian IPv4 |

Both send traffic straight out of their own public IPv4 address (no proxy or tunnel). The Tehran machine only runs `curl` for this test; the script arrives over SSH on stdin and nothing is written there.

## 📡 Request

For each site, once per run, from each side:

```
curl -sS -k -L -b "" --max-redirs 6 --connect-timeout 10 -m 15 --compressed \
     -A "<Chrome 131 on Windows User-Agent>" \
     -H "Accept: text/html,..." -H "Accept-Language: fa-IR,fa;q=0.9,en;q=0.8" <url>
```

- GET of the home or login page only. No login, no form submission, no assets.
- `-k`: certificate problems are not counted as blocks (several Iranian sites have incomplete chains); this measures reachability, not TLS hygiene.
- `-b ""` turns on curl's in-memory cookie engine so that cookie-based redirect checks (common on Iranian CDNs) don't loop.
- Sites are requested one after another with a 3-second gap. Both sides run at the same time, in the same order.

## 🏷️ Classifying one side

| state | meaning |
|---|---|
| `ok` | an HTTP response other than 403/451/5xx arrived (a page cut off after the headers still counts) |
| `http_403`, `http_451` | the server answered with “forbidden” |
| `http_5xx` | server error |
| `timeout_connect` | no TCP connection within 10 s (typical of IP-level geoblocking: packets are dropped) |
| `timeout` | connected, but no complete answer within 15 s |
| `reset`, `refused`, `tls`, `empty_reply`, `dns`, `too_many_redirects` | the corresponding network error |

If both sides get `ok` but the foreign copy contains “not from abroad / turn off your VPN / access denied” wording that the Tehran copy does not, and the page titles differ, the foreign side is treated as a geo page (`geo_page`).

## ⚖️ Verdict

1. Tehran `ok`, Germany `ok` (and no geo page) → **open**.
2. Germany `ok`, Tehran failed → **open** (reachable from abroad; the Tehran side had a problem).
3. Tehran `ok`, Germany failed → candidate **blocked**.
4. Both failed → **unknown**.

Every site in case 3 or 4, and every site where Tehran failed, is requested once more from both sides after a 2-minute pause. A site stays **blocked** only if the retry again shows Tehran `ok` and Germany failing. If Tehran fails on the retry, the verdict is **unknown**. An unknown site never becomes blocked on a single observation.

## 📋 Choosing the sites

Hosts were taken from each organisation’s own website (for example the online-banking link on the bank’s home page) and confirmed by loading them from Tehran. Hosts that did not resolve or answer from Tehran during selection were replaced or dropped.

## ⚠️ Limitations

- One datacenter IP per side. Residential or mobile IPs abroad can see different results, and some sites block datacenter ranges whatever the country.
- Only the first page is tested. A site may open but block foreign IPs at login, the SMS-code step, payment, or in its mobile app API.
- Each run is a snapshot; sites change rules without notice, and outages happen.
- The list is a selection, not a census of Iranian websites.
