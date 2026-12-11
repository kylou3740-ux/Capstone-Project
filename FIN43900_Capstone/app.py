"""FIN 43900 integrated financial analysis system — educational prototype."""
import json
import math
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT / "corporate_finance"))
sys.path.insert(0, str(ROOT / "portfolio_management"))
sys.path.insert(0, str(ROOT / "robo_advisor"))

import model
from robo_core import load_history, client_allocation, metrics, largest_stock_share
from ai_component.client_letter import generate_letter


def validate_cross_component_inputs(base_value, stressed_value, review_threshold):
    """Reject missing or invalid values before calculating an investment-review result."""
    if base_value is None or stressed_value is None:
        raise ValueError("Apple valuation input is missing; investment review is blocked.")
    try:
        base_value = float(base_value)
        stressed_value = float(stressed_value)
        review_threshold = float(review_threshold)
    except (TypeError, ValueError):
        raise ValueError("Apple valuation and review threshold must be numeric.")
    if not math.isfinite(base_value) or base_value <= 0:
        raise ValueError("Baseline Apple valuation must be finite and greater than zero.")
    if not math.isfinite(stressed_value) or stressed_value <= 0:
        raise ValueError("Stressed Apple valuation must be finite and greater than zero.")
    if not math.isfinite(review_threshold) or not 0 < review_threshold < 1:
        raise ValueError("Investment-review threshold must be greater than 0% and less than 100%.")
    return base_value, stressed_value, review_threshold


st.set_page_config(page_title="Integrated Financial Analysis System", layout="wide")
st.title("Integrated Financial Analysis System")
st.caption("FIN 43900 capstone prototype | Educational analysis, not investment advice.")
st.info(
    "AI disclosure: ChatGPT was used to help assemble and document this prototype. "
    "The analyst must verify the code, evidence, assumptions and final decisions. "
    "All analysis and investment decisions remain the analyst’s responsibility. "
    "Education, not investment advice."
)

t1, t2, t3 = st.tabs(["Corporate valuation", "Portfolio integration", "Robo-advisor & AI letter"])

with t1:
    st.header("Apple corporate-finance component")
    st.warning(
        "Inherited Project 1 inputs are provisional. Reconcile filing periods, cash/debt bridge, "
        "diluted shares, market price date and peer definitions before relying on valuation."
    )
    try:
        report = model.run_report()
        d = report["dcf"]
        a = report["assumptions"]
        c1, c2, c3 = st.columns(3)
        c1.metric("DCF value/share", f"${d['value_per_share']:.2f}")
        c2.metric("PV terminal value / EV", f"{d['terminal_value_share']:.1%}")
        c3.metric("Market reference", f"${a['market_price']:.2f}", str(a["market_price_date"]))
        st.write("Forecast and assumptions inherited from Project 1. These are not independently refreshed in this capstone build.")
        st.dataframe(pd.DataFrame({f"FY{y}E": report["forecast"][y] for y in model.YEARS}).T)
        st.subheader("Valuation sensitivity")
        st.dataframe(pd.DataFrame(report["sensitivity"]))
    except Exception as e:
        st.error(f"Project 1 model did not run: {e}")

