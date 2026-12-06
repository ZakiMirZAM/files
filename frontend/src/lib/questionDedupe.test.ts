import { describe, expect, it } from "vitest";
import { UniqueQuestions } from "./questionDedupe";

const wacc = {
  prompt: "A firm has equity of $600, debt of $400, a cost of equity of 10% and an after-tax cost of debt of 5%. What is its WACC?",
  choices: ["8.0%", "7.5%", "10.0%", "6.0%"],
};

describe("UniqueQuestions", () => {
  it("rejects the same question asked again in other words", () => {
    const u = new UniqueQuestions();
    expect(u.add(wacc)).toBe(true);
    // Same numbers, same choices in another order, different wording.
    expect(
      u.add({
        prompt: "Given equity of $600 and debt of $400, with a 10% cost of equity and a 5% after-tax cost of debt, calculate the WACC.",
        choices: ["10.0%", "6.0%", "8.0%", "7.5%"],
      }),
    ).toBe(false);
  });

  it("rejects the same numbers with similar wording even when the choices differ", () => {
    const u = new UniqueQuestions();
    u.add(wacc);
    expect(
      u.add({
        prompt: "Equity is $600, debt is $400, cost of equity 10%, after-tax cost of debt 5%. Find the weighted average cost of capital (WACC).",
        choices: ["8%", "9%", "7%", "6.5%"],
      }),
    ).toBe(false);
  });

  it("rejects an exact repeat and a near-identical short answer", () => {
    const u = new UniqueQuestions();
    expect(u.add({ prompt: "Explain why a company with a high ROIC can still destroy value." })).toBe(true);
    expect(u.add({ prompt: "Explain why a company with a high ROIC can still destroy value." })).toBe(false);
    expect(u.add({ prompt: "Explain why a company with high ROIC can still destroy value?" })).toBe(false);
  });

  it("rejects a template: the same question with new numbers dropped in", () => {
    const u = new UniqueQuestions();
    u.add(wacc);
    expect(
      u.add({
        prompt: "A firm has equity of $900, debt of $100, a cost of equity of 12% and an after-tax cost of debt of 4%. What is its WACC?",
        choices: ["11.2%", "12.0%", "8.0%", "10.4%"],
      }),
    ).toBe(false);
  });

  it("keeps a different question about the same formula", () => {
    const u = new UniqueQuestions();
    u.add(wacc);
    expect(
      u.add({
        prompt: "A utility issues more debt to buy back shares, and its credit rating falls two notches. Why can its WACC rise even though debt is cheaper than equity?",
      }),
    ).toBe(true);
  });

  it("keeps two different questions that share a word-only choice set", () => {
    const u = new UniqueQuestions();
    const choices = ["It rises", "It falls", "It stays the same", "It cannot be known"];
    expect(u.add({ prompt: "What happens to a bond's price when market interest rates go up?", choices })).toBe(true);
    expect(u.add({ prompt: "If a company buys back shares with cash, what happens to its earnings per share?", choices })).toBe(true);
  });

  it("keeps questions on different ideas", () => {
    const u = new UniqueQuestions();
    expect(u.add({ prompt: "What does free cash flow to the firm measure?" })).toBe(true);
    expect(u.add({ prompt: "Why is the terminal value sensitive to the stable growth rate?" })).toBe(true);
    expect(u.add({ prompt: "Which ratio compares market value to replacement cost?" })).toBe(true);
  });
});
