"use client";

/**
 * Footer — one line of links (what the site is, star the public repo, privacy, content policy, the ghcertified GPL-3.0 credit) and a
 * one-line Microsoft disclaimer, kept small like ghcertified's. The links never break inside; the tagline may wrap
 * (it is wider than a phone).
 * Client component because it renders in the root layout (outside [locale]),
 * where setRequestLocale hasn't been called yet.
 */

import { Fragment, type ReactNode } from "react";
import Link from "next/link";
import { useLocale, useTranslations } from "next-intl";
import { CONTRIBUTE_REPO_URL, MS_LEARN_CERTS_URL, UPSTREAM_REPO_URL } from "@/lib/site";

const linkClass = "text-primary no-underline hover:underline";

function external(href: string) {
  function ExternalLink(chunks: ReactNode) {
    return (
      <a href={href} target="_blank" rel="noopener noreferrer" className={linkClass}>
        {chunks}
      </a>
    );
  }
  return ExternalLink;
}

export function Footer() {
  const t = useTranslations("Footer");
  const locale = useLocale();
  const items = [
    t.rich("tagline", { link: external(MS_LEARN_CERTS_URL) }),
    external(CONTRIBUTE_REPO_URL)(t("star")),
    <Link key="privacy" href={`/${locale}/privacy`} className={linkClass}>
      {t("privacy")}
    </Link>,
    <Link key="content-policy" href={`/${locale}/content-policy`} className={linkClass}>
      {t("contentPolicy")}
    </Link>,
    t.rich("credit", { link: external(UPSTREAM_REPO_URL) }),
  ];
  return (
    <footer className="mt-12 border-t border-border">
      <div className="py-4 px-4 sm:px-8 text-center text-muted-foreground max-w-[960px] mx-auto">
        <p className="text-[13px]">
          {items.map((item, i) => (
            <Fragment key={i}>
              {i > 0 && <span aria-hidden="true"> · </span>}
              <span className={i > 0 ? "whitespace-nowrap" : undefined}>{item}</span>
            </Fragment>
          ))}
        </p>
        <p className="mt-1 text-[11px] opacity-80">{t("disclaimer")}</p>
      </div>
    </footer>
  );
}
