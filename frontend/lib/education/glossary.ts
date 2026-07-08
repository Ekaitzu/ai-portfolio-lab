import type { GlossaryEntry } from "./types";

export const GLOSSARY: GlossaryEntry[] = [
  {
    key: "asset",
    term: "Asset",
    definition:
      "A portfolio building block, such as a stock fund, bond fund, gold fund, or crypto asset.",
    example: "SPY, GLD, and BTC-USD are assets in this educational catalog.",
    relatedKeys: ["allocation"],
  },
  {
    key: "allocation",
    term: "Allocation",
    definition:
      "The percentage of the portfolio assigned to each asset.",
    example: "A 60/40 allocation means 60% in one group and 40% in another.",
    relatedKeys: ["asset", "rebalancing"],
  },
  {
    key: "benchmark",
    term: "Benchmark / comparison asset",
    definition:
      "A reference asset used to compare a simulation path or relationship.",
    example: "A broad stock fund can be used as a comparison asset.",
    relatedKeys: ["correlation"],
  },
  {
    key: "bond",
    term: "Bond",
    definition:
      "A debt investment. Bond funds can still rise or fall when rates and market conditions change.",
    relatedKeys: ["cash-like", "risk"],
  },
  {
    key: "cash-like",
    term: "Cash-like / defensive holding",
    definition:
      "A lower-volatility asset used by some rules as a defensive sleeve. It is not synthetic cash and can still move in price.",
    relatedKeys: ["bond", "volatility"],
  },
  {
    key: "correlation",
    term: "Correlation",
    definition:
      "A measure of how closely two return streams moved together in the historical simulation.",
    example: "A value near 1 means they moved similarly; a value near 0 means the relationship was weaker.",
    relatedKeys: ["benchmark", "risk"],
  },
  {
    key: "drawdown",
    term: "Drawdown",
    definition:
      "A fall from a previous simulated peak to a later lower point.",
    example: "A -30% drawdown means an illustrative 10,000 value fell to about 7,000 before any recovery.",
    relatedKeys: ["risk", "return"],
  },
  {
    key: "equity",
    term: "Equity",
    definition:
      "Ownership exposure to companies, commonly represented by stock or stock funds.",
    relatedKeys: ["ETF", "risk"],
  },
  {
    key: "ETF",
    term: "ETF",
    definition:
      "An exchange-traded fund, a pooled investment that trades during market hours.",
    relatedKeys: ["asset", "equity", "listing"],
  },
  {
    key: "instrument",
    term: "Instrument",
    definition:
      "A specific real product or reference asset identified separately from its exchange ticker.",
    example:
      "The same ETF share class can have one instrument identity and several exchange listings.",
    relatedKeys: ["ISIN", "listing", "ticker"],
  },
  {
    key: "index",
    term: "Index",
    definition:
      "A rules-based market reference that many funds try to track. It is not itself the traded fund.",
    relatedKeys: ["ETF", "tracking-difference"],
  },
  {
    key: "ISIN",
    term: "ISIN",
    definition:
      "A 12-character international security identifier used to distinguish a specific instrument or share class.",
    example: "Investors often search broker platforms by ISIN to reduce ticker confusion.",
    relatedKeys: ["instrument", "ticker"],
  },
  {
    key: "ticker",
    term: "Ticker",
    definition:
      "A short exchange symbol. Tickers can vary by listing, exchange, currency, or data provider.",
    relatedKeys: ["ISIN", "listing"],
  },
  {
    key: "listing",
    term: "Market listing",
    definition:
      "One exchange venue where an instrument is traded, including ticker and trading currency.",
    relatedKeys: ["instrument", "ticker", "currency"],
  },
  {
    key: "currency",
    term: "Currency",
    definition:
      "The currency used by a fund share class, a listing, or a historical price series. These can differ.",
    relatedKeys: ["currency-hedging", "listing"],
  },
  {
    key: "currency-hedging",
    term: "Currency hedging",
    definition:
      "A fund feature that attempts to reduce currency exposure relative to a target currency, with limits and costs.",
    relatedKeys: ["currency"],
  },
  {
    key: "reporting-currency",
    term: "Reporting currency",
    definition:
      "The currency selected for displaying and calculating analytics results after any required FX conversion.",
    relatedKeys: ["currency", "real-return"],
  },
  {
    key: "real-return",
    term: "Real return",
    definition:
      "A return or wealth index adjusted for an inflation assumption to express start-date purchasing power.",
    relatedKeys: ["inflation", "purchasing-power", "return"],
  },
  {
    key: "inflation",
    term: "Inflation",
    definition:
      "A general rise in prices that reduces purchasing power. Version 1.8 supports fixed inflation scenarios, not official historical CPI/HICP series.",
    relatedKeys: ["real-return", "purchasing-power"],
  },
  {
    key: "purchasing-power",
    term: "Purchasing power",
    definition:
      "The value of money after accounting for the selected inflation assumption.",
    relatedKeys: ["inflation", "real-return"],
  },
  {
    key: "accumulating",
    term: "Accumulating share class",
    definition:
      "A fund share class that reinvests income inside the fund rather than distributing it directly.",
    relatedKeys: ["ETF"],
  },
  {
    key: "distributing",
    term: "Distributing share class",
    definition:
      "A fund share class that may pay income out to investors instead of automatically reinvesting it.",
    relatedKeys: ["ETF"],
  },
  {
    key: "replication",
    term: "Replication method",
    definition:
      "How a fund attempts to track its index, such as physical holdings, sampling, or synthetic swap exposure.",
    relatedKeys: ["index", "tracking-difference"],
  },
  {
    key: "history-status",
    term: "Historical-series status",
    definition:
      "Whether AI Portfolio Lab has an exact provider price series, only a proxy/reference, or no simulation-ready series.",
    relatedKeys: ["instrument", "listing"],
  },
  {
    key: "ongoing-charge",
    term: "Ongoing charge",
    definition:
      "A product metadata field that may change over time. It is shown only with source context and is not used in return calculations.",
    relatedKeys: ["ETF", "tracking-difference"],
  },
  {
    key: "tracking-difference",
    term: "Tracking difference",
    definition:
      "The difference between fund performance and the index it aims to track. It is not modeled separately.",
    relatedKeys: ["index", "ongoing-charge"],
  },
  {
    key: "momentum",
    term: "Momentum",
    definition:
      "A rule that looks at recent past returns and favors assets that were stronger over that lookback period.",
    relatedKeys: ["return", "risk"],
  },
  {
    key: "rebalancing",
    term: "Rebalancing",
    definition:
      "Trading back toward target weights after market movement changes the portfolio mix.",
    relatedKeys: ["allocation", "turnover"],
  },
  {
    key: "return",
    term: "Return",
    definition:
      "The percentage gain or loss from investment movement over a period.",
    relatedKeys: ["risk", "volatility"],
  },
  {
    key: "risk",
    term: "Risk",
    definition:
      "The possibility that simulated outcomes vary, decline, or behave differently than expected.",
    relatedKeys: ["drawdown", "volatility"],
  },
  {
    key: "risk-capacity",
    term: "Risk capacity",
    definition:
      "The practical ability to withstand losses based on horizon, liquidity needs, reserves, income stability, and dependence on the money.",
    relatedKeys: ["liquidity-need", "investment-horizon", "emergency-reserve"],
  },
  {
    key: "risk-tolerance",
    term: "Risk tolerance",
    definition:
      "The emotional willingness to accept temporary losses, volatility, uncertainty, and recovery periods.",
    relatedKeys: ["loss-scenario", "drawdown", "risk"],
  },
  {
    key: "liquidity-need",
    term: "Liquidity need",
    definition:
      "How soon a meaningful part of the money may need to be withdrawn. Near-term needs can limit market exposure.",
    relatedKeys: ["risk-capacity", "investment-horizon"],
  },
  {
    key: "investment-horizon",
    term: "Investment horizon",
    definition:
      "The approximate time before the money may be needed. Short horizons can make market losses harder to withstand.",
    relatedKeys: ["liquidity-need", "risk-capacity"],
  },
  {
    key: "emergency-reserve",
    term: "Emergency reserve",
    definition:
      "Accessible savings kept separately for unexpected expenses. AI Portfolio Lab does not ask for exact balances.",
    relatedKeys: ["liquidity-need", "risk-capacity"],
  },
  {
    key: "loss-scenario",
    term: "Loss scenario",
    definition:
      "A fixed illustrative decline used to think about behavior under stress. It does not predict future losses.",
    relatedKeys: ["risk-tolerance", "drawdown"],
  },
  {
    key: "allocation-range",
    term: "Allocation range",
    definition:
      "A broad educational band for an exposure, used to avoid pretending there is one precise answer.",
    relatedKeys: ["allocation", "illustrative-portfolio"],
  },
  {
    key: "illustrative-portfolio",
    term: "Illustrative portfolio",
    definition:
      "An educational model generated from answers or assumptions. It is not personal financial advice.",
    relatedKeys: ["allocation-range", "financial-advice"],
  },
  {
    key: "diversification",
    term: "Diversification",
    definition:
      "Spreading exposure across markets or asset types. It can reduce concentration but cannot remove risk.",
    relatedKeys: ["overlap", "risk"],
  },
  {
    key: "overlap",
    term: "Overlap",
    definition:
      "When two instruments hold substantially similar exposure, which can make a portfolio less diversified than it appears.",
    relatedKeys: ["diversification", "core-holding"],
  },
  {
    key: "core-holding",
    term: "Core holding",
    definition:
      "A broad diversified building block used as a main part of an educational model.",
    relatedKeys: ["diversification", "satellite-holding"],
  },
  {
    key: "satellite-holding",
    term: "Satellite holding",
    definition:
      "A smaller optional exposure around the core. AI Portfolio Lab does not add specialist satellites automatically in the guided builder.",
    relatedKeys: ["core-holding", "diversification"],
  },
  {
    key: "suitability-assessment",
    term: "Suitability assessment",
    definition:
      "A regulated assessment performed by qualified firms. The guided builder is not a suitability assessment.",
    relatedKeys: ["financial-advice", "illustrative-portfolio"],
  },
  {
    key: "financial-advice",
    term: "Financial advice",
    definition:
      "Personal advice considers individual circumstances under applicable rules. AI Portfolio Lab provides educational models only.",
    relatedKeys: ["suitability-assessment", "illustrative-portfolio"],
  },
  {
    key: "adjusted-price",
    term: "Adjusted price",
    definition:
      "A provider-adjusted historical price intended to reflect splits and distributions in the price path used for return calculations.",
    relatedKeys: ["distribution-adjustment", "stock-split"],
  },
  {
    key: "raw-closing-price",
    term: "Raw closing price",
    definition:
      "The unadjusted closing market price. AI Portfolio Lab does not silently substitute this when an adjusted provider series is required.",
    relatedKeys: ["adjusted-price", "total-return-interpretation"],
  },
  {
    key: "distribution-adjustment",
    term: "Distribution adjustment",
    definition:
      "A provider adjustment that reflects cash distributions in the historical price path so they are not added again by the engine.",
    relatedKeys: ["adjusted-price", "total-return-interpretation"],
  },
  {
    key: "stock-split",
    term: "Stock split",
    definition:
      "A change in share count and per-share price. Adjusted historical prices avoid treating the mechanical price change as an investment loss.",
    relatedKeys: ["adjusted-price"],
  },
  {
    key: "total-return-interpretation",
    term: "Total-return interpretation",
    definition:
      "A cautious reading of provider-adjusted prices as reflecting distributions and splits, without treating them as an official total-return index.",
    relatedKeys: ["adjusted-price", "return"],
  },
  {
    key: "underwater-period",
    term: "Underwater period",
    definition:
      "The time a performance path remains below a previous peak before recovery, or through the final observation if recovery has not occurred.",
    relatedKeys: ["drawdown", "risk"],
  },
  {
    key: "financial-engine-version",
    term: "Financial-engine version",
    definition:
      "The documented version of the portfolio accounting, formula, and price-policy contract used for an analytics result.",
    relatedKeys: ["adjusted-price", "return"],
  },
  {
    key: "volatility",
    term: "Volatility",
    definition:
      "How much returns moved around over time in the historical simulation.",
    relatedKeys: ["risk", "return"],
  },
  {
    key: "turnover",
    term: "Turnover",
    definition:
      "How much trading a rule creates as it changes holdings.",
    relatedKeys: ["rebalancing"],
  },
];
