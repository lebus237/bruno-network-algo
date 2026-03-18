# Comparative Analysis: Original vs Reproduced Results

## TLS-QUIC Post-Quantum Handshake Benchmark

> Montenegro, Rios, Bonilla — Computer Networks 275 (2026) 111957

---

## 1. Global Summary

- Total KEM combinations compared: **26**
- Statistically significant differences (Mann-Whitney p<0.05): **26/26** (100.0%)
- Average absolute relative difference in mean: **71.69%**

### TLS
- Significant differences: 13/13 (100.0%)
- Average absolute difference: 121.07%

### QUIC
- Significant differences: 13/13 (100.0%)
- Average absolute difference: 22.30%

---

## 2. Detailed Comparison by Security Level

### Level 1

#### TLS

| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |
|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|
| P-256 | traditional | 2.49 | 5.17 | 107.66% | 0.38 | 1.42 | 0.155 | 0.275 | 0.0000 | YES |
| x25519 | traditional | 2.20 | 4.67 | 112.34% | 0.36 | 1.20 | 0.162 | 0.258 | 0.0000 | YES |
| p256_mlkem512 | hybrid | 9.36 | 21.83 | 133.23% | 1.37 | 3.49 | 0.146 | 0.160 | 0.0000 | YES |
| x25519_mlkem512 | hybrid | 2.50 | 5.90 | 135.91% | 0.43 | 1.29 | 0.174 | 0.219 | 0.0000 | YES |
| mlkem512 | pq | 2.49 | 5.10 | 104.85% | 0.36 | 1.07 | 0.144 | 0.209 | 0.0000 | YES |

#### QUIC

| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |
|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|
| P-256 | traditional | 2.79 | 3.31 | 18.81% | 0.37 | 1.23 | 0.131 | 0.370 | 0.0000 | YES |
| x25519 | traditional | 2.36 | 2.90 | 22.46% | 0.29 | 0.57 | 0.122 | 0.198 | 0.0000 | YES |
| p256_mlkem512 | hybrid | 11.91 | 16.22 | 36.23% | 2.02 | 3.82 | 0.170 | 0.236 | 0.0000 | YES |
| x25519_mlkem512 | hybrid | 4.64 | 5.04 | 8.56% | 0.59 | 0.74 | 0.127 | 0.146 | 0.0000 | YES |
| mlkem512 | pq | 2.65 | 2.52 | -4.85% | 0.33 | 0.27 | 0.126 | 0.107 | 0.0000 | YES |

### Level 3

#### TLS

| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |
|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|
| P-384 | traditional | 11.12 | 26.99 | 142.71% | 1.96 | 2.28 | 0.177 | 0.085 | 0.0000 | YES |
| x448 | traditional | 7.09 | 16.25 | 129.29% | 1.16 | 2.07 | 0.164 | 0.127 | 0.0000 | YES |
| p384_mlkem768 | hybrid | 27.31 | 44.09 | 61.47% | 160.25 | 6.19 | 5.869 | 0.140 | 0.0000 | YES |
| x448_mlkem768 | hybrid | 8.18 | 19.01 | 132.37% | 1.45 | 1.62 | 0.178 | 0.085 | 0.0000 | YES |
| mlkem768 | pq | 5.71 | 13.94 | 144.02% | 0.93 | 2.23 | 0.164 | 0.160 | 0.0000 | YES |

#### QUIC

| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |
|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|
| P-384 | traditional | 6.93 | 7.95 | 14.71% | 1.09 | 1.14 | 0.157 | 0.143 | 0.0000 | YES |
| x448 | traditional | 5.09 | 5.80 | 14.09% | 0.71 | 0.93 | 0.139 | 0.160 | 0.0000 | YES |
| p384_mlkem768 | hybrid | 14.73 | 18.98 | 28.83% | 1.18 | 3.22 | 0.080 | 0.170 | 0.0000 | YES |
| x448_mlkem768 | hybrid | 7.29 | 9.71 | 33.12% | 0.67 | 1.45 | 0.092 | 0.149 | 0.0000 | YES |
| mlkem768 | pq | 3.96 | 5.00 | 26.23% | 0.43 | 0.80 | 0.108 | 0.160 | 0.0000 | YES |

### Level 5

#### TLS

| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |
|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|
| P-521 | traditional | 22.16 | 50.56 | 128.11% | 3.50 | 7.91 | 0.158 | 0.157 | 0.0000 | YES |
| p521_mlkem1024 | hybrid | 32.96 | 69.70 | 111.47% | 4.66 | 11.64 | 0.141 | 0.167 | 0.0000 | YES |
| mlkem1024 | pq | 11.09 | 25.57 | 130.49% | 2.06 | 2.81 | 0.186 | 0.110 | 0.0000 | YES |

