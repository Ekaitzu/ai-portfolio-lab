import { Alert } from "@/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

type PlaceholderPageProps = {
  eyebrow: string;
  title: string;
  body: string;
};

export function PlaceholderPage({ eyebrow, title, body }: PlaceholderPageProps) {
  return (
    <div className="space-y-6">
      <section>
        <p className="text-sm font-medium uppercase tracking-[0.18em] text-teal-700">
          {eyebrow}
        </p>
        <h1 className="mt-2 max-w-3xl text-3xl font-semibold tracking-tight text-slate-950">
          {title}
        </h1>
      </section>
      <Card>
        <CardHeader>
          <CardTitle>Migration note</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="leading-7 text-slate-600">{body}</p>
        </CardContent>
      </Card>
      <Alert
        title="No recommendations"
        description="These views are for learning about historical simulations and risk/return trade-offs, not for choosing investments."
      />
    </div>
  );
}
