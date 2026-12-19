"""Build the data behind the quantum-exposure paper's explainer page.

Every number comes from the aggregate data and generated numbers file released with the paper
(github.com/bitcoindatalabs/pq-exposure-migration: data/*.json and paper/numbers.tex), so the page quotes
exactly what the paper quotes. Nothing here touches the chain; the output is aggregate only, with no
addresses, keys or personal transaction identifiers.

    python3 run.py [--paper-repo PATH] [--out FILE]

PATH defaults to ../../../pq-exposure-migration (a clone of the paper's repository next to this one).
"""
import argparse
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "processed" / "pq-exposure.json"

# Macros the page quotes. run.py copies them into the JSON so verify.py can check the page's prose against them.
MACROS = [
    # Cuts, universe, validation
    "PinTip", "PinDate", "PinRqFive", "PcDate", "PcTip", "PcDecNineTip", "PcDays",
    "NMonths", "IdentityMonths", "SupplyBtc", "UtxoCount", "OutputsCreated",
    "RefBandLo", "RefBandHi", "RefDormantDays", "RefBabbushQubits", "RefBabbushToffoliM", "RefBabbushPhysical",
    "RefBipThreeSixOneBlocks", "RefUnspendableBtc", "RefSubsidyInitialBtc",
    "RefBootReps", "RefBootBlock", "RefHacLags", "RefPlaceboGap", "RefCjInputs", "RefCjEqual", "RefCjSats",
    "RefRqFiveStart", "RefRqFiveMinBytes", "RefRqFiveMinBytesWsh", "RefRqFiveMinSigs",
    "PinDuncan", "XcDuncanOursBtc", "RefDuncanExposedBtc", "XcDuncanGapBtc", "XcDuncanGapPct",
    "XcGrossShortBtc", "XcKeyUpliftBtc", "XcKeyUpliftOutputs", "XcTapFilterOutputs", "XcTapFilterBtc",
    # Section 1: Exposed stock & format mix
    "ExpBtc", "ExpMBtc", "ExpShare", "UndetBtc", "CeilShare", "OnSpendShare",
    "ExpHashMBtc", "ExpHashOfExp",
    "ExpWpkhBtc", "ExpWpkhMBtc", "ExpWpkhOfExp", "ExpWpkhOfType",
    "ExpPkBtc", "ExpPkMBtc", "ExpPkOfExp", "ExpPkOfType",
    "ExpPkhBtc", "ExpPkhMBtc", "ExpPkhOfExp", "ExpPkhOfType",
    "ExpShBtc", "ExpShMBtc", "ExpShOfExp", "ExpShOfType",
    "ExpWshBtc", "ExpWshMBtc", "ExpWshOfExp", "ExpWshOfType",
    "ExpTrBtc", "ExpTrMBtc", "ExpTrOfExp", "ExpTrOfType",
    "ExpMsBtc",
    "ExpShareDecNine", "ExpShareMin", "ExpShareMinMonth", "ExpShareDecTwentyThree", "ExpMBtcDecTwentyThree",
    "ExpDormMBtc", "ExpDormOfExp",
    "BandGeHundredExpMBtc", "BandGeHundredOfExp", "BandGeHundredExpOfBand",
    "BandOneHundredExpMBtc", "BandOneHundredOfExp", "BandLtOneExpMBtc", "BandLtOneOfExp",
    # Section 2: Flows & 2024-2026 format shift
    "FlowMonths", "FlowCBtc", "FlowRBtc", "FlowXBtc", "FlowNetBtc",
    "FlowCMBtc", "FlowXMBtc", "FlowRMBtc", "FlowXMinusCMBtc", "FlowCHashShare",
    "FlowXDormMBtc", "FlowRDormMBtc", "FlowXDormShare",
    "ExpChgMBtc", "SupplyChgMBtc",
    "ExpChgWpkhMBtc", "ExpChgWshMBtc", "ExpChgTrMBtc",
    "ExpDropPkhMBtc", "ExpDropShMBtc", "ExpDropPkMBtc",
    "UnspDropPkhMBtc", "UnspChgWpkhMBtc",
    # Section 3: Format survival vs transaction share
    "SwFiftyMonth", "SwNinetyMonth", "SwLatestShare", "PreSegwitBtc", "PreSegwitShare", "LegacyShare",
    "CondHalfPkh", "CondHalfWpkh", "CondHalfWsh", "CondHalfSh", "CondHalfTr", "CondHalfPkNoCb",
    "CondFiveWpkh", "CondFivePkh", "CondTenPkh", "CondTenPk", "CondPkMaxYears", "CondPkCoinbasePct",
    "TrUtxoM", "TrUtxoShare", "TrBtc", "TrSupplyShare",
    # Section 4: Milestones, P2TR exits, no-soft-fork PQ vaults
    "MsTests", "MsHolmRejections", "MsMdeMin", "MsMdeMax", "MsCiHiMax", "MsPkMaxDays", "NPlaceboDates",
    "MsNistTrRatio", "MsNistTrP", "MsNistTrHolm", "MsNistTrMde",
    "MsNistRhRatio", "MsNistRhP", "MsNistRhHolm", "MsNistRhMde",
    "MsChaincodeTrRatio", "MsChaincodeTrP", "MsChaincodeTrHolm", "MsChaincodeTrMde",
    "MsChaincodeRhRatio", "MsChaincodeRhP", "MsChaincodeRhHolm", "MsChaincodeRhMde",
    "MsBabbushTrRatio", "MsBabbushTrP", "MsBabbushTrHolm", "MsBabbushTrMde",
    "MsBabbushRhRatio", "MsBabbushRhP", "MsBabbushRhHolm", "MsBabbushRhMde",
    "MsBipTrRatio", "MsBipTrP", "MsBipTrHolm", "MsBipTrMde",
    "MsBipRhRatio", "MsBipRhP", "MsBipRhHolm", "MsBipRhMde",
    "MsJointTrRatio", "MsJointTrLo", "MsJointTrHi", "MsJointTrP", "MsJointTrMde",
    "MsJointTrHolmThirteen", "MsJointTrHacRatio", "MsJointTrHacP", "MsJointTrPreBtc", "MsJointTrPostBtc",
    "MsJointRhRatio", "MsJointRhLo", "MsJointRhHi", "MsJointRhP",
    "PbJointTrN", "PbJointTrCount", "PbTrN", "PbTrBipCount",
    "RbJointTrFixedRatio", "RbJointTrPriceRatio", "RbJointTrDropTenRatio",
    "ScSigCount", "ScCells", "ScVinSigCount",
    "ScNistRhVinRatio", "ScNistRhVinP", "ScBabbushRhVinRatio", "ScBabbushRhVinP",
    "ScBipRhVinRatio", "ScBipRhVinP", "ScBipTrVinRatio", "ScBipTrVinP",
    "ExFocusBtc", "ExFocusTxs", "ExFocusMonths", "ExBaseBtc", "ExBaseTxs", "ExBaseMonths",
    "ExFocusPerMonthBtc", "ExBasePerMonthBtc", "ExBaseStockAvgBtc", "ExFocusStockAvgBtc",
    "ExBaseRatePct", "ExFocusRatePct", "ExJanAprRatePct", "ExRateStockRatio",
    "ExFocusToHashShare", "ExBaseToHashShare", "ExFocusDestWpkh", "ExFocusDestTr", "ExBaseDestTr",
    "ExFocusFreshDay", "ExFocusFreshCut", "ExFocusNotFreshDay", "ExBaseFreshDay",
    "ExPeakMonth", "ExPeakBtc", "ExJulShareOfFocus", "ExPeakDestWpkh", "ExPeakFreshDay",
    "ExFocusClustersA", "ExFocusTopThreeA", "ExBaseTopThreeA", "ExFocusTopFiveA", "ExBaseTopFiveA",
    "NfBareOutputs", "NfSegwitSpends", "NfAllCount", "NfTotalBtc", "NfFirstSegwitHeight",
    "NfDecEightSpends", "NfDecNineSpends", "NfDecEightNineSpends",
    "NfSegwitVbytes", "NfBlockEquiv", "NfSegwitBtc", "NfSegwitMedianSats", "NfOpLimit",
    "NfDistinctLocks", "NfDoubleSpentLocks", "NfRepeatSpends", "NfMaxSpendsLock",
    "NfReusedLocks", "NfReusePayments", "NfReuseSats", "NfReuseAfterSpend", "NfBareUnspent",
    "NfDestNonOpret", "NfDestTr", "NfDestTrShare", "NfDestTrValShare", "NfDestWpkhValShare",
    # Section 5: December 1-13 post-cut check
    "PcDecOneExpShare", "PcDecNineExpBtc", "PcDecNineExpMBtc", "PcDecNineExpShare", "PcDecNineDropBtc",
    "PcExpBtc", "PcExpMBtc", "PcExpShare", "PcDropBtc", "PcDropPp", "PcLateDropBtc",
    "PcDormMBtc", "PcDormOfExp", "PcDormDropBtc",
    "PcGeHundredDropBtc", "PcGeHundredShareOfDrop", "PcGeHundredExpOfBand",
    "PcLtOneDropBtc", "PcLtOneShareOfDrop",
    "PcHashDropBtc", "PcHashShareOfDrop",
    "PcShDropBtc", "PcPkhDropBtc", "PcWpkhDropBtc", "PcWshDropBtc",
    "PcTrBtc", "PcTrDropBtc", "PcTrDropPct", "PcTrPreLedgerDropBtc", "PcTrPostLedgerDropBtc",
    "PcPkBtc", "PcPkMBtc", "PcPkDropBtc", "PcPkDropPct", "PcPkRemPct",
    "PcPkCbOutputs", "PcPkCbBtc", "PcPkCbFreshPct", "PcPkCbWshPct", "PcPkCbWpkhPct",
]

