"""What exists, and which source answers for it.

`discover` is how breadth becomes usable: twenty sources behind one search
instead of twenty tool names the model has to read.
"""

from __future__ import annotations

import os
from typing import Any

from .sources import (bls, cboe, cftc, congress, fred, insider, sector,
                      thirteenf, treasury)

# Field prefix -> source. This is the router.
PREFIXES = {
    "price:": "prices",
    "fred:": "fred",
    "crypto:": "crypto",
    "short:": "finra",
    "vol:": "cboe",
    "ust:": "treasury",
    "cot:": "cftc",
    "congress:": "congress",
    "insider:": "insider",
    "sector:": "sector",
    "13f:": "thirteenf",
    "bls:": "bls",
    "index:": "prices",
    "filing:": "sec-edgar-filings",
    "us-gaap:": "sec-edgar-xbrl",
    "dei:": "sec-edgar-xbrl",
    "ifrs-full:": "sec-edgar-xbrl",
    "srt:": "sec-edgar-xbrl",
    "invest:": "sec-edgar-xbrl",
}

SOURCES = [
    {
        "source": "sec-edgar-xbrl",
        "covers": "US filer fundamentals, every XBRL concept",
        "field_form": "us-gaap:Assets (needs an entity)",
        "point_in_time": "yes, native filing dates",
        "key_required": False,
    },
    {
        "source": "sec-edgar-filings",
        "covers": "filing stream: 8-K, 10-K, 10-Q, Form 4, 13D/G",
        "field_form": "filing:* (needs an entity)",
        "point_in_time": "yes, exact filing timestamps",
        "key_required": False,
    },
    {
        "source": "yahoo-finance",
        "covers": "daily OHLCV and adjusted close, full history",
        "field_form": "price:close / price:adjclose (needs an entity)",
        "point_in_time": "partial, adjusted retroactively",
        "key_required": False,
        "note": "unofficial endpoint; Stooq is blocked behind a JS check as of 2026-08",
    },
    {
        "source": "coinbase-exchange",
        "covers": "crypto OHLCV, every listed pair, no key",
        "field_form": "crypto:close (needs an entity like BTC-USD)",
        "point_in_time": "yes, trade prints are never restated",
        "key_required": False,
        "note": "Currently-listed products only; dead tokens are absent, so crypto survivorship is worse than equities.",
    },
    {
        "source": "finra-short-volume",
        "covers": "daily short volume and short ratio per symbol",
        "field_form": "short:short_ratio (needs an entity)",
        "point_in_time": "yes, published after the close, never revised",
        "key_required": False,
    },
    {
        "source": "cboe-indices",
        "covers": "VIX and the volatility family: term structure, VVIX, SKEW",
        "field_form": "vol:VIX, vol:VIX3M, vol:SKEW",
        "point_in_time": "yes, index levels are not revised",
        "key_required": False,
        "note": "Index levels only. Historical option chains are paid everywhere.",
    },
    {
        "source": "us-treasury",
        "covers": "par yield curve, 14 tenors from 1 month to 30 years",
        "field_form": "ust:10y, ust:2y, ust:all",
        "point_in_time": "yes, published daily and never revised",
        "key_required": False,
    },
    {
        "source": "sec-edgar-sic",
        "covers": "the industry a filer files under: SIC code, SEC description, division",
        "field_form": "sector:sic, sector:name (needs an entity)",
        "point_in_time": "no, EDGAR states the current code with no date of change",
        "key_required": False,
        "note": "The label a cross-sectional neutralizer needs. Current only, so "
                "group today's cross-section with it rather than backdating it.",
    },
    {
        "source": "cftc-cot",
        "covers": "weekly futures positioning by trader class",
        "field_form": "cot:noncommercial_net (needs an entity like SP500)",
        "point_in_time": "yes, Tuesday positions, released Friday, lag preserved",
        "key_required": False,
    },
    {
        "source": "house-stock-watcher",
        "covers": "US House stock trades, STOCK Act periodic transaction reports",
        "field_form": "congress:house",
        "point_in_time": "yes, trade date and disclosure date both kept",
        "key_required": False,
        "note": "Amounts are disclosed bands, never figures.",
    },
    {
        "source": "sec-form-4",
        "covers": "insider transactions, with the code that says whether anyone chose",
        "field_form": "insider:trades, or insider:open_market (needs an entity)",
        "point_in_time": "yes, trade date and SEC acceptance both kept",
        "key_required": False,
        "note": "Due within two business days. 13F says the same kind of thing 45 days late.",
    },
    {
        "source": "senate-efd",
        "covers": "US Senate stock trades, STOCK Act periodic transaction reports",
        "field_form": "congress:senate, or congress:trades for both chambers",
        "point_in_time": "yes, trade date and disclosure date both kept",
        "key_required": False,
        "note": (
            "Behind a click-through agreement quoting the Ethics in Government "
            "Act, which bars commercial use of these reports."
        ),
    },
    {
        "source": "sec-form-13f",
        "covers": "institutional equity holdings for every manager over $100m",
        "field_form": "13f:value, 13f:shares (needs an entity like BERKSHIRE)",
        "point_in_time": "yes, quarter end and filing date, up to 45 days apart",
        "key_required": False,
        "note": "Long US equity only. Values normalised across the 2023 thousands-to-dollars change.",
    },
    {
        "source": "bls",
        "covers": "CPI to item level, payrolls, JOLTS, wages, productivity",
        "field_form": "bls:CUUR0000SA0",
        "point_in_time": "no, BLS ships no release date with the value",
        "key_required": False,
        "note": "Keyless tier is 25 queries a day. Use fred: when the vintage matters.",
    },
    {
        "source": "fred",
        "covers": "800k macro series, with ALFRED first-release vintages",
        "field_form": "fred:CPIAUCSL",
        "point_in_time": "yes, real-time vintages",
        "key_required": True,
    },
]

