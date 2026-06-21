import type { StrategyEducation } from "./types";

export const STRATEGY_EDUCATION: StrategyEducation[] = [
  {
    strategyType: "buy-and-hold",
    title: "Buy & Hold",
    shortSummary:
      "Invest once into the starting mix and let market movement change the weights.",
    whatItDoes:
      "The engine makes the initial allocation at the first close and does not schedule later rebalances.",
    howItWorks: [
      "Start with the selected target weights.",
      "Allocate fractional shares on the first available price date.",
      "Hold those shares while prices move.",
    ],
    stepByStepExample: [
      "Target mix starts at 60% stocks and 40% bonds.",
      "Stocks rise more than bonds.",
      "The portfolio may drift to 70% stocks and 30% bonds because no scheduled rebalance occurs.",
    ],
    historicalRationale:
      "A hold-only rule is simple and lets long-term asset returns drive the simulation.",
    whyItMightHelp:
      "It can keep trading low and makes the effect of the starting allocation easy to inspect.",
    whenItMayStruggle:
      "It may become more concentrated in assets that have recently grown more, which can change the risk profile.",
    mainTradeoff:
      "Simplicity and low trading in exchange for allocation drift.",
    complexity: "Low",
    typicalTradingFrequency: "Initial allocation only, plus cash-flow trades if configured.",
    parameterIds: [],
    relatedGlossaryKeys: ["allocation", "asset"],
    learnAnchor: "strategy-rules",
  },
  {
    strategyType: "periodic-rebalance",
    title: "Periodic Rebalancing",
    shortSummary:
      "Return to the target weights on a regular schedule.",
    whatItDoes:
      "The engine trades back toward the selected target allocation on monthly, quarterly, or yearly dates.",
    howItWorks: [
      "Start with target weights.",
      "Let prices move between rebalance dates.",
      "On each scheduled date, trade back toward the target weights.",
    ],
    stepByStepExample: [
      "Target allocation is 60% stocks and 40% bonds.",
      "Market movement changes the mix to 72% stocks and 28% bonds.",
      "The next rebalance trades back toward 60% and 40%.",
    ],
    historicalRationale:
      "Rebalancing keeps portfolio exposure closer to the chosen allocation through time.",
    whyItMightHelp:
      "It can control allocation drift and make risk exposure more consistent in the simulation.",
    whenItMayStruggle:
      "It can trade away from assets that keep rising and may create more transaction costs.",
    mainTradeoff:
      "More stable weights in exchange for more trading.",
    complexity: "Low",
    typicalTradingFrequency: "Monthly, quarterly, or yearly when selected.",
    parameterIds: ["strategy_frequency"],
    relatedGlossaryKeys: ["rebalancing", "allocation", "turnover"],
    learnAnchor: "strategy-rules",
  },
  {
    strategyType: "momentum-12m",
    title: "12-Month Momentum",
    shortSummary:
      "Favor assets with stronger prior trailing returns.",
    whatItDoes:
      "At scheduled dates, the rule ranks assets using returns ending before the trade date and equal-weights the selected top assets.",
    howItWorks: [
      "Look back over the selected number of prior price observations.",
      "Rank assets by prior return only.",
      "Allocate equally to the top selected assets on the schedule date.",
    ],
    stepByStepExample: [
      "Previous period: Asset A +15%, Asset B +7%, Asset C -3%.",
      "With top-N set to 1, the rule selects Asset A.",
      "With top-N set to 2, the rule splits weight between Asset A and Asset B.",
    ],
    historicalRationale:
      "Some markets have shown periods where recent relative strength persisted for a while.",
    whyItMightHelp:
      "It may tilt toward assets that were stronger in the recent historical window.",
    whenItMayStruggle:
      "It may lag at turning points or chase a move that reverses soon after.",
    mainTradeoff:
      "Responsiveness to recent strength in exchange for higher turnover and possible whipsaw.",
    complexity: "Medium",
    typicalTradingFrequency: "Usually monthly in this app when selected.",
    parameterIds: ["momentum_lookback", "momentum_top_n", "strategy_frequency"],
    relatedGlossaryKeys: ["momentum", "return", "turnover"],
    learnAnchor: "strategy-rules",
  },
  {
    strategyType: "trend-following",
    title: "Simple Trend Following",
    shortSummary:
      "Use a prior moving-average signal to decide whether an asset stays active or moves to a defensive holding.",
    whatItDoes:
      "The rule compares prior price information with a prior moving average and shifts signal-off exposure to a selected defensive holding.",
    howItWorks: [
      "Calculate the trend signal from data before the trade date.",
      "Keep assets whose prior trend signal is active.",
      "Move signal-off weight to the defensive holding.",
    ],
    stepByStepExample: [
      "An asset is above its prior moving average, so it remains active.",
      "Another asset is below its prior moving average, so its sleeve moves to the defensive holding.",
      "The rule updates only on scheduled dates.",
    ],
    historicalRationale:
      "Trend rules try to reduce exposure after sustained weakness, using only prior price information.",
    whyItMightHelp:
      "It may reduce participation in some extended downtrends in the historical simulation.",
    whenItMayStruggle:
      "It can switch after losses have already happened and can get whipsawed in sideways markets.",
    mainTradeoff:
      "Potentially lower exposure during some weak trends in exchange for missed rebounds and extra trading.",
    complexity: "Medium",
    typicalTradingFrequency: "Monthly, quarterly, or yearly when selected.",
    parameterIds: ["trend_window", "defensive_holding", "strategy_frequency"],
    relatedGlossaryKeys: ["cash-like", "risk", "turnover"],
    learnAnchor: "strategy-rules",
  },
  {
    strategyType: "volatility-targeting",
    title: "Volatility Targeting",
    shortSummary:
      "Reduce exposure when prior realized volatility is above the selected target.",
    whatItDoes:
      "The rule estimates prior realized volatility and reduces risky exposure when estimated volatility is high. This implementation does not use leverage.",
    howItWorks: [
      "Estimate volatility from prior returns.",
      "Compare that estimate with the target.",
      "Reduce exposure if the estimate is above target and move residual weight to the defensive holding.",
    ],
    stepByStepExample: [
      "Target volatility is 10%.",
      "Prior realized volatility is above the target.",
      "The rule reduces exposure and assigns the remainder to the defensive holding.",
    ],
    historicalRationale:
      "Volatility has often clustered, so recent swings can provide context for current exposure.",
    whyItMightHelp:
      "It may make simulated exposure lower during some higher-volatility periods.",
    whenItMayStruggle:
      "It can reduce exposure after volatility has already risen and may miss recoveries.",
    mainTradeoff:
      "Lower exposure during some choppy periods in exchange for slower participation after risk falls.",
    complexity: "Higher",
    typicalTradingFrequency: "Monthly, quarterly, or yearly when selected.",
    parameterIds: [
      "volatility_window",
      "volatility_target",
      "defensive_holding",
      "strategy_frequency",
    ],
    relatedGlossaryKeys: ["volatility", "cash-like", "risk"],
    learnAnchor: "strategy-rules",
  },
  {
    strategyType: "inverse-volatility",
    title: "Inverse-Volatility Allocation",
    shortSummary:
      "Give larger weights to assets with lower prior realized volatility.",
    whatItDoes:
      "The rule estimates each asset's prior volatility and weights assets by the inverse of that estimate. It is not covariance-based optimization.",
    howItWorks: [
      "Estimate each asset's prior volatility.",
      "Invert those volatility estimates.",
      "Normalize the inverted values so weights sum to 100%.",
    ],
    stepByStepExample: [
      "Asset A had lower prior volatility than Asset B.",
      "The inverse-volatility rule assigns more weight to Asset A.",
      "Weights update on scheduled dates after enough history exists.",
    ],
    historicalRationale:
      "Lower-volatility assets may help reduce overall portfolio swings in some historical periods.",
    whyItMightHelp:
      "It may spread risk more evenly than dollar weights when assets have very different volatility.",
    whenItMayStruggle:
      "It can overweight assets that were calm before a sudden change and ignores correlations between assets.",
    mainTradeoff:
      "Simple volatility balancing in exchange for ignoring covariance and future regime changes.",
    complexity: "Medium",
    typicalTradingFrequency: "Monthly, quarterly, or yearly when selected.",
    parameterIds: ["volatility_window", "strategy_frequency"],
    relatedGlossaryKeys: ["volatility", "allocation", "risk"],
    learnAnchor: "strategy-rules",
  },
];
