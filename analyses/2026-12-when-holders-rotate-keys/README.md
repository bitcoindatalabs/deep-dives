# 🔑 When Do Bitcoin Holders Rotate Their Keys? (the paper, explained)

> **Paper:** [arXiv:2612.21075](https://arxiv.org/abs/2612.21075) · data to 2026-11-30 (block 978,255)
> **Interactive Report:** [`./index.html`](./index.html)
> **Paper code and data:** [bitcoindatalabs/cold-storage-key-rotation](https://github.com/bitcoindatalabs/cold-storage-key-rotation)

---

## 📌 What this page is
A short guide to our paper *When Do Bitcoin Holders Rotate Their Keys? Evidence from Wallet Vulnerability
Disclosures, 2013–2026*, with interactive charts. Nothing here is new analysis: every number and chart comes from the
aggregate data and `numbers.tex` generated in the paper repository.

### Findings
1. **Theft moved holders, in 2013 and in 2026.** In Week 1, spends of exposed keys rose 3.177-fold after the Android
   alert and 4.349-fold after the Coldcard drain, against matched controls.
2. **The attackers were faster.** They took 75.9% of what they swept on day 0. By then holders had moved 0.7% of their
   excess BTC; half took until day 3.
3. **Vaults that need more signers moved later, and none was drained.** Half the excess transactions came by day 3 for
   single-key outputs, day 5 for 2-of-3, day 6 for 3-of-5.
4. **Holders swept whole outputs, and some moved coins the flaw could not reach.** Single-key coins made before the
   flawed firmware moved 9,174.86 BTC in excess.
5. **Without theft, no movement we could detect.** Randstorm moved nothing above a floor of 56% of baseline; of 17
   tests on 2023 disclosures, one survives correction.

### Writing rules followed (specific to this page)
* Wallets and vendors (Android's Bitcoin Wallet, Coldcard, Ledger, Trust Wallet, Milk Sad, BitForge) are named because
  the paper names them; no address, transaction or key is.
* Estimates are quoted to the paper's three decimals (3.177-fold), and "x-fold" means what the paper's Methods says:
  exposed spends rose x times as much as the control's, after fees.
* "The attackers were faster" draws two released series on one axis, each as a share of its own total: the attackers'
  running share of the 1,432.17 BTC swept (`stage06_crosscheck.json`, `sweep_census.by_day`) and the holders' running
  share of their 30-day excess (`figure_data.json`, Fig. 2b). The paper compares them in its text; `run.py` asserts
  the day-0 and day-1 values against `SweepShareByDayZeroPct`, `SweepShareByDayOnePct` and `HolderShareByDayOnePct`.
* The placebo chart is the paper's Fig. 6 with every quiet date drawn. Randstorm is not in it because the paper's
  released figure data has no Randstorm quiet dates; its numbers are in the text. The table's "quiet dates at least as
  far from 1" uses the paper's rule (`econlib.perm_p`).

---

## 📁 Files
* **[`index.html`](./index.html)**: the page (served over HTTP; it fetches `data/processed/key-rotation.json`).
* **`run.py`**: builds `data/processed/key-rotation.json` from the paper's repository (`data/figure_data.json`,
  `data/stage06_crosscheck.json`, `data/events.json` and `paper/numbers.tex`). Run
  `python3 run.py --paper-repo /path/to/cold-storage-key-rotation`.
* **`data/processed/key-rotation.json`**: the aggregates behind every chart, and the `numbers.tex` values the text quotes.
* Shared with the other paper guides: `../../shared/css/explainer.css`, `../../shared/js/explainer-charts.js` (this page
  added a numeric day axis and reference lines to `lines`, and a `step` option to `strip`).
