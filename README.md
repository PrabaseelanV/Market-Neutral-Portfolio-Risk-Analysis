# Market-Neutral Portfolio Construction & Risk Analysis

**Quantitative finance · Financial econometrics · Equity factor exposure · Portfolio risk**

Graduate research completed by **Group 2**, Financial Econometrics, Ontario Tech University (April 2026). Presented in the professional portfolio of **Prabaseelan Vettivelu**, Master of Financial Data Analytics student. This repository documents collaborative coursework and a separate independently implemented replication; it does not claim sole authorship of the underlying research.

## Research question

Can a fixed-hedge long–short portfolio formed from six Canadian bank equities remain market-neutral and produce statistically significant spread returns outside the estimation period?

| Universe | Estimation period | Holdout period |
| --- | --- | --- |
| Six Canadian banks | Jan 2001–Dec 2010 (120 months) | Jan 2011–Dec 2020 (120 months) |

## Key findings

- Fixed market-factor hedge ratios produced approximately zero in-sample beta by construction.
- Out-of-sample full-portfolio market beta increased to **+0.1426** (p = 0.0053, conventional OLS), demonstrating statistically significant residual market exposure.
- The full portfolio's out-of-sample mean monthly spread return was **+0.131%**, with **1.732%** monthly volatility and annualized spread Sharpe of **0.261**.
- The estimated full-portfolio alpha (0.128% per month, p = 0.412) was not statistically significant, nor was its mean return (p = 0.410).
- None of the tested pair or full-portfolio means or intercepts was statistically different from zero at the 5% level in either period. This is a lack of evidence for significant abnormal returns, not proof that they cannot occur.

![Market factor beta drift with confidence intervals](figures/market_beta_drift.png)

## Methodology

1. Align 240 monthly observations and reconcile return units: the archived workbook's stock returns are percentages and the factors and risk-free rate are decimals. Convert the latter to percentage units and recompute excess returns.
2. Estimate each stock's in-sample Fama–French three-factor-style regression: excess stock return = alpha + market beta × market excess return + SMB loading × SMB + HML loading × HML + error.
3. Construct fixed hedge ratios from the in-sample market betas, with one unit long and h units short, where h = beta(long) / beta(short). The three pairs are BMO–BNS, CM–NA, and RY–TD.
4. Average the three pair spread series equally. Keep the estimated hedge ratios unchanged through the ten-year out-of-sample holdout.
5. Regress the pair and combined spread returns on the same factors and calculate monthly mean, standard deviation, annualized Sharpe (monthly mean / sample standard deviation × √12), and conventional two-sided t-tests.

Stock and market-return data are from WRDS according to the archived group report. The report identifies the S&P/TSX Composite Index as the market proxy and the one-month Treasury bill rate as the risk-free proxy; SMB and HML come from the Kenneth R. French Data Library. See [data notes](data/README.md).

### In-sample hedge construction

| Pair | Long market beta | Short market beta | Fixed short hedge ratio |
| --- | ---: | ---: | ---: |
| BMO–BNS | 0.5947 | 0.6884 | 0.8638 |
| CM–NA | 0.6343 | 0.6455 | 0.9828 |
| RY–TD | 0.6086 | 0.8724 | 0.6976 |

A hedge ratio calibrated from the same estimates used to assess historical beta will mechanically eliminate estimated market exposure in the training window. Only the subsequent holdout tests the stability of that calibration.

## Out-of-sample results

| Portfolio | Mean monthly spread (%) | Monthly volatility (%) | Annualized Sharpe | Market beta | Beta p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| BMO–BNS | +0.373 | 3.426 | +0.378 | +0.225 | 0.0264 |
| CM–NA | -0.307 | 2.805 | -0.379 | -0.081 | 0.3434 |
| RY–TD | +0.326 | 2.247 | +0.503 | +0.284 | <0.001 |
| Full portfolio | +0.131 | 1.732 | +0.261 | +0.143 | 0.0053 |

Metrics are recomputed and rounded directly from the workbook; the archived report used some intermediate rounding (e.g., CM–NA Sharpe -0.380). Betas and p-values come from conventional OLS regressions. Sharpe ratios here describe spread series under the original convention, not realized fund performance.

![Volatility comparisons](figures/volatility_comparison.png)

![Risk-adjusted spread performance](figures/sharpe_comparison.png)

## Risk-management interpretation

The project shows why an in-sample hedge should not be confused with a robust risk-control process. The holdout demonstrates material factor-exposure drift despite static hedge ratios, while equal diversification across spreads reduced volatility. The study evaluates a market-risk hedge, not a fully factor-neutral strategy. Candidate research extensions include rolling-window estimation, explicit SMB and HML constraints, trading-cost/borrow-cost sensitivity and a separate prospective evaluation. These extensions were not tested in the original study.

## Reproducibility

The independent NumPy/SciPy implementation reproduced **40 core archived metrics within 0.00056** (allowing two-stage rounding), including mean, volatility, annualized Sharpe, alpha and market beta for four portfolios across both periods. It also regenerated conventional OLS confidence intervals and p-values and the three summary charts.

- [Replication script](src/replicate.py)
- [Aggregate portfolio metrics](results/portfolio_metrics.csv)
- [Bank factor loadings](results/bank_factor_loadings.csv)
- [Hedge ratios](results/hedge_ratios.csv)
- [Data access and schema](data/README.md)

With independently authorized access to the original workbook, run:

```bash
python -m pip install -r requirements.txt
python src/replicate.py --data /path/to/Dataset.xlsx --check-reference
```

Outputs are written to the local ignored `reproduced/` directory. No raw observations are exported by the script. The original workbook is not distributed here: it includes historical data sourced through WRDS, and redistribution rights have not been separately verified.

## Limitations

- Historical single-sector, six-stock sample; no demonstrated generalizability or predictive investment performance.
- The spread is an unnormalized excess-return difference per unit of the long leg, not a return on invested capital; gross/net capital exposures, funding, short-borrow and margin requirements are not modeled. Dollar neutrality is not imposed.
- The market factor is targeted; industry, size and value neutrality are not established.
- Trading costs, borrowing costs, rebalancing and implementation frictions are omitted.
- Reported inference uses conventional OLS/t-tests; dependence, heteroskedasticity, parameter uncertainty, pair-selection effects and multiple testing can affect significance. The replicated script does not reproduce the archived notebook's supplementary HAC exercise.
- The underlying dataset's exact source vintage and licensing were not reconstructed. Findings reflect the archived workbook and original unit conversion.

## Tools

Python · pandas · NumPy · SciPy · Matplotlib · OLS · Factor exposure · Hypothesis testing · Out-of-sample validation

## Attribution

Based on Group 2's Financial Econometrics research (Ontario Tech University, April 22, 2026). The underlying academic work is collaborative, shared with permission confirmed by the portfolio owner. Specific individual contributions have not been supplied; the replication code and visuals are portfolio adaptations. This is an academic historical analysis, not an investment recommendation.
