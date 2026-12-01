# V12 Team · Gold Arc AI landing page

Two files do everything:
- `index.html`: the page itself
- `config.js`: **everything you will want to change**: deal end date, prices, links, signal numbers

## Change the deal date
Open `config.js` and edit `dealEnds`, for example `"2027-01-15T23:59:59+01:00"`.
When the date passes (or if `dealEnds` is empty), the page switches to "no deal" mode: the top bar and the countdown disappear,
every price shows the regular price, and the deal headlines change to calm "one payment, no subscription" copy.

The "$299 later" line comes from `price.final`. Set it to `null` and the page stops mentioning a later price.
The deal name (`dealName`) is used on the bar, the offer block, the marquee and the Telegram preview.

## Live signal numbers + chart
- `update_signal.py` reads the public MQL5 signal page and writes `signal.json`
  (growth, win rate, trades, profit factor, monthly bars, and the growth after every trade for the chart).
- The page loads `signal.json` on open and every 10 minutes, so the big numbers and the live equity chart follow it.
  If the file is missing, the numbers fall back to `config.js > stats`.
- **Keep it live automatically:** put this folder in a GitHub repo. `.github/workflows/update-signal.yml` runs the
  script every hour for free and commits the new `signal.json`. Host the repo with GitHub Pages or connect it to Netlify,
  and the site redeploys on each update. You can also run it by hand: `python update_signal.py`.

## Preview locally
```
python -m http.server 8812 --directory E:/v12-landing
```
Then open http://localhost:8812

## Put it online (free)
Drag the folder onto https://app.netlify.com/drop, or push it to a GitHub repo and enable GitHub Pages.
No build step is needed.

## How it is live now (set up 2026-12-01)
- Site: https://syczfx.club (Netlify project `wonderful-pegasus-5cc910`, deployed by Netlify Drop).
- Numbers: GitHub repo `itzVane/gold-arc-site` runs `update_signal.py` every hour and commits `signal.json`.
  The page reads it from GitHub (`signalUrl` in `config.js`), so Netlify never needs a redeploy for new numbers.
- To change the page (prices, dates, text): edit the files, push to GitHub, then zip `index.html`, `config.js`
  and `signal.json` and drop the zip on the Netlify project's overview page.
