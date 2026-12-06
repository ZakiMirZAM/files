import { describe, expect, it } from "vitest";
import {
  MAX_INPUT_LENGTH,
  MAX_RANGE_CELLS,
  evaluateSheet,
  normalizeRef,
  parseCellInput,
  refsOf,
} from "./sheetFormula";

/** Evaluate one formula with optional surrounding cells; returns the result of Z999. */
function calc(formula: string, cells: Record<string, string> = {}) {
  return evaluateSheet({ ...cells, Z999: formula }).Z999;
}
const val = (formula: string, cells: Record<string, string> = {}) => calc(formula, cells).value;
const err = (formula: string, cells: Record<string, string> = {}) => calc(formula, cells).error;

describe("parseCellInput plain values", () => {
  it("reads empty, numbers, separators and percent", () => {
    expect(parseCellInput("   ")).toEqual({ kind: "empty" });
    expect(parseCellInput("42")).toEqual({ kind: "number", value: 42 });
    expect(parseCellInput("1,250.5")).toEqual({ kind: "number", value: 1250.5 });
    expect(parseCellInput("12%")).toEqual({ kind: "number", value: 0.12 });
    expect(parseCellInput("−3.5")).toEqual({ kind: "number", value: -3.5 });
    expect(parseCellInput(".5")).toEqual({ kind: "number", value: 0.5 });
    expect(parseCellInput("1e3")).toEqual({ kind: "number", value: 1000 });
  });

  it("rejects text and badly placed separators", () => {
    expect(parseCellInput("abc").kind).toBe("error");
    expect(parseCellInput("1,23").kind).toBe("error");
    expect(parseCellInput("12 apples").kind).toBe("error");
  });
});

describe("precedence and associativity", () => {
  it("follows the usual order of operations", () => {
    expect(val("=1+2*3")).toBe(7);
    expect(val("=(1+2)*3")).toBe(9);
    expect(val("=10-4-3")).toBe(3);
    expect(val("=24/4/2")).toBe(3);
    expect(val("=2*3^2")).toBe(18);
  });

  it("^ is right-associative and binds tighter than unary minus", () => {
    expect(val("=2^3^2")).toBe(512);
    expect(val("=-2^2")).toBe(-4);
    expect(val("=(-2)^2")).toBe(4);
    expect(val("=2^-1")).toBe(0.5);
    expect(val("=--3")).toBe(3);
    expect(val("=+3")).toBe(3);
  });

  it("accepts the typographic minus and multiplication sign", () => {
    expect(val("=10−4")).toBe(6);
    expect(val("=3×4")).toBe(12);
  });

  it("reads numbers in every form", () => {
    expect(val("=1.5+.5")).toBe(2);
    expect(val("=1e3/10")).toBe(100);
  });
});

describe("percent", () => {
  it("divides by 100 and binds tightly", () => {
    expect(val("=5%")).toBeCloseTo(0.05, 12);
    expect(val("=200*5%")).toBeCloseTo(10, 12);
    expect(val("=(1+B2)%", { B2: "49" })).toBeCloseTo(0.5, 12);
    expect(val("=B2%", { B2: "10" })).toBeCloseTo(0.1, 12);
  });
});

describe("functions", () => {
  const cells = { A1: "1", B1: "2", C1: "3", A2: "4", B2: "", C2: "6" };
  it("SUM, AVERAGE, MIN, MAX over ranges and values", () => {
    expect(val("=SUM(A1:C1)", cells)).toBe(6);
    expect(val("=sum(A1:C2, 10)", cells)).toBe(26);
    expect(val("=AVERAGE(A1:C1)", cells)).toBe(2);
    expect(val("=AVERAGE(A2:C2)", cells)).toBe(5); // the empty B2 is skipped
    expect(val("=MIN(A1:C2)", cells)).toBe(1);
    expect(val("=Max(A1:C2, 7)", cells)).toBe(7);
    expect(val("=SUM($A$1:C1)", cells)).toBe(6);
    expect(val("=SUM(C1:A1)", cells)).toBe(6);
  });

  it("ABS, ROUND, SQRT, LN, EXP, POWER", () => {
    expect(val("=ABS(−5)")).toBe(5);
    expect(val("=ROUND(2.345, 2)")).toBe(2.35);
    expect(val("=ROUND(-2.5, 0)")).toBe(-3);
    expect(val("=ROUND(1234, -2)")).toBe(1200);
    expect(val("=SQRT(16)")).toBe(4);
    expect(val("=LN(EXP(2))")).toBeCloseTo(2, 12);
    expect(val("=POWER(2, 10)")).toBe(1024);
  });

  it("reports domain and arity errors in plain words", () => {
    expect(err("=SQRT(-1)")).toBe("SQRT needs a number that is not negative.");
    expect(err("=LN(0)")).toBe("LN needs a number above zero.");
    expect(err("=POWER(2)")).toBe("POWER takes exactly 2 values.");
    expect(err("=ABS(A1:B1)")).toMatch(/^ABS takes a single number, not a range/);
    expect(err("=AVERAGE(B2:B2)", cells)).toBe("AVERAGE has no numbers to read.");
    expect(err("=FOO(1)")).toBe("Unknown function FOO at character 2.");
    expect(err("=EXP(1000)")).toBe("The result is not a finite number.");
  });
});

