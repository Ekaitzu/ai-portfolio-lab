# Product Spec

AI Portfolio Lab is an educational Python and Streamlit application for learning
portfolio analysis concepts.

Version 0.7 provides a redesigned thin Streamlit interface for educational
portfolio setup, historical simulation, risk review, and simple strategy
comparison. It does not change financial calculations or include optimization,
machine learning, broker integration, trading automation, or investment
recommendations.

## Target User

Learners, builders, and researchers who want a clear, inspectable portfolio
analysis lab.

## Current Scope

- Load and cache market data through the data layer.
- Run deterministic fractional-share backtests through the backtesting engine.
- Display portfolio results, educational risk views, and strategy comparisons in
  Streamlit.
- Present pages with consistent headers, cards, banners, empty states, and
  methodology copy.
- Keep financial, risk, and strategy calculations in tested package modules.
