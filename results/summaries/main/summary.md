# Results summary: `main`

Configuration: `configs/main.yaml`; code commit `2e553220f75af674692ec3a4e12e6f3ab41e2345` (with uncommitted changes); Python 3.13.18, NumPy 2.5.3.
Coverage in percent with Monte Carlo standard error in parentheses; differences in percentage points.

## Semi-synthetic design (20,000 paired replications)

### Table 1. Coverage and mean width

| noise_level | process | K | naive | split | modsel | fixed | width naive | width split | width modsel | width fixed |
|---|---|---|---|---|---|---|---|---|---|---|
| snr_original | IID Gaussian | 5 | 88.89 (0.22) | 89.91 (0.21) | 90.21 (0.21) | 90.11 (0.21) | 12.34 | 13.02 | 12.83 | 13.31 |
| snr_original | IID Gaussian | 50 | 87.27 (0.24) | 90.20 (0.21) | 89.81 (0.21) | 90.11 (0.21) | 11.35 | 12.48 | 12.23 | 13.31 |
| snr_original | AR(1), phi = 0.5 | 5 | 88.75 (0.22) | 89.95 (0.21) | 89.96 (0.21) | 89.98 (0.21) | 12.34 | 13.03 | 12.83 | 13.31 |
| snr_original | AR(1), phi = 0.5 | 50 | 87.19 (0.24) | 90.14 (0.21) | 89.65 (0.22) | 89.98 (0.21) | 11.35 | 12.48 | 12.20 | 13.31 |
| snr_original | AR(1), phi = 0.9 | 5 | 88.67 (0.22) | 90.11 (0.21) | 89.98 (0.21) | 89.91 (0.21) | 12.35 | 13.01 | 12.85 | 13.31 |
| snr_original | AR(1), phi = 0.9 | 50 | 87.62 (0.23) | 90.18 (0.21) | 90.12 (0.21) | 89.91 (0.21) | 11.35 | 12.46 | 12.21 | 13.31 |
| snr_original | Brent returns, shuffled | 5 | 88.74 (0.22) | 89.77 (0.21) | 90.04 (0.21) | 89.90 (0.21) | 12.30 | 12.97 | 12.80 | 13.26 |
| snr_original | Brent returns, shuffled | 50 | 87.17 (0.24) | 90.05 (0.21) | 89.67 (0.22) | 89.90 (0.21) | 11.30 | 12.43 | 12.19 | 13.26 |
| snr_original | Brent returns, in time order | 5 | 88.78 (0.22) | 89.99 (0.21) | 90.00 (0.21) | 89.77 (0.21) | 12.29 | 12.98 | 12.78 | 13.26 |
| snr_original | Brent returns, in time order | 50 | 87.18 (0.24) | 89.86 (0.21) | 89.58 (0.22) | 89.77 (0.21) | 11.30 | 12.43 | 12.16 | 13.26 |
| snr_original | Brent price deviation | 5 | 88.85 (0.22) | 90.04 (0.21) | 90.11 (0.21) | 89.92 (0.21) | 12.33 | 12.99 | 12.81 | 13.30 |
| snr_original | Brent price deviation | 50 | 87.39 (0.23) | 90.12 (0.21) | 89.86 (0.21) | 89.92 (0.21) | 11.33 | 12.44 | 12.19 | 13.30 |
| snr_1 | IID Gaussian | 5 | 88.39 (0.23) | 89.98 (0.21) | 89.76 (0.21) | 89.74 (0.21) | 17.62 | 18.59 | 18.37 | 18.66 |
| snr_1 | IID Gaussian | 50 | 86.61 (0.24) | 90.05 (0.21) | 89.73 (0.21) | 89.74 (0.21) | 16.64 | 18.36 | 18.11 | 18.66 |
| snr_1 | AR(1), phi = 0.5 | 5 | 88.39 (0.23) | 89.80 (0.21) | 89.90 (0.21) | 90.03 (0.21) | 17.61 | 18.60 | 18.40 | 18.65 |
| snr_1 | AR(1), phi = 0.5 | 50 | 87.08 (0.24) | 90.01 (0.21) | 89.92 (0.21) | 90.03 (0.21) | 16.63 | 18.34 | 18.06 | 18.65 |
| snr_1 | AR(1), phi = 0.9 | 5 | 88.63 (0.22) | 90.30 (0.21) | 89.93 (0.21) | 89.93 (0.21) | 17.57 | 18.49 | 18.34 | 18.61 |
| snr_1 | AR(1), phi = 0.9 | 50 | 87.34 (0.24) | 90.17 (0.21) | 90.02 (0.21) | 89.93 (0.21) | 16.58 | 18.21 | 18.00 | 18.61 |
| snr_1 | Brent returns, shuffled | 5 | 88.50 (0.23) | 89.59 (0.22) | 89.83 (0.21) | 89.98 (0.21) | 16.50 | 17.52 | 17.30 | 17.58 |
| snr_1 | Brent returns, shuffled | 50 | 87.23 (0.24) | 89.89 (0.21) | 90.00 (0.21) | 89.98 (0.21) | 15.47 | 17.21 | 16.93 | 17.58 |
| snr_1 | Brent returns, in time order | 5 | 87.89 (0.23) | 89.78 (0.21) | 89.46 (0.22) | 89.28 (0.22) | 16.56 | 17.67 | 17.35 | 17.66 |
| snr_1 | Brent returns, in time order | 50 | 86.54 (0.24) | 89.69 (0.22) | 89.41 (0.22) | 89.28 (0.22) | 15.53 | 17.36 | 16.98 | 17.66 |
| snr_1 | Brent price deviation | 5 | 87.70 (0.23) | 89.22 (0.22) | 89.04 (0.22) | 89.19 (0.22) | 17.00 | 17.48 | 17.72 | 18.06 |
| snr_1 | Brent price deviation | 50 | 86.62 (0.24) | 89.50 (0.22) | 89.33 (0.22) | 89.19 (0.22) | 15.98 | 17.12 | 17.24 | 18.06 |

