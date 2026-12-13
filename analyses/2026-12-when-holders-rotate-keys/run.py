"""Build the data behind the key-rotation paper's explainer page.

Every number comes from the aggregate data and generated numbers file released with the paper
(github.com/bitcoindatalabs/cold-storage-key-rotation: data/*.json and paper/numbers.tex), so the page quotes exactly
what the paper quotes. Nothing here touches the chain; the output is aggregate only. Wallets and vendors are named
because the paper names them; no address, transaction or key is.

    python3 run.py [--paper-repo PATH] [--out FILE]

PATH defaults to ../../../cold-storage-key-rotation (a clone of the paper's repository next to this one).
"""
import argparse
import json
import math
import re
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "processed" / "key-rotation.json"
DAYS = 30  # the paper's 30-day window, day 0 to day 29

# Macros the page quotes. run.py copies them into the JSON so verify.sh can check the page's prose against them.
MACROS = [
    "PinTip", "PinDate", "CwVictims", "CwBtc", "SweepTxs", "SweepInputBtc",
    # Android 2013
    "ShkOneSweepThirtyPreTxsDay", "ShkOneSweepThirtyWkOneTxsDay", "ShkOneSweepThirtyPeakRelDay", "ShkOneSweepThirtyPeakXPre",
    "ShkOneSweepThirtyWkOnePpmlFeeDid", "ShkOneSweepThirtyWkOnePpmlFeeCiLo", "ShkOneSweepThirtyWkOnePpmlFeeCiHi",
    "ShkOneSweepThirtyPostTwentyEightPpmlFeeDid", "PlaceboNShkOne", "PlaceboFloorShkOne", "RreuseKeysClosure",
    # Coldcard 2026
    "ShkFourOneOfOnePreTxsDay", "ShkFourOneOfOneWkOneTxsDay", "ShkFourOneOfOnePpmlFeeDid", "ShkFourOneOfOnePpmlFeeCiLo",
    "ShkFourOneOfOnePpmlFeeCiHi", "PlaceboNShkFour", "PlaceboFloorShkFour", "ShkFourPTwoWpkhNetThirtyDExcessBtc",
    "ShkFourOneOfOneBtcPFifty", "ShkFourOneOfOneBtcPNinety", "SweepShareByDayZeroPct", "SweepShareByDayOnePct",
    "HolderShareByDayOnePct", "AuditHoldersDayZeroShareExcessBtcPct", "ConcShkFourWpkhDistinctDestWkOne",
    "ConcShkFourWpkhTopTenTxShareBtcExcessPctPostThirty",
    # quorum
    "ShkFourOneOfOneTxPFifty", "ShkFourWshTwoOfThreeTxPFifty", "ShkFourWshThreeOfFiveTxPFifty", "ShkFourGeSixKeyTxPFifty",
    "ShkFourShTwoOfThreeTxPFifty", "ShkFourOneOfOneTxPNinety", "AuditDrainedMultisigUtxos", "ShkFourGeSixKeyWkOneTxs",
    "EcnSFourMsGeSixColdcardPermP",
    # who moved, into what
    "ShkFourFpPTwoWpkhVulnPreTwentyNineDNOutOnePct", "ShkFourFpPTwoWpkhVulnWkOneSevenDNOutOnePct",
    "ShkFourFpPTwoWshExLnPreTwentyNineDNOutOnePct", "ShkFourFpPTwoWshExLnWkOneSevenDNOutOnePct",
    "TransShkFourPTwoWpkhVulnToPTwoWshPctPre", "TransShkFourPTwoWpkhVulnToPTwoWshPctWkOne",
    "PrebugExcessBtc", "PrebugPFifty", "AuditPrebugTopTenTxShareBtcExcessPct",
    "KmShkFourWpkhExcessPctDayThirty", "KmShkFourWpkhEntryOutputs",
    # 2023 and the registered tests
    "RegHolmFamilySize", "RegHolmSignificantNew", "ShkThreeLedgerrecoverUpgradeWkOnePpmlFeeDid",
    "RegHolmSeventeenLedgerRecoverUpgradeP", "EcnConcLedgerrecoverUpgradeWkOneToptenSharePct",
    "EcnConcLedgerrecoverUpgradeWkOneDidExtopten", "EcnSTwentyThreeUpgradeLedgerrecoverPermP",
    "RegRandstormTrPreMean", "RegRandstormPpmlFeeDid", "RegRandstormPpmlFeeCiLo", "RegRandstormPpmlFeeCiHi",
    "RegRandstormMdeExcessTxsDayEightyPct", "RegRandstormMdePctOfPreMean", "RegRandstormPlaceboP",
    "RegTrustWalletDirectPpmlFeeDid", "RegTrustWalletDirectMdePctOfPreMean", "MilksadScripts",
]

