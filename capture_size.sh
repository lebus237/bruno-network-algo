#!/bin/bash
# =============================================================================
#  capture_size.sh — Capture automatique tshark pour analyse de taille
#  Phase 2 du projet TLS-QUIC post-quantum
#
#  Usage: ./capture_size.sh [tls|quic|both]
#  Placer dans : ~/Documents/TLS-QUIC/
#  Résultats   : 2- size/ideal/TLS/capturas/ et 2- size/ideal/QUIC/capturas/
# =============================================================================

set -euo pipefail

# ─── Paramètres ──────────────────────────────────────────────────────────────
PROTOCOL=${1:-both}
IMAGE="uma-tls-quic-pq-34"
OQS_SERVER="servidor"
OQS_CLIENT="cliente"
BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

TLS_CAPTURAS="$BASE_DIR/2- size/ideal/TLS/capturas"
QUIC_CAPTURAS="$BASE_DIR/2- size/ideal/QUIC/capturas"

SIG_ALGS=("ed25519" "secp384r1" "secp521r1")
KEMS_ed25519=("P-256" "x25519" "p256_mlkem512" "x25519_mlkem512" "mlkem512")
KEMS_secp384r1=("P-384" "x448" "p384_mlkem768" "x448_mlkem768" "mlkem768")
KEMS_secp521r1=("P-521" "p521_mlkem1024" "mlkem1024")

# ─── Fonctions ───────────────────────────────────────────────────────────────

log()  { echo "[$(date '+%H:%M:%S')] $*"; }
info() { echo ""; echo "══════════════════════════════════════"; echo "  $*"; echo "══════════════════════════════════════"; }

cleaning() {
    docker kill $OQS_SERVER $OQS_CLIENT &>/dev/null || true
    sleep 1
    docker container prune -f &>/dev/null
    docker volume rm cert &>/dev/null || true
    docker network rm localNet &>/dev/null || true
    sleep 1
}

setup_network() {
    docker network inspect localNet &>/dev/null || docker network create localNet
    docker volume inspect cert &>/dev/null || docker volume create cert
}

# Détecte l'interface veth liée au conteneur $1 (après son démarrage)
get_container_iface() {
    local container_name="$1"
    local max_attempts=10
    local attempt=0

    while [ $attempt -lt $max_attempts ]; do
        # Récupère l'index de l'interface réseau dans le conteneur
        local if_index
        if_index=$(docker exec "$container_name" cat /sys/class/net/eth0/iflink 2>/dev/null || echo "")

        if [ -n "$if_index" ]; then
            # Trouve la veth correspondante sur l'hôte
            local veth
            veth=$(ip link show | awk -F': ' "\$1 == $if_index {print \$2}" | cut -d'@' -f1)
            if [ -n "$veth" ]; then
                echo "$veth"
                return 0
            fi
        fi
        attempt=$((attempt + 1))
        sleep 1
    done

    # Fallback : prendre la première veth disponible
    ip link show | grep -oP '(?<=: )veth[^:@]+' | head -1 || echo "any"
}

# Convertit pcapng → CSV avec les champs nécessaires
pcapng_to_csv() {
    local pcapng="$1"
    local csv_out="$2"
    tshark -n -r "$pcapng" \
        -T fields \
        -e frame.number \
        -e frame.time_relative \
        -e frame.len \
        -e ip.src \
        -e ip.dst \
        -e _ws.col.Protocol \
        -e _ws.col.Info \
        -E header=y \
        -E separator=, \
        -E quote=d \
        -E occurrence=f 2>/dev/null \
        | sed "1s/frame.len/Length/;1s/_ws.col.Protocol/Protocol/;1s/_ws.col.Info/Info/" \
        > "$csv_out"
}