FORMATS = [
    ("p2wpkh", "P2WPKH (reused SegWit)", "P2WPKH", "Wpkh", "wpkh"),
    ("p2pk", "P2PK (early public keys)", "P2PK", "Pk", "p2pk"),
    ("p2pkh", "P2PKH (reused legacy)", "P2PKH", "Pkh", "p2pkh"),
    ("p2sh", "P2SH (reused script)", "P2SH", "Sh", "p2sh"),
    ("p2wsh", "P2WSH (reused SegWit script)", "P2WSH", "Wsh", "p2wsh"),
    ("p2tr", "P2TR (Taproot)", "P2TR", "Tr", "p2tr"),
]

SURVIVAL_SERIES = [
    ("P2PK", "P2PK (all)", "P2PK", "p2pk", ">17.6 yr"),
    ("P2WPKH", "P2WPKH", "P2WPKH", "wpkh", "1.95 yr"),
    ("P2PK, no coinbase", "P2PK (no coinbase)", "P2PK no cb", "p2pk_nocb", "0.27 yr"),
    ("P2WSH", "P2WSH", "P2WSH", "p2wsh", "0.49 yr"),
]

MILESTONE_ROWS = [
    ("nist_fips", "p2tr", "NIST (Aug 2024): P2TR", "p2tr", "MsNistTr", False),
    ("nist_fips", "reused_hash", "NIST (Aug 2024): Reused hash", "wpkh", "MsNistRh", False),
    ("chaincode_pq", "p2tr", "Chaincode (May 2025): P2TR", "p2tr", "MsChaincodeTr", False),
    ("chaincode_pq", "reused_hash", "Chaincode (May 2025): Reused hash", "wpkh", "MsChaincodeRh", False),
    ("babbush_2026", "p2tr", "Babbush et al. (Mar 2026): P2TR", "p2tr", "MsBabbushTr", False),
    ("babbush_2026", "reused_hash", "Babbush et al. (Mar 2026): Reused hash", "wpkh", "MsBabbushRh", False),
    ("bip_361_merge", "p2tr", "BIP 361 merge (Apr 2026): P2TR", "p2tr", "MsBipTr", False),
    ("bip_361_merge", "reused_hash", "BIP 361 merge (Apr 2026): Reused hash", "wpkh", "MsBipRh", False),
    ("joint", "p2tr", "Joint Mar–Apr 2026: P2TR", "p2tr", "MsJointTr", True),
    ("joint", "reused_hash", "Joint Mar–Apr 2026: Reused hash", "wpkh", "MsJointRh", True),
]