with t2:
    st.header("Cross-component integration")
    st.write(
        "This overlay passes an Apple-specific valuation stress result into the investment "
        "decision review. It does not translate a single-stock DCF into portfolio weights "
        "or assume that the portfolio holds a known amount of Apple."
    )

    try:
        base_report = model.run_report()
        base_value = float(base_report["dcf"]["value_per_share"])
        st.subheader("1 — Corporate-finance input: Apple valuation stress")
        st.caption(
            "The baseline is the inherited Project 1 DCF. Adjust the downside assumptions "
            "to test how a weaker Apple valuation changes the investment-system review status."
        )
        with st.form("cross_component_stress"):
            stress_growth = st.slider(
                "Apple stressed annual revenue growth (%)", 0.0, 6.0, 0.0, 0.5
            ) / 100
            stress_wacc = st.slider(
                "Apple stressed WACC (%)", 8.0, 12.0, 10.5, 0.25
            ) / 100
            review_threshold = st.slider(
                "Valuation decline that triggers investment review (%)", 5, 30, 15, 1
            ) / 100
            simulate_missing_input = st.checkbox(
                "Simulate missing stressed valuation (failure test)",
                value=False,
                help="Test-only control: deliberately withholds the stressed valuation from the review layer.",
            )
            run_stress = st.form_submit_button("Run cross-component stress test")

        if "cross_component_result" not in st.session_state:
            st.session_state["cross_component_result"] = None
        if run_stress:
            st.session_state["cross_component_result"] = None
            try:
                stressed_report = model.run_report({
                    "revenue_growth": stress_growth,
                    "wacc": stress_wacc,
                })
                if simulate_missing_input:
                    # Deliberately simulate a missing value at the handoff to the review layer.
                    raw_stressed_value = None
                else:
                    raw_stressed_value = stressed_report.get("dcf", {}).get("value_per_share")

                base_value_checked, stressed_value, threshold_checked = validate_cross_component_inputs(
                    base_value, raw_stressed_value, review_threshold
                )
                valuation_change = stressed_value / base_value_checked - 1
                review_triggered = valuation_change <= -threshold_checked
                st.session_state["cross_component_result"] = {
                    "base_value_per_share": base_value_checked,
                    "stressed_value_per_share": stressed_value,
                    "valuation_change_pct": valuation_change * 100,
                    "stress_revenue_growth_pct": stress_growth * 100,
                    "stress_wacc_pct": stress_wacc * 100,
                    "review_threshold_pct": threshold_checked * 100,
                    "review_triggered": review_triggered,
                }
            except Exception as exc:
                st.session_state["cross_component_result"] = None
                failure_record = {
                    "test": "missing_stressed_valuation_input",
                    "stress_revenue_growth_pct": stress_growth * 100,
                    "stress_wacc_pct": stress_wacc * 100,
                    "review_threshold_pct": review_threshold * 100,
                    "simulated_missing_input": bool(simulate_missing_input),
                    "review_decision_generated": False,
                    "status": "BLOCKED",
                    "error": str(exc),
                }
                Path(ROOT / "outputs").mkdir(exist_ok=True)
                (ROOT / "outputs" / "cross-component-failure-test.json").write_text(
                    json.dumps(failure_record, indent=2), encoding="utf-8"
                )
                st.error(f"INVESTMENT REVIEW BLOCKED: {exc}")
                st.warning("No investment-review status was generated because a required valuation input was unavailable or invalid.")

        result = st.session_state.get("cross_component_result")
        if result:
            st.subheader("2 — Investment-management input and review outcome")
            c1, c2, c3 = st.columns(3)
            c1.metric("Baseline Apple DCF/share", f"${result['base_value_per_share']:.2f}")
            c2.metric("Stressed Apple DCF/share", f"${result['stressed_value_per_share']:.2f}")
            c3.metric(
                "Change in Apple valuation",
                f"{result['valuation_change_pct']:.2f}%",
                f"Threshold: -{result['review_threshold_pct']:.1f}%",
            )
            st.write(
                f"Stress inputs: revenue growth {result['stress_revenue_growth_pct']:.1f}%; "
                f"WACC {result['stress_wacc_pct']:.2f}%."
            )
            if result["review_triggered"]:
                st.error(
                    "INVESTMENT REVIEW TRIGGERED: the Apple valuation decline meets or exceeds "
                    "the selected threshold. The investment decision process should review "
                    "any actual or potential Apple-related exposure before approval."
                )
                st.metric("Investment-system review status", "REVIEW REQUIRED")
            else:
                st.success(
                    "No Apple valuation review trigger under the selected threshold. "
                    "This does not constitute portfolio approval."
                )
                st.metric("Investment-system review status", "NO OVERLAY TRIGGER")

            st.caption(
                "Integration boundary: this is an issuer-specific governance alert passed from "
                "the corporate model into the investment decision layer. It does not change ETF "
                "weights, forecast portfolio returns, quantify Apple look-through exposure, or "
                "replace the portfolio's own mandate and risk tests. ACWI holdings and any actual "
                "Apple exposure must be verified separately."
            )
            Path(ROOT / "outputs").mkdir(exist_ok=True)
            (ROOT / "outputs" / "cross-component-stress.json").write_text(
                json.dumps(result, indent=2), encoding="utf-8"
            )
        else:
            st.info("Set the stress assumptions and select Run cross-component stress test to pass the Apple valuation result into the investment review layer.")

        st.subheader("3 — Existing investment-management safeguards")
        st.write(
            "The Project 2 portfolio engine is preserved under "
            "portfolio_management/source_project. Its benchmark calculation, point-in-time "
            "consistency, and out-of-sample validation still require repair before the engine "
            "can support a full portfolio approval."
        )
        st.warning(
            "The Apple overlay is a cross-component review signal, not a substitute for "
            "Project 2 mandate checks. Do not interpret either result as a completed investment approval."
        )
    except Exception as e:
        st.error(f"Cross-component calculation failed: {e}")

