#!/usr/bin/env python3
"""Trading and market relevance scoring for news records."""

from __future__ import annotations

from typing import Any

# High-confidence trading topic keywords (specific phrases)
PREDICTION_MARKET_KEYWORDS = [
    "polymarket",
    "kalshi",
    "metaculus",
    "prediction market",
    "event contract",
    "manifold markets",
    "futuur",
    "augur",
    "market resolution",
    "implied probability",
    "betting odds",
    "election market",
    "prediction contract",
    "contract expires",
]

EARNINGS_KEYWORDS = [
    "earnings",
    "revenue",
    "quarterly results",
    "quarterly earnings",
    "earnings call",
    "earnings beat",
    "earnings miss",
    "revenue beat",
    "profit warning",
    "investor day",
    "analyst day",
    "fiscal year results",
    "annual results",
    "eps beat",
    "eps miss",
    "eps miss",
    "raises guidance",
    "cuts guidance",
    "full-year guidance",
    "revenue outlook",
    "earnings per share",
    "beats estimates",
    "misses estimates",
    "beats expectations",
    "misses expectations",
]

MACRO_KEYWORDS = [
    "federal reserve",
    "fomc meeting",
    "fomc decision",
    "interest rate decision",
    "rate cut",
    "rate hike",
    "rate increase",
    "rate decrease",
    "inflation data",
    "cpi report",
    "ppi report",
    "gdp report",
    "jobs report",
    "nonfarm payroll",
    "non-farm payroll",
    "unemployment report",
    "retail sales data",
    "consumer confidence",
    "core pce",
    "jerome powell",
    "janet yellen",
    "treasury yields",
    "yield curve",
    "quantitative tightening",
    "monetary policy decision",
    "debt ceiling",
    "government shutdown",
]

CEO_EVENT_KEYWORDS = [
    "ceo",
    "cfo",
    "coo",
    "chairman",
    "ceo resigns",
    "ceo departs",
    "ceo departure",
    "ceo steps down",
    "new ceo",
    "named ceo",
    "ceo appointed",
    "ceo appointment",
    "cfo departs",
    "cfo resigns",
    "chairman resigns",
    "chairman steps down",
    "leadership transition",
    "executive departure",
    "c-suite change",
    "board of directors",
    "shareholder meeting",
    "annual meeting",
    "activist investor",
    "proxy fight",
    "investor letter",
    "earnings call",
]

MERGER_ACQUISITION_KEYWORDS = [
    "acquires",
    "acquisition",
    "merger",
    "buyout",
    "merger agreement",
    "acquisition deal",
    "takeover bid",
    "leveraged buyout",
    "buyout offer",
    "strategic acquisition",
    "deal closed",
    "deal announced",
    "ipo filing",
    "s-1 filing",
    "direct listing",
    "spac merger",
    "going public",
    "spinoff",
    "spin-off",
    "divestiture",
    "strategic review",
    "series a",
    "series b",
    "series c",
    "series d",
    "valuation",
    "fundraising round",
    "venture round",
]

REGULATORY_KEYWORDS = [
    "antitrust",
    "settlement",
    "lawsuit",
    "sec charges",
    "sec investigation",
    "sec enforcement",
    "cftc enforcement",
    "doj lawsuit",
    "ftc antitrust",
    "antitrust probe",
    "regulatory fine",
    "settlement reached",
    "class action",
    "securities fraud",
    "insider trading",
    "market manipulation",
    "enforcement action",
    "congressional hearing",
    "executive order",
    "subpoena",
    "criminal charges",
]

MARKET_MOVE_KEYWORDS = [
    "all-time high",
    "record high",
    "52-week high",
    "52-week low",
    "market selloff",
    "market rally",
    "flash crash",
    "circuit breaker",
    "trading halted",
    "short squeeze",
    "bear market",
    "bull market",
    "market correction",
    "volatility spike",
    "margin call",
    "options expiration",
    "gamma squeeze",
    "technical breakout",
]

CRYPTO_KEYWORDS = [
    "bitcoin price",
    "bitcoin surges",
    "bitcoin drops",
    "btc",
    "ethereum",
    "eth price",
    "crypto market",
    "crypto regulation",
    "bitcoin etf",
    "spot bitcoin etf",
    "stablecoin",
    "binance",
    "coinbase earnings",
    "crypto exchange",
    "blockchain adoption",
    "defi",
    "nft market",
    "solana",
    "web3",
]

GENERAL_FINANCE_KEYWORDS = [
    "stock market",
    "equity market",
    "bond market",
    "oil prices",
    "gold prices",
    "nasdaq",
    "s&p 500",
    "dow jones",
    "russell 2000",
    "nyse",
    "wall street",
    "hedge fund",
    "etf flows",
    "dividend",
    "share buyback",
    "stock split",
    "ipo",
    "public offering",
    "commodities",
    "futures",
    "options market",
]

# Broad single-word signals — only contribute score when no specific signal matched
BROAD_TRADING_SIGNALS = [
    "fomc",
    "profit",
    "bitcoin",
    "crypto",
    "stocks",
    "trading",
    "market",
    "rally",
    "selloff",
    "inflation",
    "recession",
    "yields",
]

TRADING_RELEVANCE_THRESHOLD = 0.60

