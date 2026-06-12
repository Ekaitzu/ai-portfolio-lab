import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const workflow = [
  {
    title: "Configure a portfolio",
    body: "Choose example assets, target weights, dates, and assumptions.",
  },
  {
    title: "Run a historical simulation",
    body: "Call the new FastAPI backend and reuse the tested Python engine.",
  },
  {
    title: "Review the outputs",
    body: "Inspect portfolio value, key metrics, and demo-data warnings.",
  },
];

export default function HomePage() {
  return (
    <div className="space-y-8">
      <section className="grid gap-6 lg:grid-cols-[1.4fr_0.8fr]">
        <div className="space-y-5">
          <p className="text-sm font-medium uppercase tracking-[0.18em] text-teal-700">
            Web migration foundation
          </p>
          <h1 className="max-w-3xl text-4xl font-semibold tracking-tight text-slate-950 md:text-5xl">
            A modern portfolio laboratory, now with a FastAPI and Next.js path.
          </h1>
          <p className="max-w-2xl text-lg leading-8 text-slate-600">
            Version 0.8 introduces a parallel web app foundation while preserving
            the existing Streamlit experience and all tested financial logic.
          </p>
          <Button asChild href="/backtest">
            Open Historical Simulation
          </Button>
        </div>
        <Alert
          title="Educational use only"
          variant="warning"
          description="AI Portfolio Lab is not financial advice and does not provide recommendations or trading instructions."
        />
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        {workflow.map((item) => (
          <Card key={item.title}>
            <CardHeader>
              <CardTitle>{item.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-6 text-slate-600">{item.body}</p>
            </CardContent>
          </Card>
        ))}
      </section>
    </div>
  );
}
