"""Independent implementation of the archived Group 2 market-neutral study.

Requires the authorized original workbook, not redistributed with this repository.
Usage: python src/replicate.py --data /path/to/Dataset.xlsx
Publishes only aggregate regression/statistical results, not raw monthly observations.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
FIRMS = ["BMO", "BNS", "CM", "NA", "RY", "TD"]
PAIRS = [("BMO","BNS"),("CM","NA"),("RY","TD")]
FACTORS = ["MktRF", "SMB", "HML"]

def load_data(path):
    data = pd.read_excel(path, sheet_name="monthly returns", header=1).dropna(axis=1, how="all")
    data.columns = ["Date", *FIRMS, "MktIndex", *FACTORS, "RF", "UMD", *[f"{f}_stored_ex" for f in FIRMS]]
    data["Date"] = pd.to_datetime(data.Date)
    data = data.set_index("Date").sort_index()
    expected = pd.date_range("2001-01-31", "2020-12-31", freq="ME")
    if not data.index.equals(expected):
        raise ValueError("Expected 240 complete, unique monthly observations from Jan 2001 to Dec 2020.")
    cols = FIRMS + FACTORS + ["RF"]
    data[cols] = data[cols].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(data[cols].to_numpy()).all():
        raise ValueError("Missing or non-finite data.")
    # The original notebook uses percentage stock returns, decimal factors/RF.
    # Recompute excess returns instead of relying on precomputed workbook columns.
    data[FACTORS + ["RF"]] *= 100
    for firm in FIRMS:
        data[f"{firm}_ex"] = data[firm] - data.RF
    return data

def regression(y, factors):
    X = np.column_stack([np.ones(len(factors)), factors[FACTORS].to_numpy()])
    Y = np.asarray(y)
    b = np.linalg.lstsq(X,Y,rcond=None)[0]
    error = Y-X@b
    df = len(Y)-X.shape[1]
    se = np.sqrt((error@error/df)*np.diag(np.linalg.inv(X.T@X)))
    t = b/se
    p = 2*stats.t.sf(np.abs(t),df)
    critical = stats.t.ppf(.975,df)
    return dict(alpha=b[0], alpha_p=p[0], beta=b[1], beta_p=p[1], beta_se=se[1],
                beta_ci_low=b[1]-critical*se[1], beta_ci_high=b[1]+critical*se[1],
                smb=b[2], hml=b[3], r2=1-(error@error)/((Y-Y.mean())@(Y-Y.mean())))

def analyze(data):
    periods = {"In-sample": data.loc[:"2010-12-31"], "Out-of-sample": data.loc["2011-01-01":]}
    assert all(len(d)==120 for d in periods.values())
    train=periods["In-sample"]
    equity=pd.DataFrame([dict(bank=f,**regression(train[f"{f}_ex"],train)) for f in FIRMS])
    betas=equity.set_index("bank").beta
    ratios=pd.DataFrame([dict(pair=f"{l}-{s}",long_beta=betas[l],short_beta=betas[s],
                               hedge_ratio=betas[l]/betas[s],
                               net_beta=betas[l]-(betas[l]/betas[s])*betas[s]) for l,s in PAIRS])
    rows=[]
    for name, sample in periods.items():
        ret=pd.DataFrame({f"{l}-{s}":sample[f"{l}_ex"]-(betas[l]/betas[s])*sample[f"{s}_ex"] for l,s in PAIRS})
        ret["Full"] = ret.mean(axis=1)
        for col in ret:
            y=ret[col]
            t,p=stats.ttest_1samp(y,0)
            rows.append(dict(period=name,portfolio=col,observations=len(y),mean_pct=y.mean(),
                vol_pct=y.std(ddof=1),sharpe_ann=np.sqrt(12)*y.mean()/y.std(ddof=1),mean_t=t,mean_p=p,
                **regression(y,sample)))
    return equity,ratios,pd.DataFrame(rows)

def reference_check(result):
    # Independently compare against rounded figures in the archived report.
    archived = {
        "BMO-BNS": [-.252,4.936,-.177,-.343,0,.373,3.426,.378,.347,.225],
        "CM-NA": [-.276,6.295,-.152,-.714,0,-.307,2.805,-.380,-.279,-.081],
        "RY-TD": [.350,4.407,.275,.256,0,.326,2.247,.503,.315,.284],
        "Full": [-.059,3.131,-.065,-.267,0,.131,1.732,.261,.128,.143],
    }
    columns=["mean_pct","vol_pct","sharpe_ann","alpha","beta"]
    for name,expected in archived.items():
        actual=result[result.portfolio.eq(name)][columns].to_numpy().flatten()
        np.testing.assert_allclose(actual,expected,atol=.00056,rtol=0)
    assert (result[result.period.eq("In-sample")].beta.abs()<1e-10).all()

def make_figures(res, equity, ratios, out):
    out.mkdir(exist_ok=True,parents=True)
    plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,
                         "axes.titleweight":"bold","text.color":"#17304b","axes.labelcolor":"#34485b"})
    navy="#1d456d"; teal="#00887d"; gray="#a9b6c2"; red="#ad5b32"
    names=["BMO–BNS","CM–NA","RY–TD","Full"]
    test=res[res.period.eq("Out-of-sample")].reset_index(drop=True)
    train=res[res.period.eq("In-sample")].reset_index(drop=True)
    # Report exact beta estimates and conventional 95% confidence intervals for the held-out period.
    fig,ax=plt.subplots(figsize=(8.6,4))
    y=np.arange(4)
    ax.axvline(0,color=gray,lw=1.5,ls="--")
    lower=test.beta-test.beta_ci_low; upper=test.beta_ci_high-test.beta
    ax.errorbar(test.beta,y,xerr=np.vstack([lower,upper]),fmt="o",color=navy,capsize=5,ms=8)
    for i,v in enumerate(test.beta): ax.text(test.beta_ci_high[i]+.014,i,f"{v:+.3f}",va="center",fontsize=10)
    ax.set(yticks=y,yticklabels=names,xlabel="Market-factor beta (95% OLS confidence interval)",
           title="Fixed hedges did not retain market neutrality out of sample")
    ax.invert_yaxis();ax.grid(axis="x",alpha=.18);ax.set_xlim(-.32,.55)
    fig.tight_layout(); fig.savefig(out/"market_beta_drift.png",dpi=180,bbox_inches="tight");plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.6,4))
    x=np.arange(4)
    a=ax.bar(x-.19,train.vol_pct,.38,color=gray,label="2001–2010")
    b=ax.bar(x+.19,test.vol_pct,.38,color=teal,label="2011–2020")
    for bars in [a,b]:ax.bar_label(bars,fmt="%.2f",padding=3,fontsize=9)
    ax.set(xticks=x,xticklabels=names,ylabel="Monthly spread volatility (%)",ylim=(0,7.3),
           title="Diversifying three pairs reduced spread volatility")
    ax.grid(axis="y",alpha=.18);ax.legend(frameon=False)
    fig.tight_layout();fig.savefig(out/"volatility_comparison.png",dpi=180,bbox_inches="tight");plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.6,4))
    a=ax.bar(x-.19,train.sharpe_ann,.38,color=gray,label="2001–2010")
    b=ax.bar(x+.19,test.sharpe_ann,.38,color=teal,label="2011–2020")
    for bars in [a,b]:ax.bar_label(bars,fmt="%.2f",padding=3,fontsize=9)
    ax.axhline(0,color=navy,lw=.8)
    ax.set(xticks=x,xticklabels=names,ylabel="Annualized spread Sharpe (√12 convention)",ylim=(-.51,.67),
           title="Positive risk-adjusted returns were weak and inconsistent")
    ax.grid(axis="y",alpha=.18);ax.legend(frameon=False,loc="upper left")
    fig.tight_layout();fig.savefig(out/"sharpe_comparison.png",dpi=180,bbox_inches="tight");plt.close(fig)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,required=True,help="Authorized original Dataset.xlsx")
    p.add_argument("--output",type=Path,default=ROOT/"reproduced")
    p.add_argument("--check-reference",action="store_true",help="Check results against rounded archive figures")
    a=p.parse_args()
    equity,ratios,res=analyze(load_data(a.data))
    if a.check_reference:
        reference_check(res)
        print("Verified 40 archived numerical metrics within 0.00056 (allowing two-stage rounding).")
    a.output.mkdir(exist_ok=True,parents=True)
    equity.to_csv(a.output/"bank_factor_loadings.csv",index=False,float_format="%.8f")
    ratios.to_csv(a.output/"hedge_ratios.csv",index=False,float_format="%.8f")
    res.to_csv(a.output/"portfolio_metrics.csv",index=False,float_format="%.8f")
    make_figures(res,equity,ratios,a.output/"figures")
    print(res[["period","portfolio","mean_pct","vol_pct","sharpe_ann","alpha","alpha_p","beta","beta_p","mean_p"]].to_string(index=False))
if __name__=="__main__":
    main()
