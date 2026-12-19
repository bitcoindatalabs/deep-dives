# 🛡️ Do Bitcoin Holders Move Quantum-Exposed Coins? (the paper, explained)

> **Paper:** [arXiv:2612.26891](https://arxiv.org/abs/2612.26891) · data to 2026-11-30 (block 978,255) + descriptive post-cut check to 2026-12-13 (block 980,056)
> **Interactive Report:** [`./index.html`](./index.html)
> **Paper code and data:** [bitcoindatalabs/pq-exposure-migration](https://github.com/bitcoindatalabs/pq-exposure-migration)

---

## 📌 What this page is
A short guide to our paper *Do Bitcoin Holders Move Quantum-Exposed Coins? Evidence from Key-Level Exposure and Flows, 2009–2026*, with interactive charts. Nothing here is new analysis: every number and chart comes from the aggregate data and `numbers.tex` generated in the paper repository.

### Findings
1. **Over a third of supply was exposed, mostly behind reused hashes.** On 30 November 2026, 7.24 million BTC (35.96% of supply) sat exposed, 73.3% of it in reused hash-based outputs.
2. **Exposure grew in place, not from new payments to public keys.** In 2024–2026, spends exceeded creation inflows by 4.49 million BTC, while 5.79 million BTC became exposed after creation.
3. **Transactions changed format fast, while stored value stayed behind.** SegWit reached 90.5% of transactions, yet 48.96% of supply still sat in pre-SegWit formats at the November cut.
4. **Technical milestones drew no robust move to fresh keys.** None of 12 pre-registered tests survives correction; dormant Taproot exits went mostly to public keys, and no-soft-fork vaults moved 0.2098 BTC.
5. **Large reused outputs rotated in December; P2PK stayed put.** Over 1–13 December, exposure fell 878,277 BTC to 31.59%, led by reused outputs of at least 100 BTC; 98.8% of P2PK stayed unspent.

### Writing rules followed (specific to this page)
* All figures and prose trace to the paper's `numbers.tex` macros and released aggregate JSON (`figure_data.json`, `stage01_format_survival.json`, `stage02_p2tr_exits.json`, `stage03_exposure_series.json`, `stage04_milestones.json`, `stage06b_december_postcut.json`).
* Values are rounded half-up with `decimal.Decimal` in `run.py` and asserted against `numbers.tex`.
* The 1–13 December 2026 post-cut check (block 980,056) is explicitly separated from the pre-registered milestone tests, and notes the overlapping 10 December hardware-wallet Taproot key-reuse disclosure.
* The Taproot destination chart splits dormant P2TR spending into fresh hash-based (protected on spend day), already-public hash-based, and Taproot using `stage02_p2tr_exits.json`, asserted to sum to the paper's totals.
* Aggregates only: no Bitcoin addresses, raw public keys or personal transaction identifiers appear here or in the data.

---

## 📁 Files
* **[`index.html`](./index.html)**: the page (served over HTTP; it fetches `data/processed/pq-exposure.json`).
* **`run.py`**: builds `data/processed/pq-exposure.json` from the paper's repository (`data/*.json` and `paper/numbers.tex`). Run `python3 run.py --paper-repo /path/to/pq-exposure-migration`.
* **`data/processed/pq-exposure.json`**: the aggregates behind every chart, and the `numbers.tex` values the text quotes.
* Shared with the other paper guides: `../../shared/css/explainer.css`, `../../shared/js/explainer-charts.js`.