DROP_FORMATS = [
    ("p2sh", "P2SH (reused script)", "p2sh", "PcShDropBtc"),
    ("p2pkh", "P2PKH (reused legacy)", "p2pkh", "PcPkhDropBtc"),
    ("p2tr", "P2TR (Taproot)", "p2tr", "PcTrDropBtc"),
    ("p2wpkh", "P2WPKH (reused SegWit)", "wpkh", "PcWpkhDropBtc"),
    ("p2wsh", "P2WSH (reused SegWit script)", "p2wsh", "PcWshDropBtc"),
    ("p2pk", "P2PK (early public keys)", "p2pk", "PcPkDropBtc"),
]


def r(x, nd=1):
    """Round half up with Decimal so values match the paper's tables and prose."""
    q = Decimal(1) if nd == 0 else Decimal(10) ** -nd
    val = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    return int(val) if nd == 0 else float(val)


def fmt_dec(x, nd=2):
    """Format Decimal half-up to fixed decimal places with commas."""
    q = Decimal(1) if nd == 0 else Decimal(10) ** -nd
    val = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    return f"{val:,.{nd}f}"


def parse_macros(path):
    raw = dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.+?)\}\s*$", path.read_text(encoding="utf-8"), re.M))
    clean = {}
    for k, v in raw.items():
        clean[k] = v.replace("{,}", ",").replace("$-$", "-").replace("$+$", "+")
    return clean