# Hand-picked series so `discover` answers well before FRED has a key.
CURATED = [
    {"field": "fred:DGS10", "label": "10-year Treasury constant maturity yield"},
    {"field": "fred:DGS2", "label": "2-year Treasury yield"},
    {"field": "fred:CPIAUCSL", "label": "CPI, all urban consumers"},
    {"field": "fred:UNRATE", "label": "Unemployment rate"},
    {"field": "fred:GDPC1", "label": "Real GDP"},
    {"field": "fred:FEDFUNDS", "label": "Effective federal funds rate"},
    {"field": "fred:T10Y2Y", "label": "10y-2y term spread"},
    {"field": "fred:BAMLH0A0HYM2", "label": "High-yield credit spread"},
    {"field": "fred:VIXCLS", "label": "VIX"},
    {"field": "fred:SOFR", "label": "Secured overnight financing rate"},
    {"field": "fred:M2SL", "label": "M2 money stock"},
    {"field": "fred:INDPRO", "label": "Industrial production"},
]


def route(field: str) -> str | None:
    for prefix, source in PREFIXES.items():
        if field.startswith(prefix):
            return source
    return "sec-edgar-xbrl" if ":" not in field else None


# --------------------------------------------------------------- capability

# The adapters `fetch` actually branches on. A prefix routing to anything else
# is not fetchable, whatever the router says, `test_capabilities` enforces it.
FETCH_ADAPTERS = {
    "sec-edgar-xbrl", "prices", "fred", "crypto", "finra", "cboe", "treasury",
    "cftc", "congress", "insider", "thirteenf", "bls", "sector",
}

# route() returns the adapter that answers; SOURCES names the publisher. They
# are deliberately different vocabularies, so the join lives here rather than
# being guessed at the call site.
ADAPTER_SOURCE = {
    "sec-edgar-xbrl": "sec-edgar-xbrl",
    "sec-edgar-filings": "sec-edgar-filings",
    "prices": "yahoo-finance",
    "fred": "fred",
    "crypto": "coinbase-exchange",
    "finra": "finra-short-volume",
    "cboe": "cboe-indices",
    "treasury": "us-treasury",
    "cftc": "cftc-cot",
    "congress": "house-stock-watcher",
    "insider": "sec-form-4",
    "sector": "sec-edgar-sic",
    "thirteenf": "sec-form-13f",
    "bls": "bls",
}

