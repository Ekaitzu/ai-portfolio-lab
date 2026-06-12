import Link from "next/link";
import type { AnchorHTMLAttributes, ButtonHTMLAttributes, ReactNode } from "react";

import { cn } from "@/lib/utils";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  asChild?: false;
};

type LinkButtonProps = AnchorHTMLAttributes<HTMLAnchorElement> & {
  asChild: true;
  href: string;
  children: ReactNode;
};

const buttonClassName =
  "inline-flex h-10 items-center justify-center rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60";

export function Button(props: ButtonProps | LinkButtonProps) {
  if (props.asChild) {
    const { asChild, className, href, ...rest } = props;
    void asChild;
    return <Link href={href} className={cn(buttonClassName, className)} {...rest} />;
  }

  const { asChild, className, ...rest } = props;
  void asChild;
  return <button className={cn(buttonClassName, className)} {...rest} />;
}
