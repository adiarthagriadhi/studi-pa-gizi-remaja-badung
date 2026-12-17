"""Analisis E1 bingkai ulang: keterbatasan waktu belajar, segmen hari dan jenis kelamin.

Mengikuti rencana yang dikunci 17 Des 2026: dokumen/rencana-analisis-e1-waktu-belajar.md (commit 4350e9e).
Masukan: dataset publik E2 (Mendeley Data, doi:10.17632/f2mvjrf32w.1), e2_dataset.csv
(SHA-256 8cccfe84aaed1ff264f050455991d1de548dc16c9fdd59d0757293c06be2d31e). Data per siswa tidak di-commit.
Keluaran: hasil/waktu_belajar/ (tabel agregat + results.json), tanpa baris per siswa.

Jalankan:  python3 kode/analisis_waktu_belajar.py data/e2/e2_dataset.csv [primer|laten|semua]
Tahap "primer" = H1, H2a–c, sensitivitas; tahap "laten" = P3, P4. Hasil digabung di results.json.
"""
import hashlib
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.miscmodels.ordinal_model import OrderedModel
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings("ignore")
SEED = 20261217
SESOI = 0.15
SHA = "8cccfe84aaed1ff264f050455991d1de548dc16c9fdd59d0757293c06be2d31e"
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "data/e2/e2_dataset.csv")
STAGE = sys.argv[2] if len(sys.argv) > 2 else "semua"
OUT = Path(__file__).resolve().parent.parent / "hasil" / "waktu_belajar"
OUT.mkdir(parents=True, exist_ok=True)

sha = hashlib.sha256(SRC.read_bytes()).hexdigest()
assert sha == SHA, f"dataset tidak sama dengan versi Mendeley ({sha})"
d = pd.read_csv(SRC)
assert len(d) == 1898
RJ = Path(__file__).resolve().parent.parent / "hasil" / "waktu_belajar" / "results.json"
R = json.loads(RJ.read_text()) if RJ.exists() else {}
R.update({"dataset_sha256": sha, "n": len(d), "seed": SEED, "sesoi": SESOI})


def save():
    RJ.write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")

d["T"] = d["barrier_no_time"].astype(int)
d["girl"] = (d["sex"] == "girl").astype(int)
d["grade"] = d["grade"].astype(str)
d["area"] = pd.Categorical(d["area"], ["urban", "suburban", "rural"])
ITEMS = {"pa_school_outside_pe": 0, "pa_after_school": 1, "pa_evenings": 1, "pa_weekend": 1}
OUTI = [k for k, v in ITEMS.items() if v == 1]
d["out_mean"] = d[OUTI].mean(axis=1)
R["missing_segment_items"] = int(d[list(ITEMS)].isna().sum().sum())


def long(df, items=ITEMS):
    x = df.reset_index().rename(columns={"index": "sid"})
    L = x.melt(id_vars=["sid", "T", "girl", "grade", "area", "barrier_no_facilities", "barrier_illness_injury",
                        "barrier_dislike_sport"], value_vars=list(items), var_name="item", value_name="y")
    L["out"] = L["item"].map(items)
    return L.dropna(subset=["y"])


def mixed(formula, L):
    m = smf.mixedlm(formula, L, groups=L["sid"]).fit(reml=True)
    return m


def coef(m, name, level=0.95):
    b = m.params[name]
    se = m.bse[name]
    z = stats.norm.ppf(1 - (1 - level) / 2)
    return {"b": float(b), "se": float(se), "ci_low": float(b - z * se), "ci_high": float(b + z * se),
            "p": float(2 * stats.norm.sf(abs(b / se)))}


def tost(m, name):
    c90 = coef(m, name, 0.90)
    b, se = c90["b"], c90["se"]
    p_low = stats.norm.sf((b + SESOI) / se)   # H0: b <= -SESOI
    p_high = stats.norm.cdf((b - SESOI) / se)  # H0: b >= SESOI
    return {"ci90_low": c90["ci_low"], "ci90_high": c90["ci_high"], "p_tost": float(max(p_low, p_high)),
            "equivalent": bool(max(p_low, p_high) < 0.05)}


