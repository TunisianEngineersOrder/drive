import type { Resource } from "i18next";

import upstream from "@/features/i18n/translations.json";

const load = (brand?: string) => {
  jest.resetModules();
  if (brand) {
    process.env.NEXT_PUBLIC_OIT_BRAND = brand;
  } else {
    delete process.env.NEXT_PUBLIC_OIT_BRAND;
  }
  return {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    ...require("../translations"),
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    ...require("@/features/i18n/options"),
  };
};

afterEach(() => load());

const texts = (resources: Resource) =>
  Object.values(resources).map(
    ({ translation }) =>
      translation as { app_title: string; home: { subtitle: string } },
  );

describe("brand", () => {
  it("leaves upstream's texts and language alone without the switch", () => {
    const { withOitTranslations, i18nOptions } = load();
    const result = withOitTranslations(upstream);

    expect(result["fr-fr"].translation.app_title).toBe("Fichiers");
    expect(result["fr-fr"].translation.oit.team).toBe("Groupe");
    expect(i18nOptions.fallbackLng).toBe("en-us");
    expect(i18nOptions.detection.order).toContain("navigator");
  });

  it("names OIT and starts in French with the switch", () => {
    const { withOitTranslations, i18nOptions } = load("true");

    for (const { app_title, home } of texts(withOitTranslations(upstream))) {
      expect(app_title).toBe("Drive OIT");
      expect(home.subtitle).not.toMatch(/fran[cç]|frans|lasuite/i);
    }
    expect(i18nOptions.fallbackLng).toBe("fr-fr");
    expect(i18nOptions.detection.order).toEqual(["cookie"]);
  });
});
