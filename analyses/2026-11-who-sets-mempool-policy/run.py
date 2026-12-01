"""Build the data behind the Paper 05 mempool-policy explainer page.

Every number comes from the aggregate data and generated numbers file released with the paper
(github.com/bitcoindatalabs/mempool-policy-adoption: data/*.json and paper/numbers.tex), so the page quotes
exactly what the paper quotes. Nothing here touches the chain or the node lake; the output is aggregate only.
Pools are named because the paper names them; no node or address is.

    python run.py [--paper-repo PATH]

PATH defaults to ../../../mempool-policy-adoption (a clone of the paper's repository next to this one).
"""
import argparse
import bisect
import csv
import json
import re
import statistics
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEK_START, WEEK_END = date(2024, 7, 1), date(2026, 11, 2)     # weekly grid for the curves (window: 29 Jun 2024 to 3 Nov 2026)

RULES = {  # rule id -> (macro prefix, label on the page)
    "R5_SUB_1_SAT_VB": ("SubOne", "Sub-1 sat/vB fee floor"),
    "R1_TRUC_V3": ("Truc", "TRUC (version 3)"),
    "R10_ZERO_FEE_PARENT_1P1C": ("OnePc", "1p1c package relay"),
    "R4_EPHEMERAL_DUST": ("EphDust", "Ephemeral dust"),
    "R3_P2A_SPEND": ("Pta", "P2A anchor spend"),
    "R6A_OP_RETURN_SINGLE_BIG": ("OpRetOne", "One OP_RETURN > 83 B"),
    "R6B_OP_RETURN_MULTI": ("OpRetMany", "Several OP_RETURNs"),
}
SAFETY = ["R1_TRUC_V3", "R10_ZERO_FEE_PARENT_1P1C", "R4_EPHEMERAL_DUST", "R3_P2A_SPEND"]


def r(x, nd=1):
    """Round half up, matching the paper's tables and prose."""
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def default_paper_repo():
    return HERE.parents[2] / "mempool-policy-adoption"


def load(repo, name):
    return json.loads((repo / "data" / name).read_text(encoding="utf-8"))


def macros(repo):
    """Rendered values of paper/numbers.tex, e.g. {'NBlocks': '124,395'}."""
    bs = chr(92)
    src = (repo / "paper" / "numbers.tex").read_text(encoding="utf-8")
    pat = re.escape(bs + "newcommand{" + bs) + r"([A-Za-z]+)\}\{(.*)\}\s*$"
    out = {}
    for k, v in re.findall(pat, src, re.M):
        out[k] = v.replace("{,}", ",").replace("~", " ").replace("$-$", "-").replace("$+$", "+")
    return out


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B} {d.year}"


def step_at(points, t):
    """Value of a step series [(iso, value)] at day t (last point on or before t; 0 before the first)."""
    keys = [p[0] for p in points]
    i = bisect.bisect_right(keys, t) - 1
    return points[i][1] if i >= 0 else 0.0


