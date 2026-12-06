import { describe, expect, it } from "vitest";
import { renderTex } from "./Markdown";

describe("renderTex", () => {
  it("returns null for deeply nested TeX instead of throwing", () => {
    const nested = "{".repeat(20000) + "x" + "}".repeat(20000);
    expect(() => renderTex(nested, false)).not.toThrow();
    expect(renderTex(nested, false)).toBeNull();
    const underCap = "{".repeat(2400) + "x" + "}".repeat(2400);
    expect(() => renderTex(underCap, true)).not.toThrow();
  });

  it("returns null for TeX longer than 5000 characters", () => {
    expect(renderTex("x".repeat(5001), true)).toBeNull();
  });

  it("renders ordinary TeX to a string", () => {
    const html = renderTex("x^2", false);
    expect(typeof html).toBe("string");
    expect(html).toContain("katex");
  });
});
