"""Pull the live Gold Arc AI signal stats from MQL5 and write signal.json.

Run by hand:     python update_signal.py
Run on a timer:  .github/workflows/update-signal.yml (every hour, free on GitHub)

The page reads signal.json. If the file is missing or old, it falls back to config.js.
"""
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SIGNAL_ID = 2395993
URL = f"https://www.mql5.com/en/signals/{SIGNAL_ID}"
OUT = Path(__file__).with_name("signal.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
            return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
        except Exception as e:  # network hiccup: wait and retry
            if i == tries - 1:
                raise
            print("retry after error:", e)
            time.sleep(5 * (i + 1))


def text_after(html, label, span=400):
    """Plain text that follows a label like 'Profit Factor:'."""
    p = html.find(label)
    if p < 0:
        return ""
    return re.sub(r"<[^>]+>|\s+", " ", html[p + len(label): p + len(label) + span]).strip()


def num(s):
    m = re.search(r"-?[\d\s]*\d(?:\.\d+)?", s or "")
    return float(m.group(0).replace(" ", "")) if m else None


def pairs(flat):
    vals = [float(x) for x in flat.split(",") if x.strip()]
    return [[vals[i], vals[i + 1]] for i in range(0, len(vals) - 1, 2)]


def main():
    html = fetch(URL)

    acc = re.search(r"var acc=\{growth:([-\d.]+),balance:([-\d.]+),equity:([-\d.]+)", html)
    if not acc:
        sys.exit("Could not find the account block; MQL5 may have changed the page.")

    # growth % after each trade: growthChart(..., [[0,0,1,11.58,...],])
    g = html.find("growthChart(")
    j = html.find("[[", g)
    k = html.find("]", j)
    series = [round(v, 2) for _, v in pairs(html[j + 2:k])]

    # daily growth points: renderMiniChart(el,"D1",[ts,growth,...])
    daily = []
    m = re.search(r'renderMiniChart\([^,]+,"D1",\[([-\d.,\s]+)\]', html)
    if m:
        daily = [[int(t), round(v, 2)] for t, v in pairs(m.group(1))]

    # monthly growth table: months:{"9":0.2855,"10":1.7906,}
    monthly = []
    mm = re.search(r"growthChart\(.*?months:\{([^}]*)\}", html, re.S)
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    if mm:
        for key, val in re.findall(r'"(\d+)":([-\d.]+)', mm.group(1)):
            monthly.append({"label": names[int(key)], "value": round(float(val) * 100, 2)})

    profit_trades = text_after(html, "Profit Trades:")
    win = re.search(r"\(([\d.]+)%\)", profit_trades)
    maxdd = re.search(r"\(([\d.]+)%\)", text_after(html, "Maximal:"))

    data = {
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "growth": round(float(acc.group(1)) * 100, 2),
        "balance": float(acc.group(2)),
        "equity": float(acc.group(3)),
        "trades": int(num(text_after(html, "Trades:")) or 0),
        "winRate": float(win.group(1)) if win else None,
        "profitFactor": num(text_after(html, "Profit Factor:")),
        "avgHoldMin": num(text_after(html, "Avg holding time:")),
        "weeksLive": int(num(text_after(html, "Weeks:")) or 0),
        "subscribers": int(num(text_after(html, "Subscribers:")) or 0),
        "maxDrawdown": float(maxdd.group(1)) if maxdd else None,
        "monthly": monthly,
        "series": series,
        "daily": daily,
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"signal.json: growth {data['growth']}%, {data['trades']} trades, {len(series)} chart points")


if __name__ == "__main__":
    main()
