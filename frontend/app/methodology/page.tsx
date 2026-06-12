import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const notes = [
  "The web app calls the FastAPI backend, which delegates calculations to existing tested Python modules.",
  "Demo prices are artificial and intended only to prove the end-to-end application flow.",
  "Historical simulations use the existing simplified close-price, fractional-share model.",
  "This application is educational and is not financial advice.",
];

export default function MethodologyPage() {
  return (
    <div className="space-y-6">
      <section>
        <p className="text-sm font-medium uppercase tracking-[0.18em] text-teal-700">
          Methodology
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">
          Migration assumptions and boundaries
        </h1>
      </section>
      <Card>
        <CardHeader>
          <CardTitle>Version 0.8 boundaries</CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="grid gap-3 text-sm leading-6 text-slate-600">
            {notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
