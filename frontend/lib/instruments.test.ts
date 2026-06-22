import { describe, expect, it } from "vitest";

import {
  BROKER_SAFE_COPY,
  filterInstruments,
  historyBadgeLabel,
  isSimulationDisabled,
} from "./instruments";
import type { InstrumentInfo } from "./types";

const exactInstrument = makeInstrument({
  id: "etf.ishares.core_sp500.acc",
  isin: "IE00B5BMR087",
  ticker: "SXR8",
  assetClass: "equity",
  available: true,
});

const referenceInstrument = makeInstrument({
  id: "fund.fidelity.sp500.p_acc_eur",
  isin: "IE00BYX5MX67",
  ticker: "",
  assetClass: "equity",
  available: false,
});

describe("instrument helpers", () => {
  it("searches by ISIN, ticker, and stable ID", () => {
    expect(filterInstruments([exactInstrument], { query: "SXR8" })).toHaveLength(1);
    expect(filterInstruments([exactInstrument], { query: "IE00B5BMR087" })).toHaveLength(1);
    expect(filterInstruments([exactInstrument], { query: "core_sp500" })).toHaveLength(1);
  });

  it("filters by asset class and simulation availability", () => {
    const filtered = filterInstruments(
      [exactInstrument, referenceInstrument],
      { assetClass: "equity", simulationOnly: true },
    );

    expect(filtered).toEqual([exactInstrument]);
  });

  it("labels exact and reference-only history status", () => {
    expect(historyBadgeLabel(exactInstrument)).toBe("Exact history available");
    expect(historyBadgeLabel(referenceInstrument)).toBe("Reference only");
    expect(isSimulationDisabled(referenceInstrument)).toBe(true);
  });

  it("uses broker-safe wording without availability guarantees", () => {
    const lowerCopy = BROKER_SAFE_COPY.toLowerCase();

    expect(lowerCopy).toContain("availability");
    expect(lowerCopy).not.toContain("commission-free");
    expect(lowerCopy).not.toContain("tax-efficient");
    expect(lowerCopy).not.toContain("available at your broker");
  });
});

function makeInstrument({
  id,
  isin,
  ticker,
  assetClass,
  available,
}: {
  id: string;
  isin: string;
  ticker: string;
  assetClass: string;
  available: boolean;
}): InstrumentInfo {
  return {
    id,
    exposure_id: "equity.us_large_cap",
    legal_name: id,
    short_name: id,
    isin,
    vehicle_type: "ucits_etf",
    provider_name: "Provider",
    domicile: "Ireland",
    ucits: true,
    base_currency: "USD",
    share_class_currency: "USD",
    income_policy: "accumulating",
    replication_method: "physical",
    currency_hedged: false,
    ongoing_cost_percent: null,
    inception_date: null,
    official_product_url: "https://example.com",
    metadata_verified_at: "2026-06-21",
    verification_status: "verified",
    is_core_instrument: true,
    core_classification: "core_diversified",
    available_for_portfolio: available,
    available_as_benchmark: available,
    available_as_defensive_asset: false,
    exposure: {
      id: "equity.us_large_cap",
      display_name: "US large-cap equities",
      short_description: "Large US companies.",
      asset_class: assetClass,
      subcategory: "core regional equity",
      geographic_scope: "United States",
      index_name: "S&P 500",
      is_core_exposure: true,
    },
    listings: ticker
      ? [
          {
            id: `${id}.listing`,
            exchange_name: "Xetra",
            exchange_code: "XETR",
            ticker,
            trading_currency: "EUR",
            data_provider: "yfinance",
            data_provider_symbol: `${ticker}.DE`,
            is_preferred_data_listing: true,
            listing_verified_at: "2026-06-21",
            verification_status: "verified",
            source_note: "Test fixture",
          },
        ]
      : [],
    historical_series: {
      series_type: available ? "exact_market_price" : "reference_only",
      data_provider: available ? "yfinance" : null,
      provider_symbol: available ? `${ticker}.DE` : null,
      exact_instrument_history: available,
      proxy_explanation: null,
      available_for_simulation: available,
      price_basis: available ? "Adjusted close" : null,
      verified_at: available ? "2026-06-21" : null,
      verification_status: available ? "verified" : "partial",
      verification_method: available ? "Test fixture" : "Reference only",
    },
  };
}
