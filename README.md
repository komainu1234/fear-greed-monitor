# fear-greed-monitor

A tiny, read-only monitor for the **Crypto Fear & Greed Index**
(Alternative.me public API). No account, no API key, no wallet, no orders —
it only reads a public number and summarizes it.

- Latest value + classification (Extreme Fear … Extreme Greed)
- Average / min / max over the period you ask for
- Change versus the oldest reading in the period
- A plain alert line when the index is in an extreme zone (≤24 or ≥75)
- Python standard library only, single file

## Usage

```bash
python3 fear_greed_monitor.py            # latest + 30-day summary
python3 fear_greed_monitor.py --days 7   # last 7 days
python3 fear_greed_monitor.py --json     # machine-readable output
python3 fear_greed_monitor.py --sample   # offline demo, no network
```

Example (`--sample`):

```text
Fear & Greed Index: 18 (Extreme Fear)
  period : last 5 reading(s)
  average: 42.0   min: 18   max: 72
  change vs oldest in period: -54
  ALERT  : Extreme Fear zone (informational only, not advice)
  recent : 18, 24, 41, 55, 72
```

Run it on a schedule (cron, Task Scheduler, …) if you want a daily check;
exit code is `0` on success and `1` if the index could not be fetched.

## Tests

```bash
python3 -m unittest -v
```

All tests run offline against sample data.

## Data source

[Alternative.me Fear & Greed Index API](https://alternative.me/crypto/fear-and-greed-index/)
— free public endpoint, no key required. Please respect their terms and
don't hammer the API; once a day is plenty for a daily index.

## Disclaimer

This tool is for information and education only. It is **not** financial
advice, and nothing here is a recommendation to buy or sell anything.
The index describes market sentiment; it does not predict prices, and
no profit is guaranteed. Use at your own risk.

## License

MIT — see [LICENSE](LICENSE).