def weeks():
    d, out = WEEK_START, []
    while d <= WEEK_END:
        out.append(d.isoformat())
        d += timedelta(days=7)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper-repo", default=str(default_paper_repo()))
    repo = Path(ap.parse_args().paper_repo)

    m = macros(repo)
    res = load(repo, "results.json")
    node = load(repo, "node_adoption.json")
    fees = load(repo, "fee_shares.json")
    orep = load(repo, "opreturn_report_check.json")
    with (repo / "data" / "pool_adoption_dates.csv").open(encoding="utf-8") as f:
        adopt = list(csv.DictReader(f))
    label = {row["pool_slug"]: row["pool"] for row in adopt}
    W = weeks()

    # --- curves: hashrate (stage 06 step series) and node share (stage 08b daily series), weekly -------------------
    hash_steps = {rid: [(p["d"], p["s"]) for p in res["rules"][rid]["curve_series"]] for rid in RULES}
    nd = node["series"]["dates"]
    node_steps = {rid: [(d, v) for d, v in zip(nd, node["series"][rid]) if v is not None] for rid in RULES}

    def hcurve(rid):
        return [r(100 * step_at(hash_steps[rid], t)) for t in W]

    def ncurve(rid):
        return [r(100 * step_at(node_steps[rid], t)) for t in W]

    # --- per-rule dates (Core first release, hashrate T50, node T50) ------------------------------------------------
    chain = []
    for rid, (P, lab) in RULES.items():
        e, nr = res["rules"][rid], node["rules"][rid]
        h50, n50 = e["curve"]["T50"], nr["node"]["T50"]
        assert long_date(h50["date"]) == m[f"{P}TFiftyDate"], rid
        assert long_date(n50["date"]) == m[f"Node{P}TFiftyDate"], rid
        gap = n50["d_hash_T50"]
        assert str(abs(gap)) == m[f"Node{P}DHashAbs"].replace(",", ""), rid
        chain.append({"id": rid, "label": lab, "release": e["core_dates"]["primary"],
                      "release_tag": nr["core_first_release"]["tag"], "hash_t50": h50["date"],
                      "hash_days": h50["d_primary"], "node_t50": n50["date"], "node_minus_hash": gap,
                      "node_fragile": nr["variants_with_T50"] < len(nr["variants"]),
                      "end_pct": int(r(100 * e["curve"]["share_end"], 0))})
    assert sum(c["node_minus_hash"] > 0 for c in chain if c["id"] != "R6B_OP_RETURN_MULTI") == int(m["NodeRulesMinersFirst"])

    # --- 1. the fee floor ------------------------------------------------------------------------------------------
    sub = res["rules"]["R5_SUB_1_SAT_VB"]
    sub1_pools = sorted(
        [{"pool": label[p["pool"]], "blocks": p["blocks"], "adopted": p.get("regime"),
          "days": p.get("regime_d_primary") if p.get("regime") else None}
         for p in sub["pools"] if p["blocks"] >= 1000], key=lambda x: -x["blocks"])
    lead = {x["pool"]: x["days"] for x in sub1_pools}
    assert lead["SpiderPool"] == int(m["SubOneSpiderLag"]) and lead["OCEAN"] == int(m["SubOneOceanLag"])

    # --- 2. fees paid per rule ------------------------------------------------------------------------------------
    fee_rows = []
    for rid, (P, lab) in RULES.items():
        a = fees["rules"][rid]["adopters_90d"]
        pct = 100 * a["share_of_fees"]
        shown = f"{pct:.1f}" if pct >= 1 else f"{pct:.3f}"
        assert shown == m[f"Fee{P}Pct"], rid
        fee_rows.append({"id": rid, "label": lab, "pct": pct, "text": shown + "%",
                         "sat_per_block": round(a["sat_per_block"]), "rev_pct": 100 * a["share_of_revenue"]})
    assert m["FeeSubOneTimesNext"] == "42" and m["FeeCodeMaxPct"] == "0.016"

    # --- 3. AntPool's group -----------------------------------------------------------------------------------------
    ft = res["friends_test"]
    holdouts = []
    for row in ft["rows"]:
        if row["adopted_any_code_rule"]:
            continue
        o = row["truc_opp_before_regime"]
        holdouts.append({"pool": label.get(row["pool"], row["pool"]), "blocks": row["blocks"], "exp": r(o["exp"], 0),
                         "exp_raw": o["exp"],
                         "obs": o["obs"], "luxor": not row["in_without_luxor"],
                         "fee_lag": row["r5_lag_days_vs_antpool"]})
    holdouts.sort(key=lambda x: -x["exp"])
    assert len(holdouts) == int(m["FriendsNeverCode"]) and all(h["obs"] == 0 for h in holdouts)
    assert f"{round(sum(h['exp_raw'] for h in holdouts if not h['luxor'])):,}" == m["FriendsNeverCodeTrucExpNoLux"]
    for h in holdouts:
        del h["exp_raw"]
    tracer = [{"label": "Pools outside the group", "pct": float(m["RunesNonFriendsSharePct"])},
              {"label": "AntPool", "pct": float(m["RunesAntSharePct"])},
              {"label": f"Braiins Pool (upgraded {m['TrucBraiinsDate']})", "pct": float(m["RunesBraiinsSharePct"])},
              {"label": f"The {m['FriendsNeverCodeNoLux']} holdouts other than Luxor", "pct": float(m["RunesFriendsNoLuxSharePct"])}]

    # --- 4. OP_RETURN -------------------------------------------------------------------------------------------------
    bm = orep["by_month"]                          # months with no such transaction are absent: fill them with 0
    first, last = orep["months_compared"][0], max(bm)   # first full month of the scan; last month is partial
    months, y, mo = [], int(first[:4]), int(first[5:])
    while f"{y:04d}-{mo:02d}" < last:
        months.append(f"{y:04d}-{mo:02d}")
        y, mo = (y + 1, 1) if mo == 12 else (y, mo + 1)
    op_monthly = [{"t": f"{k}-01", "txs": bm.get(k, {}).get("txs", 0)} for k in months]
    a, b = orep["after_v30_to_report"], orep["after_r6a_t50"]
    assert f"{round(a['median_txs']):,}" == m["OrepAfterVthirtyMedianTxs"]
    assert f"{round(b['median_txs']):,}" == m["OrepAfterTfiftyMedianTxs"] and f"{b['max_txs']:,}" == m["OrepAfterTfiftyMaxTxs"]

    cd = {rid: res["rules"][rid]["core_dates"] for rid in RULES}
    data = {
        "paper": {"id": "05", "window": [m["WindowStartDate"], m["WindowEndDate"]], "node_end": m["NodeDataEndDate"]},
        "releases": {"v28.0": cd["R1_TRUC_V3"]["primary"], "v29.0": cd["R4_EPHEMERAL_DUST"]["primary"],
                     "v29.1": cd["R5_SUB_1_SAT_VB"]["primary"], "v30.0": cd["R6A_OP_RETURN_SINGLE_BIG"]["primary"]},
        "weeks": W,
        "sub1_curve": {"hash": hcurve("R5_SUB_1_SAT_VB"), "node": ncurve("R5_SUB_1_SAT_VB")},
        "sub1_pools": sub1_pools,
        "safety_curves": {rid: hcurve(rid) for rid in SAFETY},
        "fees": fee_rows,
        "holdouts": holdouts,
        "tracer": tracer,
        "opreturn_curves": {"one": hcurve("R6A_OP_RETURN_SINGLE_BIG"), "many": hcurve("R6B_OP_RETURN_MULTI"),
                            "node": ncurve("R6A_OP_RETURN_SINGLE_BIG")},
        "opreturn_monthly": op_monthly,
        "opreturn_t50": res["rules"]["R6A_OP_RETURN_SINGLE_BIG"]["curve"]["T50"]["date"],
        "chain": chain,
    }
    dest = HERE / "data" / "processed" / "paper05.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {dest} ({dest.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
