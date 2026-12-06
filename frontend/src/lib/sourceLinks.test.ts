import { describe, expect, it } from "vitest";
import { parseInline } from "./markdown";
import { pagesText, stripSourceTags } from "./sourceLinks";

describe("source tags", () => {
  it("parses a tag as a source token between text", () => {
    expect(parseInline("Variance squares each deviation. [S:bcd] Next.")).toEqual([
      { kind: "text", value: "Variance squares each deviation. " },
      { kind: "source", value: "bcd" },
      { kind: "text", value: " Next." },
    ]);
  });

  it("leaves look-alike text alone", () => {
    for (const s of ["[S:12]", "[S:ABC]", "[S:abcdefgh]", "[s:abc]", "[S abc]"]) {
      expect(parseInline(s)).toEqual([{ kind: "text", value: s }]);
    }
  });

  it("does not read a tag inside inline math or code", () => {
    expect(parseInline("`[S:bcd]`")).toEqual([{ kind: "code", value: "[S:bcd]" }]);
  });

  it("strips tags for copying", () => {
    expect(stripSourceTags("ROIC is 14.20%. [S:bcd] Margins rose. [S:xy]")).toBe("ROIC is 14.20%. Margins rose.");
  });

  it("formats pages", () => {
    expect(pagesText("70-97")).toBe("p. 70-97");
    expect(pagesText("")).toBe("");
  });
});
