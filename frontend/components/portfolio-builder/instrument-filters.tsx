import { Search } from "lucide-react";

import { Input } from "@/components/ui/input";
import {
  ALL_FILTER_VALUE,
  buildInstrumentCategories,
  formatAssetClass,
  formatToken,
  listUniqueFilterValues,
  type PortfolioBuilderFilters,
} from "@/lib/portfolio-builder";
import type { InstrumentInfo } from "@/lib/types";

type InstrumentFiltersProps = {
  instruments: InstrumentInfo[];
  filters: PortfolioBuilderFilters;
  onFiltersChange: (filters: PortfolioBuilderFilters) => void;
};

export function InstrumentFilters({
  instruments,
  filters,
  onFiltersChange,
}: InstrumentFiltersProps) {
  const categories = buildInstrumentCategories(instruments);
  const assetClasses = listUniqueFilterValues(
    instruments,
    (instrument) => instrument.exposure.asset_class,
  );
  const vehicleTypes = listUniqueFilterValues(
    instruments,
    (instrument) => instrument.vehicle_type,
  );
  const regions = listUniqueFilterValues(
    instruments,
    (instrument) => instrument.exposure.geographic_scope,
  );
  const currencies = listUniqueFilterValues(
    instruments,
    (instrument) =>
      instrument.listings.find((listing) => listing.is_preferred_data_listing)
        ?.trading_currency ?? instrument.share_class_currency,
  );
  const exchanges = listUniqueFilterValues(
    instruments,
    (instrument) =>
      instrument.listings.find((listing) => listing.is_preferred_data_listing)
        ?.exchange_name,
  );
  const incomePolicies = listUniqueFilterValues(
    instruments,
    (instrument) => instrument.income_policy,
  );

  function update<K extends keyof PortfolioBuilderFilters>(
    key: K,
    value: PortfolioBuilderFilters[K],
  ): void {
    onFiltersChange({ ...filters, [key]: value });
  }

  return (
    <div className="space-y-4">
      <div
        className="grid gap-2 rounded-lg border border-slate-200 bg-white p-2 sm:grid-cols-2"
        aria-label="Catalog scope"
      >
        <ScopeButton
          active={filters.catalogScope === "core"}
          title="Core simulation set"
          description="A concise starting set of verified, simulation-compatible instruments."
          onClick={() => onFiltersChange({ ...filters, catalogScope: "core" })}
        />
        <ScopeButton
          active={filters.catalogScope === "all"}
          title="Broader catalog"
          description="Browse specialist and reference-only instruments with filters."
          onClick={() => onFiltersChange({ ...filters, catalogScope: "all" })}
        />
      </div>

      <label className="block space-y-1 text-sm text-slate-600">
        Search by name, ISIN, ticker, exposure, or provider symbol
        <div className="relative">
          <Search
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            aria-hidden="true"
          />
          <Input
            value={filters.query}
            onChange={(event) => update("query", event.target.value)}
            placeholder="Try SXR8, IE00B5BMR087, bonds, gold..."
            className="pl-9"
          />
        </div>
      </label>

      <div
        className="flex max-w-full flex-wrap gap-2 pb-1"
        aria-label="Asset groups"
      >
        <CategoryButton
          label="All"
          count={instruments.length}
          active={filters.category === ALL_FILTER_VALUE}
          onClick={() => update("category", ALL_FILTER_VALUE)}
        />
        {categories.map((category) => (
          <CategoryButton
            key={category.id}
            label={category.label}
            count={category.count}
            active={filters.category === category.id}
            onClick={() => update("category", category.id)}
          />
        ))}
      </div>

      <details className="rounded-lg border border-slate-200 bg-slate-50 p-4">
        <summary className="cursor-pointer text-sm font-semibold text-slate-950 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2">
          More filters
        </summary>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          <FilterSelect
            label="Asset class"
            value={filters.assetClass}
            onChange={(value) => update("assetClass", value)}
            options={assetClasses.map((value) => ({
              value,
              label: formatAssetClass(value),
            }))}
          />
          <FilterSelect
            label="Vehicle type"
            value={filters.vehicleType}
            onChange={(value) => update("vehicleType", value)}
            options={vehicleTypes.map((value) => ({
              value,
              label: formatToken(value),
            }))}
          />
          <FilterSelect
            label="Region"
            value={filters.region}
            onChange={(value) => update("region", value)}
            options={regions.map((value) => ({ value, label: value }))}
          />
          <FilterSelect
            label="Currency"
            value={filters.currency}
            onChange={(value) => update("currency", value)}
            options={currencies.map((value) => ({ value, label: value }))}
          />
          <FilterSelect
            label="Exchange"
            value={filters.exchange}
            onChange={(value) => update("exchange", value)}
            options={exchanges.map((value) => ({ value, label: value }))}
          />
          <FilterSelect
            label="Income policy"
            value={filters.incomePolicy}
            onChange={(value) => update("incomePolicy", value)}
            options={incomePolicies.map((value) => ({
              value,
              label: formatToken(value),
            }))}
          />
          <div className="rounded-md border border-slate-200 bg-white p-3 text-sm text-slate-600">
            <p className="font-medium text-slate-950">History availability</p>
            <p className="mt-1 text-xs leading-5 text-slate-500">
              Build & Simulate only shows instruments with verified exact real
              market-price history. Reference-only entries remain in the full
              catalog.
            </p>
          </div>
        </div>
      </details>
    </div>
  );
}

function ScopeButton({
  active,
  description,
  onClick,
  title,
}: {
  active: boolean;
  description: string;
  onClick: () => void;
  title: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={
        active
          ? "rounded-md border border-teal-300 bg-teal-50 px-3 py-2 text-left focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
          : "rounded-md border border-transparent bg-white px-3 py-2 text-left hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
      }
    >
      <span className="block text-sm font-semibold text-slate-950">{title}</span>
      <span className="mt-1 block text-xs leading-5 text-slate-500">
        {description}
      </span>
    </button>
  );
}

function CategoryButton({
  active,
  count,
  label,
  onClick,
}: {
  active: boolean;
  count: number;
  label: string;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={
        active
          ? "rounded-full border border-teal-300 bg-teal-50 px-3 py-2 text-xs font-semibold text-teal-950 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
          : "rounded-full border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:border-slate-300 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
      }
    >
      {label} <span className="text-slate-500">{count}</span>
    </button>
  );
}

function FilterSelect({
  label,
  value,
  onChange,
  options,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: Array<{ value: string; label: string }>;
}) {
  return (
    <label className="space-y-1 text-sm text-slate-600">
      {label}
      <select
        className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      >
        <option value={ALL_FILTER_VALUE}>All</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
