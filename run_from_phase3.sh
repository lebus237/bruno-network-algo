#!/usr/bin/env bash
set -euo pipefail

# Ajouter ~/bin au PATH pour pumba et autres outils utilisateur
export PATH="$HOME/bin:$PATH"

# Forcer la version de l'API Docker (pumba utilise une ancienne version)
export DOCKER_API_VERSION="1.44"

ROOT="/home/bruno/ARTICLE/mldsa-mlkem-tls-quic-performance"

echo "===== RESUME FROM PHASE 3 $(date) ====="

echo ""
echo "=========================================="
echo "📊 PHASE 3: CONVERSION LOGS → CSV"
echo "=========================================="
echo ""

cd "$ROOT/5- pq-signatures"
echo "Converting ML-KEM logs to CSV..."
python3 scripts/parse_my_logs_to_csv.py

cd "$ROOT/6- hqc"
echo "Converting HQC logs to CSV..."
python3 "$ROOT/5- pq-signatures/scripts/parse_my_logs_to_csv.py" --data-dir "$ROOT/6- hqc"
echo "   ✅ CSV HQC générés dans 6- hqc/TLS/csv/ et QUIC/csv/"

echo ""
echo "=========================================="
echo "📈 PHASE 4: GÉNÉRATION DES GRAPHES ML-KEM"
echo "=========================================="
echo ""

cd "$ROOT"
echo "Generating ML-KEM ideal plots (fig1-5)..."
python3 "$ROOT/5- pq-signatures/scripts/plot_pq_signatures.py" \
    --data-dir "$ROOT/5- pq-signatures/" \
    --out-dir "$ROOT/5- pq-signatures/plots/" 2>/dev/null || echo "Plots generation skipped"

echo "Generating ML-KEM Africa plots (fig6-9)..."
python3 "$ROOT/5- pq-signatures/scripts/plot_africa_scenarios.py" \
    --data-dir "$ROOT/5- pq-signatures/" \
    --out-dir "$ROOT/5- pq-signatures/plots/" 2>/dev/null || echo "Africa plots skipped"

echo "Generating ML-KEM violin plots..."
python3 "$ROOT/5- pq-signatures/scripts/plot_violins_phase5.py" 2>/dev/null || echo "Violin plots skipped"

echo ""
echo "=========================================="
echo "📈 PHASE 5: GÉNÉRATION DES GRAPHES HQC"
echo "=========================================="
echo ""

cd "$ROOT/6- hqc"
echo "Generating HQC ideal plots..."
python3 scripts/plot_hqc_ideal.py \
    --data-dir "$ROOT/6- hqc/" \
    --out-dir "$ROOT/6- hqc/plots/" 2>/dev/null || echo "HQC ideal plots skipped"

echo "Generating HQC Africa plots..."
python3 scripts/plot_hqc_africa.py \
    --data-dir "$ROOT/6- hqc/" \
    --out-dir "$ROOT/6- hqc/plots/" 2>/dev/null || echo "HQC Africa plots skipped"

echo "Generating HQC violin plots..."
python3 scripts/plot_violins_phase6.py \
    --data-dir "$ROOT/6- hqc/" 2>/dev/null || echo "HQC violin plots skipped"

echo ""
echo "=========================================="
echo "📋 PHASE 6: ANALYSES STATISTIQUES ML-KEM"
echo "=========================================="
echo ""

cd "$ROOT/5- pq-signatures"
mkdir -p Analysis

echo "Génération analysis_output.txt (conditions idéales)..."
python3 scripts/analysis_pq_signatures.py --data-dir "$ROOT/5- pq-signatures/" > Analysis/analysis_output.txt 2>&1
echo "   ✅ Analysis/analysis_output.txt"

echo "Génération analysis_africa_output.txt (scénarios Afrique)..."
python3 scripts/analysis_africa_scenarios.py --data-dir "$ROOT/5- pq-signatures/" > Analysis/analysis_africa_output.txt 2>&1
echo "   ✅ Analysis/analysis_africa_output.txt"

echo "Génération analysis_ge_output.txt (Gilbert-Elliott)..."
python3 scripts/analysis_ge.py --study1-dir "$ROOT/5- pq-signatures/" --study2-dir "$ROOT/6- hqc/" > Analysis/analysis_ge_output.txt 2>&1
echo "   ✅ Analysis/analysis_ge_output.txt"

echo ""
echo "=========================================="
echo "📋 PHASE 7: ANALYSES STATISTIQUES HQC"
echo "=========================================="
echo ""

cd "$ROOT/6- hqc"
mkdir -p Analysis

echo "Génération analysis_hqc_output.txt (HQC conditions idéales)..."
python3 scripts/analysis_hqc.py --data-dir "$ROOT/6- hqc/" > Analysis/analysis_hqc_output.txt 2>&1
echo "   ✅ Analysis/analysis_hqc_output.txt"

echo "Génération analysis_hqc_africa.txt (HQC scénarios Afrique)..."
python3 scripts/analysis_hqc_africa.py --data-dir "$ROOT/6- hqc/" > Analysis/analysis_hqc_africa.txt 2>&1
echo "   ✅ Analysis/analysis_hqc_africa.txt"

echo "Génération analysis_ge.txt (GE ML-KEM + HQC)..."
python3 "$ROOT/5- pq-signatures/scripts/analysis_ge.py" --study1-dir "$ROOT/5- pq-signatures/" --study2-dir "$ROOT/6- hqc/" > Analysis/analysis_ge.txt 2>&1
echo "   ✅ Analysis/analysis_ge.txt"

echo ""
echo "===== END $(date) ====="
echo ""
echo "✅ TOUS LES RÉSULTATS SONT PRÊTS!"
echo ""
echo "📁 Emplacement des résultats ML-KEM:"
echo "   - Logs:    5- pq-signatures/TLS/log/*.log"
echo "   - Logs:    5- pq-signatures/QUIC/log/*.log"
echo "   - CSV:     5- pq-signatures/TLS/csv/ & QUIC/csv/"
echo "   - Graphes: 5- pq-signatures/plots/*.png & *.pdf"
echo "   - Analyses:5- pq-signatures/Analysis/*.txt"
echo ""
echo "📁 Emplacement des résultats HQC:"
echo "   - Logs:    6- hqc/TLS/log/*.log"
echo "   - Logs:    6- hqc/QUIC/log/*.log"
echo "   - CSV:     6- hqc/TLS/csv/ & QUIC/csv/"
echo "   - Graphes: 6- hqc/plots/*.png & *.pdf"
echo "   - Analyses:6- hqc/Analysis/*.txt"
echo ""