### Table 2a. Coverage shift relative to IID noise (paired)

| noise_level | process | K | naive | split | modsel | fixed |
|---|---|---|---|---|---|---|
| snr_1 | AR(1), phi = 0.5 | 5 | -0.01 (0.21) | -0.18 (0.21) | 0.14 (0.20) | 0.29 (0.17) |
| snr_1 | AR(1), phi = 0.5 | 50 | 0.47 (0.24) | -0.04 (0.22) | 0.18 (0.22) | 0.29 (0.17) |
| snr_1 | AR(1), phi = 0.9 | 5 | 0.24 (0.28) | 0.32 (0.26) | 0.17 (0.26) | 0.18 (0.24) |
| snr_1 | AR(1), phi = 0.9 | 50 | 0.74 (0.30) | 0.12 (0.26) | 0.29 (0.27) | 0.18 (0.24) |
| snr_1 | Brent price deviation | 5 | -0.69 (0.31) | -0.76 (0.29) | -0.72 (0.29) | -0.56 (0.28) |
| snr_1 | Brent price deviation | 50 | 0.01 (0.32) | -0.55 (0.29) | -0.40 (0.29) | -0.56 (0.28) |
| snr_1 | Brent returns, in time order | 5 | -0.51 (0.30) | -0.19 (0.28) | -0.30 (0.28) | -0.46 (0.27) |
| snr_1 | Brent returns, in time order | 50 | -0.07 (0.32) | -0.36 (0.29) | -0.33 (0.29) | -0.46 (0.27) |
| snr_1 | Brent returns, shuffled | 5 | 0.11 (0.30) | -0.39 (0.28) | 0.07 (0.29) | 0.23 (0.27) |
| snr_1 | Brent returns, shuffled | 50 | 0.62 (0.32) | -0.17 (0.29) | 0.27 (0.29) | 0.23 (0.27) |
| snr_original | AR(1), phi = 0.5 | 5 | -0.14 (0.16) | 0.04 (0.16) | -0.25 (0.15) | -0.12 (0.11) |
| snr_original | AR(1), phi = 0.5 | 50 | -0.07 (0.20) | -0.06 (0.19) | -0.15 (0.18) | -0.12 (0.11) |
| snr_original | AR(1), phi = 0.9 | 5 | -0.22 (0.20) | 0.19 (0.19) | -0.24 (0.19) | -0.20 (0.15) |
| snr_original | AR(1), phi = 0.9 | 50 | 0.36 (0.23) | -0.02 (0.22) | 0.32 (0.21) | -0.20 (0.15) |
| snr_original | Brent price deviation | 5 | -0.04 (0.21) | 0.13 (0.20) | -0.10 (0.20) | -0.18 (0.17) |
| snr_original | Brent price deviation | 50 | 0.12 (0.25) | -0.08 (0.23) | 0.06 (0.23) | -0.18 (0.17) |
| snr_original | Brent returns, in time order | 5 | -0.11 (0.21) | 0.08 (0.21) | -0.21 (0.20) | -0.34 (0.17) |
| snr_original | Brent returns, in time order | 50 | -0.08 (0.25) | -0.34 (0.23) | -0.23 (0.23) | -0.34 (0.17) |
| snr_original | Brent returns, shuffled | 5 | -0.14 (0.21) | -0.14 (0.21) | -0.17 (0.20) | -0.21 (0.17) |
| snr_original | Brent returns, shuffled | 50 | -0.10 (0.25) | -0.15 (0.23) | -0.14 (0.23) | -0.21 (0.17) |

