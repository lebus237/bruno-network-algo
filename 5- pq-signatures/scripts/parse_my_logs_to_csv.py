#!/usr/bin/env python3
"""
parse_my_logs_to_csv.py
=======================
Convertit les logs générés par run_all_tests.sh en CSV structurés
dans TLS/csv/ et QUIC/csv/ pour les scripts d'analyse.

Usage:
    cd "5- pq-signatures"
    python3 scripts/parse_my_logs_to_csv.py
"""

import os
import re
import csv
import argparse
from collections import defaultdict

# ── Configuration ──────────────────────────────────────────────────────────

SIG_LEVEL = {
    "ed25519": 1, "secp384r1": 3, "secp521r1": 5,
    "mldsa44": 1, "mldsa65": 3, "mldsa87": 5,
}

KEMS_MLKEM = {
    1: ["P-256", "x25519", "p256_mlkem512", "x25519_mlkem512", "mlkem512"],
    3: ["P-384", "x448", "p384_mlkem768", "x448_mlkem768", "mlkem768"],
    5: ["P-521", "p521_mlkem1024", "mlkem1024"],
}

KEMS_HQC = {
    1: ["P-256", "x25519", "hqc128", "p256_hqc128", "x25519_hqc128"],
    3: ["P-384", "x448", "hqc192", "p384_hqc192", "x448_hqc192"],
    5: ["P-521", "hqc256", "p521_hqc256"],
}


def parse_log_file(log_path):
    """
    Parse un fichier log et retourne un dict: {sig: {kem: [temms]}}
    """
    data = defaultdict(lambda: defaultdict(list))
    current_sig = None
    current_kem = None

    with open(log_path, 'r') as f:
        for line in f:
            line = line.strip()

            # Détection SIG_ALG
            sig_match = re.search(r'SIG_ALG:\s*(\w+)', line)
            if sig_match:
                sig = sig_match.group(1)
                if sig in SIG_LEVEL:
                    current_sig = sig

            # Détection KEM
            kem_match = re.search(r'-> KEM:\s*(\S+)', line)
            if kem_match:
                kem = kem_match.group(1)
                current_kem = kem

            # Extraction temps handshake
            time_match = re.search(r'Handshake duration:\s*([\d.]+)\s*ms', line)
            if time_match and current_sig and current_kem:
                duration = float(time_match.group(1))
                data[current_sig][current_kem].append(duration)

    return data


