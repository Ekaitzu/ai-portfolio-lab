"use client";

import {
  createContext,
  type ReactNode,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import { getAssets, getInstruments } from "@/lib/api";
import {
  createConfigFingerprint,
  createDefaultPortfolioConfig,
  createPersistedPortfolioConfig,
  FALLBACK_ASSET_DETAILS,
  parsePersistedPortfolioConfig,
  PORTFOLIO_STORAGE_KEY,
  repairPortfolioConfig,
  type PortfolioConfig,
} from "@/lib/portfolio-state";
import type { AssetInfo, InstrumentInfo } from "@/lib/types";

type PortfolioContextValue = {
  config: PortfolioConfig;
  assetDetails: AssetInfo[];
  instrumentDetails: InstrumentInfo[];
  availableAssets: string[];
  hydrated: boolean;
  settingsError: string | null;
  restorationNotice: string | null;
  fingerprint: string;
  updateConfig: (updater: (current: PortfolioConfig) => PortfolioConfig) => void;
  resetConfig: () => void;
  dismissRestorationNotice: () => void;
  getAssetInfo: (symbol: string) => AssetInfo | undefined;
  getInstrumentInfo: (instrumentId: string) => InstrumentInfo | undefined;
};

const PortfolioContext = createContext<PortfolioContextValue | null>(null);

export function PortfolioProvider({ children }: { children: ReactNode }) {
  const [config, setConfig] = useState<PortfolioConfig>(createDefaultPortfolioConfig);
  const [assetDetails, setAssetDetails] = useState<AssetInfo[]>(FALLBACK_ASSET_DETAILS);
  const [instrumentDetails, setInstrumentDetails] = useState<InstrumentInfo[]>([]);
  const [hydrated, setHydrated] = useState(false);
  const [settingsError, setSettingsError] = useState<string | null>(null);
  const [restorationNotice, setRestorationNotice] = useState<string | null>(null);

  const availableAssets = useMemo(
    () =>
      instrumentDetails.length > 0
        ? instrumentDetails
            .filter((instrument) => instrument.available_for_portfolio)
            .map((instrument) => instrument.id)
        : assetDetails.map((asset) => asset.symbol),
    [assetDetails, instrumentDetails],
  );
  const assetMap = useMemo(
    () => new Map(assetDetails.map((asset) => [asset.symbol, asset])),
    [assetDetails],
  );
  const instrumentMap = useMemo(
    () => new Map(instrumentDetails.map((instrument) => [instrument.id, instrument])),
    [instrumentDetails],
  );
  const fingerprint = useMemo(() => createConfigFingerprint(config), [config]);

  useEffect(() => {
    const rawValue = window.localStorage.getItem(PORTFOLIO_STORAGE_KEY);
    const parsed = parsePersistedPortfolioConfig(rawValue, availableAssets);
    setConfig(parsed.config);
    setRestorationNotice(parsed.notice);
    setHydrated(true);
    // Run only after client mount; later asset catalog changes repair current state.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    Promise.allSettled([getAssets(), getInstruments()]).then(
      ([assetsResult, instrumentsResult]) => {
        if (instrumentsResult.status === "fulfilled") {
          const instruments = instrumentsResult.value.instruments;
          setInstrumentDetails(instruments);
          const simulationAssets = instruments
            .filter((instrument) => instrument.available_for_portfolio)
            .map(instrumentToAssetInfo);
          if (simulationAssets.length > 0) {
            setAssetDetails(simulationAssets);
            return;
          }
        }

        if (assetsResult.status === "fulfilled") {
          const response = assetsResult.value;
          if (response.asset_details && response.asset_details.length > 0) {
            setAssetDetails(
              response.asset_details_by_instrument &&
                response.asset_details_by_instrument.length > 0
                ? response.asset_details_by_instrument.map(instrumentToAssetInfo)
                : response.asset_details,
            );
          } else {
            setAssetDetails(
              response.assets.map(
                (symbol) =>
                  FALLBACK_ASSET_DETAILS.find((asset) => asset.symbol === symbol) ?? {
                    symbol,
                    friendly_name: symbol,
                    asset_class: "unknown",
                    region: "unknown",
                    style: "unknown",
                    purpose: "portfolio asset",
                    description: "Metadata could not be loaded for this asset.",
                    risk_label: "Approximate risk: unknown",
                  },
              ),
            );
          }
          return;
        }

        setSettingsError(
          "Could not load asset descriptions. The app is using fallback labels.",
        );
      },
    );
  }, []);

  useEffect(() => {
    if (!hydrated) {
      return;
    }
    setConfig((current) => {
      const repaired = repairPortfolioConfig(current, availableAssets);
      if (repaired.repaired) {
        setRestorationNotice(repaired.notice);
        return repaired.config;
      }
      return current;
    });
  }, [availableAssets, hydrated]);

  useEffect(() => {
    if (!hydrated) {
      return;
    }
    window.localStorage.setItem(
      PORTFOLIO_STORAGE_KEY,
      JSON.stringify(createPersistedPortfolioConfig(config)),
    );
  }, [config, hydrated]);

  const value = useMemo<PortfolioContextValue>(
    () => ({
      config,
      assetDetails,
      instrumentDetails,
      availableAssets,
      hydrated,
      settingsError,
      restorationNotice,
      fingerprint,
      updateConfig: (updater) => setConfig((current) => updater(current)),
      resetConfig: () => {
        setConfig(createDefaultPortfolioConfig());
        setRestorationNotice("Portfolio settings were reset to safe defaults.");
      },
      dismissRestorationNotice: () => setRestorationNotice(null),
      getAssetInfo: (symbol) => assetMap.get(symbol),
      getInstrumentInfo: (instrumentId) => instrumentMap.get(instrumentId),
    }),
    [
      assetDetails,
      assetMap,
      availableAssets,
      config,
      fingerprint,
      hydrated,
      instrumentDetails,
      instrumentMap,
      restorationNotice,
      settingsError,
    ],
  );

  return (
    <PortfolioContext.Provider value={value}>{children}</PortfolioContext.Provider>
  );
}

function instrumentToAssetInfo(instrument: InstrumentInfo): AssetInfo {
  const listing = instrument.listings.find(
    (item) => item.is_preferred_data_listing,
  );
  return {
    symbol: instrument.id,
    friendly_name: instrument.short_name,
    asset_class: instrument.exposure.asset_class,
    region: instrument.exposure.geographic_scope,
    style: instrument.exposure.subcategory,
    purpose: instrument.exposure.display_name,
    description: [
      instrument.legal_name,
      listing
        ? `${listing.exchange_name} ${listing.ticker} (${listing.trading_currency})`
        : "No verified simulation listing",
    ].join(" - "),
    risk_label: instrument.historical_series.available_for_simulation
      ? "History support: exact market-price series available"
      : "History support: reference only; not available for simulation",
  };
}

export function usePortfolioContext(): PortfolioContextValue {
  const context = useContext(PortfolioContext);
  if (context === null) {
    throw new Error("usePortfolioContext must be used inside PortfolioProvider.");
  }
  return context;
}
