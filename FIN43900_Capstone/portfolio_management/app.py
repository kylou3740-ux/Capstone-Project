"""FIN 43900 Project 2: Investment Committee Portfolio decision app."""
from datetime import date
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf
from portfolio_core import (annualized_stats, max_drawdown, portfolio_metrics,
                           momentum_12_1, optimize_min_vol, mandate_verdict)

st.set_page_config(page_title="Investment Committee Portfolio | Project 2", layout="wide")
st.title("Investment Committee Portfolio — Investment Decision Application")
st.caption("Course demonstration. Historical estimates are uncertain and are not forecasts or investment advice.")

ASSETS={"Treasury bills / reserve":"SGOV", "Treasury 10-year proxy":"IEF", "Investment-grade bonds":"AGG", "Global equities":"ACWI"}
RISK_ASSETS=list(ASSETS.keys())[1:]
BENCHMARK=pd.Series({"Treasury bills / reserve":0.0,"Treasury 10-year proxy":0.0,"Investment-grade bonds":0.40,"Global equities":0.60})

@st.cache_data(ttl=3600, show_spinner="Downloading price history…")
def get_prices(start, end_exclusive):
    symbols=list(ASSETS.values())
    raw=yf.download(symbols,start=start,end=end_exclusive,auto_adjust=True,progress=False,group_by="column")
    if raw is None or raw.empty: raise ValueError("Price download returned no rows. Check connection, tickers, and dates.")
    close=raw["Close"] if isinstance(raw.columns,pd.MultiIndex) else raw[["Close"]].rename(columns={"Close":symbols[0]})
    close=close.rename(columns={ticker:name for name,ticker in ASSETS.items()})
    close=close.reindex(columns=list(ASSETS)).sort_index().ffill().dropna()
    if close.shape[0]<260: raise ValueError("Less than approximately one year of daily data is available.")
    return close


with st.sidebar:
    st.header("Run controls")
    asof=st.date_input("Decision / data cutoff",date.today())
    history_start=st.date_input("History start",date(2015,1,1))
    estimation_years=st.slider("Estimation window (years)",3,10,5)
    signal_months=st.select_slider("Momentum lookback (months; skips latest month)",[6,9,12],value=12)
    hurdle=st.slider("Estimated annual return hurdle (%)",0.0,15.0,6.5,0.25)/100
    reserve_min=st.slider("Reserve minimum (%)",3,20,3,1)/100
    cost_bps=st.slider("One-way implementation cost (bps)",0,100,10,5)
    stress_return_shift=st.slider("Stress: shift annual return estimates (percentage points)",-5.0,5.0,0.0,0.5)/100
    st.caption("Inputs are stress controls. The return hurdle is not a forecast or a guarantee.")

st.info("**Mandate summary:** $100m reserve; $750,000 quarterly payout; CPI + 4% over rolling five-year periods; 7-year horizon; 60/40 reference benchmark. Lab 13 constraints are carried forward, but several are not fully measurable in this prototype.")
if history_start>=asof:
    st.error("History start must be earlier than the cutoff.")
    st.stop()
