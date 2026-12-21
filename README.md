<div align="center">

<img src="assets/banner.png" alt="Iran Geoblock Tracker: 60 of 112 Iranian sites refuse foreign IPs" width="100%">

<br>

[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-06B6D4?logo=creativecommons&logoColor=white)](https://creativecommons.org/licenses/by/4.0/)
[![Code: MIT](https://img.shields.io/badge/code-MIT-1B2540)](LICENSE)
[![Updated weekly](https://img.shields.io/badge/updated-weekly-10B981)](https://irnebula.com/en/blog/geoblock)
[![Sites tested](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Firnebula.com%2Fdata%2Fgeoblock.json&query=%24.summary.total&label=sites%20tested&color=06B6D4)](https://irnebula.com/data/geoblock.json)
[![Blocked for foreign IPs](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Firnebula.com%2Fdata%2Fgeoblock.json&query=%24.summary.blocked&label=blocked%20for%20foreign%20IPs&suffix=%20sites&color=F06A6F)](https://irnebula.com/en/blog/geoblock)
[![Open from abroad](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Firnebula.com%2Fdata%2Fgeoblock.json&query=%24.summary.open&label=open%20from%20abroad&suffix=%20sites&color=10B981)](https://irnebula.com/en/blog/geoblock)

**Which Iranian websites refuse visitors who have a non-Iranian IP address?**<br>
Banks, payment gateways and government e-services, tested every week from a server in Tehran and a server in Germany.

[**🌐 Live table**](https://irnebula.com/en/blog/geoblock) &nbsp;·&nbsp;
[**📥 Download CSV**](https://irnebula.com/data/geoblock.csv) &nbsp;·&nbsp;
[**🧾 JSON**](https://irnebula.com/data/geoblock.json) &nbsp;·&nbsp;
[**🔬 Methodology**](METHODOLOGY.md) &nbsp;·&nbsp;
[**🇮🇷 فارسی**](https://irnebula.com/blog/geoblock)

</div>

---

## 📊 Latest results

Run of **20 December 2026** (UTC). **60 of 112 sites (54%)** loaded from Tehran but refused the German IP on two separate tries. 44 were open from abroad and 8 were unclear (they failed from both sides).

| Category | Sites | Blocked for foreign IPs | Open | Unclear |
|:--|--:|--:|--:|--:|
| 🏦 Banks & online banking | 48 | **34** (71%) | 9 | 5 |
| 🏛️ Government e-services (Sana, Sejam, tax, Tamin…) | 19 | **12** (63%) | 4 | 3 |
| 💳 Payment gateways (Shaparak) | 14 | **8** (57%) | 6 | 0 |
| 🎓 Universities | 2 | **1** (50%) | 1 | 0 |
| 📶 Telecom operators | 6 | **2** (33%) | 4 | 0 |
| 🛒 Shopping & services | 7 | **2** (29%) | 5 | 0 |
| 📈 Stock & crypto exchanges | 6 | **1** (17%) | 5 | 0 |
| 📺 Streaming & news | 10 | **0** (0%) | 10 | 0 |
| **All sites** | **112** | **60 (54%)** | **44** | **8** |

<p align="center">
  <img src="assets/blocked-by-category.svg" alt="Bar chart: share of sites blocked for foreign IPs by category. Banks 71%, government 63%, payment gateways 57%, universities 50%, telecom 33%, shopping 29%, stock and crypto 17%, streaming and news 0%; all sites 54%." width="860">
</p>

The table above is a snapshot of the first run. The badges at the top and the [live table](https://irnebula.com/en/blog/geoblock) always show the latest run, and every past run is kept in [`data/geoblock-history.csv`](data/geoblock-history.csv).

<details>
<summary><b>🖼️ Screenshot of the live tracker page</b></summary>
<br>
<p align="center"><img src="assets/tracker-screenshot.png" alt="Screenshot of the live tracker page at irnebula.com/en/blog/geoblock: 112 sites tested, 60 blocked, 44 open, 8 unclear, with the summary table by category" width="800"></p>
</details>

## 🗂️ Data files

| File | What it holds | Also online |
|:--|:--|:--|
| [`data/geoblock.csv`](data/geoblock.csv) | latest run, one row per site (UTF-8 with BOM so Excel shows Persian names) | [geoblock.csv](https://irnebula.com/data/geoblock.csv) |
| [`data/geoblock.json`](data/geoblock.json) | latest run plus a summary per category | [geoblock.json](https://irnebula.com/data/geoblock.json) |
| [`data/geoblock-history.csv`](data/geoblock-history.csv) | one line per site per run: `date_utc, id, verdict, tehran_state, germany_state` | [geoblock-history.csv](https://irnebula.com/data/geoblock-history.csv) |

<details>
<summary><b>Columns of <code>geoblock.csv</code></b></summary>

| Column | Meaning |
|:--|:--|
| `tested_utc` | start of the run (UTC, ISO 8601) |
| `id` | stable short id of the site |
| `name_en`, `name_fa` | name in English and Persian |
| `category` | `bank`, `payment`, `gov`, `finance`, `telecom`, `media`, `news`, `services`, `edu` |
| `url` | the page we request (home or login page) |
| `verdict` | `open`, `blocked` (blocked for foreign IPs) or `unknown` |
| `foreign_error` | for `blocked`: what the foreign side saw (`timeout_connect`, `timeout`, `reset`, `http_403`, `geo_page`, `dns`, …) |
| `tehran_state`, `germany_state` | `ok` or the error type on each side |
| `tehran_http`, `germany_http` | final HTTP status (0 = no HTTP response) |
| `tehran_time_s`, `germany_time_s` | total time of the request in seconds |
| `retried` | 1 if the site was tried a second time in this run |

</details>

### How to use the data

**pandas**

```python
import pandas as pd

df = pd.read_csv("https://irnebula.com/data/geoblock.csv")
print(df["verdict"].value_counts())

# share of sites blocked for foreign IPs, per category
print((df["verdict"] == "blocked").groupby(df["category"]).mean().round(2).sort_values(ascending=False))

# which banks refuse foreign IPs?
print(df.query("category == 'bank' and verdict == 'blocked'")[["name_en", "url", "foreign_error"]])
```

**Python, no dependencies**

```python
import csv, io, urllib.request

raw = urllib.request.urlopen("https://irnebula.com/data/geoblock.csv").read().decode("utf-8-sig")
rows = list(csv.DictReader(io.StringIO(raw)))
blocked = [r for r in rows if r["verdict"] == "blocked"]
print(f"{len(blocked)} of {len(rows)} sites blocked for foreign IPs")
```

**curl**

```bash
curl -sLO https://irnebula.com/data/geoblock.csv          # latest run
curl -sLO https://irnebula.com/data/geoblock-history.csv  # every run
curl -s https://irnebula.com/data/geoblock.json | python3 -m json.tool | head -40
```

## 🔬 Methodology

In short: once a week, every listed page (home or online-banking login page) is requested **once from each side** with `curl` and a normal browser User-Agent, 15 s limit, redirects followed, no login. Anything that fails or disagrees is tried again after a 2-minute pause. A site is **blocked for foreign IPs** only if it loads from Tehran *and* fails from Germany on **both** tries. If Tehran fails too, the verdict is *unclear*, never *blocked*.

| Vantage point | Where | Address |
|:--|:--|:--|
| `tehran` | VPS in a Tehran datacenter | Iranian IPv4 |
| `germany` | VPS in a German datacenter (Hetzner) | non-Iranian IPv4 |

Full details, error types and the verdict rules: [**METHODOLOGY.md**](METHODOLOGY.md).

**Limitations, honestly:**

- ⚠️ Only the **first page** (home or login page) is tested. A site can open but still block foreign IPs at login, at the SMS-code step, at payment or in its mobile-app API.
- 🔐 No logins, no forms, no accounts: we never sign in anywhere.
- 📍 Only **two vantage points**, both datacenter IPs. Home or mobile IPs abroad can see different results, and some sites block datacenter ranges whatever the country.
- 🕒 Each run is a snapshot; sites change their rules without notice and outages happen.
- 📋 The list is a selection of ~110 sites Iranians abroad actually need, not a census of Iranian websites.

## 🧪 Check your own IP

Want to see what a few sites do for *your* connection? One light request each, with the same limits the tracker uses:

```bash
for u in https://bank-melli.ir/ https://adliran.ir/ https://www.digikala.com/; do
  curl -s -o /dev/null --connect-timeout 10 -m 15 -A "Mozilla/5.0" \
       -w "%{http_code}  %{time_total}s  $u\n" "$u"
done
```

Example output from a home connection in Europe:

```text
403  0.16s   https://bank-melli.ir/      ← refused (HTTP 403 Forbidden)
000  10.00s  https://adliran.ir/         ← no connection at all (packets dropped)
200  0.35s   https://www.digikala.com/   ← open
```

`200` (or a redirect that ends in a page) means the site opened for you. `403`, `000` or a timeout from outside Iran, while the site works inside Iran, is what the tracker counts as a block. For the exact request the tracker sends, see [`scripts/probe.sh`](scripts/probe.sh).

**Run the whole tracker yourself.** Requirements: Python 3.8+ on the foreign machine; `bash`, `curl` ≥ 7.75, `head` and `base64` on both machines. Nothing is installed or written on the Iranian machine: the probe script is sent over SSH on stdin.

```bash
cd scripts
cp config.example.json config.json   # set tehran_cmd to reach your server in Iran
python3 geoblock.py
```

Edit [`scripts/sites.json`](scripts/sites.json) to change the list. Please keep the load light: one request per site per run, a few seconds apart.

## ⚖️ License & citation

- **Data** ([`data/`](data/)): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use it for anything, including commercially, with credit and a link.
- **Code** ([`scripts/`](scripts/)): MIT.

See [`LICENSE`](LICENSE).

**Suggested citation**

> NebulaVPN (2026). *Iran Geoblock Tracker: which Iranian websites refuse foreign IP addresses* [Data set, updated weekly]. https://irnebula.com/en/blog/geoblock — data and code: https://github.com/Lotin77/iran-geoblock-tracker

```bibtex
@misc{nebulavpn_iran_geoblock_tracker,
  author       = {{NebulaVPN}},
  title        = {Iran Geoblock Tracker: which Iranian websites refuse foreign IP addresses},
  year         = {2026},
  howpublished = {\url{https://irnebula.com/en/blog/geoblock}},
  note         = {Data set, updated weekly. Data CC BY 4.0, code MIT. https://github.com/Lotin77/iran-geoblock-tracker}
}
```

## 🤝 Contributing / report a wrong result

- **A result looks wrong?** [Open an issue](https://github.com/Lotin77/iran-geoblock-tracker/issues/new) with the site, where you are (country, home/mobile/datacenter) and what you see. A screenshot or the output of the `curl` line above helps a lot.
- **A site is missing?** Open an issue or a pull request that adds it to [`scripts/sites.json`](scripts/sites.json). Please use the address the organisation itself links to (for example the online-banking link on the bank's home page).
- **Using the data** in an article, paper or tool? We'd love to hear about it in an issue.

## ❓ FAQ

<details>
<summary><b>Why does a site "refuse foreign IPs"?</b></summary>
<br>
Many Iranian banks, payment gateways and government services drop or reject connections from non-Iranian IP addresses, usually as a security or anti-fraud measure. For Iranians abroad this means they can't reach their own bank or government services without an Iranian IP.
</details>

<details>
<summary><b>What is the difference between "blocked" and "unclear"?</b></summary>
<br>
<i>Blocked</i> means the site loaded from Tehran and failed from Germany, twice. <i>Unclear</i> means it also failed from Tehran (an outage, or a block of datacenter IPs), so we can't tell whether foreign IPs are the reason.
</details>

<details>
<summary><b>Does "open" mean everything works from abroad?</b></summary>
<br>
No. Only the first page is tested. Login, the SMS code or payment can still be blocked. "Open" means the front door opened.
</details>

<details>
<summary><b>How often is it updated?</b></summary>
<br>
Once a week. The live tables, the files at <code>irnebula.com/data/</code> and the badges above update right after each run; the history file keeps every run.
</details>

<details>
<summary><b>Who runs this, and is it neutral?</b></summary>
<br>
It is maintained by the <a href="https://irnebula.com/">NebulaVPN</a> team, a commercial VPN that has a real server in Tehran, so we have an interest in the topic. That is why the method, the code and every raw result are public: anyone can check or rerun it.
</details>

---

<div dir="rtl" lang="fa">

## 🇮🇷 ردیاب سایت‌های ایرانی بسته برای آی‌پی خارجی

کدام سایت‌های ایرانی آی‌پی خارج از ایران را نمی‌پذیرند؟

هر هفته حدود ۱۱۰ سایتی را که ایرانیان خارج از کشور لازم دارند (بانک‌ها و اینترنت‌بانک‌ها، درگاه‌های شاپرک، سامانه‌های دولتی مثل ثنا، سجام، سامانه‌ی مالیاتی و تأمین اجتماعی، اپراتورها و برای مقایسه چند سرویس پخش و فروشگاه) از دو جا باز می‌کنیم:

- سروری در دیتاسنتری در **تهران** (آی‌پی ایران)
- سروری در دیتاسنتری در **آلمان** (آی‌پی خارجی)

حکم «بسته برای آی‌پی خارجی» فقط وقتی است که سایت از تهران باز شود و از آلمان در دو تلاش جدا باز نشود.

### 📊 نتیجه‌ی آخرین تست (۲۹ آذر ۱۴۰۵)

از **۱۱۲** سایت، **۶۰ سایت (۵۴٪)** برای آی‌پی خارجی بسته بودند، ۴۴ سایت از خارج باز شدند و ۸ سایت نامشخص بودند.

| دسته | تعداد سایت | بسته برای آی‌پی خارجی |
|:--|--:|--:|
| بانک‌ها و اینترنت‌بانک‌ها | ۴۸ | **۳۴** (۷۱٪) |
| سامانه‌های دولتی | ۱۹ | **۱۲** (۶۳٪) |
| درگاه‌های پرداخت (شاپرک) | ۱۴ | **۸** (۵۷٪) |
| دانشگاه‌ها | ۲ | **۱** (۵۰٪) |
| اپراتورهای موبایل و اینترنت | ۶ | **۲** (۳۳٪) |
| فروشگاه‌ها و خدمات | ۷ | **۲** (۲۹٪) |
| بورس و رمزارز | ۶ | **۱** (۱۷٪) |
| پخش آنلاین و خبر | ۱۰ | **۰** (۰٪) |
| **همه** | **۱۱۲** | **۶۰ (۵۴٪)** |

### 🔗 پیوندها

- [جدول زنده‌ی فارسی](https://irnebula.com/blog/geoblock) (هر هفته به‌روز می‌شود)
- داده‌ی آخرین تست: [CSV](https://irnebula.com/data/geoblock.csv) و [JSON](https://irnebula.com/data/geoblock.json)؛ تاریخچه‌ی همه‌ی تست‌ها: [geoblock-history.csv](https://irnebula.com/data/geoblock-history.csv)
- روش کار و محدودیت‌ها: [METHODOLOGY.md](METHODOLOGY.md)

### ⚠️ محدودیت‌ها

- فقط صفحه‌ی اول (صفحه‌ی اصلی یا ورود) تست می‌شود؛ ممکن است سایتی باز شود ولی ورود، پیامک رمز یا پرداخت آن برای آی‌پی خارجی بسته باشد.
- هیچ‌جا وارد حساب نمی‌شویم و فرمی نمی‌فرستیم.
- فقط دو نقطه‌ی تست داریم و هر دو آی‌پی دیتاسنتر هستند؛ نتیجه با اینترنت خانگی یا موبایل در خارج ممکن است فرق کند.

### ⚖️ مجوز و گزارش خطا

داده با مجوز CC BY 4.0 آزاد است؛ فقط منبع را با لینک ذکر کنید. کد با مجوز MIT است.
اگر نتیجه‌ای اشتباه است یا سایتی جا افتاده، لطفاً یک [Issue](https://github.com/Lotin77/iran-geoblock-tracker/issues/new) باز کنید.

این پروژه را تیم [نبولا وی‌پی‌ان](https://irnebula.com/) نگه می‌دارد؛ یک وی‌پی‌ان تجاری با سرور واقعی در تهران. برای همین روش، کد و همه‌ی داده‌ی خام عمومی است تا هر کسی بتواند آن را بررسی یا دوباره اجرا کند.

</div>

---

<div align="center">
<sub>Maintained by the <a href="https://irnebula.com/">NebulaVPN</a> team · a commercial VPN with a real server in Tehran · data CC BY 4.0, code MIT</sub>
</div>
