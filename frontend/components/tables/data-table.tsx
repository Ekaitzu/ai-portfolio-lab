import type { ReactNode } from "react";

type Column<T> = {
  key: string;
  header: string;
  render: (row: T) => ReactNode;
  align?: "left" | "right" | "center";
};

type DataTableProps<T> = {
  columns: Column<T>[];
  rows: T[];
  emptyMessage?: string;
  caption?: string;
};

export function DataTable<T>({
  columns,
  rows,
  emptyMessage = "No rows to display.",
  caption,
}: DataTableProps<T>) {
  if (rows.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-slate-200 bg-slate-50 px-4 py-6 text-sm text-slate-500">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
      <table className="w-full border-collapse text-sm">
        {caption ? (
          <caption className="caption-top px-3 py-2 text-left text-xs font-medium uppercase tracking-[0.14em] text-slate-500">
            {caption}
          </caption>
        ) : null}
        <thead className="bg-slate-50 text-left text-xs uppercase tracking-[0.12em] text-slate-500">
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                className={alignClassName(column.align, "px-3 py-2 font-semibold")}
              >
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {rows.map((row, index) => (
            <tr key={index} className="hover:bg-slate-50/70">
              {columns.map((column) => (
                <td
                  key={column.key}
                  className={alignClassName(column.align, "px-3 py-2 text-slate-700")}
                >
                  {column.render(row)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function alignClassName(
  align: Column<unknown>["align"],
  baseClassName: string,
): string {
  if (align === "right") {
    return `${baseClassName} text-right`;
  }
  if (align === "center") {
    return `${baseClassName} text-center`;
  }
  return `${baseClassName} text-left`;
}
