/**
 * Privacy page — what the site stores, why, for how long, and how to delete it (GDPR information).
 *
 * Keep it true: change it together with the sign-in data (Supabase auth, supabase/migrations) and the hosting.
 */

import type { Metadata } from "next";
import type { ReactNode } from "react";
import { setRequestLocale, getTranslations } from "next-intl/server";
import { buildAlternates } from "@/lib/seo";
import { CONTACT_EMAIL } from "@/lib/site";

interface Props {
  params: Promise<{ locale: string }>;
}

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

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "Privacy" });
  return {
    title: t("title"),
    description: t("description"),
    alternates: buildAlternates(locale, "/privacy"),
  };
}

const SECTIONS = ["visit", "signIn", "public", "why", "keep", "delete", "contact"] as const;

export default async function PrivacyPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Privacy");

  const rich = {
    github: external("https://github.com/Toonssen"),
    cloudflare: external("https://www.cloudflare.com/privacypolicy/"),
    b: (chunks: ReactNode) => <strong className="font-semibold text-foreground">{chunks}</strong>,
    mail: (chunks: ReactNode) => (
      <a href={`mailto:${CONTACT_EMAIL}`} className={linkClass}>
        {chunks}
      </a>
    ),
    email: CONTACT_EMAIL,
  };

  return (
    <div className="max-w-[720px] mx-auto px-4 sm:px-8 py-10 sm:py-14">
      <h1 className="font-display text-[clamp(28px,4vw,40px)] font-extrabold tracking-tight text-foreground">
        {t("title")}
      </h1>
      <p className="mt-4 text-[15px] leading-relaxed text-muted-foreground">{t.rich("intro", rich)}</p>
      {SECTIONS.map((s) => (
        <section key={s} className="mt-8">
          <h2 className="font-display text-[20px] font-bold tracking-tight text-foreground">{t(`${s}Heading`)}</h2>
          <p className="mt-2 text-[15px] leading-relaxed text-muted-foreground">
            {s === "delete"
              ? t.rich("deleteBody", {
                  ...rich,
                  github: external("https://github.com/settings/applications"),
                })
              : t.rich(`${s}Body`, rich)}
          </p>
        </section>
      ))}
    </div>
  );
}