def log_to_csv_scenario(log_filename, proto, scenario_suffix, root_dir):
    """
    Convertit un fichier log en CSV dans TLS/csv/ ou QUIC/csv/
    """
    log_path = os.path.join(root_dir, log_filename)
    log_path = os.path.normpath(log_path)

    if not os.path.isfile(log_path):
        print(f"❌ Fichier non trouvé: {log_path}")
        return

    print(f"\n📄 Parsing: {log_filename}")
    data = parse_log_file(log_path)

    if not data:
        print(f"   ⚠️ Aucune donnée extraite")
        return

    # Créer le dossier de sortie
    out_dir = os.path.join(root_dir, proto.upper(), 'csv')
    out_dir = os.path.normpath(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    # Détecter si le log contient des KEMs HQC ou ML-KEM
    all_kem_names = set()
    for kems_data in data.values():
        all_kem_names.update(kems_data.keys())
    is_hqc = any('hqc' in k for k in all_kem_names)
    kems_ref = KEMS_HQC if is_hqc else KEMS_MLKEM

    # Créer un CSV par signature
    for sig, kems_data in data.items():
        level = SIG_LEVEL.get(sig, 1)
        all_kems = kems_ref[level]

        # Ne garder que les KEMs réellement présents dans les données du log
        # (éviter le defaultdict qui crée des entrées vides à l'accès)
        present_kems = [k for k in all_kems if k in kems_data and len(kems_data[k]) > 0]
        if not present_kems:
            continue

        # Trouver le nombre maximum de runs
        max_runs = max(len(kems_data[k]) for k in present_kems) if present_kems else 0

        # Préparer les données pour le CSV
        rows = []
        for i in range(max_runs):
            row = {}
            for kem in present_kems:
                if i < len(kems_data[kem]):
                    row[kem] = kems_data[kem][i]
                else:
                    row[kem] = ''
            rows.append(row)

        # Sauvegarder
        csv_filename = f"{sig}_{proto.lower()}_{scenario_suffix}.csv"
        csv_path = os.path.join(out_dir, csv_filename)

        with open(csv_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=present_kems)
            writer.writeheader()
            writer.writerows(rows)

        print(f"   ✅ {csv_filename} ({max_runs} runs, {len(present_kems)} KEMs)")


def find_log_files(root_dir):
    """
    Trouve tous les fichiers .log dans TLS/log/ et QUIC/log/
    """
    log_files = []
    
    for proto in ['TLS', 'QUIC']:
        log_dir = os.path.join(root_dir, proto, 'log')
        if os.path.isdir(log_dir):
            for filename in os.listdir(log_dir):
                if filename.endswith('.log') and ('run_mlkem_' in filename or 'run_hqc_' in filename):
                    log_files.append((proto, filename))
    
    return log_files


def main():
    """
    Convertit tous les logs run_mlkem_*.log et run_hqc_*.log
    depuis TLS/log/ et QUIC/log/
    """
    parser = argparse.ArgumentParser(description='Convert logs to CSV')
    parser.add_argument('--data-dir', type=str, default=None,
                        help='Directory containing TLS/log and QUIC/log')
    args = parser.parse_args()

    if args.data_dir:
        root_dir = args.data_dir
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.join(script_dir, '..')
        root_dir = os.path.normpath(root_dir)

    # Détecter tous les fichiers log dans les sous-dossiers
    log_files = find_log_files(root_dir)

    if not log_files:
        print("❌ Aucun fichier run_mlkem_*.log ou run_hqc_*.log trouvé dans TLS/log/ ou QUIC/log/")
        return

    print(f"\n{'='*60}")
    print("Conversion des logs en CSV")
    print(f"{'='*60}")

    for proto, log_file in sorted(log_files):
        # Extraire le scénario depuis le nom du fichier
        # run_hqc_tls_none_0_0.log → ideal
        # run_hqc_tls_africa_local.log → africa_local
        # run_hqc_tls_africa_backbone.log → africa_backbone
        # run_hqc_tls_africa_degraded.log → africa_degraded
        # run_hqc_tls_simple_2_35.log → africa_local (rétrocompatibilité)
        # run_hqc_tls_simple_4_200.log → africa_backbone (rétrocompatibilité)
        # run_hqc_tls_simple_10_200.log → africa_degraded (rétrocompatibilité)
        if '_none_0_0' in log_file:
            scenario = 'ideal'
        elif '_africa_local' in log_file:
            scenario = 'africa_local'
        elif '_africa_backbone' in log_file:
            scenario = 'africa_backbone'
        elif '_africa_degraded' in log_file:
            scenario = 'africa_degraded'
        elif '_simple_2_35' in log_file:
            scenario = 'africa_local'
        elif '_simple_4_200' in log_file:
            scenario = 'africa_backbone'
        elif '_simple_10_200' in log_file:
            scenario = 'africa_degraded'
        elif '_ge_stable' in log_file:
            scenario = 'ge_stable'
        elif '_ge_unstable' in log_file:
            scenario = 'ge_unstable'
        elif '_stable' in log_file:
            scenario = 'ge_stable'
        elif '_unstable' in log_file:
            scenario = 'ge_unstable'
        else:
            scenario = 'data'

        # Modifier le chemin pour log_to_csv_scenario
        full_log_path = os.path.join(proto, 'log', log_file)
        log_to_csv_scenario(full_log_path, proto, scenario, root_dir)

    print(f"\n{'='*60}")
    print("Conversion terminée!")
    print(f"Les CSV sont dans: TLS/csv/ et QUIC/csv/")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
