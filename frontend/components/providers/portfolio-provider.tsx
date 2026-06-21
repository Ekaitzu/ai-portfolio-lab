"use client";

import {
  createContext,
  type ReactNode,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import { getAssets } from "@/lib/api";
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
import type { AssetInfo } from "@/lib/types";

type PortfolioContextValue = {
  config: PortfolioConfig;
  assetDetails: AssetInfo[];
  availableAssets: string[];
  hydrated: boolean;
  settingsError: string | null;
  restorationNotice: string | null;
  fingerprint: string;
  updateConfig: (updater: (current: PortfolioConfig) => PortfolioConfig) => void;
  resetConfig: () => void;
  dismissRestorationNotice: () => void;
  getAssetInfo: (symbol: string) => AssetInfo | undefined;
};

const PortfolioContext = createContext<PortfolioContextValue | null>(null);

export function PortfolioProvider({ children }: { children: ReactNode }) {
  const [config, setConfig] = useState<PortfolioConfig>(createDefaultPortfolioConfig);
  const [assetDetails, setAssetDetails] = useState<AssetInfo[]>(FALLBACK_ASSET_DETAILS);
  const [hydrated, setHydrated] = useState(false);
  const [settingsError, setSettingsError] = useState<string | null>(null);
  const [restorationNotice, setRestorationNotice] = useState<string | null>(null);

  const availableAssets = useMemo(
    () => assetDetails.map((asset) => asset.symbol),
    [assetDetails],
  );
  const assetMap = useMemo(
    () => new Map(assetDetails.map((asset) => [asset.symbol, asset])),
    [assetDetails],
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
    getAssets()
      .then((response) => {
        if (response.asset_details && response.asset_details.length > 0) {
          setAssetDetails(response.asset_details);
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
      })
      .catch(() => {
        setSettingsError(
          "Could not load asset descriptions. The app is using fallback labels.",
        );
      });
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
    }),
    [
      assetDetails,
      assetMap,
      availableAssets,
      config,
      fingerprint,
      hydrated,
      restorationNotice,
      settingsError,
    ],
  );

  return (
    <PortfolioContext.Provider value={value}>{children}</PortfolioContext.Provider>
  );
}

export function usePortfolioContext(): PortfolioContextValue {
  const context = useContext(PortfolioContext);
  if (context === null) {
    throw new Error("usePortfolioContext must be used inside PortfolioProvider.");
  }
  return context;
}
