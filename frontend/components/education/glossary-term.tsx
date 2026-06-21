import { getGlossaryEntry } from "@/lib/education/lookups";

type GlossaryTermProps = {
  termKey: string;
};

export function GlossaryTerm({ termKey }: GlossaryTermProps) {
  const entry = getGlossaryEntry(termKey);

  return (
    <a
      className="font-medium text-teal-700 underline decoration-dotted underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-600 focus-visible:ring-offset-2"
      href={`/methodology#glossary-${entry.key}`}
      title={entry.definition}
    >
      {entry.term}
    </a>
  );
}
