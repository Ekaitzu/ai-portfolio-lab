import type { MetricEducation } from "./types";

export const METRIC_EDUCATION: MetricEducation[] = [
  {
    id: "final_value",
    title: "Final portfolio value",
    shortExplanation: "The ending account value in the simulation.",
    measures:
      "The final account value after initial capital, contributions, withdrawals, investment gains or losses, and simulated trading costs.",
    interpretation:
      "Higher or lower final value combines both investment movement and external cash flows, so it is not a pure performance measure.",
    whyItMatters:
      "It helps show the simulated account path in money terms, which is often easier to understand than percentages alone.",
    limitation:
      "It should not be used by itself to judge investment performance when contributions or withdrawals are present.",
    example:
      "If an account starts at 10,000, receives 1,000 of additions, and ends at 11,500, the final value includes both added money and market movement.",
    relatedGlossaryKeys: ["return", "allocation"],
    learnAnchor: "portfolio-basics",
  },
  {
    id: "cagr",
    title: "CAGR / annualized return",
    shortExplanation:
      "The smoothed yearly growth rate from time-weighted investment returns.",
    measures:
      "The annualized rate implied by the portfolio return stream, excluding external contributions and withdrawals from performance.",
    interpretation:
      "A 6% CAGR means the simulated investment return path compounded at roughly 6% per year over the tested period.",
    whyItMatters:
      "It summarizes a multi-year return path in one annualized number.",
    limitation:
      "It smooths the path and does not show the difficult periods experienced along the way.",
    example:
      "An illustrative value moving from 10,000 to 12,100 over two years is about 10% per year when smoothed.",
    relatedGlossaryKeys: ["return"],
    learnAnchor: "return-metrics",
  },
  {
    id: "annualized_volatility",
    title: "Annualized volatility",
    shortExplanation: "How much simulated returns moved around, scaled to a year.",
    measures:
      "The variation of daily time-weighted returns, annualized with the existing simulation convention.",
    interpretation:
      "A higher value means the return path had larger swings in the historical simulation.",
    whyItMatters:
      "It helps compare how smooth or uneven different simulated return paths were.",
    limitation:
      "Volatility treats upside and downside movement similarly and does not describe the shape of losses by itself.",
    example:
      "Two portfolios can have similar annualized returns, but the one with higher volatility took a bumpier path.",
    relatedGlossaryKeys: ["volatility", "risk", "return"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "max_drawdown",
    title: "Maximum drawdown",
    shortExplanation: "The largest simulated fall from a previous peak.",
    measures:
      "The deepest peak-to-low decline using time-weighted returns, so external cash flows do not distort the loss view.",
    interpretation:
      "A -30% drawdown means an illustrative 10,000 value would have temporarily fallen to about 7,000.",
    whyItMatters:
      "It shows the kind of historical decline a user would have needed to tolerate in the simulation.",
    limitation:
      "It describes the tested historical period and is not the maximum possible future loss.",
    example: "Peak 10,000 -> low 7,000 -> drawdown -30%.",
    relatedGlossaryKeys: ["drawdown", "risk"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "drawdown_recovery",
    title: "Drawdown recovery",
    shortExplanation: "How long a decline took to reach its low and recover.",
    measures:
      "Peak date, trough date, recovery date when reached, and total underwater time from the time-weighted return path.",
    interpretation:
      "Longer underwater periods show that a simulated decline lasted longer before returning to its previous peak.",
    whyItMatters:
      "Depth and duration can feel very different; this separates how far the path fell from how long it stayed below the prior peak.",
    limitation:
      "It describes the tested historical path and does not predict future recovery timing.",
    example:
      "Peak 10,000 -> low 7,000 -> later back to 10,000 separates decline time from recovery time.",
    relatedGlossaryKeys: ["drawdown", "underwater-period"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "sharpe_ratio",
    title: "Sharpe ratio",
    shortExplanation: "Return compared with overall volatility.",
    measures:
      "The time-weighted excess return estimate divided by annualized volatility.",
    interpretation:
      "A higher value means the simulated return was higher relative to overall swings, but it is not a complete quality score.",
    whyItMatters:
      "It gives one way to compare return and volatility together.",
    limitation:
      "It assumes volatility is the risk lens and may miss drawdowns, skewed losses, or changing market regimes.",
    example:
      "A smoother portfolio and a bumpier portfolio can have the same return, but the smoother one may show a higher Sharpe ratio.",
    relatedGlossaryKeys: ["return", "volatility", "risk"],
    learnAnchor: "return-metrics",
  },
  {
    id: "sortino_ratio",
    title: "Sortino ratio",
    shortExplanation: "Return compared with downside volatility.",
    measures:
      "The time-weighted excess return estimate divided by downside return variation.",
    interpretation:
      "A higher value means the simulated return was higher relative to downside swings.",
    whyItMatters:
      "It focuses more on negative return movement than the Sharpe ratio does.",
    limitation:
      "It still compresses a full path into one number and can be unstable for short samples.",
    example:
      "Two paths may have similar returns, but the one with fewer downside swings can show a higher Sortino ratio.",
    relatedGlossaryKeys: ["return", "volatility", "risk"],
    learnAnchor: "return-metrics",
  },
  {
    id: "calmar_ratio",
    title: "Calmar ratio",
    shortExplanation: "Annualized return compared with maximum drawdown.",
    measures:
      "The time-weighted annualized return divided by the absolute value of maximum drawdown.",
    interpretation:
      "A higher value means the simulated return was larger relative to the worst peak-to-low decline.",
    whyItMatters:
      "It connects long-run return with the largest historical decline in the simulation.",
    limitation:
      "It depends heavily on one drawdown period and can change a lot with the chosen date range.",
    example:
      "A 6% annualized return with a -20% drawdown gives a rough Calmar ratio of 0.30.",
    relatedGlossaryKeys: ["return", "drawdown", "risk"],
    learnAnchor: "return-metrics",
  },
  {
    id: "annual_returns",
    title: "Annual returns",
    shortExplanation: "The simulated investment return for each calendar year.",
    measures:
      "Compounded time-weighted returns by year.",
    interpretation:
      "Year-by-year values reveal whether the overall result came from steady gains or a few strong and weak years.",
    whyItMatters:
      "They make the path easier to inspect than a single summary metric.",
    limitation:
      "Calendar years are convenient but arbitrary; different start and end dates can tell a different story.",
    example:
      "A portfolio might show +12%, -8%, and +6% across three years even if its annualized return is positive.",
    relatedGlossaryKeys: ["return"],
    learnAnchor: "return-metrics",
  },
  {
    id: "rolling_volatility",
    title: "Rolling volatility",
    shortExplanation: "How return swings changed through time.",
    measures:
      "Annualized volatility calculated over a moving window of time-weighted returns.",
    interpretation:
      "Higher sections show periods when the simulated return path was more unstable.",
    whyItMatters:
      "It helps users see whether risk was concentrated in certain periods instead of assuming it was constant.",
    limitation:
      "The result depends on the lookback window and does not forecast the next period.",
    example:
      "A 63-day window can rise during a choppy quarter and fall during calmer periods.",
    relatedGlossaryKeys: ["volatility", "risk"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "rolling_correlation",
    title: "Rolling correlation",
    shortExplanation: "How closely the portfolio moved with the comparison asset.",
    measures:
      "The rolling relationship between portfolio returns and comparison-asset returns over aligned dates.",
    interpretation:
      "Values closer to 1 mean they moved more similarly in that window; values closer to 0 mean the relationship was weaker.",
    whyItMatters:
      "It helps show whether a portfolio behaved like its comparison asset or moved differently over time.",
    limitation:
      "Correlation can change quickly and does not explain cause or future behavior.",
    example:
      "A portfolio may have high correlation with stocks during one market period and lower correlation later.",
    relatedGlossaryKeys: ["correlation", "benchmark", "risk"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "concentration",
    title: "Concentration",
    shortExplanation: "How much of the portfolio sits in its largest holdings.",
    measures:
      "Individual asset weights and cumulative weights in the selected portfolio.",
    interpretation:
      "A portfolio with one very large holding is more concentrated than one spread across several holdings.",
    whyItMatters:
      "Concentration can make results depend heavily on a small number of assets.",
    limitation:
      "A low concentration number does not guarantee diversification if the assets behave similarly.",
    example:
      "A 70% weight in one asset means most of the portfolio is exposed to that asset's path.",
    relatedGlossaryKeys: ["allocation", "asset", "risk"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "stress_test_impact",
    title: "Stress-test impact",
    shortExplanation: "A deterministic scenario applied to current weights.",
    measures:
      "The weighted portfolio impact from fixed scenario shocks.",
    interpretation:
      "A negative value shows the scenario would reduce the illustrative portfolio value under those assumptions.",
    whyItMatters:
      "It helps users reason about what types of shocks matter most for the current mix.",
    limitation:
      "Stress tests are scenarios, not forecasts, and they do not estimate probability.",
    example:
      "If a 50% stock sleeve receives a -20% shock, that sleeve contributes about -10% to the total scenario impact.",
    relatedGlossaryKeys: ["allocation", "risk"],
    learnAnchor: "risk-metrics",
  },
  {
    id: "transaction_count",
    title: "Transaction count",
    shortExplanation: "How many simulated trades were logged.",
    measures:
      "The number of transaction rows produced by the backtesting engine.",
    interpretation:
      "More transactions usually mean a rule changed holdings more often.",
    whyItMatters:
      "It helps users understand how active a simulation or strategy rule was.",
    limitation:
      "The count does not show trade size by itself, and this app does not model taxes or real broker execution.",
    example:
      "A monthly rebalance rule usually logs more trades than a hold-only rule.",
    relatedGlossaryKeys: ["turnover", "rebalancing"],
    learnAnchor: "simulation-assumptions",
  },
  {
    id: "total_contributions",
    title: "Total contributions",
    shortExplanation: "Money added from outside the portfolio.",
    measures:
      "External additions specified in the simulation settings.",
    interpretation:
      "Contributions increase account value but are excluded from time-weighted investment returns.",
    whyItMatters:
      "They explain part of the account-value path when recurring additions are enabled.",
    limitation:
      "They are cash-flow assumptions, not investment performance.",
    relatedGlossaryKeys: ["return"],
    learnAnchor: "portfolio-basics",
  },
  {
    id: "total_withdrawals",
    title: "Total withdrawals",
    shortExplanation: "Money removed from outside the portfolio.",
    measures:
      "External withdrawals specified in the simulation settings.",
    interpretation:
      "Withdrawals lower account value but are excluded from time-weighted investment returns.",
    whyItMatters:
      "They help explain why account value may fall even when investment returns are flat or positive.",
    limitation:
      "They are cash-flow assumptions, not investment performance.",
    relatedGlossaryKeys: ["return"],
    learnAnchor: "portfolio-basics",
  },
  {
    id: "real_return",
    title: "Real purchasing-power value",
    shortExplanation:
      "A nominal result deflated by the selected inflation assumption.",
    measures:
      "The simulated nominal account value or performance index expressed in start-date purchasing power.",
    interpretation:
      "If inflation is positive, the real value is lower than the nominal value because each currency unit buys less in the scenario.",
    whyItMatters:
      "It separates money growth from purchasing-power growth.",
    limitation:
      "Version 1.8 supports fixed inflation assumptions only; this is a scenario view, not an official CPI/HICP calculation.",
    example:
      "A 10% nominal gain with 5% inflation is about 1.10 / 1.05 - 1, not 10% minus 5%.",
    relatedGlossaryKeys: ["real-return", "inflation", "purchasing-power"],
    learnAnchor: "return-metrics",
  },
  {
    id: "financial_engine_version",
    title: "Financial-engine version",
    shortExplanation: "The version of the documented calculation contract.",
    measures:
      "The accounting, formula, and price-policy versions used to produce the simulation output.",
    interpretation:
      "Matching versions mean the same documented calculation conventions were used.",
    whyItMatters:
      "It makes historical results easier to audit when application features change over time.",
    limitation:
      "A version label documents calculation meaning; it does not validate provider availability by itself.",
    relatedGlossaryKeys: ["financial-engine-version", "adjusted-price"],
    learnAnchor: "simulation-assumptions",
  },
];
