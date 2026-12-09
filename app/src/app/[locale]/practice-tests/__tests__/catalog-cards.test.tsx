// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import messages from "../../../../../messages/en.json";
import { CatalogCards } from "../catalog-cards";

// next-intl needs a provider; answer from the real English messages so a missing key fails here.
vi.mock("next-intl", () => ({
  useTranslations: (ns: string) => (key: string, values?: Record<string, unknown>) => {
    const text = (messages as Record<string, Record<string, string>>)[ns]?.[key];
    if (text === undefined) throw new Error(`missing message ${ns}.${key}`);
    return text.replace(/\{(\w+)\}/g, (_, k) => String(values?.[k]));
  },
}));

const base = { description: "d", color: 1, icon: "cloud", questions: 10 };

describe("catalog card badges", () => {
  it("marks a work-in-progress cert and leaves a finished one alone", () => {
    render(
      <CatalogCards
        locale="en"
        certs={[
          { ...base, id: "az-104", name: "Admin", draft: false, wip: false },
          { ...base, id: "az-900", name: "Fundamentals", draft: false, wip: true },
        ]}
      />,
    );
    expect(screen.getAllByText("Work in progress")).toHaveLength(1);
    const badge = screen.getByText("Work in progress");
    expect(badge.closest("button")?.textContent).toContain("Fundamentals");
  });

  it("keeps the Beta badge for drafts", () => {
    render(<CatalogCards locale="en" certs={[{ ...base, id: "sc-500", name: "Sec", draft: true, wip: false }]} />);
    expect(screen.getByText("Beta")).toBeTruthy();
    expect(screen.queryByText("Work in progress")).toBeNull();
  });
});