# ─── Capture pour un protocole donné ─────────────────────────────────────────
run_capture() {
    local use_tls="$1"       # "true" ou "false"
    local capturas_dir="$2"  # répertoire de sortie
    local proto_label="$3"   # "TLS" ou "QUIC"

    info "PHASE 2 — Captures $proto_label"
    mkdir -p "$capturas_dir"

    for SIG_ALG in "${SIG_ALGS[@]}"; do
        log "→ Génération certificats SIG_ALG=$SIG_ALG"
        docker run --rm -v cert:/cert \
            -e CERT_PATH=/cert/ \
            -e SIG_ALG=$SIG_ALG \
            "$IMAGE" doCert.sh 2>&1 | tail -1

        local kems_var="KEMS_${SIG_ALG}[@]"
        local KEMS=("${!kems_var}")

        for KEM in "${KEMS[@]}"; do
            local PCAP_OUT="$capturas_dir/SIG_ALG=${SIG_ALG} and KEM_ALG=${KEM}.pcapng"
            local CSV_OUT="$capturas_dir/SIG_ALG=${SIG_ALG} and KEM_ALG=${KEM}.csv"

            log "  $proto_label: SIG=$SIG_ALG  KEM=$KEM"

            # Nettoyage
            docker rm -f $OQS_SERVER $OQS_CLIENT &>/dev/null || true
            setup_network

            # Lancer le serveur
            docker run --cap-add=NET_ADMIN \
                --name $OQS_SERVER \
                --network localNet \
                -v cert:/cert \
                -e TC_DELAY=0ms \
                -e TC_LOSS=0% \
                -e CERT_PATH=/cert/ \
                -e KEM_ALG=$KEM \
                -e SIG_ALG=$SIG_ALG \
                -e USE_TLS=$use_tls \
                -e MUTUAL=false \
                -d "$IMAGE" perftestServerTlsQuic.sh &>/dev/null

            sleep 2

            # IP du serveur
            local IP
            IP=$(docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $OQS_SERVER)

            # Interface veth du conteneur (détectée dynamiquement)
            local NET_IF
            NET_IF=$(get_container_iface $OQS_SERVER)
            log "    Interface: $NET_IF | IP: $IP"

            # Filtre tshark selon protocole
            local FILTER="host $IP"
            if [ "$use_tls" = "false" ]; then
                FILTER="host $IP and udp"
            fi

            # Lancer tshark en arrière-plan
            tshark -i "$NET_IF" \
                -f "$FILTER" \
                -w "$PCAP_OUT" \
                -a duration:20 \
                &>/dev/null &
            local TSHARK_PID=$!

            sleep 1

            # Lancer 1 handshake client
            docker run --rm --cap-add=NET_ADMIN \
                --network localNet \
                -v cert:/cert \
                -e DOCKER_HOST=$IP \
                -e TC_DELAY=0ms \
                -e TC_LOSS=0% \
                -e CERT_PATH=/cert/ \
                -e KEM_ALG=$KEM \
                -e SIG_ALG=$SIG_ALG \
                -e USE_TLS=$use_tls \
                -e NUM_RUNS=1 \
                -e MUTUAL=false \
                "$IMAGE" perftestClientTlsQuic.sh &>/dev/null

            sleep 5

            # Arrêter tshark proprement
            kill $TSHARK_PID &>/dev/null || true
            wait $TSHARK_PID &>/dev/null || true

            # Convertir pcapng → CSV
            if [ -f "$PCAP_OUT" ] && [ -s "$PCAP_OUT" ]; then
                pcapng_to_csv "$PCAP_OUT" "$CSV_OUT"
                local nb_pkts
                nb_pkts=$(wc -l < "$CSV_OUT")
                log "    ✅ OK — $nb_pkts paquets capturés"
            else
                log "    ⚠️  Capture vide ou absente pour SIG=$SIG_ALG KEM=$KEM"
            fi

            docker kill $OQS_SERVER &>/dev/null || true
            docker rm -f $OQS_SERVER &>/dev/null || true
            sleep 1
        done
    done

    log "✅ Captures $proto_label terminées → $capturas_dir"
}

# ─── Main ─────────────────────────────────────────────────────────────────────
info "capture_size.sh — Protocole: $PROTOCOL"
cleaning

case "$PROTOCOL" in
    tls)
        setup_network
        run_capture "true"  "$TLS_CAPTURAS"  "TLS"
        ;;
    quic)
        setup_network
        run_capture "false" "$QUIC_CAPTURAS" "QUIC"
        ;;
    both)
        setup_network
        run_capture "true"  "$TLS_CAPTURAS"  "TLS"
        run_capture "false" "$QUIC_CAPTURAS" "QUIC"
        ;;
    *)
        echo "Usage: $0 [tls|quic|both]"
        exit 1
        ;;
esac

cleaning
info "TOUTES LES CAPTURES TERMINÉES"
echo "  TLS  → $TLS_CAPTURAS"
echo "  QUIC → $QUIC_CAPTURAS"