# One row per prefix: the verb that serves it, whether it needs an entity, and
# an example that runs as written. This is the whole surface, machine-readable,
# so an agent never has to infer the grammar from a docstring.
#
#   as_of: "enforced", rows filed after as_of are dropped
#          "partial", filtered, but the source cannot date every row
#          "none". The source carries no filing date at all
PREFIX_SPECS: dict[str, dict[str, Any]] = {
    "us-gaap:": dict(verb="fetch", answers="US GAAP fundamentals, any tagged concept",
                     needs_entity=True, entity_example="AAPL",
                     example_field="us-gaap:Assets", as_of="enforced"),
    "dei:": dict(verb="fetch", answers="cover-page facts: shares outstanding, filer status",
                 needs_entity=True, entity_example="AAPL",
                 example_field="dei:EntityCommonStockSharesOutstanding", as_of="enforced"),
    "ifrs-full:": dict(verb="fetch", answers="IFRS fundamentals, foreign private issuers",
                       needs_entity=True, entity_example="RELX",
                       example_field="ifrs-full:Assets", as_of="enforced",
                       note="Only filers that report under IFRS. US filers use us-gaap:."),
    "srt:": dict(verb="fetch", answers="SEC reporting taxonomy: segments, ranges, axes",
                 needs_entity=True, entity_example="AAPL",
                 example_field="srt:ScheduleOfEquityMethodInvestmentsTable", as_of="enforced"),
    "invest:": dict(verb="fetch", answers="investment-company taxonomy concepts",
                    needs_entity=True, entity_example="BRK-B",
                    example_field="invest:InvestmentOwnedAtFairValue", as_of="enforced"),
    "filing:": dict(verb="events", answers="the filing stream itself: 8-K, 10-K, Form 4, 13D/G",
                    needs_entity=True, entity_example="AAPL",
                    example_field="filing:8-K", as_of="enforced",
                    note="Served by `events`, not `fetch`. A filing is a timestamp, not a value."),
    "price:": dict(verb="fetch", answers="daily OHLCV and adjusted close",
                   needs_entity=True, entity_example="AAPL",
                   example_field="price:close", as_of="partial",
                   note="price:pit_adjclose rebuilds the unadjusted series as of a date."),
    "index:": dict(verb="fetch", answers="index levels, same adapter as price:",
                   needs_entity=True, entity_example="^GSPC",
                   example_field="index:close", as_of="partial"),
    "fred:": dict(verb="fetch", answers="800k macro series with ALFRED first-release vintages",
                  needs_entity=False, entity_example=None,
                  example_field="fred:CPIAUCSL", as_of="enforced"),
    "crypto:": dict(verb="fetch", answers="crypto OHLCV from Coinbase",
                    needs_entity=True, entity_example="BTC-USD",
                    example_field="crypto:close", as_of="enforced"),
    "sector:": dict(verb="fetch",
                    answers="the industry a company files under, SIC code and description",
                    needs_entity=True, entity_example="AAPL",
                    example_field="sector:sic", as_of="none"),
    "short:": dict(verb="fetch", answers="daily short volume and short ratio",
                   needs_entity=True, entity_example="AAPL",
                   example_field="short:short_ratio", as_of="enforced"),
    "vol:": dict(verb="fetch", answers="the VIX family: term structure, VVIX, SKEW",
                 needs_entity=False, entity_example=None,
                 example_field="vol:VIX", as_of="enforced"),
    "ust:": dict(verb="fetch", answers="Treasury par yield curve, 14 tenors",
                 needs_entity=False, entity_example=None,
                 example_field="ust:10y", as_of="enforced"),
    "cot:": dict(verb="fetch", answers="weekly futures positioning by trader class",
                 needs_entity=True, entity_example="SP500",
                 example_field="cot:noncommercial_net", as_of="enforced"),
    "congress:": dict(verb="fetch", answers="US House stock trades, disclosed under the STOCK Act",
                      needs_entity=False, entity_example=None,
                      example_field="congress:trades", as_of="enforced",
                      note=("known_at is the disclosure date, not the trade date, and "
                            "the two are weeks apart. Amounts are bands; `value` is a "
                            "midpoint for sorting, never a flow. House only.")),
    "insider:": dict(verb="fetch", answers="Form 4 insider transactions, with the transaction code",
                     needs_entity=True, entity_example="AAPL",
                     example_field="insider:open_market", as_of="enforced",
                     note=("Read transaction_code. P and S are decisions; A, M and F "
                           "are a grant vesting and the tax withheld on it. "
                           "insider:open_market keeps only the discretionary ones.")),
    "13f:": dict(verb="fetch", answers="institutional equity holdings, every manager over $100m",
                 needs_entity=True, entity_example="BERKSHIRE",
                 example_field="13f:value", as_of="enforced",
                 note="Entity is a manager, not a stock. `quarter` selects the period."),
    "bls:": dict(verb="fetch", answers="CPI to item level, payrolls, JOLTS, wages",
                 needs_entity=False, entity_example=None,
                 example_field="bls:CUUR0000SA0", as_of="none",
                 note="25 queries a day without a key. Prefer fred: when vintage matters."),
}


def _source_meta(name: str) -> dict[str, Any]:
    for s in SOURCES:
        if s["source"] == name:
            return s
    return {}


def capabilities() -> list[dict[str, Any]]:
    """Every prefix an agent can call, with the arguments it needs.

    Built by joining the router (PREFIXES), the per-prefix grammar
    (PREFIX_SPECS) and the publisher metadata (SOURCES), so the map cannot
    describe a prefix the router does not have or a source that does not exist.
    """
    out: list[dict[str, Any]] = []
    for prefix, adapter in PREFIXES.items():
        spec = PREFIX_SPECS[prefix]
        source = ADAPTER_SOURCE[adapter]
        meta = _source_meta(source)

        args: dict[str, Any] = {"field": spec["example_field"]}
        if spec["needs_entity"]:
            args["entity"] = spec["entity_example"]

        out.append({
            "prefix": prefix,
            "verb": spec["verb"],
            "answers": spec["answers"],
            "source": source,
            "publisher_covers": meta.get("covers"),
            "needs_entity": spec["needs_entity"],
            "entity_example": spec["entity_example"],
            "as_of": spec["as_of"],
            "point_in_time": meta.get("point_in_time"),
            "key_required": meta.get("key_required", False),
            "example": {"verb": spec["verb"], "args": args},
            "note": spec.get("note") or meta.get("note"),
        })
    return out


