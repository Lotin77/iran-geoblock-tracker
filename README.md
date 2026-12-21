# Iran geoblock tracker

Which Iranian websites refuse visitors who have a non-Iranian IP address?

Every week we load about 110 Iranian websites that Iranians abroad need (banks and their online banking, Shaparak payment gateways, government e-services such as Sana, Sejam, the tax portal and Tamin, telecom operators, streaming and a few shopping sites as controls) from **two vantage points**:

- a server in a **Tehran datacenter** (Iranian IP), and
- a server in a **German datacenter** (non-Iranian IP).

A site is marked **blocked for foreign IPs** only when it loads from Tehran and fails from Germany on two separate tries.

- Live table (Persian): https://irnebula.com/blog/geoblock
- Live table (English): https://irnebula.com/en/blog/geoblock
- Latest data: [`data/geoblock.csv`](data/geoblock.csv), [`data/geoblock.json`](data/geoblock.json)
- History of every run: [`data/geoblock-history.csv`](data/geoblock-history.csv)
- Method and limitations: [`METHODOLOGY.md`](METHODOLOGY.md)

## Data format

`data/geoblock.csv` (UTF-8 with BOM so Excel shows Persian correctly), one row per site:

| column | meaning |
|---|---|
| `tested_utc` | start of the run (UTC, ISO 8601) |
| `id` | stable short id of the site |
| `name_en`, `name_fa` | name in English and Persian |
| `category` | `bank`, `payment`, `gov`, `finance`, `telecom`, `media`, `news`, `services`, `edu` |
| `url` | the page we request (home or login page) |
| `verdict` | `open`, `blocked` (blocked for foreign IPs) or `unknown` |
| `foreign_error` | for `blocked`: what the foreign side saw (`timeout_connect`, `timeout`, `reset`, `http_403`, `geo_page`, `dns`, ...) |
| `tehran_state`, `germany_state` | `ok` or the error type on each side |
| `tehran_http`, `germany_http` | final HTTP status (0 = no HTTP response) |
| `tehran_time_s`, `germany_time_s` | total time of the request in seconds |
| `retried` | 1 if the site was tried a second time in this run |

`data/geoblock.json` has the same results plus a summary per category. `data/geoblock-history.csv` keeps one line per site per run (`date_utc, id, verdict, tehran_state, germany_state`), so you can see when a site started or stopped blocking.

## Run it yourself

Requirements: Python 3.8+ on the foreign machine; `bash`, `curl` ≥ 7.75, `head` and `base64` on both machines. Nothing is installed or written on the Iranian machine: the probe script is sent over SSH on stdin.

```bash
cd scripts
cp config.example.json config.json   # set tehran_cmd to reach your server in Iran
python3 geoblock.py
```

Edit `scripts/sites.json` to change the list. Please keep the load light: one request per site per run, a few seconds apart.

## License

- **Data** (`data/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit: “NebulaVPN Iran geoblock tracker, https://irnebula.com/en/blog/geoblock”.
- **Code** (`scripts/`): MIT.

See [`LICENSE`](LICENSE).

---

## ردیاب سایت‌های ایرانی بسته برای آی‌پی خارجی

کدام سایت‌های ایرانی آی‌پی خارج از ایران را می‌بندند؟

هر هفته حدود ۱۱۰ سایت را که ایرانیان خارج از کشور لازم دارند (بانک‌ها و اینترنت‌بانک‌ها، درگاه‌های شاپرک، سامانه‌های دولتی مثل ثنا، سجام، سامانه‌ی مالیاتی و تأمین اجتماعی، اپراتورها، سرویس‌های پخش و چند فروشگاه برای مقایسه) از دو جا باز می‌کنیم:

- سروری در دیتاسنتری در **تهران** (آی‌پی ایران)
- سروری در دیتاسنتری در **آلمان** (آی‌پی خارجی)

حکم «بسته برای آی‌پی خارجی» فقط وقتی است که سایت از تهران باز شود و از آلمان در دو تلاش جدا باز نشود.

- جدول زنده: https://irnebula.com/blog/geoblock
- داده‌ی آخرین تست: پوشه‌ی `data/`
- روش و محدودیت‌ها: `METHODOLOGY.md`

داده با مجوز CC BY 4.0 آزاد است؛ فقط منبع را با لینک ذکر کنید. کد با مجوز MIT است.
