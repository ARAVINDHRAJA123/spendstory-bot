"""
Pure formatting logic — turns a SpendStory /api/analyse JSON response into
a Telegram message. Kept separate from telegram.py so it's testable without
a bot token or network access.
"""
from __future__ import annotations


def inr(n: float) -> str:
    return f"₹{n:,.0f}"


def format_summary(data: dict) -> str:
    """The main reply after a statement is analysed."""
    s = data["stats"]
    bank = data.get("bank", "Unknown")
    lines = [
        f"📄 *{bank} statement analysed*",
        "",
        f"💸 Money out: {inr(s['total_spend'])}",
        f"💰 Money in: {inr(s['total_income'])}",
        f"📊 Net: {inr(s['net_cash_flow'])}",
        f"🧾 Transactions: {s['txn_count']}",
    ]

    cats = sorted(data.get("categories", []), key=lambda c: -c["spend"])[:3]
    if cats:
        lines.append("")
        lines.append("*Top categories:*")
        for c in cats:
            lines.append(f"  • {c['category']}: {inr(c['spend'])}")

    anomalies = data.get("anomalies", [])
    if anomalies:
        lines.append("")
        lines.append(f"⚠️ *{len(anomalies)} unusually large payment(s):*")
        for a in anomalies[:3]:
            lines.append(f"  • {a['merchant']}: −{inr(a['debit'])} ({a['date']})")

    lines.append("")
    lines.append("_Your statement was analysed in memory and has already been deleted — nothing is stored._")
    return "\n".join(lines)


def format_error(detail: str) -> str:
    return f"⚠️ {detail}"


NEEDS_PASSWORD_MARKERS = ("password-protected", "wrong password")


def needs_password(detail: str) -> bool:
    return any(m in detail.lower() for m in NEEDS_PASSWORD_MARKERS)
