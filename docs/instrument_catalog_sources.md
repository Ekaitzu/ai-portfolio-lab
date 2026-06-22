# Instrument Catalog Sources

Version 1.4 introduced an educational real-instrument catalog for browsing and
simulation setup. It is not broker availability, tax guidance, fee advice, or a
recommendation list.

## Verification Layers

Official instrument metadata and provider-series mappings are separate checks:

- official metadata: product name, ISIN, provider, domicile, income policy,
  replication method, ongoing charge when displayed, and official product URL;
- listing metadata: exchange, ticker, trading currency, listing verification
  date, and source note;
- provider series: yfinance symbol, exact/proxy/reference status, verification
  date, and verification method.

An official product page is not treated as proof that a yfinance symbol is
correct. Provider symbols are only marked simulation-compatible when they were
validated separately and represent the exact instrument/share class.

## Simulation Policy

- `exact_market_price`: selectable for simulation when the instrument, preferred
  listing, and provider series are verified.
- `index_proxy`: browsable only. No proxy-consent flow exists yet.
- `reference_only`: browsable only. Analytics attempts return
  `INSTRUMENT_HISTORY_UNAVAILABLE`.

Production analytics do not accept demo, synthetic, proxy, or substitute
history. Instrument history support describes catalog capability; current
execution source describes whether a result used verified cache or a provider
fetch.

Version 1.5 readiness checks expose requested calendar dates and effective
market-observation dates. Weekend or holiday boundaries may normalize to nearby
real observations, but genuine missing coverage remains a typed error.

## Broker-Safe Wording

Users may search at their broker using the ISIN. Availability, minimum
investment, and fees vary by broker and country. The catalog does not claim that
any instrument is available at a specific broker, commission-free, tax-efficient,
or suitable for any individual user.

## Future Extension Areas

Future catalog entities may cover broker availability, fee schedules, tax
treatment, custody, commissions, foreign exchange, minimums, and fund-transfer
eligibility. These remain intentionally out of scope.