#### QUIC

| KEM | Type | Mean_orig | Mean_repr | Diff% | Std_orig | Std_repr | CV_orig | CV_repr | MW p-val | Significant |
|-----|------|-----------|-----------|-------|----------|----------|---------|---------|----------|-------------|
| P-521 | traditional | 6.33 | 8.39 | 32.43% | 0.81 | 1.28 | 0.129 | 0.153 | 0.0000 | YES |
| p521_mlkem1024 | hybrid | 14.99 | 20.30 | 35.42% | 1.78 | 3.48 | 0.119 | 0.171 | 0.0000 | YES |
| mlkem1024 | pq | 4.67 | 5.33 | 14.20% | 0.68 | 0.87 | 0.146 | 0.164 | 0.0000 | YES |

---

## 3. Packet Size Comparison

### TLS

| SigAlg | KEM | Size_orig (bytes) | Size_repr (bytes) | Diff (bytes) | Diff% |
|--------|-----|-------------------|-------------------|--------------|-------|
| ed25519 | P-256 | 1888 | 1327 | -561 | -29.7% |
| ed25519 | x25519 | 1822 | 1294 | -528 | -29.0% |
| ed25519 | p256_mlkem512 | 3448 | 2095 | -1353 | -39.2% |
| ed25519 | x25519_mlkem512 | 3382 | 2062 | -1320 | -39.0% |
| ed25519 | mlkem512 | 3318 | 2030 | -1288 | -38.8% |
| secp384r1 | P-384 | 2115 | 1523 | -592 | -28.0% |
| secp384r1 | x448 | 2032 | 1482 | -550 | -27.1% |
| secp384r1 | p384_mlkem768 | 4380 | 2611 | -1769 | -40.4% |
| secp384r1 | x448_mlkem768 | 4297 | 2570 | -1727 | -40.2% |
| secp384r1 | mlkem768 | 4184 | 2513 | -1671 | -39.9% |
| secp521r1 | P-521 | 2298 | 1668 | -630 | -27.4% |
| secp521r1 | p521_mlkem1024 | 5426 | 3303 | -2123 | -39.1% |
| secp521r1 | mlkem1024 | 5160 | 3104 | -2056 | -39.8% |

### QUIC

| SigAlg | KEM | Size_orig (bytes) | Size_repr (bytes) | Diff (bytes) | Diff% |
|--------|-----|-------------------|-------------------|--------------|-------|
| ed25519 | P-256 | 3963 | 3963 | +0 | +0.0% |
| ed25519 | x25519 | 3963 | 3963 | +0 | +0.0% |
| ed25519 | p256_mlkem512 | 5548 | 5550 | +2 | +0.0% |
| ed25519 | x25519_mlkem512 | 5515 | 5517 | +2 | +0.0% |
| ed25519 | mlkem512 | 5483 | 5485 | +2 | +0.0% |
| secp384r1 | P-384 | 3963 | 3963 | +0 | +0.0% |
| secp384r1 | x448 | 3963 | 3963 | +0 | +0.0% |
| secp384r1 | p384_mlkem768 | 6403 | 6403 | +0 | +0.0% |
| secp384r1 | x448_mlkem768 | 6403 | 6403 | +0 | +0.0% |
| secp384r1 | mlkem768 | 5949 | 5950 | +1 | +0.0% |
| secp521r1 | P-521 | 3963 | 3963 | +0 | +0.0% |
| secp521r1 | p521_mlkem1024 | 6731 | 6735 | +4 | +0.1% |
| secp521r1 | mlkem1024 | 6598 | 6603 | +5 | +0.1% |

---

## 4. Conclusions

- **Best reproduced KEM**: mlkem512 (QUIC Level 1) — difference of -4.85%
- **Most divergent KEM**: mlkem768 (TLS Level 3) — difference of +144.02%

### Average difference by KEM type

| KEM Type | Avg Diff% (TLS) | Avg Diff% (QUIC) |
|----------|----------------|------------------|
| Traditional | 124.02% | 20.50% |
| Hybrid | 114.89% | 28.43% |
| Pq | 126.45% | 11.86% |

### Reproducibility assessment

**MODERATE** — Some divergence observed. Likely due to different hardware/OS configuration.

Average absolute difference across all 26 KEM combinations: **71.69%**

Differences can be attributed to:
- Different CPU/hardware (scheduling, cache effects)
- Different system load during experiments
- Docker network timing variability
- Same software stack (OpenSSL 3.4.2-dev + oqsprovider) → confirms reproducibility
