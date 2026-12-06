import { describe, expect, it } from "vitest";
import { parseInline, parseMarkdown } from "./markdown";

describe("LaTeX in markdown", () => {
  it("reads a $$ block written across several lines", () => {
    const md = "Intro line.\n\n$$\n\\text{G} = \\left( \\prod_{t=1}^{n} (1 + R_t) \\right)^{1/n} - 1\n$$\n\nAfter.";
    expect(parseMarkdown(md)).toEqual([
      { type: "paragraph", text: "Intro line." },
      { type: "math", tex: "\\text{G} = \\left( \\prod_{t=1}^{n} (1 + R_t) \\right)^{1/n} - 1" },
      { type: "paragraph", text: "After." },
    ]);
  });

  it("reads a one-line $$ block and a \\[ \\] block", () => {
    expect(parseMarkdown("$$1.20 \\times 0.90 = 1.08$$")).toEqual([{ type: "math", tex: "1.20 \\times 0.90 = 1.08" }]);
    expect(parseMarkdown("\\[\nx^2\n\\]")).toEqual([{ type: "math", tex: "x^2" }]);
  });

  it("ends a paragraph where a $$ block starts on the next line", () => {
    expect(parseMarkdown("Step one:\n$$a = b$$")).toEqual([
      { type: "paragraph", text: "Step one:" },
      { type: "math", tex: "a = b" },
    ]);
  });

  it("keeps an unclosed $$ as plain text", () => {
    expect(parseMarkdown("$$ costs rose")).toEqual([{ type: "paragraph", text: "$$ costs rose" }]);
  });

  it("reads \\( \\) as inline math, and a single $ as a dollar amount", () => {
    expect(parseInline("Each \\( R_t \\) grew $1 to $1.134 and *fell*")).toEqual([
      { kind: "text", value: "Each " },
      { kind: "math", value: " R_t " },
      { kind: "text", value: " grew $1 to $1.134 and " },
      { kind: "italic", value: "fell" },
    ]);
  });

  it("does not read * inside inline math as italic", () => {
    expect(parseInline("\\( a*b*c \\)")).toEqual([{ kind: "math", value: " a*b*c " }]);
  });

  it("stops looking for a display-math close after 200 lines", () => {
    const body = Array.from({ length: 300 }, (_, k) => `line ${k}`);
    const far = ["$$ x", ...body, "$$"].join("\n");
    const blocks = parseMarkdown(far);
    expect(blocks.some((b) => b.type === "math")).toBe(false);
    expect(blocks[0]).toEqual({ type: "paragraph", text: `$$ x ${body.join(" ")}` });

    const near = ["$$", ...body.slice(0, 150), "$$"].join("\n");
    expect(parseMarkdown(near)).toEqual([{ type: "math", tex: body.slice(0, 150).join("\n") }]);
  });

  it("bounds inline math to 2000 characters on one line", () => {
    const ok = "x".repeat(2000);
    expect(parseInline(`\\(${ok}\\)`)).toEqual([{ kind: "math", value: ok }]);
    const long = `\\(${"x".repeat(2001)}\\)`;
    expect(parseInline(long).some((t) => t.kind === "math")).toBe(false);
    expect(parseInline("\\( a\nb \\)").some((t) => t.kind === "math")).toBe(false);
    const t0 = performance.now();
    parseInline("\\(".repeat(20000));
    expect(performance.now() - t0).toBeLessThan(2000);
  });
});
