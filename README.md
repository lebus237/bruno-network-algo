```markdown
# ML-DSA × ML-KEM × HQC — TLS/QUIC Handshake Performance

> First systematic study of ML-DSA (FIPS 204) with ML-KEM and HQC in TLS 1.3/QUIC under constrained network conditions 
> 624,000 handshakes | 500 runs/combination | 4 scenarios calibrated from real measurements in Yaoundé, Cameroon

"Impact of Post-Quantum ML-DSA Signatures on TLS 1.3 and QUIC Handshake Performance under Constrained Network Conditions"

---

## What This Project Does

We benchmark **ML-DSA** (NIST's new post-quantum signature) combined with **ML-KEM** and **HQC** (two different KEM families) in TLS 1.3 and QUIC under realistic African network conditions.

**Key findings:**
- ✅ ML-DSA is **16–77% faster** than classical signatures in TLS under ideal conditions (AVX2)
- ❌ This advantage **reverses beyond 35 ms RTT** (penalties up to +131% in QUIC)
- 🔄 **TLS becomes faster than QUIC** at 35 ms/2% loss when using ML-DSA
- 💥 **ML-DSA87+HQC256 reaches 18,595 ms** under Gilbert-Elliott unstable (193× ideal)

---

## Quick Start (5 minutes)

```bash
# 1. Clone
git clone https://github.com/TOLOKOUM/mldsa-mlkem-hqc-tls-quic-performance.git
cd mldsa-mlkem-hqc-tls-quic-performance

# 2. Build Docker image
cd 0-docker && docker build -t uma-tls-quic-pq-34 . && cd ..

```
---

## Project Structure

```
├── 0-docker/                    # Dockerfile (OpenSSL 3.4 + oqsprovider)
├── Launcherv3_pq_mlkem.sh       # Launcher for Study 1 (ML-KEM)
├── Launcherv3_pq_hqc.sh         # Launcher for Study 2 (HQC)
├── 5- pq-signatures/          # Study 1: ML-KEM × ML-DSA
│   ├── TLS/csv/                 # Raw TLS data (500 runs per CSV)
│   ├── QUIC/csv/                # Raw QUIC data
│   ├── scripts/                 # Python analysis scripts
│   └── plots/                   # Generated figures
|   └── Analysis/                # outputs
└── 6- hqc/            # Study 2: HQC × ML-DSA (same structure)
```

---

## Run Experiments

### Study 1: ML-KEM × ML-DSA

```bash
cd 5- pq-signatures

# Ideal conditions
../Launcherv3_pq_mlkem.sh tls single nocapture none 0 0
../Launcherv3_pq_mlkem.sh quic single nocapture none 0 0

# Local YDE (35 ms, 2% loss)
../Launcherv3_pq_mlkem.sh tls single nocapture simple 2 35
../Launcherv3_pq_mlkem.sh quic single nocapture simple 2 35

# Backbone (200 ms, 4% loss)
../Launcherv3_pq_mlkem.sh tls single nocapture simple 4 200
../Launcherv3_pq_mlkem.sh quic single nocapture simple 4 200

# Gilbert-Elliott (burst loss)
../Launcherv3_pq_mlkem.sh tls single nocapture stable 0 0   # stable model
../Launcherv3_pq_mlkem.sh tls single nocapture unstable 0 0 # unstable model

../Launcherv3_pq_mlkem.sh quic single nocapture stable 0 0   # stable model
../Launcherv3_pq_mlkem.sh quic single nocapture unstable 0 0 # unstable model
```

### Study 2: HQC × ML-DSA

```bash
cd 6- hqc
../Launcherv3_pq_hqc.sh tls single nocapture none 0 0
../Launcherv3_pq_hqc.sh tls single nocapture simple 2 35
```

---

## Network Scenarios

| Scenario | RTT | Loss | Command |
|----------|-----|------|---------|
| **Ideal** | 0 ms | 0% | `none 0 0` |
| **Local YDE** | 35 ms | 2% | `simple 2 35` |
| **Backbone** | 200 ms | 4% | `simple 4 200` |
| **Degraded** | 200 ms | 10% | `simple 10 200` |
| **GE Stable** | — | — | `stable 0 0` |
| **GE Unstable** | — | — | `unstable 0 0` |

*Calibrated from real measurements at ENSP Yaoundé via Orange Cameroon (April 2026).*

---