# Placebo rows of the page's "is this unusual?" chart. Each: (row label, kind, [(figure key, event label), ...]).
# The four 2023 single-key events share one set of quiet dates, so they share a row.
PLACEBO_ROWS = [
    ("Android 2013, sweeps", "single", [("s1_sweep30|android_securerandom_2013", "Android alert")]),
    ("Coldcard 2026, single-key", "single", [("s4_wpkh|coldcard_2026", "Coldcard drain")]),
    ("Coldcard 2026, P2WSH vaults", "vault", [("s4_wsh_all_exln|coldcard_2026", "Coldcard drain")]),
    ("2023, single-key", "single", [("s23_wpkh|trust_wallet_2023_04_22", "Trust Wallet"),
                                    ("s23_wpkh|ledger_recover_2023_05_16", "Ledger Recover"),
                                    ("s23_wpkh|milksad_bitforge_2023_08_08", "Milk Sad, BitForge"),
                                    ("s23_wpkh|ledger_connectkit_2023_12_14", "Connect Kit")]),
    ("2023, upgrades to P2WSH", "vault", [("s23_upgrade|ledger_recover_2023_05_16", "Ledger Recover")]),
]

QUORUM = [("wpkh_txs", "Single-key", "single"), ("wsh_2of3_txs", "2-of-3", "q23"),
          ("wsh_3of5_txs", "3-of-5", "q35"), ("ms_ge6_txs", "6 or more keys", "q6")]
QUORUM_MACRO = {"wpkh_txs": "ShkFourOneOfOneTxPFifty", "wsh_2of3_txs": "ShkFourWshTwoOfThreeTxPFifty",
                "wsh_3of5_txs": "ShkFourWshThreeOfFiveTxPFifty", "ms_ge6_txs": "ShkFourGeSixKeyTxPFifty"}

FINGERPRINTS = [("p2wpkh_vuln", "Exposed single-key (P2WPKH)", "single"),
                ("p2wsh_ex_ln", "P2WSH vaults", "vault"),
                ("neg_p2pkh", "P2PKH control", "control")]


def r(x, nd=1):
    """Round half up, matching the paper's tables and prose."""
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def read_macros(path):
    """numbers.tex -> {name: display string}; '{,}' becomes ',' and '~' a space."""
    out = {}
    for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}\s*$", path.read_text(encoding="utf-8"), re.M):
        out[m.group(1)] = m.group(2).replace("{,}", ",").replace("~", " ")
    return out


def num(s):
    return float(s.replace(",", ""))


def first_day_at(cum, pct):
    """First day whose running share reaches pct (the paper's p50 and p90 milestones)."""
    return next(d for d, v in enumerate(cum) if v >= pct)


