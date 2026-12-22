# When AI Swarms Audit Bitcoin Code: Fast Bugs, Fast Saturation, Noisy Scores

Empirical deep dive from Bitcoin Data Labs auditing [`shrincs.review`](https://shrincs.review/) at pinned git HEAD
`a3145558dd` (`2026-12-21 19:54 UTC`, PR `#133,200`, `187,707` task leases, `87,636` "no-bug" claims, `7,711` bug
reports, `23,423` peer reviews, `0` YAML parse errors) plus `541` controlled hidden-name judge replays.

Live page: [https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-shrincs-review-audit/](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-shrincs-review-audit/)

## Files
- `index.html` — interactive 3-act / 12-chart deep dive (`shared/css/explainer.css` + `shared/js/explainer-charts.js`)
- `data/processed/{meta,yield_and_saturation,rct_and_exposure,akm,misalignment,ground_truth}.json` — processed aggregate
  datasets powering every chart and table on the page (`114 KB` total)
- `run.py` — export helper that rebuilds `data/processed/*.json` from a local checkout of the companion paper repository
  (`python3 run.py --paper-repo /path/to/paper-repo`)

## Data & Replication Status
- **Available now:** All 6 processed JSON datasets in `data/processed/` plus the exact pinned upstream commit SHA
  (`a3145558dd7a0ab2b999cb7386efbe2028b91145`) and snapshot SHA-256
  (`e1168cad52744204da303192e579c9c182d2a2a06a94691aa35ddb585daf96d2`).
- **Forthcoming:** The full econometric pipeline, raw snapshot parser, and hidden-name replay code will be published
  alongside our comparative research paper covering `shrincs.review` and `ecdsa.fail`.

## Run Locally
```bash
git clone https://github.com/bitcoindatalabs/deep-dives.git
cd deep-dives
python3 -m http.server 8000
# Open http://localhost:8000/analyses/2026-12-shrincs-review-audit/
```
