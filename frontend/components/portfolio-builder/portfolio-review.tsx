import { StatusBanner } from "@/components/feedback/status-banner";
import { formatCurrency } from "@/lib/format";
import {
  buildAllocationByAssetClass,
  formatToken,
  getPreferredListing,
  type AllocationBreakdownRow,
} from "@/lib/portfolio-builder";
import type { DataMode, InstrumentInfo, RebalanceFrequency } from "@/lib/types";

type PortfolioReviewProps = {
  selectedInstrumentIds: string[];
  instruments: InstrumentInfo[];
  weights: Record<string, number>;
  startDate: string;
  endDate: string;
  initialCapital: number;
  monthlyContribution: number;
  monthlyWithdrawal: number;
  transactionCostPercent: number;
  rebalanceFrequency: RebalanceFrequency;
  benchmarkInstrumentId: string;
  dataMode: DataMode;
  readinessIssues: string[];
};

export function PortfolioReview({
  selectedInstrumentIds,
  instruments,
  weights,
  startDate,
  endDate,
  initialCapital,
  monthlyContribution,
  monthlyWithdrawal,
  transactionCostPercent,
  rebalanceFrequency,
  benchmarkInstrumentId,
  dataMode,
  readinessIssues,
}: PortfolioReviewProps) {
  const instrumentMap = new Map(instruments.map((instrument) => [instrument.id, instrument]));
  const allocation = buildAllocationByAssetClass(
    selectedInstrumentIds,
    weights,
    instruments,
  );
  const benchmark =
    benchmarkInstrumentId === "None"
      ? "None"
      : (instrumentMap.get(benchmarkInstrumentId)?.short_name ?? benchmarkInstrumentId);

  return (
    <section className="space-y-4">
      <div>
        <h3 className="text-sm font-semibold text-slate-950">Review before running</h3>
        <p className="mt-1 text-xs leading-5 text-slate-500">
          Confirm the selected instruments, allocation, data source, and basic
          assumptions before running the historical simulation.
        </p>
      </div>

      {readinessIssues.length > 0 ? (
        <StatusBanner
          tone="warning"
          title="Simulation is not ready yet"
          description={readinessIssues.join(" ")}
        />
      ) : (
        <StatusBanner
          tone="success"
          title="Ready to simulate"
          description="The portfolio has valid assets, weights, dates, and capital assumptions."
        />
      )}

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px]">
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
          <table className="min-w-[620px] w-full text-sm">
            <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3 font-semibold">Instrument</th>
                <th className="px-4 py-3 font-semibold">Listing</th>
                <th className="px-4 py-3 text-right font-semibold">Weight</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {selectedInstrumentIds.map((instrumentId) => {
                const instrument = instrumentMap.get(instrumentId);
                const listing = instrument ? getPreferredListing(instrument) : undefined;
                return (
                  <tr key={instrumentId}>
                    <td className="px-4 py-3 align-top">
                      <div className="max-w-sm break-words font-medium text-slate-950">
                        {instrument?.short_name ?? instrumentId}
                      </div>
                      <div className="mt-1 break-all text-xs text-slate-500">
                        {instrumentId}
                      </div>
                    </td>
                    <td className="px-4 py-3 align-top text-slate-600">
                      {listing
                        ? `${listing.ticker} - ${listing.exchange_name} - ${listing.trading_currency}`
                        : "No verified listing"}
                    </td>
                    <td className="px-4 py-3 text-right align-top font-semibold text-slate-950">
                      {(weights[instrumentId] ?? 0).toFixed(2)}%
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="space-y-3">
          <ReviewGroup title="Allocation by asset class" rows={allocation} />
          <dl className="grid gap-2 rounded-lg border border-slate-200 bg-white p-4 text-sm">
            <ReviewItem label="Date range" value={`${startDate} to ${endDate}`} />
            <ReviewItem label="Initial amount" value={formatCurrency(initialCapital)} />
            <ReviewItem
              label="Monthly addition"
              value={formatCurrency(monthlyContribution)}
            />
            <ReviewItem
              label="Monthly withdrawal"
              value={formatCurrency(monthlyWithdrawal)}
            />
            <ReviewItem
              label="Trading cost"
              value={`${transactionCostPercent.toFixed(2)}%`}
            />
            <ReviewItem
              label="Rebalance"
              value={formatToken(rebalanceFrequency)}
            />
            <ReviewItem label="Comparison asset" value={benchmark} />
            <ReviewItem label="Data source" value={formatToken(dataMode)} />
          </dl>
        </div>
      </div>
    </section>
  );
}

function ReviewGroup({
  title,
  rows,
}: {
  title: string;
  rows: AllocationBreakdownRow[];
}) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4">
      <h4 className="text-sm font-semibold text-slate-950">{title}</h4>
      <div className="mt-3 space-y-2">
        {rows.map((row) => (
          <div key={row.group}>
            <div className="flex justify-between gap-3 text-xs font-medium text-slate-600">
              <span>{row.group}</span>
              <span>{row.weight.toFixed(2)}%</span>
            </div>
            <div className="mt-1 h-2 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-teal-600"
                style={{ width: `${Math.min(Math.max(row.weight, 0), 100)}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function ReviewItem({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid gap-1 rounded-md bg-slate-50 px-3 py-2">
      <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </dt>
      <dd className="break-words font-medium text-slate-950">{value}</dd>
    </div>
  );
}