def as_extreme(real, placebo):
    """Quiet dates whose estimate is at least as far from 1 (on the log scale) as the real one: econlib.perm_p."""
    rr = abs(math.log(real))
    return sum(1 for v in placebo if v > 0 and abs(math.log(v)) >= rr - 1e-12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper-repo", default=str(HERE / "../../../cold-storage-key-rotation"))
    ap.add_argument("--out", default=str(OUT), help="where to write the JSON (verify.sh writes elsewhere and compares)")
    args = ap.parse_args()
    out_path = Path(args.out)
    repo = Path(args.paper_repo).resolve()
    M = read_macros(repo / "paper" / "numbers.tex")
    missing = [k for k in MACROS if k not in M]
    assert not missing, f"macros missing from numbers.tex: {missing}"
    F = json.loads((repo / "data" / "figure_data.json").read_text())["figures"]
    X = json.loads((repo / "data" / "stage06_crosscheck.json").read_text())["sweep_census"]
    assert json.loads((repo / "data" / "events.json").read_text())["pin_tip"] == int(num(M["PinTip"]))

    # 1. Event time: daily dormant spends over their own baseline mean, exposed and control
    event_time = {}
    for key, name in [("(a) Android 2013", "android"), ("(d) Coldcard 2026", "coldcard")]:
        p = F["fig1_event_time"][key]
        event_time[name] = {"t0": p["t0"], "rel_day": p["rel_day"],
                            "exposed": [r(v, 2) for v in p["treated_index"]],
                            "control": [r(v, 2) for v in p["control_index"]]}
    a = event_time["android"]
    peak = max(range(len(a["rel_day"])), key=lambda i: a["exposed"][i])
    assert a["rel_day"][peak] == int(M["ShkOneSweepThirtyPeakRelDay"]), "Android peak day"
    assert f"{a['exposed'][peak]:.2f}" == M["ShkOneSweepThirtyPeakXPre"], "Android peak multiple"

    # 2. The race: attackers' cumulative share of what they swept vs holders' share of their 30-day excess BTC
    t0 = date.fromisoformat(F["fig1_event_time"]["(d) Coldcard 2026"]["t0"])
    total = X["input_btc"]
    assert f"{total:,.2f}" == M["SweepInputBtc"] and X["txs_found"] == int(num(M["SweepTxs"]))
    cum_by_day = {d["utc_day"]: d["cum_input_btc"] for d in X["by_day"]}
    last_census_day = max(cum_by_day)
    attackers, running = [], 0.0
    for d in range(DAYS):
        day = (t0 + timedelta(days=d)).isoformat()
        if day in cum_by_day:
            running = cum_by_day[day]
        elif day > last_census_day:
            running = total  # the census total: every listed sweep happened by its last day
        attackers.append(r(100 * running / total, 1))
    holders = [r(v, 1) for v in F["fig2_quorum_pace"]["wpkh_btc"]["cum_share_pct"]]
    assert len(holders) == DAYS
    assert attackers[0] == num(M["SweepShareByDayZeroPct"]) and attackers[1] == num(M["SweepShareByDayOnePct"])
    assert holders[0] == num(M["AuditHoldersDayZeroShareExcessBtcPct"]) and holders[1] == num(M["HolderShareByDayOnePct"])
    assert first_day_at(holders, 50) == int(M["ShkFourOneOfOneBtcPFifty"]) == F["fig2_quorum_pace"]["wpkh_btc"]["p50"]
    assert first_day_at(holders, 90) == int(M["ShkFourOneOfOneBtcPNinety"]) == F["fig2_quorum_pace"]["wpkh_btc"]["p90"]
    race = {"day": list(range(DAYS)), "attackers": attackers, "holders": holders,
            "census_first_day": min(cum_by_day), "census_last_day": last_census_day}

    # 3. Quorum pace: running share of each series' 30-day net excess, counting transactions
    quorum = []
    for key, label, kind in QUORUM:
        q = F["fig2_quorum_pace"][key]
        pct = [r(v, 1) for v in q["cum_share_pct"]]
        assert q["p50"] == int(M[QUORUM_MACRO[key]]), key
        quorum.append({"id": key, "label": label, "kind": kind, "p50": q["p50"], "p90": q["p90"], "pct": pct})
    assert quorum[0]["p90"] == int(M["ShkFourOneOfOneTxPNinety"])

    # 4. Fingerprints: baseline against Week 1
    fp = F["fig3_fingerprints"]
    fingerprints = {k: [{"id": i, "label": lab, "kind": kind, "pre": fp[k][i]["pre"], "wk1": fp[k][i]["wk1"]}
                        for i, lab, kind in FINGERPRINTS] for k in ("pct_n_out_1", "pct_to_p2wsh")}
    chk = {"pct_n_out_1": ("ShkFourFpPTwoWpkhVulnPreTwentyNineDNOutOnePct", "ShkFourFpPTwoWpkhVulnWkOneSevenDNOutOnePct"),
           "pct_to_p2wsh": ("TransShkFourPTwoWpkhVulnToPTwoWshPctPre", "TransShkFourPTwoWpkhVulnToPTwoWshPctWkOne")}
    for k, (pre, wk1) in chk.items():
        row = fingerprints[k][0]
        assert f"{row['pre']:.2f}" == M[pre] and f"{row['wk1']:.2f}" == M[wk1], k
    wsh = fingerprints["pct_n_out_1"][1]
    assert f"{wsh['pre']:.2f}" == M["ShkFourFpPTwoWshExLnPreTwentyNineDNOutOnePct"]
    assert f"{wsh['wk1']:.2f}" == M["ShkFourFpPTwoWshExLnWkOneSevenDNOutOnePct"]

    # 5. Placebo dates: each real Week-1 estimate against the quiet dates of the same year
    placebo = []
    for label, kind, events in PLACEBO_ROWS:
        sets = [F["fig6_placebo"][k]["placebo_did_fee_sorted"] for k, _ in events]
        assert all(s == sets[0] for s in sets), f"{label}: events in one row must share their quiet dates"
        vals = sets[0]
        reals = []
        for k, ev in events:
            real = F["fig6_placebo"][k]["real_did_fee"]
            reals.append({"event": ev, "real": real, "as_extreme": as_extreme(real, vals)})
        placebo.append({"label": label, "kind": kind, "n": len(vals), "placebo": vals, "events": reals})
    by_key = {k: F["fig6_placebo"][k]["real_did_fee"] for k in F["fig6_placebo"]}
    assert f"{by_key['s1_sweep30|android_securerandom_2013']:.3f}" == M["ShkOneSweepThirtyWkOnePpmlFeeDid"]
    assert f"{by_key['s4_wpkh|coldcard_2026']:.3f}" == M["ShkFourOneOfOnePpmlFeeDid"]
    assert f"{by_key['s23_upgrade|ledger_recover_2023_05_16']:.3f}" == M["ShkThreeLedgerrecoverUpgradeWkOnePpmlFeeDid"]
    android, cold = placebo[0], placebo[1]
    assert android["n"] == int(M["PlaceboNShkOne"]) and cold["n"] == int(M["PlaceboNShkFour"])
    assert android["events"][0]["as_extreme"] == 0 and cold["events"][0]["as_extreme"] == 0, "theft events beat every quiet date"
    assert f"{1 / (android['n'] + 1):.4f}" == M["PlaceboFloorShkOne"] and f"{1 / (cold['n'] + 1):.4f}" == M["PlaceboFloorShkFour"]
    upgrade = placebo[4]
    assert f"{upgrade['events'][0]['as_extreme'] / upgrade['n']:.3f}" == M["EcnSTwentyThreeUpgradeLedgerrecoverPermP"], "upgrade placebo p"

    out = {
        "source": "github.com/bitcoindatalabs/cold-storage-key-rotation (data/*.json, paper/numbers.tex)",
        "pin_tip": int(num(M["PinTip"])), "data_to": M["PinDate"],
        "numbers": {k: M[k] for k in MACROS},
        "event_time": event_time, "race": race, "quorum": quorum, "fingerprints": fingerprints, "placebo": placebo,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out_path} ({out_path.stat().st_size:,} bytes); all checks against numbers.tex passed")


if __name__ == "__main__":
    main()
