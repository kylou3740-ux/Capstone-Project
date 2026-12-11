"""Guarded client-letter generation for the FIN 43900 capstone.

Python owns all numerical facts and rule conclusions. Purdue GenAI Studio is
used for the explanatory prose only; its prose is audited before display.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any


def _facts_table(evidence: dict[str, Any]) -> str:
    """Render source-of-truth financial facts without asking the model to restate them."""
    rows = [
        ("Asset allocation", f"{evidence['stocks_pct']:.0f}% stocks, {evidence['bonds_pct']:.0f}% bonds, {evidence['cash_pct']:.0f}% cash"),
        ("Guiding rule", str(evidence['rule'])),
        ("Historical worst 12-month loss", f"{evidence['worst_12m_pct']:.2f}% (approximately ${abs(evidence['worst_12m_dollars']):,.2f} loss on the stated initial investment)"),
        ("Maximum acceptable loss", f"{evidence['max_acceptable_loss_pct']:.0f}%"),
        ("Fits stated loss limit?", "Yes" if evidence['fits_limit'] else "No — historical worst 12-month loss exceeds the stated limit"),
        ("Historical sample", f"{evidence['months']} monthly observations, {evidence['start']} through {evidence['end']}"),
        ("CAGR", f"{evidence['cagr_pct']:.2f}%"),
        ("Volatility", f"{evidence['volatility_pct']:.2f}%"),
        ("Maximum drawdown", f"{evidence['max_drawdown_pct']:.2f}%"),
    ]
    largest = evidence.get("largest_stock_share_pct")
    if largest is None:
        largest_text = "No tested stock/bond mix on the 10-percentage-point grid satisfies the stated historical loss limit."
    else:
        largest_text = (
            f"{largest:.0f}% is the largest tested stock allocation on the 10-percentage-point grid "
            "that satisfies the stated historical loss limit (with the current cash allocation held fixed)."
        )
    rows.append(("Largest tested stock allocation within loss limit", largest_text))
    return "| Item | Verified application result |\n|---|---|\n" + "\n".join(
        f"| {label} | {value.replace('|', '\\|')} |" for label, value in rows
    )


def _prompt_for_explanation(evidence: dict[str, Any]) -> str:
    largest = evidence.get("largest_stock_share_pct")
    if largest is None:
        allocation_finding = (
            "The application's grid search found no tested stock/bond mix that passes. "
            "Do not suggest that a passing mix exists."
        )
    else:
        allocation_finding = (
            f"The largest tested stock allocation that passes is {largest:.0f}% with the current cash share fixed. "
            "Do not claim that no tested mix passes. Do not imply that the current allocation passes unless fits_limit is true."
        )
    return (
        "Write ONLY two or three short paragraphs of plain-language client explanation. "
        "Do not include digits, percentages, dollar amounts, dates, counts, or any other numerical claims. "
        "Do not reproduce the facts table; Python will add it separately. "
        "Explain the practical meaning of the historical loss-limit result and what kinds of changes "
        "would warrant reassessing the allocation. Do not make a personalized suitability determination, "
        "promise future performance, or give a specific new allocation. "
        "Use cautious educational language and distinguish historical observations from future outcomes.\n\n"
        f"DETERMINISTIC FINDING: {allocation_finding}\n"
        f"VERIFIED EVIDENCE (context only; do not repeat numbers):\n{json.dumps(evidence, indent=2)}"
    )


def audit_numbers(text: str, evidence: dict[str, Any]) -> dict[str, Any]:
    """Audit AI prose only; date fragments and Python-authored facts are not audited here."""
    tokens = re.findall(r"(?<![A-Za-z])[-+]?\$?\d[\d,]*(?:\.\d+)?%?", text)
    unsupported = sorted(set(tokens))
    largest = evidence.get("largest_stock_share_pct")
    contradictions = []
    if largest is not None and re.search(
        r"no (?:tested )?(?:stock[/ -]?bond )?(?:mix|allocation)s?\s+(?:pass|passes|satisfies)",
        text,
        flags=re.IGNORECASE,
    ):
        contradictions.append("AI prose says no mix passes, but the verified grid search found a passing allocation.")
    if largest is None and re.search(
        r"largest tested stock allocation.{0,80}(?:passes|satisfies)", text, flags=re.IGNORECASE
    ):
        contradictions.append("AI prose implies a passing allocation exists, but the verified grid search found none.")
    return {
        "unsupported_numeric_tokens": unsupported,
        "contradictions": contradictions,
        "flag": bool(unsupported or contradictions),
    }


def generate_letter(evidence: dict[str, Any], output_path: str | Path = "outputs/client-letter.md"):
    endpoint = os.getenv("GENAI_API_URL")
    key = os.getenv("GENAI_API_KEY")
    model = os.getenv("GENAI_MODEL")
    if not (endpoint and key and model):
        raise RuntimeError(
            "Configure GENAI_API_URL, GENAI_API_KEY and GENAI_MODEL in your local environment. See .env.example."
        )

    import requests

    response = requests.post(
        endpoint,
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": _prompt_for_explanation(evidence)}],
            "temperature": 0.1,
        },
        timeout=90,
    )
    response.raise_for_status()
    data = response.json()
    explanation = data.get("choices", [{}])[0].get("message", {}).get("content")
    if not explanation or not explanation.strip():
        raise ValueError("AI endpoint returned no message content.")

    audit = audit_numbers(explanation, evidence)
    largest = evidence.get("largest_stock_share_pct")
    if evidence["fits_limit"]:
        status = (
            "The tested allocation is within the stated historical loss limit. This describes the historical "
            "sample only and does not guarantee that future losses will remain within the limit."
        )
    else:
        status = (
            "The tested allocation is outside the stated historical loss limit. It should not be represented "
            "as meeting that constraint. The grid-search result above identifies whether a lower tested stock "
            "allocation passed while holding the cash share fixed."
        )
    if largest is None:
        grid_note = "No tested allocation on the specified grid passed the historical loss-limit screen."
    else:
        grid_note = f"The largest passing stock allocation found by the grid search was {largest:.0f}%."

    letter = (
        "# AI-generated client letter\n\n"
        "Dear Client,\n\n"
        "The following educational summary reports the portfolio calculation and historical risk screen.\n\n"
        + _facts_table(evidence)
        + "\n\n## Interpretation\n\n"
        + status
        + " "
        + grid_note
        + "\n\n"
        + explanation.strip()
        + "\n\n## Important limitations\n\n"
        "Historical results are not forecasts and do not establish that a portfolio is suitable for any individual. "
        "The bond series is an approximation based on Treasury yields, not a published bond index. "
        "This tool is educational and is not investment advice.\n\n"
        "Sincerely,\n\nYour Investment Analysis Team\n"
    )
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(letter, encoding="utf-8")
    return letter, audit