L = long(d)
COV = " + C(grade) + C(area)"
PRIMER = STAGE in ("primer", "semua")
LATEN = STAGE in ("laten", "semua")
if PRIMER:
    # ------------------------------------------------------------------ H1
    res = {}
    for layer, cov in [("overall", ""), ("adjusted", " + girl" + COV)]:
        m = mixed("y ~ C(item) + T + T:out" + cov, L)
        res[layer] = {"interaction_out_minus_in": coef(m, "T:out"), "in_school_effect": coef(m, "T"),
                      "in_school_tost": tost(m, "T")}
        # efek luar sekolah = T + T:out
        v = m.cov_params().loc[["T", "T:out"], ["T", "T:out"]].values
        b = m.params["T"] + m.params["T:out"]
        se = float(np.sqrt(v.sum()))
        res[layer]["out_school_effect"] = {"b": float(b), "se": se, "ci_low": float(b - 1.96 * se),
                                           "ci_high": float(b + 1.96 * se), "p": float(2 * stats.norm.sf(abs(b / se)))}
    R["H1"] = res

    # ------------------------------------------------------------------ H2a
    res = {}
    for layer, cov in [("overall", ""), ("adjusted", COV)]:
        m = mixed("y ~ C(item) + girl + girl:out" + cov, L)
        res[layer] = {"interaction_out_minus_in": coef(m, "girl:out"), "in_school_girl": coef(m, "girl")}
    R["H2a"] = res


    # ------------------------------------------------------------------ H2b
    DUM = pd.get_dummies(d[["grade", "area"]], drop_first=True).astype(float).values


    def design(cov, with_T, idx=None):
        cols = [np.ones(len(d)), d["girl"].values.astype(float)]
        if with_T:
            cols.append(d["T"].values.astype(float))
        X = np.column_stack(cols + ([DUM] if cov else []))
        return X if idx is None else X[idx]


    def girl_b(idx, cov, with_T):
        X = design(cov, with_T, idx)
        y = d["out_mean"].values if idx is None else d["out_mean"].values[idx]
        return np.linalg.lstsq(X, y, rcond=None)[0][1]


    rng = np.random.default_rng(SEED)
    res = {}
    for layer, cov in [("overall", ""), ("adjusted", COV)]:
        b0, b1 = girl_b(None, cov, False), girl_b(None, cov, True)
        # cek: sama dengan statsmodels
        assert abs(b0 - smf.ols("out_mean ~ girl" + cov, d).fit().params["girl"]) < 1e-8
        red = b0 - b1  # b0 < 0; pengecilan selisih = b1 - b0 > 0 bila T menjelaskan sebagian
        boots = []
        g_idx = [np.flatnonzero(d["girl"] == g) for g in (0, 1)]
        for _ in range(2000):
            idx = np.concatenate([rng.choice(ix, len(ix), replace=True) for ix in g_idx])
            boots.append(girl_b(idx, cov, False) - girl_b(idx, cov, True))
        boots = np.array(boots)
        p = float(min(1.0, 2 * min((boots <= 0).mean(), (boots >= 0).mean())))
        res[layer] = {"girl_b_without_T": float(b0), "girl_b_with_T": float(b1),
                      "attenuation": float(b1 - b0), "attenuation_ci_low": float(-np.percentile(boots, 97.5)),
                      "attenuation_ci_high": float(-np.percentile(boots, 2.5)),
                      "attenuation_pct_of_gap": float(100 * (b1 - b0) / abs(b0)), "p_boot": p}
    R["H2b"] = res

    # ------------------------------------------------------------------ Holm (model disesuaikan)
    p3 = [R["H1"]["adjusted"]["interaction_out_minus_in"]["p"], R["H2a"]["adjusted"]["interaction_out_minus_in"]["p"],
          R["H2b"]["adjusted"]["p_boot"]]
    R["holm_primary"] = dict(zip(["H1", "H2a", "H2b"], [float(x) for x in multipletests(p3, method="holm")[1]]))
    h1 = R["H1"]["adjusted"]
    R["H1_supported"] = bool(h1["interaction_out_minus_in"]["b"] < 0 and R["holm_primary"]["H1"] < 0.05
                             and h1["in_school_tost"]["equivalent"])

    # ------------------------------------------------------------------ H2c (sekunder)
    Lo = L[L["out"] == 1]
    m = mixed("y ~ C(item) + T * girl" + COV, Lo)
    v = m.cov_params().loc[["T", "T:girl"], ["T", "T:girl"]].values
    bg = m.params["T"] + m.params["T:girl"]
    seg = float(np.sqrt(v.sum()))
    R["H2c"] = {"interaction_T_x_girl": coef(m, "T:girl"), "T_effect_boys": coef(m, "T"),
                "T_effect_girls": {"b": float(bg), "se": seg, "ci_low": float(bg - 1.96 * seg),
                                   "ci_high": float(bg + 1.96 * seg), "p": float(2 * stats.norm.sf(abs(bg / seg)))}}

    # ------------------------------------------------------------------ sensitivitas
    S = {}
    # 1 ordinal per item
    S["ordinal_per_item"] = {}
    for it in ITEMS:
        x = d[[it, "T", "girl", "grade", "area"]].dropna().copy()
        X = pd.get_dummies(x[["T", "girl", "grade", "area"]], columns=["grade", "area"], drop_first=True).astype(float)
        r = OrderedModel(x[it].astype(int), X, distr="logit").fit(method="bfgs", disp=False)
        S["ordinal_per_item"][it] = {"log_or_T": float(r.params["T"]), "se": float(r.bse["T"]), "p": float(r.pvalues["T"])}
    # 2 per item luar sekolah vs di sekolah
    rows = {}
    for it in OUTI:
        Li = long(d, {"pa_school_outside_pe": 0, it: 1})
        rows[it] = coef(mixed("y ~ out + T + T:out + girl" + COV, Li), "T:out")
    ph = multipletests([rows[k]["p"] for k in OUTI], method="holm")[1]
    for k, p in zip(OUTI, ph):
        rows[k]["p_holm"] = float(p)
    S["per_out_item"] = rows
    # 3 hambatan lain sebagai kovariat
    S["other_barriers"] = coef(mixed("y ~ C(item) + T + T:out + girl" + COV +
                                     " + barrier_no_facilities + barrier_illness_injury + barrier_dislike_sport", L), "T:out")
    # 4 tanpa siswa yang mencentang keempat hambatan utama
    all4 = (d[["barrier_no_time", "barrier_no_facilities", "barrier_illness_injury", "barrier_dislike_sport"]].sum(axis=1) == 4)
    S["n_all_four_barriers"] = int(all4.sum())
    S["exclude_all_four"] = coef(mixed("y ~ C(item) + T + T:out + girl" + COV, long(d[~all4])), "T:out")
    # 5 per wilayah
    S["per_area"] = {a: coef(mixed("y ~ C(item) + T + T:out + girl + C(grade)", L[L["area"] == a]), "T:out")
                     for a in ["urban", "suburban", "rural"]}
    # 7 OLS dengan galat baku berklaster siswa
    o = smf.ols("y ~ C(item) + T + T:out + girl" + COV, L).fit(cov_type="cluster", cov_kwds={"groups": L["sid"]})
    S["ols_cluster_student"] = coef(o, "T:out")
    S["school_random_effect"] = "tidak dapat dijalankan: dataset E2 tidak memuat kode sekolah"
    R["sensitivity"] = S

    # ------------------------------------------------------------------ deskriptif segmen
    desc = d.groupby(["sex", "T"])[list(ITEMS)].agg(["mean", "std", "count"])
    desc.columns = [f"{a}_{b}" for a, b in desc.columns]
    desc = desc.reset_index().rename(columns={"T": "barrier_no_time"})
    desc.round(4).to_csv(OUT / "segmen_menurut_jk_hambatan.csv", index=False)
    R["prevalence_no_time"] = {"total": float(d["T"].mean()), "girls": float(d.loc[d.girl == 1, "T"].mean()),
                               "boys": float(d.loc[d.girl == 0, "T"].mean())}
    R["segment_corr"] = {f"{a}~{b}": float(d[a].corr(d[b])) for i, a in enumerate(ITEMS) for b in list(ITEMS)[i + 1:]}



    save()

