# ⛏️ Who Sets Bitcoin's Mempool Policy? (the paper, explained)

> **Paper:** [arXiv:2611.39760](https://arxiv.org/abs/2611.39760) · blocks to 2026-11-03 (block 974,394), nodes to 2026-11-15
> **Interactive Report:** [`./index.html`](./index.html)
> **Paper code and data:** [bitcoindatalabs/mempool-policy-adoption](https://github.com/bitcoindatalabs/mempool-policy-adoption)

---

## 📌 What this page is
A short guide to our paper *Who Sets Bitcoin's Mempool Policy? Evidence from Blocks and Node Snapshots,
2024–2026*, with interactive charts. Nothing here is new analysis: every number and chart comes from the aggregate
data and `numbers.tex` generated in the paper repository.

### Findings
1. **Miners cut the fee floor before Core shipped it.** Half the hashrate mined sub-1 sat/vB transactions 43 days
   before v29.1, when no node relayed them by default.
2. **Lightning's safety rules reached half the hashrate 8 to 20 months after release.** They needed new code and paid
   adopters at most 0.016% of fee income; the fee floor paid 3.1%.
3. **Pools grouped with AntPool copied its fee floor, not its upgrades.** All 8 followed its fee cut within 11 days;
   7 never adopted a safety rule.
4. **On OP_RETURN, neither a setting nor money decided.** The setting form and the code form moved together,
   reaching half the hashrate 211 days after v30.0.
5. **Most nodes moved last.** On 5 of 6 rules, half the hashrate mined a rule before half of reachable nodes relayed
   it by default.

### Writing rules followed (specific to this page)
* Pools are named because the paper names them; no node or address is.
* The weekly curves are the paper's step series (stage 06) and daily node series (stage 08b) read on Mondays; the
  dates quoted in the text are the paper's exact crossing dates, which `run.py` asserts against `numbers.tex`.
* The fee shares are the paper's `Fee*Pct` macros (gross fees, 90 days from the hashrate T50).
* "When each large pool adopted" shows pools with at least 1,000 blocks; the paper's per-pool figure has all 22.

---

## 📁 Files
* **[`index.html`](./index.html)**: the page (served over HTTP; it fetches `data/processed/paper05.json`).
* **`run.py`**: builds `data/processed/paper05.json` from the paper's repository (`data/*.json`,
  `data/pool_adoption_dates.csv` and `paper/numbers.tex`). Run
  `python3 run.py --paper-repo /path/to/mempool-policy-adoption`.
* **`data/processed/paper05.json`**: the aggregates behind every chart.
* Shared with the other paper guides: `../../shared/css/explainer.css`, `../../shared/js/explainer-charts.js` (this page added
  the `timeline` chart and release lines on `lines`).