describe("references and ranges", () => {
  it("normalizes names and ignores $", () => {
    expect(normalizeRef("b$3")).toBe("B3");
    expect(normalizeRef("$ZZ$999")).toBe("ZZ999");
    expect(normalizeRef("AAA1")).toBeNull();
    expect(normalizeRef("A0")).toBeNull();
    expect(normalizeRef("A1000")).toBeNull();
  });

  it("refsOf lists cells in order with ranges expanded", () => {
    expect(refsOf("=B3*(1+$B$2)+b3")).toEqual(["B3", "B2"]);
    expect(refsOf("=SUM(A1:B2)")).toEqual(["A1", "B1", "A2", "B2"]);
    expect(refsOf("12")).toEqual([]);
    expect(refsOf("=1+")).toEqual([]);
  });

  it("a range outside a function is an error", () => {
    expect(err("=A1:B1")).toMatch(/can only be used inside a function/);
  });

  it("reading an empty or missing cell is an error", () => {
    expect(err("=A1+1")).toBe("Cell A1 is empty.");
    expect(err("=A1+1", { A1: " " })).toBe("Cell A1 is empty.");
    expect(err("=A1+1", { A1: "oops" })).toBe("Cell A1 has an error.");
  });

  it("division by zero", () => {
    expect(err("=1/0")).toBe("Division by zero.");
    expect(err("=1/(A1-A1)", { A1: "3" })).toBe("Division by zero.");
  });

  it("refs are reported on every cell", () => {
    const r = evaluateSheet({ A1: "2", B1: "=A1*3" });
    expect(r.B1).toEqual({ value: 6, error: null, refs: ["A1"] });
    expect(r.A1).toEqual({ value: 2, error: null, refs: [] });
  });
});

describe("circular references", () => {
  it("length 1", () => {
    const r = evaluateSheet({ A1: "=A1+1" });
    expect(r.A1.error).toBe("Circular reference: A1 reads itself.");
  });

  it("length 2 names both cells", () => {
    const r = evaluateSheet({ A1: "=B1", B1: "=A1*2" });
    expect(r.A1.error).toBe("Circular reference: A1 and B1 read each other in a loop.");
    expect(r.B1.error).toBe("Circular reference: A1 and B1 read each other in a loop.");
  });

  it("length 3 names all three, and a reader of the loop gets a plain error", () => {
    const r = evaluateSheet({ D1: "=A1+1", A1: "=B1", B1: "=C1", C1: "=A1" });
    const msg = "Circular reference: A1, B1 and C1 read each other in a loop.";
    expect(r.A1.error).toBe(msg);
    expect(r.B1.error).toBe(msg);
    expect(r.C1.error).toBe(msg);
    expect(r.D1.error).toBe("Cell A1 has an error.");
  });
});

describe("syntax error positions", () => {
  it("names the character where the problem is", () => {
    expect(parseCellInput("=1+*2")).toEqual({
      kind: "error",
      message: 'Unexpected "*" at character 4.',
    });
    expect(parseCellInput("  =1+*2")).toEqual({
      kind: "error",
      message: 'Unexpected "*" at character 6.',
    });
    expect(parseCellInput("=(1+2")).toEqual({
      kind: "error",
      message: "A closing bracket is missing at character 6.",
    });
    expect(parseCellInput("=1+")).toEqual({
      kind: "error",
      message: "The formula ends too early at character 4.",
    });
    expect(parseCellInput("=2#3")).toEqual({
      kind: "error",
      message: 'The character "#" at character 3 is not allowed.',
    });
    expect(parseCellInput("=AAA1+1")).toEqual({
      kind: "error",
      message: "AAA1 at character 2 is not a cell. Cells run from A1 to ZZ999.",
    });
    expect(parseCellInput("=").kind).toBe("error");
  });
});

