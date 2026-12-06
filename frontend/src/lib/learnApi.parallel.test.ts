import { describe, expect, it } from "vitest";
import { planBookCardBatches, planBookQuestionBatches, planQuestionBatches, QUESTIONS_PER_CALL, splitEven, spreadEven } from "./learnApi";

describe("splitEven", () => {
  it("splits into near-equal whole parts, larger first", () => {
    expect(splitEven(75, 3)).toEqual([25, 25, 25]);
    expect(splitEven(60, 3)).toEqual([20, 20, 20]);
    expect(splitEven(10, 3)).toEqual([4, 3, 3]);
  });
});

describe("planQuestionBatches", () => {
  it("covers every question in as few batches as fit one call", () => {
    for (const [mc, short] of [[15, 5], [10, 3], [16, 14], [1, 15], [40, 0], [0, 7]]) {
      const plan = planQuestionBatches(mc, short);
      expect(plan.reduce((a, b) => a + b.mc, 0)).toBe(mc);
      expect(plan.reduce((a, b) => a + b.short, 0)).toBe(short);
      expect(plan.every((b) => b.mc + b.short <= QUESTIONS_PER_CALL && b.mc + b.short > 0)).toBe(true);
      expect(plan.length).toBeLessThanOrEqual(Math.ceil((mc + short) / QUESTIONS_PER_CALL) + 1);
    }
  });

  it("makes a 20-question test two parallel batches", () => {
    expect(planQuestionBatches(15, 5)).toEqual([{ mc: 8, short: 2 }, { mc: 7, short: 3 }]);
  });
});
describe("book plans read every part of the book", () => {
  it("spreads a small total evenly, reaching the last part", () => {
    expect(spreadEven(3, 6)).toEqual([0, 1, 0, 1, 0, 1]);
    expect(spreadEven(12, 4)).toEqual([3, 3, 3, 3]);
    expect(spreadEven(0, 3)).toEqual([0, 0, 0]);
  });

  it("makes at least one batch per part of the book", () => {
    const { batches, of } = planBookQuestionBatches(20, 10, 15);
    expect(of).toBe(15);
    expect(batches).toHaveLength(15);
    expect(batches.map((b) => b.index)).toEqual([...Array(15).keys()]);
    expect(batches.reduce((t, b) => t + b.mc, 0)).toBe(20);
    expect(batches.reduce((t, b) => t + b.short, 0)).toBe(10);
  });

  it("adds parts when the questions do not fit one call per part", () => {
    const { batches, of } = planBookQuestionBatches(100, 20, 2);
    expect(of).toBeGreaterThanOrEqual(8);
    expect(batches.every((b) => b.mc + b.short <= QUESTIONS_PER_CALL)).toBe(true);
    expect(batches.reduce((t, b) => t + b.mc + b.short, 0)).toBe(120);
  });

  it("plans a deck across the parts", () => {
    const { batches, of } = planBookCardBatches(30, 6);
    expect(of).toBe(6);
    expect(batches.map((b) => b.count)).toEqual([5, 5, 5, 5, 5, 5]);
  });
});