### Table 2b. Brent returns in time order minus the same returns shuffled (paired)

| noise_level | K | naive | split | modsel | fixed |
|---|---|---|---|---|---|
| snr_1 | 5 | -0.62 (0.30) | 0.19 (0.28) | -0.36 (0.28) | -0.69 (0.27) |
| snr_1 | 50 | -0.69 (0.32) | -0.19 (0.29) | -0.60 (0.29) | -0.69 (0.27) |
| snr_original | 5 | 0.03 (0.21) | 0.22 (0.20) | -0.04 (0.20) | -0.13 (0.16) |
| snr_original | 50 | 0.01 (0.24) | -0.18 (0.23) | -0.10 (0.22) | -0.13 (0.16) |

### Table 2c. ModSel-CP minus each other method (paired coverage difference; mean width difference)

| noise_level | process | K | modsel - naive | modsel - split | modsel - fixed |
|---|---|---|---|---|---|
| snr_1 | AR(1), phi = 0.5 | 5 | +1.52 (0.09); width +0.78 | +0.10 (0.16); width -0.20 | -0.14 (0.19); width -0.26 |
| snr_1 | AR(1), phi = 0.5 | 50 | +2.84 (0.12); width +1.44 | -0.10 (0.19); width -0.28 | -0.12 (0.21); width -0.59 |
| snr_1 | AR(1), phi = 0.9 | 5 | +1.30 (0.08); width +0.77 | -0.36 (0.17); width -0.15 | +0.00 (0.19); width -0.27 |
| snr_1 | AR(1), phi = 0.9 | 50 | +2.67 (0.11); width +1.42 | -0.15 (0.20); width -0.21 | +0.09 (0.21); width -0.61 |
| snr_1 | Brent price deviation | 5 | +1.34 (0.08); width +0.72 | -0.18 (0.18); width +0.24 | -0.15 (0.19); width -0.34 |
| snr_1 | Brent price deviation | 50 | +2.71 (0.11); width +1.27 | -0.17 (0.20); width +0.13 | +0.14 (0.22); width -0.81 |
| snr_1 | Brent returns, in time order | 5 | +1.57 (0.09); width +0.79 | -0.33 (0.17); width -0.32 | +0.18 (0.19); width -0.31 |
| snr_1 | Brent returns, in time order | 50 | +2.86 (0.12); width +1.44 | -0.29 (0.19); width -0.38 | +0.12 (0.21); width -0.68 |
| snr_1 | Brent returns, shuffled | 5 | +1.32 (0.08); width +0.80 | +0.24 (0.15); width -0.22 | -0.15 (0.18); width -0.28 |
| snr_1 | Brent returns, shuffled | 50 | +2.77 (0.12); width +1.46 | +0.12 (0.19); width -0.28 | +0.03 (0.21); width -0.65 |
| snr_1 | IID Gaussian | 5 | +1.36 (0.08); width +0.75 | -0.21 (0.16); width -0.22 | +0.01 (0.19); width -0.29 |
| snr_1 | IID Gaussian | 50 | +3.12 (0.12); width +1.47 | -0.32 (0.19); width -0.25 | -0.01 (0.22); width -0.55 |
| snr_original | AR(1), phi = 0.5 | 5 | +1.21 (0.08); width +0.49 | +0.01 (0.16); width -0.20 | -0.02 (0.20); width -0.48 |
| snr_original | AR(1), phi = 0.5 | 50 | +2.46 (0.11); width +0.85 | -0.50 (0.19); width -0.28 | -0.33 (0.24); width -1.11 |
| snr_original | AR(1), phi = 0.9 | 5 | +1.31 (0.08); width +0.50 | -0.13 (0.16); width -0.16 | +0.07 (0.20); width -0.46 |
| snr_original | AR(1), phi = 0.9 | 50 | +2.50 (0.11); width +0.87 | -0.06 (0.19); width -0.25 | +0.21 (0.24); width -1.09 |
| snr_original | Brent price deviation | 5 | +1.26 (0.08); width +0.48 | +0.07 (0.16); width -0.18 | +0.18 (0.20); width -0.49 |
| snr_original | Brent price deviation | 50 | +2.47 (0.11); width +0.86 | -0.26 (0.20); width -0.25 | -0.07 (0.23); width -1.11 |
| snr_original | Brent returns, in time order | 5 | +1.22 (0.08); width +0.49 | +0.01 (0.16); width -0.19 | +0.23 (0.20); width -0.48 |
| snr_original | Brent returns, in time order | 50 | +2.40 (0.11); width +0.87 | -0.29 (0.20); width -0.27 | -0.19 (0.23); width -1.09 |
| snr_original | Brent returns, shuffled | 5 | +1.29 (0.08); width +0.50 | +0.27 (0.16); width -0.17 | +0.14 (0.20); width -0.46 |
| snr_original | Brent returns, shuffled | 50 | +2.50 (0.11); width +0.89 | -0.38 (0.19); width -0.24 | -0.23 (0.24); width -1.07 |
| snr_original | IID Gaussian | 5 | +1.32 (0.08); width +0.49 | +0.30 (0.16); width -0.19 | +0.10 (0.20); width -0.48 |
| snr_original | IID Gaussian | 50 | +2.54 (0.11); width +0.88 | -0.40 (0.20); width -0.25 | -0.30 (0.24); width -1.08 |

