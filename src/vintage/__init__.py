"""Vintage, point-in-time financial data, as a library and as an MCP server.

    import vintage as v
    v.prices("AAPL")
    v.macro("CPIAUCSL")

Every function is documented in `vintage.sdk`. The MCP server lives in
`vintage.server` and exposes the same data behind five verbs.
"""

__version__ = "0.9.0"

from .sdk import (  # noqa: F401
    backtest,
    corporate_actions,
    crypto,
    filings,
    frame,
    index,
    fundamentals,
    macro,
    panel,
    positioning,
    prices,
    resolve,
    restatements,
    returns,
    search,
    sectors,
    splits,
    overfitting_probability,
    short_volume,
    signals,
    sources,
    volatility,
    treasury_yields,
    trials,
)

__all__ = [
    "prices", "panel", "returns", "crypto", "corporate_actions", "fundamentals", "restatements",
    "filings", "resolve", "macro", "short_volume",
    "search", "sources", "signals", "backtest", "trials", "frame",
    "volatility", "index",
    "treasury_yields", "positioning", "sectors", "splits", "overfitting_probability",
    "__version__",
]