describe("safety caps", () => {
  it("rejects input over the length cap", () => {
    const long = "=" + "1+".repeat(MAX_INPUT_LENGTH) + "1";
    expect(parseCellInput(long)).toEqual({
      kind: "error",
      message: `The cell holds more than ${MAX_INPUT_LENGTH} characters.`,
    });
  });

  it("rejects nesting deeper than the cap", () => {
    const deep = "=" + "(".repeat(100) + "1" + ")".repeat(100);
    expect(parseCellInput(deep)).toEqual({
      kind: "error",
      message: "The formula is nested too deeply.",
    });
    expect(parseCellInput("=" + "-".repeat(100) + "1").kind).toBe("error");
    expect(val("=" + "(".repeat(10) + "1" + ")".repeat(10))).toBe(1);
  });

  it("rejects a range larger than the cap", () => {
    const r = parseCellInput("=SUM(A1:ZZ999)");
    expect(r.kind).toBe("error");
    if (r.kind === "error") expect(r.message).toContain(`larger than ${MAX_RANGE_CELLS} cells`);
  });

  it("a long chain of references stops with an error instead of overflowing", () => {
    const cells: Record<string, string> = { A1: "1" };
    for (let row = 2; row <= 999; row++) cells[`A${row}`] = `=A${row - 1}+1`;
    const r = evaluateSheet(cells);
    expect(r.A1.value).toBe(1);
    expect(r.A300.value).toBe(300);
    // every cell either holds its row number or a plain error
    for (let row = 1; row <= 999; row++) {
      const c = r[`A${row}`];
      expect(c.value === row || c.error !== null).toBe(true);
    }
  });
});

describe("worked DCF row", () => {
  // B1 base revenue, B2 growth, B3 operating margin, B4 tax rate, B5 discount rate.
  // Row 1 revenue, row 2 after-tax operating income, row 3 year number, row 4 present value.
  const cells: Record<string, string> = {
    B1: "1,000",
    B2: "10%",
    B3: "20%",
    B4: "25%",
    B5: "8%",
    C3: "1",
    D3: "=C3+1",
    E3: "=D3+1",
    F3: "=E3+1",
    G3: "=F3+1",
    C1: "=B1*(1+$B$2)",
    D1: "=C1*(1+$B$2)",
    E1: "=D1*(1+$B$2)",
    F1: "=E1*(1+$B$2)",
    G1: "=F1*(1+$B$2)",
    C2: "=C1*$B$3*(1−$B$4)",
    D2: "=D1*$B$3*(1-$B$4)",
    E2: "=E1*$B$3*(1-$B$4)",
    F2: "=F1*$B$3*(1-$B$4)",
    G2: "=G1*$B$3*(1-$B$4)",
    C4: "=C2/(1+$B$5)^C3",
    D4: "=D2/(1+$B$5)^D3",
    E4: "=E2/(1+$B$5)^E3",
    F4: "=F2/(1+$B$5)^F3",
    G4: "=G2/(1+$B$5)^G3",
    H4: "=ROUND(SUM(C4:G4), 2)",
  };

  it("matches hand arithmetic", () => {
    const r = evaluateSheet(cells);
    // Revenue: 1100, 1210, 1331, 1464.1, 1610.51
    expect(r.G1.value).toBeCloseTo(1610.51, 9);
    // After-tax operating income = revenue x 0.20 x 0.75 = revenue x 0.15
    expect(r.C2.value).toBeCloseTo(165, 9);
    expect(r.G2.value).toBeCloseTo(241.5765, 9);
    const hand =
      165 / 1.08 +
      181.5 / 1.08 ** 2 +
      199.65 / 1.08 ** 3 +
      219.615 / 1.08 ** 4 +
      241.5765 / 1.08 ** 5;
    expect(r.H4.value).toBe(Math.round(hand * 100) / 100);
    // 152.78 + 155.61 + 158.49 + 161.42 + 164.41
    expect(r.H4.value).toBe(792.71);
    for (const c of Object.values(r)) expect(c.error).toBeNull();
  });
});