### Table 3. Effect of K and its interaction with dependence (paired)

| noise_level | method | process | coverage_K5 | coverage_K50 | delta_K | interaction vs IID |
|---|---|---|---|---|---|---|
| snr_1 | naive | AR(1), phi = 0.5 | 88.39 | 87.08 | -1.31 (0.22) | 0.48 (0.28) |
| snr_1 | naive | AR(1), phi = 0.9 | 88.63 | 87.34 | -1.29 (0.22) | 0.51 (0.30) |
| snr_1 | naive | Brent price deviation | 87.70 | 86.62 | -1.08 (0.23) | 0.71 (0.31) |
| snr_1 | naive | Brent returns, in time order | 87.89 | 86.54 | -1.34 (0.22) | 0.45 (0.30) |
| snr_1 | naive | Brent returns, shuffled | 88.50 | 87.23 | -1.27 (0.21) | 0.52 (0.30) |
| snr_1 | naive | IID Gaussian | 88.39 | 86.61 | -1.79 (0.22) |  |
| snr_1 | split | AR(1), phi = 0.5 | 89.80 | 90.01 | 0.21 (0.20) | 0.14 (0.26) |
| snr_1 | split | AR(1), phi = 0.9 | 90.30 | 90.17 | -0.12 (0.20) | -0.20 (0.28) |
| snr_1 | split | Brent price deviation | 89.22 | 89.50 | 0.28 (0.22) | 0.21 (0.29) |
| snr_1 | split | Brent returns, in time order | 89.78 | 89.69 | -0.10 (0.20) | -0.17 (0.28) |
| snr_1 | split | Brent returns, shuffled | 89.59 | 89.89 | 0.29 (0.20) | 0.22 (0.28) |
| snr_1 | split | IID Gaussian | 89.98 | 90.05 | 0.07 (0.20) |  |
| snr_1 | modsel | AR(1), phi = 0.5 | 89.90 | 89.92 | 0.01 (0.20) | 0.04 (0.26) |
| snr_1 | modsel | AR(1), phi = 0.9 | 89.93 | 90.02 | 0.09 (0.21) | 0.12 (0.28) |
| snr_1 | modsel | Brent price deviation | 89.04 | 89.33 | 0.29 (0.22) | 0.32 (0.29) |
| snr_1 | modsel | Brent returns, in time order | 89.46 | 89.41 | -0.06 (0.20) | -0.03 (0.28) |
| snr_1 | modsel | Brent returns, shuffled | 89.83 | 90.00 | 0.18 (0.20) | 0.21 (0.28) |
| snr_1 | modsel | IID Gaussian | 89.76 | 89.73 | -0.03 (0.20) |  |
| snr_original | naive | AR(1), phi = 0.5 | 88.75 | 87.19 | -1.56 (0.24) | 0.07 (0.24) |
| snr_original | naive | AR(1), phi = 0.9 | 88.67 | 87.62 | -1.04 (0.24) | 0.58 (0.28) |
| snr_original | naive | Brent price deviation | 88.85 | 87.39 | -1.46 (0.24) | 0.17 (0.29) |
| snr_original | naive | Brent returns, in time order | 88.78 | 87.18 | -1.60 (0.24) | 0.03 (0.29) |
| snr_original | naive | Brent returns, shuffled | 88.74 | 87.17 | -1.58 (0.24) | 0.04 (0.29) |
| snr_original | naive | IID Gaussian | 88.89 | 87.27 | -1.62 (0.24) |  |
| snr_original | split | AR(1), phi = 0.5 | 89.95 | 90.14 | 0.19 (0.22) | -0.10 (0.23) |
| snr_original | split | AR(1), phi = 0.9 | 90.11 | 90.18 | 0.07 (0.22) | -0.21 (0.26) |
| snr_original | split | Brent price deviation | 90.04 | 90.12 | 0.08 (0.23) | -0.21 (0.28) |
| snr_original | split | Brent returns, in time order | 89.99 | 89.86 | -0.12 (0.22) | -0.41 (0.27) |
| snr_original | split | Brent returns, shuffled | 89.77 | 90.05 | 0.27 (0.22) | -0.01 (0.27) |
| snr_original | split | IID Gaussian | 89.91 | 90.20 | 0.29 (0.22) |  |
| snr_original | modsel | AR(1), phi = 0.5 | 89.96 | 89.65 | -0.31 (0.23) | 0.10 (0.22) |
| snr_original | modsel | AR(1), phi = 0.9 | 89.98 | 90.12 | 0.14 (0.23) | 0.55 (0.26) |
| snr_original | modsel | Brent price deviation | 90.11 | 89.86 | -0.25 (0.23) | 0.15 (0.27) |
| snr_original | modsel | Brent returns, in time order | 90.00 | 89.58 | -0.43 (0.23) | -0.02 (0.27) |
| snr_original | modsel | Brent returns, shuffled | 90.04 | 89.67 | -0.37 (0.23) | 0.03 (0.27) |
| snr_original | modsel | IID Gaussian | 90.21 | 89.81 | -0.40 (0.23) |  |