# Source site IDs that receive a trust boost for trading topics
TRADING_TRUSTED_SOURCE_IDS = {
    "reuters",
    "cnbc",
    "marketwatch",
    "sec_edgar",
    "bloomberg",
    "wsj",
    "ft",
    "benzinga",
    "seekingalpha",
    "theblock",
    "coindesk",
    "cointelegraph",
    "yahoo_finance",
}

LABEL_PRIORITY: list[tuple[str, list[str]]] = [
    ("prediction_market", PREDICTION_MARKET_KEYWORDS),
    ("earnings", EARNINGS_KEYWORDS),
    ("ceo_event", CEO_EVENT_KEYWORDS),
    ("macro_event", MACRO_KEYWORDS),
    ("merger_acquisition", MERGER_ACQUISITION_KEYWORDS),
    ("regulatory", REGULATORY_KEYWORDS),
    ("market_move", MARKET_MOVE_KEYWORDS),
    ("crypto_market", CRYPTO_KEYWORDS),
    ("general_markets", GENERAL_FINANCE_KEYWORDS),
]


def _contains_any(haystack: str, keywords: list[str]) -> bool:
    h = haystack.lower()
    return any(k in h for k in keywords)


def _matched_terms(haystack: str, keywords: list[str]) -> list[str]:
    h = haystack.lower()
    return sorted({k for k in keywords if k in h})


def _trading_label(text: str) -> str:
    for label, keywords in LABEL_PRIORITY:
        if _contains_any(text, keywords):
            return label
    return "general_markets"


def score_trading_relevance(record: dict[str, Any]) -> dict[str, Any]:
    """Return a trading relevance score and topic label for a news record."""
    site_id = str(record.get("site_id") or "")
    title = str(record.get("title") or "")
    source = str(record.get("source") or "")
    site_name = str(record.get("site_name") or "")
    url = str(record.get("url") or "")
    text = f"{title} {source} {site_name} {url}".lower()

    source_prior = 0.35 if site_id in TRADING_TRUSTED_SOURCE_IDS else 0.0

    pred_signals = _matched_terms(text, PREDICTION_MARKET_KEYWORDS)
    earnings_signals = _matched_terms(text, EARNINGS_KEYWORDS)
    macro_signals = _matched_terms(text, MACRO_KEYWORDS)
    ceo_signals = _matched_terms(text, CEO_EVENT_KEYWORDS)
    ma_signals = _matched_terms(text, MERGER_ACQUISITION_KEYWORDS)
    regulatory_signals = _matched_terms(text, REGULATORY_KEYWORDS)
    market_move_signals = _matched_terms(text, MARKET_MOVE_KEYWORDS)
    crypto_signals = _matched_terms(text, CRYPTO_KEYWORDS)
    general_signals = _matched_terms(text, GENERAL_FINANCE_KEYWORDS)
    broad_signals = _matched_terms(text, BROAD_TRADING_SIGNALS)

    # Crypto price/exchange news is high-signal for trading (prediction markets, futures)
    high_value = pred_signals + earnings_signals + macro_signals + ceo_signals + ma_signals + regulatory_signals + crypto_signals
    medium_value = market_move_signals
    low_value = general_signals

    all_topic_signals = high_value + medium_value + low_value

    if not all_topic_signals and not broad_signals and source_prior == 0.0:
        return {
            "is_trading_related": False,
            "trading_score": 0.0,
            "trading_label": "not_trading",
            "trading_reason": "no_trading_signals",
            "trading_signals": [],
        }

    base_score = source_prior
    if high_value:
        # One clear financial signal is sufficient to cross the 0.60 threshold
        base_score += 0.60 + min(0.20, 0.04 * len(set(high_value)))
    elif medium_value:
        base_score += 0.45 + min(0.15, 0.04 * len(set(medium_value)))
    elif low_value:
        base_score += 0.30 + min(0.10, 0.03 * len(set(low_value)))
    elif broad_signals:
        base_score += 0.20 + min(0.10, 0.03 * len(set(broad_signals)))

    score = min(1.0, base_score)
    is_trading = score >= TRADING_RELEVANCE_THRESHOLD
    label = _trading_label(text) if is_trading else "not_trading"

    top_signals = sorted(set(pred_signals + earnings_signals + macro_signals + ceo_signals + ma_signals + regulatory_signals + market_move_signals + crypto_signals))[:10]
    if not top_signals:
        top_signals = sorted(set(broad_signals))[:5]

    if high_value:
        reason = "matched_high_value_trading_signal"
    elif medium_value:
        reason = "matched_market_move_signal"
    elif source_prior > 0.0:
        reason = "trusted_financial_source"
    else:
        reason = "matched_broad_trading_signal"

    return {
        "is_trading_related": is_trading,
        "trading_score": round(score, 2),
        "trading_label": label,
        "trading_reason": reason,
        "trading_signals": top_signals,
    }


def add_trading_relevance_fields(record: dict[str, Any]) -> dict[str, Any]:
    """Add trading_* fields to a record dict."""
    relevance = score_trading_relevance(record)
    out = dict(record)
    out["trading_is_related"] = relevance["is_trading_related"]
    out["trading_score"] = relevance["trading_score"]
    out["trading_label"] = relevance["trading_label"]
    out["trading_reason"] = relevance["trading_reason"]
    out["trading_signals"] = relevance["trading_signals"]
    return out