def capability_for(field: str) -> dict[str, Any] | None:
    """The capability row that owns `field`, if any."""
    for cap in capabilities():
        if field.startswith(cap["prefix"]):
            return cap
    return None


def nearest_prefixes(field: str, limit: int = 4) -> list[dict[str, Any]]:
    """Prefixes worth trying for a field that routed nowhere.

    Scored on shared leading characters, then on whether any word of the field
    appears in what the prefix answers, enough to turn a dead end into a next
    call the model can actually make.
    """
    head = field.split(":", 1)[0].lower()
    words = [w for w in head.replace("-", " ").replace("_", " ").split() if w]

    def score(cap: dict[str, Any]) -> int:
        p = cap["prefix"].rstrip(":").lower()
        shared = len(os.path.commonprefix([p, head]))
        hit = sum(2 for w in words if w in cap["answers"].lower())
        return shared * 3 + hit

    ranked = sorted(capabilities(), key=score, reverse=True)
    return [
        {"prefix": c["prefix"], "answers": c["answers"], "example": c["example"]}
        for c in ranked[:limit]
    ]


# Index tickers route through the price adapter; they are listed so `discover`
# can find them, since nobody guesses "^GSPC" unprompted.
INDICES = [
    {"field": "price:close", "entity": "^GSPC", "label": "S&P 500 index"},
    {"field": "price:close", "entity": "^DJI", "label": "Dow Jones Industrial Average"},
    {"field": "price:close", "entity": "^IXIC", "label": "Nasdaq Composite"},
    {"field": "price:close", "entity": "^NDX", "label": "Nasdaq-100"},
    {"field": "price:close", "entity": "^RUT", "label": "Russell 2000"},
    {"field": "price:close", "entity": "^VIX", "label": "VIX (see also vol:VIX)"},
    {"field": "price:close", "entity": "^FTSE", "label": "FTSE 100"},
    {"field": "price:close", "entity": "^GDAXI", "label": "DAX"},
    {"field": "price:close", "entity": "^N225", "label": "Nikkei 225"},
    {"field": "price:close", "entity": "^STOXX50E", "label": "Euro Stoxx 50"},
    {"field": "price:close", "entity": "^HSI", "label": "Hang Seng"},
    {"field": "price:close", "entity": "^TNX", "label": "US 10-year yield"},
]


def capability_catalog() -> list[dict[str, Any]]:
    """The capability map, in the shape `discover` searches.

    Without this, asking `discover` for "holdings" or "short interest" finds
    nothing unless some source happened to spell it that way in a label, the
    prefixes themselves were invisible to search even though they are the
    thing the caller needs.
    """
    return [
        {
            "field": cap["example"]["args"]["field"],
            "label": cap["answers"],
            "source": cap["source"],
            "kind": "prefix",
            "prefix": cap["prefix"],
            "verb": cap["verb"],
            "needs_entity": cap["needs_entity"],
            "entity_example": cap["entity_example"],
            "key_required": cap["key_required"],
        }
        for cap in capabilities()
    ]


def static_catalog() -> list[dict[str, Any]]:
    items = (cboe.catalog() + treasury.catalog() + cftc.catalog()
             + congress.catalog() + insider.catalog()
             + thirteenf.catalog() + bls.catalog()) + [
        {**item, "source": "yahoo-finance", "kind": "index"} for item in INDICES
    ] + [
        {**item, "source": "fred", "key_required": not fred.has_key()}
        for item in CURATED
    ]
    # Prefix rows go last and only where a source has not already named the
    # field, so a specific catalog entry always outranks the generic example.
    seen = {i.get("field") for i in items}
    return items + [c for c in capability_catalog() if c["field"] not in seen]


def search_static(query: str, limit: int = 25) -> list[dict[str, Any]]:
    terms = [t for t in query.lower().split() if t]
    scored = []
    for item in static_catalog():
        haystack = f"{item.get('field','')} {item.get('label','')}".lower()
        score = sum(1 for t in terms if t in haystack)
        if score:
            scored.append((score, item))
    scored.sort(key=lambda pair: -pair[0])
    return [item for _, item in scored[:limit]]