## Rolling windows on the Brent series (block-bootstrap standard errors, 250-day blocks)

### Table 1. Coverage and mean width

| design | K | naive | split | modsel | fixed | width naive | width split | width modsel | width fixed | windows |
|---|---|---|---|---|---|---|---|---|---|---|
| ret | 5 | 88.63 (0.77) | 89.72 (0.46) | 89.52 (0.72) | 89.54 (0.76) | 7.45 | 7.86 | 7.70 | 7.75 | 8581 |
| ret | 50 | 87.78 (0.79) | 89.63 (0.45) | 89.42 (0.71) | 89.54 (0.76) | 7.19 | 7.84 | 7.69 | 7.75 | 8581 |
| ret_shuffled | 5 | 89.40 (0.22) | 90.00 (0.17) | 90.15 (0.21) | 90.00 (0.24) | 7.41 | 7.77 | 7.67 | 7.70 | 8581 |
| ret_shuffled | 50 | 88.35 (0.23) | 90.18 (0.20) | 90.00 (0.23) | 90.00 (0.24) | 7.20 | 7.80 | 7.70 | 7.70 | 8581 |
| price | 5 | 87.75 (0.94) | 88.71 (0.56) | 87.75 (0.94) | 83.09 (1.92) | 4.24 | 4.38 | 4.24 | 20.64 | 8582 |
| price | 50 | 87.75 (0.94) | 88.71 (0.56) | 87.75 (0.94) | 83.09 (1.92) | 4.24 | 4.38 | 4.24 | 20.64 | 8582 |
| price_shuffled_returns | 5 | 88.13 (0.70) | 89.04 (0.38) | 88.13 (0.70) | 84.02 (1.77) | 5.33 | 5.47 | 5.33 | 27.35 | 8582 |
| price_shuffled_returns | 50 | 88.13 (0.70) | 89.04 (0.38) | 88.13 (0.70) | 84.02 (1.77) | 5.33 | 5.47 | 5.33 | 27.35 | 8582 |

