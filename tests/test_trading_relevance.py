"""Tests for trading_relevance module."""

import pytest
from scripts.trading_relevance import (
    score_trading_relevance,
    add_trading_relevance_fields,
    TRADING_RELEVANCE_THRESHOLD,
)


def _score(title: str, site_id: str = "techurls") -> dict:
    return score_trading_relevance({"title": title, "site_id": site_id})


# --- should be classified as trading-related ---

def test_earnings_headline():
    r = _score("Apple beats Q2 earnings with record iPhone revenue")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "earnings"


def test_revenue_alone():
    r = _score("Microsoft Q1 revenue tops expectations at $61B")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "earnings"


def test_fed_macro():
    r = _score("Federal Reserve holds interest rates steady, signals rate cut ahead")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "macro_event"


def test_cpi_report():
    r = _score("US CPI report shows inflation at 3.2%, above estimates")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "macro_event"


def test_ceo_event():
    r = _score("Tesla CEO Elon Musk unveils new product at shareholder meeting")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "ceo_event"


def test_acquisition():
    r = _score("Microsoft acquires startup in $3B deal")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "merger_acquisition"


def test_polymarket():
    r = _score("Polymarket odds on Fed rate cut surge to 78%")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "prediction_market"


def test_kalshi():
    r = _score("Kalshi launches new election contract for 2026 midterms")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "prediction_market"


def test_sec_regulatory():
    r = _score("FTC files antitrust lawsuit against Google ad tech monopoly")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "regulatory"


def test_bitcoin_crypto():
    r = _score("Bitcoin surges past $100K on spot ETF approval")
    assert r["is_trading_related"] is True
    assert r["trading_label"] == "crypto_market"


def test_trusted_source_boost():
    # Reuters reporting on US jobs report — matches "jobs report" in MACRO_KEYWORDS
    r = score_trading_relevance({"title": "US jobs report beats forecasts as hiring surges", "site_id": "reuters"})
    assert r["is_trading_related"] is True


# --- should NOT be classified as trading-related ---

def test_pure_ai_news():
    r = _score("GPT-5 released with new multimodal reasoning capabilities")
    assert r["is_trading_related"] is False


def test_generic_tech_news():
    r = _score("New open-source LLM beats GPT-4 on benchmark tests")
    assert r["is_trading_related"] is False


def test_truly_unrelated():
    r = _score("How to improve your productivity with better morning routines")
    assert r["is_trading_related"] is False


# --- score properties ---

def test_score_range():
    for title in [
        "Apple earnings beat estimates",
        "Fed rate cut expected this month",
        "Random unrelated content here",
    ]:
        r = _score(title)
        assert 0.0 <= r["trading_score"] <= 1.0


def test_add_fields_keys():
    record = {"title": "Apple Q3 earnings beat analyst estimates", "site_id": "cnbc"}
    out = add_trading_relevance_fields(record)
    assert "trading_is_related" in out
    assert "trading_score" in out
    assert "trading_label" in out
    assert "trading_reason" in out
    assert "trading_signals" in out
    assert isinstance(out["trading_signals"], list)
    # original keys preserved
    assert out["title"] == record["title"]


def test_threshold_constant():
    assert TRADING_RELEVANCE_THRESHOLD == 0.60