def num(s):
    return float(str(s).replace(",", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper-repo", default=str(HERE.parents[2] / "pq-exposure-migration"))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    repo = Path(args.paper_repo).resolve()
    out_path = Path(args.out).resolve()

    M = parse_macros(repo / "paper" / "numbers.tex")
    missing = [k for k in MACROS if k not in M]
    assert not missing, f"missing macros in numbers.tex: {missing}"

    F = json.loads((repo / "data" / "figure_data.json").read_text(encoding="utf-8"))["figures"]
    S01 = json.loads((repo / "data" / "stage01_format_survival.json").read_text(encoding="utf-8"))
    S02 = json.loads((repo / "data" / "stage02_p2tr_exits.json").read_text(encoding="utf-8"))
    S03 = json.loads((repo / "data" / "stage03_exposure_series.json").read_text(encoding="utf-8"))
    S04 = json.loads((repo / "data" / "stage04_milestones.json").read_text(encoding="utf-8"))
    S06B = json.loads((repo / "data" / "stage06b_december_postcut.json").read_text(encoding="utf-8"))

    # 1a. Monthly exposed share & dormant share (2009-01 .. 2026-11)
    f1 = F["fig1"]
    months_all = f1["months"]
    assert len(months_all) == int(M["NMonths"]) == 215
    exp_pct = [r(v, 2) for v in f1["share_pct"]]
    dorm_pct = [r(v, 2) for v in f1["dormant_share_pct"]]
    assert f"{exp_pct[-1]:.2f}" == M["ExpShare"]
    assert f"{r(f1['share_pct'][months_all.index('2009-12')], 1):.1f}" == M["ExpShareDecNine"]
    assert f"{r(f1['share_pct'][months_all.index('2023-12')], 1):.1f}" == M["ExpShareDecTwentyThree"]
    i11 = months_all.index("2011-01")
    imin = min(range(i11, len(months_all)), key=lambda i: f1["share_pct"][i])
    assert months_all[imin] == "2021-01" and f"{r(f1['share_pct'][imin], 1):.1f}" == M["ExpShareMin"]
    stock_series = {
        "months": months_all,
        "exposed_pct": exp_pct,
        "dormant_pct": dorm_pct,
        "min_month": months_all[imin],
        "min_pct": r(f1["share_pct"][imin], 1),
    }

    # 1b. Exposed stock by output format on 30 Nov 2026
    i_nov = S03["months"].index("2026-11")
    i_dec23 = S03["months"].index("2023-12")
    s_nov = S03["exposed_at_rest_sats"]["S"][i_nov]
    assert fmt_dec(Decimal(s_nov) / Decimal(10**8), 0) == M["ExpBtc"]
    assert fmt_dec(Decimal(s_nov) / Decimal(10**14), 2) == M["ExpMBtc"]

    stock_formats = []
    hash_exp_sats = 0
    for key, label, short, mnm, kind in FORMATS:
        bt = S03["by_type_sats"][key]
        e_sats = bt["exposed"][i_nov]
        u_sats = bt["unspent"][i_nov]
        if key in ("p2pkh", "p2wpkh", "p2sh", "p2wsh"):
            hash_exp_sats += e_sats
        mbtc = r(Decimal(e_sats) / Decimal(10**14), 2)
        btc_i = r(Decimal(e_sats) / Decimal(10**8), 0)
        sh_exp = r(Decimal(100 * e_sats) / Decimal(s_nov), 1)
        sh_type = r(Decimal(100 * e_sats) / Decimal(u_sats), 1)
        assert fmt_dec(Decimal(e_sats) / Decimal(10**14), 2) == M[f"Exp{mnm}MBtc"], key
        assert fmt_dec(Decimal(e_sats) / Decimal(10**8), 0) == M[f"Exp{mnm}Btc"], key
        assert f"{sh_exp:.1f}" == M[f"Exp{mnm}OfExp"], key
        assert f"{sh_type:.1f}" == M[f"Exp{mnm}OfType"], key
        stock_formats.append({
            "id": key, "label": label, "short": short, "kind": kind,
            "mbtc": mbtc, "btc": btc_i, "share_of_exp": sh_exp, "share_of_type": sh_type,
        })
    assert fmt_dec(Decimal(hash_exp_sats) / Decimal(10**14), 2) == M["ExpHashMBtc"]
    assert f"{r(Decimal(100 * hash_exp_sats) / Decimal(s_nov), 1):.1f}" == M["ExpHashOfExp"]

    # 2a. Monthly flows 2024-01..2026-11 (in-place R vs dormant spends X_dormant)
    i24 = S03["months"].index("2024-01")
    flow_months = S03["months"][i24 : i_nov + 1]
    assert len(flow_months) == int(M["FlowMonths"]) == 35
    c_tot = sum(S03["exposed_at_rest_sats"]["C"][i24 : i_nov + 1])
    r_tot = sum(S03["exposed_at_rest_sats"]["R"][i24 : i_nov + 1])
    x_tot = sum(S03["exposed_at_rest_sats"]["X"][i24 : i_nov + 1])
    x_dorm_tot = sum(S03["dormant_sats"]["X_dormant"][i24 : i_nov + 1])
    r_dorm_tot = sum(S03["dormant_sats"]["R_dormant"][i24 : i_nov + 1])
    net_sats = c_tot + r_tot - x_tot
    assert net_sats == S03["exposed_at_rest_sats"]["S"][i_nov] - S03["exposed_at_rest_sats"]["S"][i_dec23]
    assert fmt_dec(Decimal(c_tot) / Decimal(10**8), 0) == M["FlowCBtc"]
    assert fmt_dec(Decimal(r_tot) / Decimal(10**8), 0) == M["FlowRBtc"]
    assert fmt_dec(Decimal(x_tot) / Decimal(10**8), 0) == M["FlowXBtc"]
    assert fmt_dec(Decimal(net_sats) / Decimal(10**8), 0) == M["FlowNetBtc"]
    assert fmt_dec(Decimal(x_tot - c_tot) / Decimal(10**14), 2) == M["FlowXMinusCMBtc"]
    assert fmt_dec(Decimal(r_tot) / Decimal(10**14), 2) == M["FlowRMBtc"]
    assert fmt_dec(Decimal(x_dorm_tot) / Decimal(10**14), 2) == M["FlowXDormMBtc"]
    assert fmt_dec(Decimal(r_dorm_tot) / Decimal(10**14), 2) == M["FlowRDormMBtc"]
    assert fmt_dec(Decimal(net_sats) / Decimal(10**14), 2) == M["ExpChgMBtc"]

    f2 = F["fig2"]
    f2_i24 = f2["months"].index("2024-01")
    assert f2["months"][f2_i24:] == flow_months
    flows_monthly = {
        "months": flow_months,
        "r_kbtc": [r(v, 1) for v in f2["R_kbtc"][f2_i24:]],
        "x_dormant_kbtc": [r(v, 1) for v in f2["X_dormant_kbtc"][f2_i24:]],
    }

    # 2b. Exposed stock shift by format: Dec 2023 -> Nov 2026
    format_shift = []
    for key, label, short, mnm, kind in FORMATS:
        bt = S03["by_type_sats"][key]
        dec23 = Decimal(bt["exposed"][i_dec23]) / Decimal(10**14)
        nov26 = Decimal(bt["exposed"][i_nov]) / Decimal(10**14)
        diff = nov26 - dec23
        assert fmt_dec(diff, 2) == M[f"ExpChg{mnm}MBtc"], key
        format_shift.append({
            "id": key, "label": short, "full_label": label, "kind": kind,
            "dec23_mbtc": r(dec23, 2), "nov26_mbtc": r(nov26, 2), "diff_mbtc": r(diff, 2),
        })

    # 3a. Conditional survival after a first dormant year (0..8.0 years quarterly, 33 grid points)
    f3 = F["fig3"]
    curves_raw = f3["curves_conditional_1y"]
    years_grid = [p[0] for p in curves_raw["P2PK"] if p[0] <= 8.0]
    assert len(years_grid) == 33 and years_grid[0] == 0.0 and years_grid[-1] == 8.0
    survival_series = []
    for src_key, label, end_label, kind, hl in SURVIVAL_SERIES:
        pts = curves_raw[src_key]
        sub = [p for p in pts if p[0] <= 8.0]
        assert [p[0] for p in sub] == years_grid, src_key
        survival_series.append({
            "id": kind, "label": label, "end_label": end_label, "kind": kind, "half_life": hl,
            "pct": [r(100.0 * p[1], 1) for p in sub],
        })
    p_all = S01["pooled_all_outputs"]
    p_ncb = S01["pooled_non_coinbase"]
    assert f"{r(p_all['p2pkh']['conditional_1y_value_weighted']['half_life_years'], 2):.2f}" == M["CondHalfPkh"]
    assert f"{r(p_all['p2wpkh']['conditional_1y_value_weighted']['half_life_years'], 2):.2f}" == M["CondHalfWpkh"]
    assert f"{r(p_all['p2wsh']['conditional_1y_value_weighted']['half_life_years'], 2):.2f}" == M["CondHalfWsh"]
    assert f"{r(p_all['p2sh']['conditional_1y_value_weighted']['half_life_years'], 2):.2f}" == M["CondHalfSh"]
    assert f"{r(p_all['p2tr']['conditional_1y_value_weighted']['half_life_years'], 2):.2f}" == M["CondHalfTr"]
    assert f"{r(p_ncb['p2pk']['conditional_1y_value_weighted']['half_life_years'], 2):.2f}" == M["CondHalfPkNoCb"]
    assert f"{r(100.0 * p_all['p2wpkh']['conditional_1y_value_weighted']['survival']['5y'], 1):.1f}" == M["CondFiveWpkh"]
    assert f"{r(100.0 * p_all['p2pkh']['conditional_1y_value_weighted']['survival']['5y'], 1):.1f}" == M["CondFivePkh"]
    assert f"{r(100.0 * p_all['p2pkh']['conditional_1y_value_weighted']['survival']['10y'], 1):.1f}" == M["CondTenPkh"]
    assert f"{r(100.0 * p_all['p2pk']['conditional_1y_value_weighted']['survival']['10y'], 1):.1f}" == M["CondTenPk"]
    survival = {"years": years_grid, "series": survival_series}

    # 3b. SegWit transaction share vs pre-SegWit supply share (2015-01..2026-11)
    assert f"{r(f3['segwit_tx_share_pct'][-1], 1):.1f}" == M["SwLatestShare"]
    assert f"{r(f3['legacy_supply_share_pct'][-1], 2):.2f}" == M["PreSegwitShare"]
    segwit_gap = {
        "months": f3["months"],
        "segwit_tx_pct": [r(v, 1) for v in f3["segwit_tx_share_pct"]],
        "pre_segwit_supply_pct": [r(v, 1) for v in f3["legacy_supply_share_pct"]],
    }

    # 4a. Milestone DiD protective outflow ratios (forest plot, 10 estimable rows)
    f4 = F["fig4"]
    milestones = []
    for ms_key, cls_key, label, kind, mpre, is_joint in MILESTONE_ROWS:
        fk = f"{ms_key}|{cls_key}"
        v = f4[fk]
        assert v["estimable"] is True, fk
        src_obj = S04["joint_babbush_bip361"][cls_key] if is_joint else S04["primary"][ms_key][cls_key]
        ppml = src_obj["ppml_fee"] if is_joint else src_obj["main"]["ppml_fee"]
        ratio = r(v["ratio"], 2)
        lo = r(v["ci"][0], 2)
        hi = r(v["ci"][1], 2)
        mde_pct = r(100.0 * v["mde"], 0)
        assert f"{ratio:.2f}" == M[f"{mpre}Ratio"], fk
        assert f"{ppml['p']:#.2g}".rstrip(".") == M[f"{mpre}P"], fk
        if not is_joint:
            assert f"{v['holm_p']:#.2g}".rstrip(".") == M[f"{mpre}Holm"] or (v["holm_p"] >= 0.995 and M[f"{mpre}Holm"] == "1.0"), fk
            assert fmt_dec(Decimal(100) * Decimal(str(v["mde"])), 0) == M[f"{mpre}Mde"], fk
        else:
            assert f"{lo:.2f}" == M[f"{mpre}Lo"] and f"{hi:.2f}" == M[f"{mpre}Hi"], fk
            if cls_key == "p2tr":
                assert fmt_dec(Decimal(100) * Decimal(str(v["mde"])), 0) == M["MsJointTrMde"]
        milestones.append({
            "id": fk, "label": label, "kind": kind, "joint": is_joint,
            "ratio": ratio, "ci_lo": lo, "ci_hi": hi,
            "p_str": M[f"{mpre}P"],
            "holm_str": M[f"{mpre}Holm"] if not is_joint else "—",
            "mde_pct": mde_pct,
        })

    # 4b. Dormant P2TR exits: where the value went (baseline vs post-merge)
    p2tr_exits = []
    for skey, label, mpre in (
        ("baseline_2024_01_2026_04", "Before merge (Jan 2024 – Apr 2026)", "ExBase"),
        ("focus_2026_05_2026_11", "After merge (May – Nov 2026)", "ExFocus"),
    ):
        obj = S02[skey]
        tot = Decimal(str(obj["dormant_p2tr_btc"]))
        fresh = Decimal(str(obj["fresh_key_test"]["fresh_as_of_spend_day_btc"]))
        to_hash = Decimal(str(obj["fresh_key_test"]["to_hash_type_btc"]))
        reused_hash = to_hash - fresh
        p2tr_dest = Decimal(str(obj["destination_btc_value_weighted"]["p2tr"]))
        assert abs((fresh + reused_hash + p2tr_dest) - tot) < Decimal("1.0"), skey
        assert fmt_dec(tot, 0) == M[f"{mpre}Btc"], skey
        assert f"{r(Decimal(100) * to_hash / tot, 1):.1f}" == M[f"{mpre}ToHashShare"], skey
        assert f"{r(Decimal(100) * fresh / to_hash, 1):.1f}" == M[f"{mpre}FreshDay"], skey
        p2tr_exits.append({
            "label": label,
            "total_btc": r(tot, 0),
            "fresh_hash_btc": r(fresh, 0),
            "reused_hash_btc": r(reused_hash, 0),
            "p2tr_btc": r(p2tr_dest, 0),
            "to_hash_pct": r(Decimal(100) * to_hash / tot, 1),
            "fresh_of_hash_pct": r(Decimal(100) * fresh / to_hash, 1),
        })

    # 5a. December 1-13 post-cut daily checkpoints (30 Nov .. 13 Dec)
    dc = S06B["daily_checkpoints"]
    pc_days = sorted(dc.keys())
    assert pc_days[0] == "2026-11-30" and pc_days[-1] == "2026-12-13" and len(pc_days) == 14
    postcut_daily = {
        "days": pc_days,
        "exposed_share_pct": [r(100.0 * dc[d]["totals"]["exposed_share"], 2) for d in pc_days],
        "exposed_mbtc": [r(dc[d]["totals"]["exposed_btc"] / 1e6, 2) for d in pc_days],
        "dormant_mbtc": [r(dc[d]["totals"]["dormant_exposed_btc"] / 1e6, 2) for d in pc_days],
    }
    assert f"{postcut_daily['exposed_share_pct'][0]:.2f}" == M["ExpShare"]
    assert f"{postcut_daily['exposed_share_pct'][1]:.2f}" == M["PcDecOneExpShare"]
    assert f"{postcut_daily['exposed_share_pct'][pc_days.index('2026-12-09')]:.2f}" == M["PcDecNineExpShare"]
    assert f"{postcut_daily['exposed_share_pct'][-1]:.2f}" == M["PcExpShare"]
    assert fmt_dec(Decimal(dc["2026-12-13"]["totals"]["exposed_sats"]) / Decimal(10**8), 0) == M["PcExpBtc"]
    assert f"{postcut_daily['dormant_mbtc'][-1]:.2f}" == M["PcDormMBtc"]

    # 5b. December drop breakdown by format (30 Nov -> 13 Dec)
    d13 = S06B["deltas"]["nov30_to_dec13"]
    total_drop_sats = -d13["exposed_change_sats"]
    assert fmt_dec(Decimal(total_drop_sats) / Decimal(10**8), 0) == M["PcDropBtc"]
    hash_drop_sats = sum(-d13["by_type_exposed_change_sats"][k] for k in ("p2sh", "p2pkh", "p2wpkh", "p2wsh"))
    assert fmt_dec(Decimal(hash_drop_sats) / Decimal(10**8), 0) == M["PcHashDropBtc"]
    assert f"{r(Decimal(100 * hash_drop_sats) / Decimal(total_drop_sats), 1):.1f}" == M["PcHashShareOfDrop"]
    ge100_drop_sats = -d13["by_value_band_exposed_change_sats"]["ge_100btc"]
    assert fmt_dec(Decimal(ge100_drop_sats) / Decimal(10**8), 0) == M["PcGeHundredDropBtc"]
    assert f"{r(Decimal(100 * ge100_drop_sats) / Decimal(total_drop_sats), 1):.1f}" == M["PcGeHundredShareOfDrop"]

    postcut_drop_by_format = []
    for key, label, kind, mname in DROP_FORMATS:
        dsats = -d13["by_type_exposed_change_sats"][key]
        dbtc = r(Decimal(dsats) / Decimal(10**8), 0)
        share = r(Decimal(100 * dsats) / Decimal(total_drop_sats), 1)
        assert fmt_dec(Decimal(dsats) / Decimal(10**8), 0) == M[mname], key
        postcut_drop_by_format.append({
            "id": key, "label": label, "kind": kind, "drop_btc": dbtc, "share_of_drop_pct": share,
        })

    out = {
        "source": "github.com/bitcoindatalabs/pq-exposure-migration (data/*.json, paper/numbers.tex)",
        "pin_tip": int(num(M["PinTip"])),
        "data_to": M["PinDate"],
        "postcut_tip": int(num(M["PcTip"])),
        "postcut_to": M["PcDate"],
        "numbers": {k: M[k] for k in MACROS},
        "stock_series": stock_series,
        "stock_formats": stock_formats,
        "flows_monthly": flows_monthly,
        "format_shift": format_shift,
        "survival": survival,
        "segwit_gap": segwit_gap,
        "milestones": milestones,
        "p2tr_exits": p2tr_exits,
        "postcut_daily": postcut_daily,
        "postcut_drop_by_format": postcut_drop_by_format,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out_path} ({out_path.stat().st_size:,} bytes); all assertions against numbers.tex passed")


if __name__ == "__main__":
    main()
