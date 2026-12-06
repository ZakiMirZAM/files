import { describe, expect, it } from "vitest";
import { buildPositionDeck, POSITION_DECK_TITLE, POSITION_METRICS, POSITION_QUESTIONS } from "./positionDeck";
import { resolveDefNumber } from "./individualDefinitions";

describe("Choose and Defend the Position deck", () => {
  it("fills every {company} and keeps three unique ids", () => {
    const [group] = buildPositionDeck({ company: "Acme", dataContext: "{}" });
    expect(group.title).toBe(POSITION_DECK_TITLE);
    expect(group.questions).toHaveLength(3);
    expect(new Set(group.questions.map((q) => q.id)).size).toBe(3);
    for (const q of group.questions) {
      expect(q.text).not.toContain("{company}");
      expect(q.dataContext).toBe("{}");
    }
    expect(group.questions[0].text).toContain("Acme's rank in its industry");
  });

  it("uses no em dashes", () => {
    for (const q of POSITION_QUESTIONS) expect(q.text).not.toContain(String.fromCharCode(0x2014));
  });

  it("every metric label on the section opens an existing definition", () => {
    const labels = Object.values(POSITION_METRICS);
    const missing = labels.filter((l) => resolveDefNumber(l) == null);
    expect(missing).toEqual([]);
  });
});
