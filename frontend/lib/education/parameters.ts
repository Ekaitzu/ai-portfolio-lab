import type { ParameterEducation } from "./types";

export const PARAMETER_EDUCATION: ParameterEducation[] = [
  {
    id: "momentum_lookback",
    title: "Past days used for momentum",
    explanation:
      "Controls how far back the momentum rule looks when ranking prior returns.",
    tradeoff:
      "Shorter windows react faster but can chase noise. Longer windows react more slowly and may miss recent changes.",
    relatedGlossaryKeys: ["momentum", "return"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "momentum_top_n",
    title: "Assets included by the rule",
    explanation:
      "Controls how many of the stronger prior performers receive weight in the momentum rule.",
    tradeoff:
      "Fewer assets create a more concentrated rule. More assets spread the allocation but may dilute the signal.",
    relatedGlossaryKeys: ["momentum", "allocation"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "trend_window",
    title: "Trend average length",
    explanation:
      "Controls the moving-average length used by the trend-following rule.",
    tradeoff:
      "Shorter averages switch more often. Longer averages switch less often but respond more slowly.",
    relatedGlossaryKeys: ["risk"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "volatility_window",
    title: "Days used to estimate swings",
    explanation:
      "Controls how many prior return days are used to estimate realized volatility.",
    tradeoff:
      "Shorter windows react faster but are noisier. Longer windows are smoother but slower to adapt.",
    relatedGlossaryKeys: ["volatility", "risk"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "volatility_target",
    title: "Risk target",
    explanation:
      "Controls the target annualized volatility for the volatility-targeting rule.",
    tradeoff:
      "Lower targets reduce exposure more often. Higher targets allow more exposure, but this implementation never uses leverage above 100%.",
    relatedGlossaryKeys: ["volatility", "risk"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "defensive_holding",
    title: "Defensive holding",
    explanation:
      "The existing portfolio asset used by some rules when they reduce exposure.",
    tradeoff:
      "A defensive holding may lower swings in some periods, but it can still lose value and does not provide protection.",
    relatedGlossaryKeys: ["cash-like", "risk"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "strategy_frequency",
    title: "Strategy frequency",
    explanation:
      "Controls how often strategy weights can update on scheduled price dates.",
    tradeoff:
      "More frequent updates can react sooner but may create more trades. Less frequent updates are simpler but slower.",
    relatedGlossaryKeys: ["rebalancing", "turnover"],
    learnAnchor: "strategy-rules",
  },
  {
    id: "risk_lookback_window",
    title: "Lookback period for risk",
    explanation:
      "Controls the rolling window used for risk charts such as rolling volatility and correlation.",
    tradeoff:
      "Shorter windows show recent changes more strongly. Longer windows produce smoother charts.",
    relatedGlossaryKeys: ["volatility", "correlation"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "difficult_period_count",
    title: "Number of difficult periods",
    explanation:
      "Controls how many worst months, years, or drawdown periods are shown.",
    tradeoff:
      "Showing fewer periods keeps the view compact. Showing more periods gives more context.",
    relatedGlossaryKeys: ["drawdown", "risk"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "data_mode",
    title: "Data source",
    explanation:
      "Controls whether the app automatically uses verified real cache/provider data, requests live provider data, or uses saved verified cache entries only.",
    tradeoff:
      "Auto is convenient but may contact the provider. Live provider data can fail or be incomplete. Cache-only avoids provider contact but needs a matching saved real dataset.",
    relatedGlossaryKeys: ["asset"],
    learnAnchor: "simulation-assumptions",
  },
  {
    id: "transaction_cost_rate",
    title: "Trading cost assumption",
    explanation:
      "Applies a simple percentage cost to simulated trade values.",
    tradeoff:
      "Higher assumed costs make active rules look more expensive. The model still does not include taxes or real execution details.",
    relatedGlossaryKeys: ["turnover", "rebalancing"],
    learnAnchor: "simulation-assumptions",
  },
  {
    id: "monthly_withdrawal",
    title: "Monthly withdrawal",
    explanation:
      "Removes a fixed external amount from the simulated account each month.",
    tradeoff:
      "Higher withdrawals reduce account value faster. They are cash flows, not investment losses.",
    relatedGlossaryKeys: ["return"],
    learnAnchor: "portfolio-basics",
  },
  {
    id: "comparison_asset",
    title: "Comparison asset",
    explanation:
      "An optional reference asset used for benchmark value and rolling correlation views.",
    tradeoff:
      "A broad comparison can provide context, but it does not define success or failure for every portfolio.",
    relatedGlossaryKeys: ["benchmark", "correlation"],
    learnAnchor: "portfolio-basics",
  },
];