try:
    end_exclusive=(pd.Timestamp(asof)+pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    daily=get_prices(history_start.isoformat(),end_exclusive)
    daily=daily.loc[daily.index<=pd.Timestamp(asof)]
    month_prices=daily.resample("ME").last().dropna()
    # Exclude incomplete month-end from monthly signal/return series.
    latest_month_end=pd.Timestamp(asof).to_period("M").to_timestamp("M")
    if pd.Timestamp(asof).date()<latest_month_end.date(): latest_month_end-=pd.offsets.MonthEnd(1)
    month_prices=month_prices.loc[month_prices.index<=latest_month_end]
    monthly_returns=month_prices.pct_change().dropna()
    if len(monthly_returns)<36: st.error("At least 36 monthly return observations are required."); st.stop()
    estimation=monthly_returns.tail(estimation_years*12)
    expected=estimation.mean()*12+stress_return_shift
    covariance=estimation.cov()*12
    signal=momentum_12_1(month_prices,signal_months)
    st.subheader("1 — Data status and point-in-time signal")
    a,b,c=st.columns(3); a.metric("Last daily price date",daily.index.max().date().isoformat()); b.metric("Monthly return observations",len(monthly_returns)); c.metric("As-of cutoff",asof.isoformat())
    st.write("**Momentum signal:** cumulative price return over the chosen lookback, ending one full month before the cutoff. The signal ranks risk sleeves; it is not presented as proven alpha.")
    st.dataframe(signal.to_frame("Momentum signal").style.format("{:.2%}"),use_container_width=True)
    selected=signal.loc[RISK_ASSETS].sort_values(ascending=False).head(2).index.tolist()
    st.write("Selected risk sleeves:",", ".join(selected))
    # Baseline 1 equal weight, baseline 2 inverse-volatility; benchmark is displayed as context.
    equal=pd.Series(0.25,index=list(ASSETS))
    vol=estimation.std(ddof=1)*np.sqrt(12)
    inv=pd.Series(0.0,index=list(ASSETS)); inv[RISK_ASSETS]=1/vol[RISK_ASSETS].replace(0,np.nan)
    inv=inv.fillna(0); inv=inv/inv.sum()
    # Constrained portfolio: reserve bills plus the top two momentum risk sleeves; min-vol feasible grid.
    selected_assets=["Treasury bills / reserve"]+selected
    selected_expected=expected[selected_assets]
    selected_cov=covariance.loc[selected_assets,selected_assets]
    optimized=optimize_min_vol(selected_expected,selected_cov,{"Treasury bills / reserve"},reserve_min,hurdle,step=0.05)
    constrained=pd.Series(0.0,index=list(ASSETS))
    if optimized is not None: constrained.loc[optimized["weights"].index]=optimized["weights"]
    portfolios={"Equal weight baseline":equal,"Inverse-volatility baseline":inv}
    if optimized is not None:
        portfolios["Constrained momentum portfolio"]=constrained
    st.subheader("2 — Allocations")
    alloc=pd.DataFrame(portfolios)*100
    st.dataframe(alloc.style.format("{:.1f}%"),use_container_width=True)
    st.bar_chart(alloc)
    st.subheader("3 — In-sample performance and risk comparison")
    rows = []
    histories = {}

    # Compare the candidate portfolios with the mandate's 60% equity / 40% bond benchmark.
    comparison_portfolios = {
        **portfolios,
        "60/40 reference benchmark": BENCHMARK
    }
    comparison_returns = monthly_returns.tail(estimation_years * 12)

    for name, w in comparison_portfolios.items():
        metrics = portfolio_metrics(w, comparison_returns, cost_bps)
        histories[name] = metrics["returns"]
        rows.append({
            "Portfolio": name,
            "Annualized historical return": metrics["annualized_return"],
            "Annualized volatility": metrics["annualized_volatility"],
            "Max drawdown": metrics["max_drawdown"],
            "Reserve weight": w.get("Treasury bills / reserve", 0)
        })

    st.dataframe(
        pd.DataFrame(rows).set_index("Portfolio").style.format("{:.2%}"),
        use_container_width=True
    )
    st.caption(
        "This is an in-sample historical comparison: the candidate strategy is developed "
        "using information from the selected historical window. It is descriptive, not an "
        "out-of-sample test. The 60/40 reference benchmark uses the same dates and "
        "one-time implementation-cost assumption."
    )
    wealth=pd.DataFrame({k:(1+v.fillna(0)).cumprod() for k,v in histories.items()})
    st.line_chart(wealth)
    st.subheader("4 — Mandate verdicts")
    verdict_rows=[]
    for name,w in portfolios.items():
        v=mandate_verdict(w,reserve_min)
        verdict_rows.append({"Portfolio":name,"Verdict":v["verdict"],"Rule results": "; ".join(v["checks"]),"Unverified hard rules":v["unverified"]})
    st.dataframe(pd.DataFrame(verdict_rows),use_container_width=True)
    st.warning("Conservative interpretation: an overall mandate PASS is not awarded because ETF look-through issuer concentration, 5-business-day liquidity, annual turnover, and the 10% calendar-year loss rule are not fully verified. These are reported as unverified rather than assumed compliant.")
    st.subheader("5 — Stress run and stop condition")
    st.write(f"Stress inputs currently applied: return-estimate shift **{stress_return_shift:+.1%}**; estimation window **{estimation_years} years**; one-way trading-cost estimate **{cost_bps} bps**; reserve floor **{reserve_min:.0%}**; annual hurdle **{hurdle:.1%}**.")
    if optimized is None:
        st.error("STOP CONDITION TRIGGERED: no feasible portfolio satisfies the selected return hurdle and reserve floor. Do not force an allocation or relax hard constraints automatically.")
    elif any(mandate_verdict(w,reserve_min)["verdict"]!="PASS—coded checks only" for w in portfolios.values()):
        st.warning("STOP / REVIEW: at least one coded rule failed. Do not recommend that portfolio without reviewing the failed rule.")
    else:
        st.success("No coded allocation rule failed. This is not a full mandate pass because several hard rules remain unverified.")
    st.caption("Use the controls to repeat the stress run with a different estimation window, return shift, hurdle, cost, and reserve floor. Record inputs, prediction, output, and decision impact.")
    st.subheader("6 — Out-of-sample and sensitivity validation")
    st.write(
        "Chronological holdout design: the first 70% of available monthly returns is used "
        "for estimation and portfolio construction; the final 30% is reserved for evaluation. "
        "Portfolio weights and selected risk sleeves are frozen before the holdout period is scored."
    )

    all_monthly_returns = monthly_returns.copy()
    split_index = int(len(all_monthly_returns) * 0.70)
    training_returns = all_monthly_returns.iloc[:split_index].copy()
    holdout_returns = all_monthly_returns.iloc[split_index:].copy()

    if len(training_returns) < 36 or len(holdout_returns) < 12:
        st.warning(
            "Holdout validation unavailable: at least 36 training months and "
            "12 holdout months are required. Extend the history start date or review the data cutoff."
        )
    else:
        training_end = training_returns.index[-1]
        holdout_start = holdout_returns.index[0]
        training_prices = month_prices.loc[month_prices.index <= training_end].copy()

        st.write(
            f"**Training period:** {training_returns.index.min().date()} through "
            f"{training_end.date()} ({len(training_returns)} monthly returns)"
        )
        st.write(
            f"**Untouched holdout period:** {holdout_start.date()} through "
            f"{holdout_returns.index.max().date()} ({len(holdout_returns)} monthly returns)"
        )

        # Construct all candidate weights using training data only.
        train_expected = training_returns.mean() * 12 + stress_return_shift
        train_covariance = training_returns.cov() * 12
        train_signal = momentum_12_1(training_prices, signal_months)

        if train_signal.empty or not set(RISK_ASSETS).issubset(train_signal.index):
            st.warning("Holdout optimizer unavailable: insufficient training-period prices for the momentum signal.")
            holdout_portfolios = {
                "Equal weight baseline": pd.Series(0.25, index=list(ASSETS)),
                "60/40 reference benchmark": BENCHMARK
            }
        else:
            train_selected = train_signal.loc[RISK_ASSETS].sort_values(ascending=False).head(2).index.tolist()
            st.write("**Risk sleeves selected using training data only:** " + ", ".join(train_selected))

            train_equal = pd.Series(0.25, index=list(ASSETS))
            train_vol = training_returns.std(ddof=1) * np.sqrt(12)
            train_inverse = pd.Series(0.0, index=list(ASSETS))
            train_inverse[RISK_ASSETS] = 1 / train_vol[RISK_ASSETS].replace(0, np.nan)
            train_inverse = train_inverse.fillna(0)
            if train_inverse.sum() > 0:
                train_inverse = train_inverse / train_inverse.sum()

            train_selected_assets = ["Treasury bills / reserve"] + train_selected
            train_optimized = optimize_min_vol(
                train_expected[train_selected_assets],
                train_covariance.loc[train_selected_assets, train_selected_assets],
                {"Treasury bills / reserve"},
                reserve_min,
                hurdle,
                step=0.05
            )

            holdout_portfolios = {
                "Equal weight baseline": train_equal,
                "Inverse-volatility baseline": train_inverse,
                "60/40 reference benchmark": BENCHMARK
            }
            if train_optimized is not None:
                train_constrained = pd.Series(0.0, index=list(ASSETS))
                train_constrained.loc[train_optimized["weights"].index] = train_optimized["weights"]
                holdout_portfolios["Constrained momentum portfolio"] = train_constrained
                st.write("**Frozen training-period constrained weights:**")
                st.dataframe(
                    (train_constrained * 100).to_frame("Training-period weight").style.format("{:.1f}%"),
                    use_container_width=True
                )
            else:
                st.warning(
                    "No feasible constrained portfolio was found using training data only. "
                    "The holdout comparison will still show the non-optimized baselines and benchmark."
                )

        # Score the frozen weights on the later holdout period. No optimizer is called here.
        holdout_rows = []
        holdout_histories = {}
        for name, frozen_weights in holdout_portfolios.items():
            holdout_result = portfolio_metrics(frozen_weights, holdout_returns, cost_bps)
            holdout_histories[name] = holdout_result["returns"]
            holdout_rows.append({
                "Portfolio": name,
                "Holdout annualized return": holdout_result["annualized_return"],
                "Holdout annualized volatility": holdout_result["annualized_volatility"],
                "Holdout max drawdown": holdout_result["max_drawdown"],
                "Reserve weight": frozen_weights.get("Treasury bills / reserve", 0)
            })

        st.markdown("**Untouched holdout results — frozen weights**")
        st.dataframe(
            pd.DataFrame(holdout_rows).set_index("Portfolio").style.format("{:.2%}"),
            use_container_width=True
        )
        st.line_chart(
            pd.DataFrame({name: (1 + series.fillna(0)).cumprod()
                          for name, series in holdout_histories.items()})
        )
        st.caption(
            "Holdout weights are fixed before scoring. The transaction-cost assumption is "
            "applied once to the first holdout return by the existing portfolio_metrics function. "
            "The holdout period is historical and does not guarantee future performance."
        )

        st.markdown("**Training-window and expected-return sensitivity**")
        st.write(
            "The table below rebuilds weights using only the training period, then scores each "
            "result on the same untouched holdout period. The return-estimate shifts are applied "
            "to training-period annualized arithmetic estimates only."
        )
        sensitivity_rows = []
        for window_years in [3, 5, 7]:
            required_months = window_years * 12
            if len(training_returns) < required_months:
                sensitivity_rows.append({
                    "Training window": f"{window_years} years",
                    "Return-estimate shift": "—",
                    "Status": "Insufficient training history",
                    "Selected sleeves": "—",
                    "Holdout annualized return": np.nan,
                    "Holdout volatility": np.nan,
                    "Holdout max drawdown": np.nan
                })
                continue

            window_returns = training_returns.tail(required_months)
            window_expected_base = window_returns.mean() * 12
            window_covariance = window_returns.cov() * 12
            window_prices = training_prices.copy()

            for shift in [-0.02, 0.0, 0.02]:
                shifted_expected = window_expected_base + shift
                window_signal = momentum_12_1(window_prices, signal_months)
                if window_signal.empty or not set(RISK_ASSETS).issubset(window_signal.index):
                    sensitivity_rows.append({
                        "Training window": f"{window_years} years",
                        "Return-estimate shift": f"{shift:+.1%}",
                        "Status": "Insufficient momentum history",
                        "Selected sleeves": "—",
                        "Holdout annualized return": np.nan,
                        "Holdout volatility": np.nan,
                        "Holdout max drawdown": np.nan
                    })
                    continue

                window_selected = window_signal.loc[RISK_ASSETS].sort_values(ascending=False).head(2).index.tolist()
                window_assets = ["Treasury bills / reserve"] + window_selected
                window_solution = optimize_min_vol(
                    shifted_expected[window_assets],
                    window_covariance.loc[window_assets, window_assets],
                    {"Treasury bills / reserve"},
                    reserve_min,
                    hurdle,
                    step=0.05
                )
                if window_solution is None:
                    sensitivity_rows.append({
                        "Training window": f"{window_years} years",
                        "Return-estimate shift": f"{shift:+.1%}",
                        "Status": "No feasible constrained portfolio",
                        "Selected sleeves": ", ".join(window_selected),
                        "Holdout annualized return": np.nan,
                        "Holdout volatility": np.nan,
                        "Holdout max drawdown": np.nan
                    })
                    continue

                frozen_sensitivity_weights = pd.Series(0.0, index=list(ASSETS))
                frozen_sensitivity_weights.loc[window_solution["weights"].index] = window_solution["weights"]
                sensitivity_result = portfolio_metrics(
                    frozen_sensitivity_weights, holdout_returns, cost_bps
                )
                sensitivity_rows.append({
                    "Training window": f"{window_years} years",
                    "Return-estimate shift": f"{shift:+.1%}",
                    "Status": "Feasible",
                    "Selected sleeves": ", ".join(window_selected),
                    "Holdout annualized return": sensitivity_result["annualized_return"],
                    "Holdout volatility": sensitivity_result["annualized_volatility"],
                    "Holdout max drawdown": sensitivity_result["max_drawdown"]
                })

        sensitivity_table = pd.DataFrame(sensitivity_rows)
        st.dataframe(
            sensitivity_table.style.format({
                "Holdout annualized return": "{:.2%}",
                "Holdout volatility": "{:.2%}",
                "Holdout max drawdown": "{:.2%}"
            }, na_rep="—"),
            use_container_width=True
        )
        st.caption(
            "Sensitivity results are descriptive. A single chronological split and a small set "
            "of historical windows do not establish statistical robustness or future alpha."
        )

    st.subheader("7 — Recommendation")
    st.write("**Preliminary recommendation: PILOT / DEFER FULL ADOPTION.** The signal is simple and transparent but not demonstrated to deliver alpha. Historical sample estimates are unstable, and mandate rules remain partly unverified.")
    st.write("**Illustrative pilot range:** 0–10% of reserve assets, only after committee approval, data verification, and completion of mandate checks. This range is a project judgment—not an optimizer output.")
    st.write("**Monitoring / reversal triggers:** point-in-time data cannot be reproduced; reserve or liquidity requirement is breached; a hard mandate rule fails; optimizer becomes infeasible; allocations change materially under small assumption/window changes; or actual costs exceed the stress assumption.")
    st.subheader("8 — Data export")
    if st.button("Save downloaded daily prices to data/prices.csv"):
        daily.to_csv("data/prices.csv")
        st.success("Saved data/prices.csv. Commit only if the project submission permits the dataset and licensing terms.")
except Exception as exc:
    st.error(f"Application run failed: {exc}")
    st.caption("Check network access, Yahoo Finance availability, package installation, ticker data, and selected dates. A failure is not a portfolio result.")
