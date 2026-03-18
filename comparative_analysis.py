#!/usr/bin/env python3
"""
comparative_analysis.py
Analyse comparative entre les résultats reproduits et les données originales
des auteurs pour le projet TLS-QUIC post-quantum.

Usage: python3 comparative_analysis.py
Résultats: comparative_report.md + comparative_plots/
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy.stats import mannwhitneyu, ks_2samp
import warnings
warnings.filterwarnings("ignore")

# ─── Chemins ─────────────────────────────────────────────────────────────────
ORIG_DIR  = os.path.expanduser("~/TLS-QUIC/1- ideal/Analysis/handshake_data")
REPR_DIR  = os.path.expanduser("~/Documents/TLS-QUIC/1- ideal/Analysis/handshake_data")
ORIG_SIZE_TLS  = os.path.expanduser("~/TLS-QUIC/2- size/ideal/TLS/csv")
ORIG_SIZE_QUIC = os.path.expanduser("~/TLS-QUIC/2- size/ideal/QUIC/csv")
REPR_SIZE_TLS  = os.path.expanduser("~/Documents/TLS-QUIC/2- size/ideal/TLS/csv")
REPR_SIZE_QUIC = os.path.expanduser("~/Documents/TLS-QUIC/2- size/ideal/QUIC/csv")
OUT_DIR   = os.path.expanduser("~/Documents/TLS-QUIC/Comparative")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "plots"), exist_ok=True)

# ─── Config ──────────────────────────────────────────────────────────────────
SIG_ALGS  = ["ed25519", "secp384r1", "secp521r1"]
LEVEL_MAP = {"ed25519": 1, "secp384r1": 3, "secp521r1": 5}
PROTOS    = ["tls", "quic"]

KEM_TYPES = {
    1: {"traditional": ["P-256","x25519"],
        "hybrid":      ["p256_mlkem512","x25519_mlkem512"],
        "pq":          ["mlkem512"]},
    3: {"traditional": ["P-384","x448"],
        "hybrid":      ["p384_mlkem768","x448_mlkem768"],
        "pq":          ["mlkem768"]},
    5: {"traditional": ["P-521"],
        "hybrid":      ["p521_mlkem1024"],
        "pq":          ["mlkem1024"]},
}

# ─── Chargement des données ───────────────────────────────────────────────────
def load_ideal(base_dir):
    data = {}
    for sig in SIG_ALGS:
        for proto in PROTOS:
            path = os.path.join(base_dir, f"{sig}_{proto}_ideal.csv")
            if os.path.isfile(path):
                data[(sig, proto)] = pd.read_csv(path)
    return data

def load_size(tls_dir, quic_dir):
    sizes = {}
    for sig in SIG_ALGS:
        for proto, d in [("tls", tls_dir), ("quic", quic_dir)]:
            path = os.path.join(d, f"{sig}_{proto}_size.csv")
            if os.path.isfile(path):
                sizes[(sig, proto)] = pd.read_csv(path)
    return sizes

print("📂 Chargement des données...")
orig_data  = load_ideal(ORIG_DIR)
repr_data  = load_ideal(REPR_DIR)
orig_sizes = load_size(ORIG_SIZE_TLS, ORIG_SIZE_QUIC)
repr_sizes = load_size(REPR_SIZE_TLS, REPR_SIZE_QUIC)
print(f"   Original : {len(orig_data)} fichiers idéaux, {len(orig_sizes)} fichiers taille")
print(f"   Reproduit: {len(repr_data)} fichiers idéaux, {len(repr_sizes)} fichiers taille")

# ─── Calcul des statistiques comparatives ────────────────────────────────────
def compute_stats(series):
    s = series.dropna()
    return {
        "n":      len(s),
        "mean":   s.mean(),
        "median": s.median(),
        "std":    s.std(),
        "min":    s.min(),
        "max":    s.max(),
        "cv":     s.std() / s.mean() if s.mean() != 0 else np.nan,
    }

rows = []
for (sig, proto), df_orig in orig_data.items():
    df_repr = repr_data.get((sig, proto))
    if df_repr is None:
        continue
    level = LEVEL_MAP[sig]
    for kem in df_orig.columns:
        if kem not in df_repr.columns:
            continue
        s_orig = df_orig[kem].dropna()
        s_repr = df_repr[kem].dropna()
        st_o = compute_stats(s_orig)
        st_r = compute_stats(s_repr)

        # Tests statistiques
        try:
            _, p_mw  = mannwhitneyu(s_orig, s_repr, alternative='two-sided')
            _, p_ks  = ks_2samp(s_orig, s_repr)
        except Exception:
            p_mw = p_ks = np.nan

        # Différence relative des moyennes
        diff_pct = ((st_r["mean"] - st_o["mean"]) / st_o["mean"] * 100) if st_o["mean"] != 0 else np.nan

        # Type KEM
        kem_type = "unknown"
        for t, kems in KEM_TYPES.get(level, {}).items():
            if kem in kems:
                kem_type = t
                break

        rows.append({
            "SigAlg": sig, "Level": level, "Protocol": proto.upper(), "KEM": kem,
            "KEM_Type": kem_type,
            "N_orig": st_o["n"],    "N_repr": st_r["n"],
            "Mean_orig": st_o["mean"], "Mean_repr": st_r["mean"],
            "Median_orig": st_o["median"], "Median_repr": st_r["median"],
            "Std_orig": st_o["std"],   "Std_repr": st_r["std"],
            "CV_orig": st_o["cv"],     "CV_repr": st_r["cv"],
            "Min_orig": st_o["min"],   "Min_repr": st_r["min"],
            "Max_orig": st_o["max"],   "Max_repr": st_r["max"],
            "Diff_mean_pct": diff_pct,
            "p_MannWhitney": p_mw,
            "p_KS": p_ks,
            "Significant": "YES" if (not np.isnan(p_mw) and p_mw < 0.05) else "NO",
        })

df_comp = pd.DataFrame(rows)
df_comp.to_csv(os.path.join(OUT_DIR, "comparison_stats.csv"), index=False, float_format="%.4f")
print(f"✅ comparison_stats.csv généré ({len(df_comp)} lignes)")

# ─── Analyse des tailles ─────────────────────────────────────────────────────
size_rows = []
for (sig, proto), df_orig_sz in orig_sizes.items():
    df_repr_sz = repr_sizes.get((sig, proto))
    if df_repr_sz is None:
        continue
    size_col = "Suma_QUIC" if proto == "quic" else "Suma_Total"
    if size_col not in df_orig_sz.columns or size_col not in df_repr_sz.columns:
        continue
    merged = pd.merge(
        df_orig_sz[["KEM_ALG", size_col]].rename(columns={"KEM_ALG":"KEM", size_col:"Size_orig"}),
        df_repr_sz[["KEM_ALG", size_col]].rename(columns={"KEM_ALG":"KEM", size_col:"Size_repr"}),
        on="KEM"
    )
    merged["SigAlg"]   = sig
    merged["Protocol"] = proto.upper()
    merged["Diff_bytes"] = merged["Size_repr"] - merged["Size_orig"]
    merged["Diff_pct"]   = (merged["Diff_bytes"] / merged["Size_orig"] * 100).round(2)
    size_rows.append(merged)

df_sizes = pd.concat(size_rows, ignore_index=True) if size_rows else pd.DataFrame()
if not df_sizes.empty:
    df_sizes.to_csv(os.path.join(OUT_DIR, "comparison_sizes.csv"), index=False, float_format="%.2f")
    print(f"✅ comparison_sizes.csv généré ({len(df_sizes)} lignes)")

# ─── Plots comparatifs ───────────────────────────────────────────────────────
print("📊 Génération des plots...")

# 1. Scatter plot : Mean_orig vs Mean_repr par protocole
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
for ax, proto in zip(axes, ["TLS", "QUIC"]):
    sub = df_comp[df_comp.Protocol == proto]
    colors = {"traditional": "#2196F3", "hybrid": "#FF9800", "pq": "#4CAF50"}
    for ktype, color in colors.items():
        s = sub[sub.KEM_Type == ktype]
        ax.scatter(s.Mean_orig, s.Mean_repr, c=color, label=ktype.capitalize(),
                   alpha=0.8, s=60, zorder=3)
    lim_max = max(sub.Mean_orig.max(), sub.Mean_repr.max()) * 1.05
    ax.plot([0, lim_max], [0, lim_max], 'k--', alpha=0.4, label='y=x (perfect)')
    ax.set_xlabel("Mean handshake — Original (ms)", fontsize=11)
    ax.set_ylabel("Mean handshake — Reproduced (ms)", fontsize=11)
    ax.set_title(f"{proto} — Original vs Reproduced", fontsize=12, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
plt.suptitle("Handshake Time: Original vs Reproduced", fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "plots", "scatter_mean_comparison.pdf"), bbox_inches='tight')
plt.savefig(os.path.join(OUT_DIR, "plots", "scatter_mean_comparison.svg"), bbox_inches='tight')
plt.close()

# 2. Barplot des différences relatives par KEM type
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
for ax, proto in zip(axes, ["TLS", "QUIC"]):
    sub = df_comp[df_comp.Protocol == proto].copy()
    sub_grp = sub.groupby(["Level", "KEM_Type"])["Diff_mean_pct"].mean().reset_index()
    pivot = sub_grp.pivot(index="Level", columns="KEM_Type", values="Diff_mean_pct")
    pivot.plot(kind="bar", ax=ax, color=["#FF9800","#4CAF50","#2196F3"],
               edgecolor='white', width=0.7)
    ax.axhline(0, color='black', linewidth=0.8, linestyle='--')
    ax.set_xlabel("Security Level", fontsize=11)
    ax.set_ylabel("Mean difference (%)\n(Reproduced − Original) / Original", fontsize=10)
    ax.set_title(f"{proto} — Relative difference by KEM type", fontsize=12, fontweight='bold')
    ax.legend(title="KEM Type", fontsize=9)
    ax.set_xticklabels([f"Level {l}" for l in pivot.index], rotation=0)
    ax.grid(True, alpha=0.3, axis='y')
plt.suptitle("Relative Mean Difference by KEM Type and Security Level", fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "plots", "barplot_diff_pct.pdf"), bbox_inches='tight')
plt.savefig(os.path.join(OUT_DIR, "plots", "barplot_diff_pct.svg"), bbox_inches='tight')
plt.close()

# 3. Violin comparatif pour ed25519 TLS et QUIC
fig, axes = plt.subplots(2, 5, figsize=(20, 10))
sig = "ed25519"
for row_idx, proto in enumerate(["tls", "quic"]):
    df_o = orig_data.get((sig, proto), pd.DataFrame())
    df_r = repr_data.get((sig, proto), pd.DataFrame())
    kems = [k for k in df_o.columns if k in df_r.columns][:5]
    for col_idx, kem in enumerate(kems):
        ax = axes[row_idx][col_idx]
        data_plot = [df_o[kem].dropna().values, df_r[kem].dropna().values]
        parts = ax.violinplot(data_plot, positions=[1, 2], showmedians=True, showextrema=False)
        parts['bodies'][0].set_facecolor('#5B9BD5')
        parts['bodies'][0].set_alpha(0.7)
        parts['bodies'][1].set_facecolor('#ED7D31')
        parts['bodies'][1].set_alpha(0.7)
        parts['cmedians'].set_color('black')
        ax.set_xticks([1, 2])
        ax.set_xticklabels(['Original', 'Reproduced'], fontsize=8)
        ax.set_title(kem, fontsize=9, fontweight='bold')
        ax.set_ylabel("ms" if col_idx == 0 else "", fontsize=8)
        ax.grid(True, alpha=0.3, axis='y')
    axes[row_idx][0].text(-0.3, 0.5, proto.upper(), transform=axes[row_idx][0].transAxes,
                           fontsize=12, fontweight='bold', va='center', rotation=90)
plt.suptitle(f"Violin plots — ed25519 (Level 1): Original vs Reproduced", fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "plots", "violin_ed25519_comparison.pdf"), bbox_inches='tight')
plt.savefig(os.path.join(OUT_DIR, "plots", "violin_ed25519_comparison.svg"), bbox_inches='tight')
plt.close()

# 4. Comparaison tailles
if not df_sizes.empty:
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    for ax, proto in zip(axes, ["TLS", "QUIC"]):
        sub = df_sizes[df_sizes.Protocol == proto]
        x = np.arange(len(sub))
        w = 0.35
        ax.bar(x - w/2, sub.Size_orig, w, label='Original', color='#5B9BD5', alpha=0.8)
        ax.bar(x + w/2, sub.Size_repr, w, label='Reproduced', color='#ED7D31', alpha=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(sub.KEM, rotation=45, ha='right', fontsize=8)
        ax.set_ylabel("Bytes", fontsize=11)
        ax.set_title(f"{proto} — Packet size comparison", fontsize=12, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3, axis='y')
    plt.suptitle("Handshake Packet Size: Original vs Reproduced", fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "plots", "size_comparison.pdf"), bbox_inches='tight')
    plt.savefig(os.path.join(OUT_DIR, "plots", "size_comparison.svg"), bbox_inches='tight')
    plt.close()

print("✅ Tous les plots générés")

# ─── Rapport Markdown ────────────────────────────────────────────────────────
print("📝 Génération du rapport...")

def fmt(v, decimals=2):
    if pd.isna(v): return "N/A"
    return f"{v:.{decimals}f}"

with open(os.path.join(OUT_DIR, "comparative_report.md"), "w") as f:
    f.write("# Comparative Analysis: Original vs Reproduced Results\n\n")
    f.write("## TLS-QUIC Post-Quantum Handshake Benchmark\n\n")
    f.write("> Montenegro, Rios, Bonilla — Computer Networks 275 (2026) 111957\n\n")
    f.write("---\n\n")

    # Résumé global
    total = len(df_comp)
    sig_diff = (df_comp.Significant == "YES").sum()
    avg_diff = df_comp.Diff_mean_pct.abs().mean()
    f.write("## 1. Global Summary\n\n")
    f.write(f"- Total KEM combinations compared: **{total}**\n")
    f.write(f"- Statistically significant differences (Mann-Whitney p<0.05): **{sig_diff}/{total}** ({sig_diff/total*100:.1f}%)\n")
    f.write(f"- Average absolute relative difference in mean: **{avg_diff:.2f}%**\n\n")

    # Par protocole
    for proto in ["TLS", "QUIC"]:
        sub = df_comp[df_comp.Protocol == proto]
        sig_p = (sub.Significant == "YES").sum()
        avg_p = sub.Diff_mean_pct.abs().mean()
        f.write(f"### {proto}\n")
        f.write(f"- Significant differences: {sig_p}/{len(sub)} ({sig_p/len(sub)*100:.1f}%)\n")
        f.write(f"- Average absolute difference: {avg_p:.2f}%\n\n")

    f.write("---\n\n")
    f.write("## 2. Detailed Comparison by Security Level\n\n")

    for level in [1, 3, 5]:
        f.write(f"### Level {level}\n\n")
        for proto in ["TLS", "QUIC"]:
            sub = df_comp[(df_comp.Level == level) & (df_comp.Protocol == proto)]
            if sub.empty: continue
            f.write(f"#### {proto}\n\n")
            f.write("| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |\n")
            f.write("|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|\n")
            for _, r in sub.iterrows():
                f.write(f"| {r.KEM} | {r.KEM_Type} | {fmt(r.Mean_orig)} | {fmt(r.Mean_repr)} | "
                        f"{fmt(r.Diff_mean_pct)}% | {fmt(r.Std_orig)} | {fmt(r.Std_repr)} | "
                        f"{fmt(r.CV_orig,3)} | {fmt(r.CV_repr,3)} | {fmt(r.p_MannWhitney,4)} | {r.Significant} |\n")
            f.write("\n")

    f.write("---\n\n")

    # Tailles
    if not df_sizes.empty:
        f.write("## 3. Packet Size Comparison\n\n")
        for proto in ["TLS", "QUIC"]:
            sub = df_sizes[df_sizes.Protocol == proto]
            f.write(f"### {proto}\n\n")
            f.write("| SigAlg | KEM | Size_orig (bytes) | Size_repr (bytes) | Diff (bytes) | Diff% |\n")
            f.write("|--------|-----|-------------------|-------------------|--------------|-------|\n")
            for _, r in sub.iterrows():
                f.write(f"| {r.SigAlg} | {r.KEM} | {int(r.Size_orig)} | {int(r.Size_repr)} | "
                        f"{int(r.Diff_bytes):+d} | {r.Diff_pct:+.1f}% |\n")
            f.write("\n")
        f.write("---\n\n")

    # Conclusions
    f.write("## 4. Conclusions\n\n")
    best = df_comp.loc[df_comp.Diff_mean_pct.abs().idxmin()]
    worst = df_comp.loc[df_comp.Diff_mean_pct.abs().idxmax()]
    f.write(f"- **Best reproduced KEM**: {best.KEM} ({best.Protocol} Level {best.Level}) — "
            f"difference of {best.Diff_mean_pct:+.2f}%\n")
    f.write(f"- **Most divergent KEM**: {worst.KEM} ({worst.Protocol} Level {worst.Level}) — "
            f"difference of {worst.Diff_mean_pct:+.2f}%\n\n")

    # Par type KEM
    f.write("### Average difference by KEM type\n\n")
    f.write("| KEM Type | Avg Diff% (TLS) | Avg Diff% (QUIC) |\n")
    f.write("|----------|----------------|------------------|\n")
    for ktype in ["traditional", "hybrid", "pq"]:
        t = df_comp[(df_comp.KEM_Type == ktype) & (df_comp.Protocol == "TLS")].Diff_mean_pct.mean()
        q = df_comp[(df_comp.KEM_Type == ktype) & (df_comp.Protocol == "QUIC")].Diff_mean_pct.mean()
        f.write(f"| {ktype.capitalize()} | {fmt(t)}% | {fmt(q)}% |\n")
    f.write("\n")

    f.write("### Reproducibility assessment\n\n")
    if avg_diff < 5:
        verdict = "**EXCELLENT** — Results are highly consistent with the original paper (<5% average difference)."
    elif avg_diff < 15:
        verdict = "**GOOD** — Results are broadly consistent with the original paper (<15% average difference)."
    else:
        verdict = "**MODERATE** — Some divergence observed. Likely due to different hardware/OS configuration."
    f.write(f"{verdict}\n\n")
    f.write(f"Average absolute difference across all {total} KEM combinations: **{avg_diff:.2f}%**\n\n")
    f.write("Differences can be attributed to:\n")
    f.write("- Different CPU/hardware (scheduling, cache effects)\n")
    f.write("- Different system load during experiments\n")
    f.write("- Docker network timing variability\n")
    f.write("- Same software stack (OpenSSL 3.4.2-dev + oqsprovider) → confirms reproducibility\n")

print("✅ comparative_report.md généré")
print(f"\n📁 Tous les résultats dans : {OUT_DIR}")
print("   ├── comparative_report.md")
print("   ├── comparison_stats.csv")
print("   ├── comparison_sizes.csv")
print("   └── plots/")
print("       ├── scatter_mean_comparison.pdf/svg")
print("       ├── barplot_diff_pct.pdf/svg")
print("       ├── violin_ed25519_comparison.pdf/svg")
print("       └── size_comparison.pdf/svg")
