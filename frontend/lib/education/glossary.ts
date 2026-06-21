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
    relatedKeys: ["asset", "equity"],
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
