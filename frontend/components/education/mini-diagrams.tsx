export function DrawdownDiagram() {
  return (
    <figure
      aria-label="Fixed example: peak 10,000, low 7,000, drawdown negative 30 percent."
      className="rounded-lg border border-slate-200 bg-white p-4 text-sm"
    >
      <figcaption className="font-semibold text-slate-950">
        Drawdown example
      </figcaption>
      <div className="mt-3 grid gap-2 text-slate-700">
        <div className="rounded-md bg-teal-50 px-3 py-2">Peak: 10,000</div>
        <div className="pl-4 text-slate-400" aria-hidden="true">
          ↓
        </div>
        <div className="rounded-md bg-rose-50 px-3 py-2">Low: 7,000</div>
        <div className="rounded-md bg-slate-50 px-3 py-2 font-medium">
          Drawdown: -30%
        </div>
      </div>
    </figure>
  );
}

export function RebalancingDiagram() {
  return (
    <figure
      aria-label="Fixed example: target 60 percent and 40 percent, market moves to 72 percent and 28 percent, rebalance returns to 60 percent and 40 percent."
      className="rounded-lg border border-slate-200 bg-white p-4 text-sm"
    >
      <figcaption className="font-semibold text-slate-950">
        Rebalancing example
      </figcaption>
      <div className="mt-3 grid gap-2 text-slate-700">
        <div className="rounded-md bg-slate-50 px-3 py-2">
          Target: 60% / 40%
        </div>
        <div className="rounded-md bg-amber-50 px-3 py-2">
          Market moves: 72% / 28%
        </div>
        <div className="rounded-md bg-teal-50 px-3 py-2">
          Rebalance: 60% / 40%
        </div>
      </div>
    </figure>
  );
}

export function MomentumDiagram() {
  return (
    <figure
      aria-label="Fixed example: previous 12 months show Asset A plus 15 percent, Asset B plus 7 percent, Asset C minus 3 percent; momentum selects prior stronger performers."
      className="rounded-lg border border-slate-200 bg-white p-4 text-sm"
    >
      <figcaption className="font-semibold text-slate-950">
        Momentum example
      </figcaption>
      <div className="mt-3 grid gap-2 text-slate-700">
        <div className="flex justify-between rounded-md bg-teal-50 px-3 py-2">
          <span>Asset A</span>
          <span>+15%</span>
        </div>
        <div className="flex justify-between rounded-md bg-slate-50 px-3 py-2">
          <span>Asset B</span>
          <span>+7%</span>
        </div>
        <div className="flex justify-between rounded-md bg-rose-50 px-3 py-2">
          <span>Asset C</span>
          <span>-3%</span>
        </div>
        <p className="text-xs text-slate-500">
          The rule selects previous stronger performers.
        </p>
      </div>
    </figure>
  );
}

export function VolatilityDiagram() {
  return (
    <figure
      aria-label="Fixed example: calmer period has small moves, choppier period has larger moves."
      className="rounded-lg border border-slate-200 bg-white p-4 text-sm"
    >
      <figcaption className="font-semibold text-slate-950">
        Volatility example
      </figcaption>
      <div className="mt-3 grid gap-3 text-slate-700">
        <div>
          <p className="text-xs font-medium uppercase tracking-[0.12em] text-slate-500">
            Calmer
          </p>
          <div className="mt-1 h-2 rounded-full bg-teal-100">
            <div className="h-2 w-1/3 rounded-full bg-teal-600" />
          </div>
        </div>
        <div>
          <p className="text-xs font-medium uppercase tracking-[0.12em] text-slate-500">
            Choppier
          </p>
          <div className="mt-1 h-2 rounded-full bg-amber-100">
            <div className="h-2 w-4/5 rounded-full bg-amber-600" />
          </div>
        </div>
      </div>
    </figure>
  );
}

export function ConcentrationDiagram() {
  return (
    <figure
      aria-label="Fixed example: one large 70 percent holding means the portfolio depends heavily on that holding."
      className="rounded-lg border border-slate-200 bg-white p-4 text-sm"
    >
      <figcaption className="font-semibold text-slate-950">
        Concentration example
      </figcaption>
      <div className="mt-3 space-y-2 text-slate-700">
        <div className="h-5 overflow-hidden rounded-full bg-slate-100">
          <div className="h-5 w-[70%] bg-teal-600" />
        </div>
        <p>One asset: 70% of the portfolio</p>
      </div>
    </figure>
  );
}
