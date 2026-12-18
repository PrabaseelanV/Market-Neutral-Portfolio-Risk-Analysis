# Data access and units

The archived Group 2 research uses a workbook with a single sheet named `monthly returns`, read with row 2 as the header. The workbook was retrieved from the source identified in the archived notebook, `ROCCYK/Econometrics_Data`, file `Dataset.xlsx` (Git blob SHA `47ffe955fab15d015a30b08a74a1023a39fff0eb`). All 240 monthly observations, Jan 2001 through Dec 2020, were available for private verification. The original workbook is not redistributed here.

Access may be subject to the terms of WRDS, the original data providers and your academic affiliation. Obtain your own authorized copy; a publicly accessible file is not itself evidence of permission to redistribute licensed data.

## Expected workbook schema, in column order

| Columns | Meaning / unit |
|---|---|
| Date | Month-end date |
| BMO, BNS, CM, NA, RY, TD | Stock returns, expressed in percent |
| MktIndex | S&P/TSX Composite Index return (decimal; not used directly) |
| MktRF, SMB, HML | Market excess return, size factor, value factor (decimal, converted to percent) |
| RF | Monthly risk-free rate (decimal, converted to percent) |
| UMD | Momentum factor (unused) |
| Six existing excess-return columns | Ignored; returns are recomputed after harmonizing units |

The original report attributes stock/index returns to WRDS and SMB/HML to the Kenneth R. French Data Library. These source descriptions are based on the archive rather than independent reconstructions of the vendor data. All original monthly observations should be kept outside the public repository.

The repository contains only aggregate results, figures and reproducibility code. To replicate, obtain the original workbook using authorized access and pass its local path to the script.
