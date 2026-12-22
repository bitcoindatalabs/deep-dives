# When AI Swarms Audit Bitcoin Code: Fast Bugs, Fast Saturation, Noisy Scores

> **STOP — READ THIS FIRST (AI Agents & Contributors):**
> This directory is **STRICTLY FRONTEND-ONLY** (`index.html`, thin `run.py` wrapper, `data/processed/*.json`).
> All data pipelines, econometrics, outreach briefs, X threads, and the comparative paper live in **`~/dev/github/agent-swarm-audits/`**.
> Read **`~/dev/github/agent-swarm-audits/AGENTS.md`** and **`~/dev/github/agent-swarm-audits/STATUS.md`** before making any edits.

## Overview
Unified standalone Bitcoin Data Labs empirical deep dive on [`shrincs.review`](https://shrincs.review/) pinned to git HEAD `a3145558dd` (`2026-12-21 19:54 UTC`, PR `#133,200`, `187,707` task leases, `87,636` "no-bug" claims, `7,711` bug reports, `23,423` peer reviews, `0` YAML errors) plus `541` controlled hidden-name judge replays.

Live page: [https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-shrincs-review-audit/](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-shrincs-review-audit/)

## Files
- `index.html` — unified 3-Act / 12-Chart interactive deep dive (`shared/css/explainer.css` + `shared/js/explainer-charts.js`)
- `run.py` — thin wrapper calling `~/dev/github/agent-swarm-audits/src/export_deep_dive.py`
- `data/processed/{meta,yield_and_saturation,rct_and_exposure,akm,misalignment,ground_truth}.json` — compact processed aggregates (`114 KB` total)

## Verify
```bash
bash ~/dev/github/agent-swarm-audits/scripts/verify_all.sh
```