# ------------------------------------------------------------------ P3 / P4: kelas laten Bernoulli (EM)
def lca(X, k, starts=50, iters=500, tol=1e-6, rng=None):
    X = np.asarray(X, float)
    M = ~np.isnan(X)
    Xz = np.nan_to_num(X)
    n, j = X.shape
    best = None
    for _ in range(starts):
        pi = rng.dirichlet(np.ones(k))
        th = rng.uniform(0.2, 0.8, (k, j))
        ll_old = -np.inf
        for _ in range(iters):
            lth, l1th = np.log(th), np.log(1 - th)
            lp = np.log(pi) + (Xz * M) @ lth.T + ((1 - Xz) * M) @ l1th.T
            mx = lp.max(1, keepdims=True)
            ll = float((mx[:, 0] + np.log(np.exp(lp - mx).sum(1))).sum())
            post = np.exp(lp - mx)
            post /= post.sum(1, keepdims=True)
            pi = post.mean(0)
            th = np.clip(((post.T @ (Xz * M)) + 1e-6) / (post.T @ M + 2e-6), 1e-4, 1 - 1e-4)
            if ll - ll_old < tol:
                break
            ll_old = ll
        if best is None or ll > best["ll"]:
            best = {"ll": ll, "pi": pi, "theta": th, "post": post}
    npar = (k - 1) + k * j
    ent = 1 - (-(best["post"] * np.log(best["post"] + 1e-12)).sum()) / (n * np.log(k)) if k > 1 else 1.0
    best.update({"k": k, "bic": -2 * best["ll"] + npar * np.log(n), "entropy": float(ent)})
    return best


