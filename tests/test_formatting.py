import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bot.formatting import format_summary, format_error, needs_password, inr

SAMPLE = {
    "bank": "HDFC",
    "stats": {"total_spend": 233398, "total_income": 225890, "net_cash_flow": -7508, "txn_count": 332},
    "categories": [
        {"category": "Finance & EMI", "spend": 100000, "txn_count": 5},
        {"category": "Food", "spend": 5000, "txn_count": 20},
    ],
    "anomalies": [
        {"merchant": "Big Purchase", "debit": 86000, "date": "2026-04-01"},
    ],
}


def test_inr_formatting():
    assert inr(1234) == "₹1,234"
    assert inr(0) == "₹0"


def test_format_summary_includes_key_numbers():
    msg = format_summary(SAMPLE)
    assert "HDFC" in msg
    assert "₹233,398" in msg
    assert "332" in msg


def test_format_summary_includes_top_categories():
    msg = format_summary(SAMPLE)
    assert "Finance & EMI" in msg


def test_format_summary_includes_anomalies():
    msg = format_summary(SAMPLE)
    assert "Big Purchase" in msg and "unusually large" in msg.lower()


def test_format_summary_no_anomalies_omits_section():
    data = {**SAMPLE, "anomalies": []}
    msg = format_summary(data)
    assert "unusually large" not in msg.lower()


def test_format_error_passthrough():
    assert "damaged" in format_error("This PDF couldn't be read. It may be damaged.")


def test_needs_password_detection():
    assert needs_password("This PDF is password-protected. Enter the password to continue.")
    assert needs_password("Wrong password for this PDF.")
    assert not needs_password("That file isn't a PDF.")