with t3:
    st.header("Client questionnaire and loss check")
    with st.form("client"):
        age = st.number_input("Age", 18, 100, 35)
        horizon = st.number_input("Investment horizon (years)", 1, 60, 15)
        need = st.number_input("When may the money be needed? (years)", 0, 60, 10)
        emergency = st.checkbox("Emergency fund is in place", value=True)
        max_loss = st.slider("Maximum acceptable loss in any 12 months (%)", 5, 50, 20) / 100
        reaction = st.selectbox("Reaction to a 20% market decline", ["Stay invested", "Feel uncomfortable", "Sell immediately"])
        initial = st.number_input("Initial investment ($)", 1000, 100000000, 100000, step=1000)
        override = st.checkbox("Manually override allocation")
        override_stocks = st.slider("Stocks (%)", 0, 100, 60, 10) if override else None
        override_cash = st.slider("Cash (%)", 0, 100, 0, 10) if override else None
        submitted = st.form_submit_button("Calculate client portfolio")

    # Keep calculated evidence in session state so it survives Streamlit reruns
    # caused by the separate AI-letter button.
    if submitted:
        try:
            weights = client_allocation(age, horizon, need, emergency, max_loss, reaction)
            sw, bw, cw, rule = weights
            if override:
                sw = override_stocks / 100
                cw = override_cash / 100
                if sw + cw > 1:
                    raise ValueError("Stocks plus cash cannot exceed 100%.")
                bw = 1 - sw - cw
                rule = rule + " Manual override applied by user."
            hist = load_history()
            result = metrics(hist, {"stocks": sw, "bonds": bw, "cash": cw}, initial)
            passes = result["worst_12m"] >= -max_loss
            largest = largest_stock_share(hist, max_loss, cw)
            evidence = {
                "stocks_pct": sw * 100,
                "bonds_pct": bw * 100,
                "cash_pct": cw * 100,
                "rule": rule,
                "worst_12m_pct": round(result["worst_12m"] * 100, 2),
                "worst_12m_dollars": round(result["worst_12m_dollars"], 2),
                "worst_12m_end": str(result["worst_12m_end"]),
                "max_acceptable_loss_pct": max_loss * 100,
                "fits_limit": passes,
                "initial_investment": initial,
                "largest_stock_share_pct": None if largest is None else largest * 100,
                "months": result["months"],
                "cagr_pct": result["cagr"] * 100,
                "volatility_pct": result["volatility"] * 100,
                "max_drawdown_pct": result["max_drawdown"] * 100,
                "start": str(result["start"]),
                "end": str(result["end"]),
            }
            st.session_state["client_evidence"] = evidence
            st.session_state.pop("client_letter", None)
            st.session_state.pop("client_letter_audit", None)
            Path(ROOT / "outputs").mkdir(exist_ok=True)
            (ROOT / "outputs" / "client-evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        except Exception as e:
            st.session_state.pop("client_evidence", None)
            st.error(f"Historical data unavailable or invalid: {e}")

    evidence = st.session_state.get("client_evidence")
    if evidence:
        st.write(
            f"Allocation: stocks {evidence['stocks_pct']:.0f}% / "
            f"bonds {evidence['bonds_pct']:.0f}% / cash {evidence['cash_pct']:.0f}%."
        )
        st.write("Rule: " + evidence["rule"])
        st.metric(
            "Historical worst 12-month loss",
            f"{evidence['worst_12m_pct']:.2f}%",
            f"${evidence['worst_12m_dollars']:,.0f}",
        )
        st.write(
            f"{evidence['months']} months | {evidence['start']} to {evidence['end']} | "
            f"CAGR {evidence['cagr_pct']:.2f}% | Volatility {evidence['volatility_pct']:.2f}% | "
            f"Max drawdown {evidence['max_drawdown_pct']:.2f}%"
        )
        if evidence["fits_limit"]:
            st.success("Historical loss fits stated limit.")
        else:
            st.error("RED FLAG: historical worst 12-month loss exceeds stated limit.")
        largest = evidence["largest_stock_share_pct"]
        st.write(
            "Largest stock share on 10% grid within stated loss limit: "
            + ("No stock/bond mix passes." if largest is None else f"{largest:.0f}%")
        )
        st.download_button(
            "Download client evidence JSON",
            json.dumps(evidence, indent=2),
            file_name="client-evidence.json",
            mime="application/json",
        )
        if st.button("Generate AI client letter", key="generate_client_letter"):
            try:
                letter, audit = generate_letter(evidence)
                st.session_state["client_letter"] = letter
                st.session_state["client_letter_audit"] = audit
            except Exception as e:
                st.session_state["client_letter_error"] = str(e)

        if st.session_state.get("client_letter_error"):
            st.error(st.session_state.pop("client_letter_error"))
        if st.session_state.get("client_letter"):
            st.subheader("AI-generated client letter")
            st.markdown(st.session_state["client_letter"])
            audit = st.session_state.get("client_letter_audit", {})
            if audit.get("flag"):
                if audit.get("unsupported_numeric_tokens"):
                    st.error(f"Numerical claims in AI-generated prose require review: {audit.get('unsupported_numeric_tokens')}")
                for issue in audit.get("contradictions", []):
                    st.error(f"Consistency check: {issue}")
            else:
                st.success("AI-generated explanation passed the numeric and consistency checks. Human review is still required.")
    else:
        st.caption("Complete the questionnaire and select Calculate client portfolio to create the evidence used by the AI letter.")

st.divider()
st.caption(
    "Robo-advisor design after matvix90/ai-robo-advisor (MIT). Data: Ken French Data Library; FRED, "
    "Federal Reserve Bank of St. Louis. Bond returns are an approximation from Treasury yields, not a published bond index. "
    "Education, not investment advice."
)