### Table 2. ModSel-CP minus each other method

| design | K | modsel - naive | modsel - split | modsel - fixed |
|---|---|---|---|---|
| ret | 5 | +0.90 (0.11); width +0.25 | -0.20 (0.36); width -0.16 | -0.01 (0.18); width -0.05 |
| ret | 50 | +1.64 (0.16); width +0.50 | -0.21 (0.37); width -0.15 | -0.12 (0.15); width -0.06 |
| ret_shuffled | 5 | +0.76 (0.11); width +0.26 | +0.15 (0.17); width -0.10 | +0.15 (0.13); width -0.03 |
| ret_shuffled | 50 | +1.65 (0.12); width +0.50 | -0.17 (0.17); width -0.10 | +0.00 (0.14); width +0.00 |
| price | 5 | +0.00 (0.00); width +0.00 | -0.96 (0.51); width -0.14 | +4.66 (1.22); width -16.40 |
| price | 50 | +0.00 (0.00); width +0.00 | -0.96 (0.51); width -0.14 | +4.66 (1.22); width -16.39 |
| price_shuffled_returns | 5 | +0.00 (0.00); width +0.00 | -0.91 (0.44); width -0.14 | +4.10 (1.29); width -22.02 |
| price_shuffled_returns | 50 | +0.00 (0.00); width +0.00 | -0.91 (0.44); width -0.14 | +4.10 (1.29); width -22.02 |

### Table 3. Effect of K (coverage at K = 50 minus K = 5)