def lca_report(X, cols, ks, tag):
    rng = np.random.default_rng(SEED)
    fits = [lca(X, k, rng=rng) for k in ks]
    fitrows = [{"k": f["k"], "loglik": f["ll"], "bic": f["bic"], "entropy": f["entropy"],
                "min_class_pct": float(100 * f["pi"].min())} for f in fits]
    ok = [f for f in fits if (f["k"] == 1 or (f["entropy"] >= 0.7 and f["pi"].min() >= 0.05))]
    pick = min(ok, key=lambda f: f["bic"])
    pd.DataFrame(fitrows).round(4).to_csv(OUT / f"{tag}_fit.csv", index=False)
    th = pd.DataFrame(pick["theta"], columns=cols)
    th.insert(0, "class_pct", 100 * pick["pi"])
    th.insert(0, "class", range(1, pick["k"] + 1))
    th.round(4).to_csv(OUT / f"{tag}_profiles.csv", index=False)
    cls = pick["post"].argmax(1) + 1
    rel = {}
    for v in ["sex", "barrier_no_time", "area"]:
        tab = pd.crosstab(d.loc[X.index, v], cls)
        chi, p, _, _ = stats.chi2_contingency(tab)
        pct = pd.crosstab(d.loc[X.index, v], cls, normalize="index").mul(100).round(1)
        pct.to_csv(OUT / f"{tag}_class_by_{v}.csv")
        rel[v] = {"chi2": float(chi), "p": float(p)}
    return {"fit": fitrows, "chosen_k": pick["k"], "class_pct": [float(x) for x in 100 * pick["pi"]],
            "entropy": pick["entropy"], "relations": rel}


if LATEN:
    PA1 = ["pa1_walking", "pa1_running", "pa1_football", "pa1_volleyball", "pa1_basketball", "pa1_swimming",
           "pa1_gymnastics_aerobics", "pa1_pencak_silat", "pa1_cycling", "pa1_other"]
    XA = (d[PA1] >= 2).astype(float).where(d[PA1].notna())
    R["P3_activity_profiles"] = lca_report(XA, PA1, range(1, 7), "p3_lca")

    FD = {0: 0.0, 1: 2 / 30, 2: 1.5 / 7, 3: 3.5 / 7, 4: 1.0, 5: 2.0}
    day = lambda f: d[f"ffq_{f}_freq"].map(FD) * d[f"ffq_{f}_portion"]
    veg = day("vegetables_cabbage_carrot") + day("spinach") + day("water_spinach")
    fruit = day("banana") * 1 + day("mango") * 2 + day("orange") * 0.5
    wk = lambda f: d[f"ffq_{f}_freq"].map(FD) * 7
    XC = pd.DataFrame({
        "out_active": (d["out_mean"] >= 3).astype(float),
        "types_3plus": ((d[PA1] >= 2).sum(axis=1) >= 3).astype(float),
        "animal_protein_7wk": ((wk("chicken") + wk("fish") + wk("egg")) >= 7).astype(float),
        "ssb_daily": ((d["ffq_sweetened_drinks_freq"] >= 4) | (d["ffq_soft_drinks_freq"] >= 4)).astype(float),
        "fruit_veg_5": ((veg + fruit) >= 5).astype(float),
    })
    R["P4_check_fruit_veg_5_pct"] = float(100 * XC["fruit_veg_5"].mean())  # harus 12,7% (E1 key_numbers)
    R["P4_check_ssb_daily_pct"] = float(100 * XC["ssb_daily"].mean())
    p4 = lca_report(XC, list(XC.columns), range(1, 6), "p4_lca")
    stab = []
    rng = np.random.default_rng(SEED + 1)
    for _ in range(200):
        idx = rng.choice(len(XC), len(XC), replace=True)
        fits = [lca(XC.iloc[idx], k, starts=5, rng=rng) for k in range(1, 6)]
        ok = [f for f in fits if (f["k"] == 1 or (f["entropy"] >= 0.7 and f["pi"].min() >= 0.05))]
        stab.append(min(ok, key=lambda f: f["bic"])["k"])
    p4["bootstrap_chosen_k"] = {str(k): int(v) for k, v in pd.Series(stab).value_counts().sort_index().items()}
    R["P4_lifestyle_clusters"] = p4


    save()

print(json.dumps({k: R.get(k) for k in ["H1", "H2a", "H2b", "holm_primary", "H1_supported", "H2c"]}, indent=1)[:6000])
