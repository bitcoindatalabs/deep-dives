# 🔬 Deep Dives

**Evidence you can reproduce.** Independent investigations and interactive guides to our research papers across the
Bitcoin ecosystem, open-source technology, and AI. Every piece starts from primary data, states its caveats plainly,
and publishes the code behind every chart and number.

👉 **Read them at [bitcoindatalabs.github.io/deep-dives](https://bitcoindatalabs.github.io/deep-dives/)**

---

## ⚡ Analyses

Newest first.

**[When AI Swarms Audit Bitcoin Code: Fast Bugs, Fast Saturation, Noisy Scores](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-shrincs-review-audit/)**
· Dec 2026<br>
We audited 100K+ AI pull requests, bug reports, and peer reviews on `shrincs.review`. Autonomous agents found real
cryptographic bugs in the first 72 hours—before targets tapped out, 99.9% of formal-proof checks skipped the proof
tool, and human setups and checker swaps skewed the public AI leaderboard.<br>
[source](analyses/2026-12-shrincs-review-audit/)

**[Do Bitcoin Holders Move Quantum-Exposed Coins?](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-do-holders-move-quantum-coins/)**
· 2009 – Dec 2026<br>
A short guide to our paper *Do Bitcoin Holders Move Quantum-Exposed Coins? Evidence from Key-Level Exposure and Flows,
2009–2026*. At the November cut, 7.24 million BTC (35.96% of supply) sat exposed, mostly behind reused hashes, and none
of 12 milestone tests survived correction. Early December's 878,277 BTC drop still left 31.59% exposed and 98.8% of
P2PK unspent.<br>
[arXiv:2612.26891](https://arxiv.org/abs/2612.26891) · [source](analyses/2026-12-do-holders-move-quantum-coins/)

**[When Do Bitcoin Holders Rotate Their Keys?](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-12-when-holders-rotate-keys/)**
· 2013 – Nov 2026<br>
A short guide to our paper *When Do Bitcoin Holders Rotate Their Keys? Evidence from Wallet Vulnerability Disclosures,
2013–2026*. Holders moved within days when coins were being stolen, and not detectably otherwise. In 2026 the attackers
took 75.9% of what they swept on day 0, half of the holders' excess BTC took until day 3, and vaults that need more
signers moved later.<br>
[arXiv:2612.21075](https://arxiv.org/abs/2612.21075) · [source](analyses/2026-12-when-holders-rotate-keys/)

**[Who Sets Bitcoin's Mempool Policy?](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-11-who-sets-mempool-policy/)**
· 2024 – Nov 2026<br>
A short guide to our paper *Who Sets Bitcoin's Mempool Policy? Evidence from Blocks and Node Snapshots, 2024–2026*.
Miners cut the fee floor 43 days before Bitcoin Core shipped it, but the rules that protect Lightning exits reached
half the hashrate 8 to 20 months after release, and on five of six rules most nodes moved last.<br>
[arXiv:2611.39760](https://arxiv.org/abs/2611.39760) · [source](analyses/2026-11-who-sets-mempool-policy/)

**[What Does It Cost to Force-Close a Lightning Channel?](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-11-lightning-force-closes/)**
· 2018 – Oct 2026<br>
A short guide to our paper *What Does It Cost to Force-Close a Lightning Channel? Evidence from 974,000 Channel Closes,
2018–2026*. Fee spikes do not bring waves of force closes. A force close costs two to six times a cooperative close
and days of locked funds, and since 2021 forwarding nodes lost only 38 payments to missed deadlines.<br>
[arXiv:2611.16311](https://arxiv.org/abs/2611.16311) · [source](analyses/2026-11-lightning-force-closes/)

**[Who Patches the Lightning Network?](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-11-who-patches-lightning/)**
· 2023 – 2026<br>
A short guide to our paper *Who Patches the Lightning Network? Evidence from Release Lines in Gossip, 2023–2026*.
Nodes patch when their platform ships an update, not when an advisory comes out. Two months after Lightning Labs'
August 2026 advisories, 71% of the exposed LND nodes still ran an affected release.<br>
[arXiv:2610.30350](https://arxiv.org/abs/2610.30350) · [source](analyses/2026-11-who-patches-lightning/)

**[Does Client Diversity Protect Lightning?](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-11-client-diversity-explained/)**
· Aug – Oct 2026<br>
A short guide to our paper *Does Client Diversity Protect the Lightning Network? Evidence from the 2026 Core Lightning
Shutdown*. When a fifth of Core Lightning nodes went offline in August 2026, the rest of the network barely noticed.
How far a failure spreads depends on the software of a few hubs, and 19 of the 20 most critical run LND.<br>
[arXiv:2610.20952](https://arxiv.org/abs/2610.20952) · [source](analyses/2026-11-client-diversity-explained/)

**[The Summer Lightning Broke (a Little)](https://bitcoindatalabs.github.io/deep-dives/analyses/2026-10-lightning-network-analysis/)**
· May – Oct 2026<br>
Every Lightning implementation shipped security fixes in summer 2026. This deep dive measures what the network felt,
from daily gossip and every on-chain channel close: a contained Core Lightning outage, force-close spikes from single
operators, and a Tor DoS wave that cost more reachability than the outage did. Presented at TABConf 2026.<br>
[source](analyses/2026-10-lightning-network-analysis/)

---

## 📡 Data

* **Sources:** primary data collected directly for each study, including our own Bitcoin Core node (on-chain
  transactions and blocks), our own LND node (daily snapshots of the public Lightning gossip graph), and public
  open-source or audit repositories where applicable.
* **In each analysis folder:** the page (`index.html`), the script that builds its data (`run.py`), and the
  aggregates the charts read (`data/processed/`). Raw data is not stored here.
* **Aggregates only.** We don't publish lists of vulnerable or unpatched nodes. The nodes we name are large public
  operators and hubs.
* **The paper guides add nothing new.** Every number comes from the paper's public repository, and `run.py`
  rebuilds the data from it.

## 💻 Run locally

```bash
git clone https://github.com/bitcoindatalabs/deep-dives.git
cd deep-dives
python3 -m http.server 8000      # then open http://localhost:8000/
```

Open the pages over HTTP, not as local files: they load their data with `fetch()`.

To rebuild a paper guide's data from the paper's repository:

```bash
cd analyses/2026-11-client-diversity-explained
python3 run.py --paper-repo /path/to/ln-client-diversity
```

## 🔗 Related

* Paper code and data: [ln-client-diversity](https://github.com/bitcoindatalabs/ln-client-diversity) ·
  [ln-upgrade-dynamics](https://github.com/bitcoindatalabs/ln-upgrade-dynamics) ·
  [ln-force-close-costs](https://github.com/bitcoindatalabs/ln-force-close-costs) ·
  [mempool-policy-adoption](https://github.com/bitcoindatalabs/mempool-policy-adoption) ·
  [cold-storage-key-rotation](https://github.com/bitcoindatalabs/cold-storage-key-rotation) ·
  [pq-exposure-migration](https://github.com/bitcoindatalabs/pq-exposure-migration)
* [Bitcoin Data Labs](https://bitcoindatalabs.org)
* Questions or corrections: open an issue, or write to
  [sorukumar@bitcoindatalabs.org](mailto:sorukumar@bitcoindatalabs.org).
