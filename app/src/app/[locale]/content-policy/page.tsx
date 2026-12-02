/**
 * Content policy page — original questions only, how we keep exam content out, and how to report it privately.
 *
 * Keep it in line with CONTENT_POLICY.md in the public repo (same promises, same contact).
 */

import type { Metadata } from "next";
import type { ReactNode } from "react";
import { setRequestLocale, getTranslations } from "next-intl/server";
import { buildAlternates } from "@/lib/seo";
import { CONTACT_EMAIL, CONTRIBUTE_REPO_URL } from "@/lib/site";

interface Props {
  params: Promise<{ locale: string }>;
}

const linkClass = "text-primary no-underline hover:underline";

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "ContentPolicy" });
  return {
    title: t("title"),
    description: t("description"),
    alternates: buildAlternates(locale, "/content-policy"),
  };
}

const SECTIONS = ["never", "how", "report"] as const;

export default async function ContentPolicyPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("ContentPolicy");

  const rich = {
    b: (chunks: ReactNode) => <strong className="font-semibold text-foreground">{chunks}</strong>,
    mail: (chunks: ReactNode) => (
      <a href={`mailto:${CONTACT_EMAIL}`} className={linkClass}>
        {chunks}
      </a>
    ),
    policy: (chunks: ReactNode) => (
      <a href={`${CONTRIBUTE_REPO_URL}/blob/main/CONTENT_POLICY.md`} target="_blank" rel="noopener noreferrer" className={linkClass}>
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
          <p className="mt-2 text-[15px] leading-relaxed text-muted-foreground">{t.rich(`${s}Body`, rich)}</p>
        </section>
      ))}
    </div>
  );
}
