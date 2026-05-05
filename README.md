```markdown
# ML-DSA × ML-KEM × HQC — Performance des Handshakes TLS/QUIC

> Première étude systématique de ML-DSA (FIPS 204) avec ML-KEM et HQC dans TLS 1.3/QUIC sous des conditions réseau contraintes 
> 624 000 handshakes | 500 exécutions/combinaison | 4 scénarios calibrés à partir de mesures réelles à Yaoundé, Cameroun

"Impact des Signatures Post-Quantiques ML-DSA sur la Performance des Handshakes TLS 1.3 et QUIC sous des Conditions Réseau Contraintes"

---

## Ce que fait ce Projet

Nous évaluons **ML-DSA** (la nouvelle signature post-quantique du NIST) combinée avec **ML-KEM** et **HQC** (deux familles KEM différentes) dans TLS 1.3 et QUIC sous des conditions réseau africaines réalistes.

**Résultats clés :**
- ✅ ML-DSA est **16–77% plus rapide** que les signatures classiques en TLS dans des conditions idéales (AVX2)
- ❌ Cet avantage **s'inverse au-delà de 35 ms RTT** (pénalités jusqu'à +131% en QUIC)
- 🔄 **TLS devient plus rapide que QUIC** à 35 ms/2% de perte avec ML-DSA
- 💥 **ML-DSA87+HQC256 atteint 18 595 ms** sous Gilbert-Elliott instable (193× l'idéal)

---

## Démarrage Rapide (5 minutes)

```bash
# 1. Clonage
git clone https://github.com/TOLOKOUM/mldsa-mlkem-hqc-tls-quic-performance.git
cd mldsa-mlkem-hqc-tls-quic-performance

# 2. Construction de l'image Docker
cd 0-docker && docker build -t uma-tls-quic-pq-34 . && cd ..

```
---

## Structure du Projet

```
├── 0-docker/                    # Dockerfile (OpenSSL 3.4 + oqsprovider)
├── Launcherv3_pq_mlkem.sh       # Lanceur pour l'Étude 1 (ML-KEM)
├── Launcherv3_pq_hqc.sh         # Lanceur pour l'Étude 2 (HQC)
├── 5- pq-signatures/          # Étude 1 : ML-KEM × ML-DSA
│   ├── TLS/csv/                 # Données TLS brutes (500 exécutions par CSV)
│   ├── QUIC/csv/                # Données QUIC brutes
│   ├── scripts/                 # Scripts d'analyse Python
│   └── plots/                   # Figures générées
|   └── Analysis/                # Sorties
└── 6- hqc/            # Étude 2 : HQC × ML-DSA (même structure)
```

---

## Lancer les Expériences

### Étude 1 : ML-KEM × ML-DSA

```bash
cd 5- pq-signatures

# Conditions idéales
../Launcherv3_pq_mlkem.sh tls single nocapture none 0 0
../Launcherv3_pq_mlkem.sh quic single nocapture none 0 0

# YDE Local (35 ms, 2% perte)
../Launcherv3_pq_mlkem.sh tls single nocapture simple 2 35
../Launcherv3_pq_mlkem.sh quic single nocapture simple 2 35

# Backbone (200 ms, 4% perte)
../Launcherv3_pq_mlkem.sh tls single nocapture simple 4 200
../Launcherv3_pq_mlkem.sh quic single nocapture simple 4 200

# Gilbert-Elliott (pertes en rafales)
../Launcherv3_pq_mlkem.sh tls single nocapture stable 0 0   # modèle stable
../Launcherv3_pq_mlkem.sh tls single nocapture unstable 0 0 # modèle instable

../Launcherv3_pq_mlkem.sh quic single nocapture stable 0 0   # modèle stable
../Launcherv3_pq_mlkem.sh quic single nocapture unstable 0 0 # modèle instable
```

### Étude 2 : HQC × ML-DSA

```bash
cd 6- hqc
../Launcherv3_pq_hqc.sh tls single nocapture none 0 0
../Launcherv3_pq_hqc.sh tls single nocapture simple 2 35
```

---

## Scénarios Réseau

| Scénario | RTT | Perte | Commande |
|----------|-----|------|---------|
| **Idéal** | 0 ms | 0% | `none 0 0` |
| **YDE Local** | 35 ms | 2% | `simple 2 35` |
| **Backbone** | 200 ms | 4% | `simple 4 200` |
| **Dégradé** | 200 ms | 10% | `simple 10 200` |
| **GE Stable** | — | — | `stable 0 0` |
| **GE Instable** | — | — | `unstable 0 0` |

*Calibré à partir de mesures réelles à l'ENSP Yaoundé via Orange Cameroun (avril 2026).*

---

