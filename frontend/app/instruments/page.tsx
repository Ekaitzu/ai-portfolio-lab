import { InstrumentBrowser } from "@/components/instruments/instrument-browser";
import { PageHeader } from "@/components/layout/page-header";

export default function InstrumentsPage() {
  return (
    <>
      <PageHeader
        eyebrow="Instrument catalog"
        title="Browse real instruments"
        description="Review verified educational instrument metadata, listings, and historical-series availability. This is not broker availability or investment advice."
      />
      <InstrumentBrowser />
    </>
  );
}