| design | method | delta_K_pp | block_bootstrap_se |
|---|---|---|---|
| ret | naive | -0.85 | 0.15 |
| ret | split | -0.09 | 0.15 |
| ret | modsel | -0.10 | 0.15 |
| ret_shuffled | naive | -1.05 | 0.15 |
| ret_shuffled | split | 0.17 | 0.15 |
| ret_shuffled | modsel | -0.15 | 0.13 |
| price | naive | 0.00 | 0.00 |
| price | split | 0.00 | 0.00 |
| price | modsel | 0.00 | 0.00 |
| price_shuffled_returns | naive | 0.00 | 0.00 |
| price_shuffled_returns | split | 0.00 | 0.00 |
| price_shuffled_returns | modsel | 0.00 | 0.00 |

### Table 4. Coverage by period of the test day (`ret` design, K = 50)

| era | windows | cov_naive | cov_split | cov_modsel | cov_fixed |
|---|---|---|---|---|---|
| 1989-99 | 2060 | 86.8 | 89.0 | 88.3 | 88.6 |
| 2000-07 | 1736 | 88.9 | 90.7 | 90.7 | 91.2 |
| 2008-09 | 505 | 86.3 | 88.5 | 88.3 | 87.7 |
| 2010-19 | 2529 | 88.7 | 89.6 | 90.0 | 90.1 |
| 2020-21 | 508 | 87.4 | 90.0 | 89.2 | 90.2 |
| 2022-26 | 1243 | 86.6 | 89.6 | 88.7 | 88.0 |

## Scenario overview (as in the report)

V1: Brent-return noise, original SNR. V2: Brent-return noise, SNR = 1. V3: Brent price-deviation noise, SNR = 1. V4: forecasting real Brent log-returns. V5: forecasting the real Brent price level.

| scenario | K | naive | split | modsel | fixed |
|---|---|---|---|---|---|
| IID (orig. SNR) | 5 | 88.89 (0.22) | 89.91 (0.21) | 90.21 (0.21) | 90.11 (0.21) |
| IID (orig. SNR) | 50 | 87.27 (0.24) | 90.20 (0.21) | 89.81 (0.21) | 90.11 (0.21) |
| V1 | 5 | 88.78 (0.22) | 89.99 (0.21) | 90.00 (0.21) | 89.77 (0.21) |
| V1 | 50 | 87.18 (0.24) | 89.86 (0.21) | 89.58 (0.22) | 89.77 (0.21) |
| IID (SNR = 1) | 5 | 88.39 (0.23) | 89.98 (0.21) | 89.76 (0.21) | 89.74 (0.21) |
| IID (SNR = 1) | 50 | 86.61 (0.24) | 90.05 (0.21) | 89.73 (0.21) | 89.74 (0.21) |
| V2 | 5 | 87.89 (0.23) | 89.78 (0.21) | 89.46 (0.22) | 89.28 (0.22) |
| V2 | 50 | 86.54 (0.24) | 89.69 (0.22) | 89.41 (0.22) | 89.28 (0.22) |
| V3 | 5 | 87.70 (0.23) | 89.22 (0.22) | 89.04 (0.22) | 89.19 (0.22) |
| V3 | 50 | 86.62 (0.24) | 89.50 (0.22) | 89.33 (0.22) | 89.19 (0.22) |
| V4 | 5 | 88.63 (0.77) | 89.72 (0.46) | 89.52 (0.72) | 89.54 (0.76) |
| V4 | 50 | 87.78 (0.79) | 89.63 (0.45) | 89.42 (0.71) | 89.54 (0.76) |
| V5 | 5 | 87.75 (0.94) | 88.71 (0.56) | 87.75 (0.94) | 83.09 (1.92) |
| V5 | 50 | 87.75 (0.94) | 88.71 (0.56) | 87.75 (0.94) | 83.09 (1.92) |

## Figures

![fig1_brent_dependence](../../figures/main/fig1_brent_dependence.png)
![fig2_coverage_by_scenario](../../figures/main/fig2_coverage_by_scenario.png)
![fig3_dependence_shift](../../figures/main/fig3_dependence_shift.png)
![fig4_coverage_width](../../figures/main/fig4_coverage_width.png)

Methods: `naive` = Naive (YK-baseline); `split` = Split selection (YK-split); `modsel` = ModSel-CP; `fixed` = Fixed model.