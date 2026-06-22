# Instrument Catalog Sources

Version 1.4 introduces an educational real-instrument catalog for browsing and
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
- `index_proxy`: browsable only in v1.4. No proxy-consent flow exists yet.
- `reference_only`: browsable only. Analytics attempts return
  `INSTRUMENT_HISTORY_UNAVAILABLE`.

Demo mode remains artificial and reproducible. Instrument history support
describes capability; current execution source describes the data actually used
for a result.

## Broker-Safe Wording

Users may search at their broker using the ISIN. Availability, minimum
investment, and fees vary by broker and country. The catalog does not claim that
any instrument is available at a specific broker, commission-free, tax-efficient,
or suitable for any individual user.

## Future Extension Areas

Future catalog entities may cover broker availability, fee schedules, tax
treatment, custody, commissions, foreign exchange, minimums, and fund-transfer
eligibility. These are intentionally out of scope for v1.4.
