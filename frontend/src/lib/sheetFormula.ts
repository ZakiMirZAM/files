// A small, safe spreadsheet formula reader for the guided practice worksheet.
//
// The learner types a number (1,250.5 or 12%) or a formula (=B3*(1+B2)).
// No eval and no Function constructor: a tokenizer, a recursive-descent
// parser and a tree walker. Hard caps on input length, nesting depth,
// range size and reference-chain depth keep a hostile string from hanging
// the page.
//
// Grammar (lowest to highest precedence):
//   expr    := add
//   add     := mul (("+" | "-") mul)*
//   mul     := unary (("*" | "/") unary)*
//   unary   := ("+" | "-") unary | pow
//   pow     := postfix ("^" unary)?          right-associative, 2^-1 works
//   postfix := primary "%"*                  each % divides by 100
//   primary := number | ref | func "(" args ")" | "(" expr ")"
//   arg     := ref ":" ref | expr             a range only as a function argument
// Unary minus binds looser than ^, so -2^2 is -4 (the usual algebra rule).
// The typographic minus (U+2212) reads as "-" and the sign U+00D7 reads as "*".

export const MAX_INPUT_LENGTH = 500;
export const MAX_DEPTH = 40;
export const MAX_RANGE_CELLS = 1000;
export const MAX_CHAIN_DEPTH = 400;

export type Ast =
  | { type: "num"; value: number }
  | { type: "ref"; ref: string }
  | { type: "range"; from: string; to: string; cells: string[] }
  | { type: "unary"; op: "-" | "+"; arg: Ast }
  | { type: "bin"; op: "+" | "-" | "*" | "/" | "^"; left: Ast; right: Ast }
  | { type: "pct"; arg: Ast }
  | { type: "call"; name: FunctionName; args: Ast[] };

export type FunctionName =
  | "SUM"
  | "AVERAGE"
  | "MIN"
  | "MAX"
  | "ABS"
  | "ROUND"
  | "SQRT"
  | "LN"
  | "EXP"
  | "POWER";

export type CellInput =
  | { kind: "empty" }
  | { kind: "number"; value: number }
  | { kind: "formula"; ast: Ast }
  | { kind: "error"; message: string };

export type CellResult = {
  value: number | null;
  error: string | null;
  refs: string[];
};

const FUNCTIONS: Record<FunctionName, { min: number; max: number; ranges: boolean }> = {
  SUM: { min: 1, max: 255, ranges: true },
  AVERAGE: { min: 1, max: 255, ranges: true },
  MIN: { min: 1, max: 255, ranges: true },
  MAX: { min: 1, max: 255, ranges: true },
  ABS: { min: 1, max: 1, ranges: false },
  ROUND: { min: 2, max: 2, ranges: false },
  SQRT: { min: 1, max: 1, ranges: false },
  LN: { min: 1, max: 1, ranges: false },
  EXP: { min: 1, max: 1, ranges: false },
  POWER: { min: 2, max: 2, ranges: false },
};

class SheetError extends Error {}

class CircularError extends Error {
  readonly cycle: string[];
  constructor(cycle: string[]) {
    super("circular");
    this.cycle = cycle;
  }
}

// -- Cell names ---------------------------------------------------------------

function colToNum(letters: string): number {
  let n = 0;
  for (const ch of letters) n = n * 26 + (ch.charCodeAt(0) - 64);
  return n;
}

function numToCol(n: number): string {
  let s = "";
  while (n > 0) {
    const r = (n - 1) % 26;
    s = String.fromCharCode(65 + r) + s;
    n = Math.floor((n - 1) / 26);
  }
  return s;
}

const REF_RE = /^\$?([A-Za-z]{1,2})\$?([1-9][0-9]{0,2})$/;

/** "b$3" -> "B3"; null when the text is not a cell name A1 to ZZ999. */
export function normalizeRef(text: string): string | null {
  const m = REF_RE.exec(text.trim());
  if (!m) return null;
  return m[1].toUpperCase() + m[2];
}

function splitRef(ref: string): { col: number; row: number } {
  const m = /^([A-Z]+)([0-9]+)$/.exec(ref)!;
  return { col: colToNum(m[1]), row: Number(m[2]) };
}

function expandRange(from: string, to: string): string[] | null {
  const a = splitRef(from);
  const b = splitRef(to);
  const c0 = Math.min(a.col, b.col);
  const c1 = Math.max(a.col, b.col);
  const r0 = Math.min(a.row, b.row);
  const r1 = Math.max(a.row, b.row);
  if ((c1 - c0 + 1) * (r1 - r0 + 1) > MAX_RANGE_CELLS) return null;
  const out: string[] = [];
  for (let r = r0; r <= r1; r++) {
    for (let c = c0; c <= c1; c++) out.push(numToCol(c) + r);
  }
  return out;
}

// -- Tokenizer ----------------------------------------------------------------

type Token =
  | { t: "num"; v: number; pos: number }
  | { t: "ref"; v: string; pos: number }
  | { t: "func"; v: string; pos: number }
  | { t: "op"; v: string; pos: number }
  | { t: "end"; pos: number };

function at(pos: number): string {
  return `at character ${pos}`;
}

/** `offset` is the 1-based character position of src[0] in what the learner typed. */
function tokenize(src: string, offset: number): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  while (i < src.length) {
    const ch = src[i];
    const pos = i + offset;
    if (ch === " " || ch === "\t") {
      i++;
      continue;
    }
    if ((ch >= "0" && ch <= "9") || ch === ".") {
      const m = /^(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?/.exec(src.slice(i));
      if (!m) throw new SheetError(`There is a stray "." ${at(pos)}.`);
      const v = Number(m[0]);
      if (!Number.isFinite(v)) throw new SheetError(`The number ${at(pos)} is too large.`);
      tokens.push({ t: "num", v, pos });
      i += m[0].length;
      continue;
    }
    if (ch === "$" || /[A-Za-z]/.test(ch)) {
      const m = /^\$?[A-Za-z]+\$?[0-9]*/.exec(src.slice(i));
      if (!m) throw new SheetError(`There is a stray "$" ${at(pos)}.`);
      const word = m[0];
      i += word.length;
      let j = i;
      while (src[j] === " ") j++;
      const isCall = src[j] === "(";
      const hasDigits = /[0-9]$/.test(word);
      if (isCall && !word.includes("$")) {
        tokens.push({ t: "func", v: word.toUpperCase(), pos });
        continue;
      }
      if (hasDigits) {
        const ref = normalizeRef(word);
        if (!ref) {
          throw new SheetError(
            `${word} ${at(pos)} is not a cell. Cells run from A1 to ZZ999.`,
          );
        }
        tokens.push({ t: "ref", v: ref, pos });
        continue;
      }
      throw new SheetError(`${word} ${at(pos)} is not a cell or a function.`);
    }
    let op = ch;
    if (ch === "−") op = "-";
    else if (ch === "×") op = "*";
    if ("+-*/^(),:%".includes(op)) {
      tokens.push({ t: "op", v: op, pos });
      i++;
      continue;
    }
    throw new SheetError(`The character "${ch}" ${at(pos)} is not allowed.`);
  }
  tokens.push({ t: "end", pos: src.length + offset });
  return tokens;
}

// -- Parser -------------------------------------------------------------------

class Parser {
  private k = 0;
  private depth = 0;
  private readonly tokens: Token[];
  constructor(tokens: Token[]) {
    this.tokens = tokens;
  }

  private peek(n = 0): Token {
    return this.tokens[Math.min(this.k + n, this.tokens.length - 1)];
  }

  private isOp(tok: Token, v: string): boolean {
    return tok.t === "op" && tok.v === v;
  }

  private enter(): void {
    this.depth++;
    if (this.depth > MAX_DEPTH) {
      throw new SheetError("The formula is nested too deeply.");
    }
  }

  private leave(): void {
    this.depth--;
  }

  private unexpected(tok: Token): SheetError {
    if (tok.t === "end") return new SheetError(`The formula ends too early ${at(tok.pos)}.`);
    const shown = tok.t === "num" ? String(tok.v) : tok.v;
    return new SheetError(`Unexpected "${shown}" ${at(tok.pos)}.`);
  }

  parseAll(): Ast {
    if (this.peek().t === "end") throw new SheetError("The formula is empty.");
    const ast = this.expr();
    const tok = this.peek();
    if (tok.t !== "end") throw this.unexpected(tok);
    return ast;
  }

  private expr(): Ast {
    this.enter();
    let left = this.mul();
    for (;;) {
      const tok = this.peek();
      if (this.isOp(tok, "+") || this.isOp(tok, "-")) {
        this.k++;
        left = { type: "bin", op: (tok as { v: "+" | "-" }).v, left, right: this.mul() };
      } else break;
    }
    this.leave();
    return left;
  }

  private mul(): Ast {
    let left = this.unary();
    for (;;) {
      const tok = this.peek();
      if (this.isOp(tok, "*") || this.isOp(tok, "/")) {
        this.k++;
        left = { type: "bin", op: (tok as { v: "*" | "/" }).v, left, right: this.unary() };
      } else break;
    }
    return left;
  }

  private unary(): Ast {
    const tok = this.peek();
    if (this.isOp(tok, "-") || this.isOp(tok, "+")) {
      this.k++;
      this.enter();
      const arg = this.unary();
      this.leave();
      return { type: "unary", op: (tok as { v: "-" | "+" }).v, arg };
    }
    return this.pow();
  }

  private pow(): Ast {
    const base = this.postfix();
    if (this.isOp(this.peek(), "^")) {
      this.k++;
      this.enter();
      const exponent = this.unary();
      this.leave();
      return { type: "bin", op: "^", left: base, right: exponent };
    }
    return base;
  }

  private postfix(): Ast {
    let node = this.primary();
    let count = 0;
    while (this.isOp(this.peek(), "%")) {
      this.k++;
      count++;
      if (count > MAX_DEPTH) throw new SheetError("The formula has too many % signs.");
      node = { type: "pct", arg: node };
    }
    return node;
  }

  private primary(): Ast {
    const tok = this.peek();
    if (tok.t === "num") {
      this.k++;
      return { type: "num", value: tok.v };
    }
    if (tok.t === "ref") {
      this.k++;
      if (this.isOp(this.peek(), ":")) {
        throw new SheetError(
          `A range such as A1:C1 ${at(tok.pos)} can only be used inside a function such as SUM.`,
        );
      }
      return { type: "ref", ref: tok.v };
    }
    if (tok.t === "func") return this.call(tok);
    if (this.isOp(tok, "(")) {
      this.k++;
      const inner = this.expr();
      const close = this.peek();
      if (!this.isOp(close, ")")) {
        if (close.t === "end") {
          throw new SheetError(`A closing bracket is missing ${at(close.pos)}.`);
        }
        throw this.unexpected(close);
      }
      this.k++;
      return inner;
    }
    throw this.unexpected(tok);
  }

  private call(tok: { t: "func"; v: string; pos: number }): Ast {
    if (!Object.prototype.hasOwnProperty.call(FUNCTIONS, tok.v)) {
      throw new SheetError(`Unknown function ${tok.v} ${at(tok.pos)}.`);
    }
    const name = tok.v as FunctionName;
    const spec = FUNCTIONS[name];
    this.k++; // name
    this.k++; // "(" (the tokenizer only emits func before "(")
    this.enter();
    const args: Ast[] = [];
    if (!this.isOp(this.peek(), ")")) {
      for (;;) {
        args.push(this.arg(name, spec.ranges));
        if (args.length > spec.max) {
          throw new SheetError(`${name} takes at most ${spec.max} ${spec.max === 1 ? "value" : "values"}.`);
        }
        if (this.isOp(this.peek(), ",")) {
          this.k++;
          continue;
        }
        break;
      }
    }
    const close = this.peek();
    if (!this.isOp(close, ")")) {
      if (close.t === "end") {
        throw new SheetError(`A closing bracket is missing ${at(close.pos)}.`);
      }
      throw this.unexpected(close);
    }
    this.k++;
    this.leave();
    if (args.length < spec.min) {
      throw new SheetError(
        spec.min === spec.max
          ? `${name} takes exactly ${spec.min} ${spec.min === 1 ? "value" : "values"}.`
          : `${name} needs at least ${spec.min} value.`,
      );
    }
    return { type: "call", name, args };
  }

  private arg(name: FunctionName, rangesAllowed: boolean): Ast {
    const a = this.peek();
    const colon = this.peek(1);
    const b = this.peek(2);
    if (a.t === "ref" && this.isOp(colon, ":")) {
      if (!rangesAllowed) {
        throw new SheetError(`${name} takes a single number, not a range ${at(a.pos)}.`);
      }
      if (b.t !== "ref") throw this.unexpected(b);
      const cells = expandRange(a.v, b.v);
      if (!cells) {
        throw new SheetError(
          `The range ${a.v}:${b.v} ${at(a.pos)} is larger than ${MAX_RANGE_CELLS} cells.`,
        );
      }
      this.k += 3;
      return { type: "range", from: a.v, to: b.v, cells };
    }
    return this.expr();
  }
}

// -- Public parsing -----------------------------------------------------------

const PLAIN_NUMBER_RE =
  /^([+\-−]?)((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]*)?|\.[0-9]+)(?:[eE]([+\-−]?[0-9]+))?\s*(%?)$/;

/** Read what the learner typed into one cell. */
export function parseCellInput(text: string): CellInput {
  if (text.length > MAX_INPUT_LENGTH) {
    return {
      kind: "error",
      message: `The cell holds more than ${MAX_INPUT_LENGTH} characters.`,
    };
  }
  const trimmed = text.trim();
  if (trimmed === "") return { kind: "empty" };
  if (trimmed.startsWith("=")) {
    const offset = text.indexOf("=") + 2; // 1-based position of the first character after "="
    try {
      const ast = new Parser(tokenize(trimmed.slice(1), offset)).parseAll();
      return { kind: "formula", ast };
    } catch (e) {
      if (e instanceof SheetError) return { kind: "error", message: e.message };
      throw e;
    }
  }
  const m = PLAIN_NUMBER_RE.exec(trimmed);
  if (!m) {
    return { kind: "error", message: "Type a number, or a formula that starts with =." };
  }
  const sign = m[1] === "" || m[1] === "+" ? 1 : -1;
  const exp = m[3] ? m[3].replace("−", "-") : "0";
  let value = sign * Number(`${m[2].replace(/,/g, "")}e${exp}`);
  if (m[4] === "%") value /= 100;
  if (!Number.isFinite(value)) {
    return { kind: "error", message: "The number is too large." };
  }
  return { kind: "number", value };
}

function collectRefs(ast: Ast, out: string[], seen: Set<string>): void {
  switch (ast.type) {
    case "ref":
      if (!seen.has(ast.ref)) {
        seen.add(ast.ref);
        out.push(ast.ref);
      }
      return;
    case "range":
      for (const c of ast.cells) {
        if (!seen.has(c)) {
          seen.add(c);
          out.push(c);
        }
      }
      return;
    case "unary":
    case "pct":
      collectRefs(ast.arg, out, seen);
      return;
    case "bin":
      collectRefs(ast.left, out, seen);
      collectRefs(ast.right, out, seen);
      return;
    case "call":
      for (const a of ast.args) collectRefs(a, out, seen);
      return;
    case "num":
      return;
  }
}

/** The cells a formula reads, in order of first use, with ranges expanded. */
export function refsOf(text: string): string[] {
  const parsed = parseCellInput(text);
  if (parsed.kind !== "formula") return [];
  const out: string[] = [];
  collectRefs(parsed.ast, out, new Set());
  return out;
}

// -- Evaluation ---------------------------------------------------------------

function finite(v: number): number {
  if (!Number.isFinite(v)) throw new SheetError("The result is not a finite number.");
  return v;
}

function roundHalfAway(x: number, digits: number): number {
  const d = Math.trunc(digits);
  if (d > 15 || d < -15) throw new SheetError("ROUND takes between −15 and 15 digits.");
  const f = 10 ** d;
  const r = Math.round(Math.abs(x) * f * (1 + Number.EPSILON)) / f;
  return x < 0 ? -r : r;
}

/** Evaluate every cell. Keys are cell names (any case, $ allowed); values are what was typed. */
export function evaluateSheet(cells: Record<string, string>): Record<string, CellResult> {
  const source = new Map<string, string>();
  for (const [key, text] of Object.entries(cells)) {
    const ref = normalizeRef(key);
    if (ref) source.set(ref, text);
  }

  const results = new Map<string, CellResult>();
  const stack: string[] = [];
  const onStack = new Set<string>();

  const readRef = (ref: string, inRange: boolean): number | null => {
    const text = source.get(ref);
    if (text === undefined || text.trim() === "") {
      if (inRange) return null;
      throw new SheetError(`Cell ${ref} is empty.`);
    }
    if (onStack.has(ref)) throw new CircularError(stack.slice(stack.indexOf(ref)));
    const r = evalCell(ref);
    if (r.error !== null || r.value === null) throw new SheetError(`Cell ${ref} has an error.`);
    return r.value;
  };

  const numbersOf = (args: Ast[]): number[] => {
    const out: number[] = [];
    for (const a of args) {
      if (a.type === "range") {
        for (const c of a.cells) {
          const v = readRef(c, true);
          if (v !== null) out.push(v);
        }
      } else out.push(evalAst(a));
    }
    return out;
  };

  const evalAst = (ast: Ast): number => {
    switch (ast.type) {
      case "num":
        return ast.value;
      case "ref":
        return readRef(ast.ref, false) as number;
      case "range":
        throw new SheetError("A range can only be used inside a function such as SUM.");
      case "pct":
        return evalAst(ast.arg) / 100;
      case "unary": {
        const v = evalAst(ast.arg);
        return ast.op === "-" ? -v : v;
      }
      case "bin": {
        const l = evalAst(ast.left);
        const r = evalAst(ast.right);
        switch (ast.op) {
          case "+":
            return l + r;
          case "-":
            return l - r;
          case "*":
            return l * r;
          case "/":
            if (r === 0) throw new SheetError("Division by zero.");
            return l / r;
          case "^":
            return finite(l ** r);
        }
        throw new SheetError("Unknown operator.");
      }
      case "call":
        return evalCall(ast.name, ast.args);
    }
  };

  const evalCall = (name: FunctionName, args: Ast[]): number => {
    switch (name) {
      case "SUM":
        return numbersOf(args).reduce((s, v) => s + v, 0);
      case "AVERAGE": {
        const xs = numbersOf(args);
        if (xs.length === 0) throw new SheetError("AVERAGE has no numbers to read.");
        return xs.reduce((s, v) => s + v, 0) / xs.length;
      }
      case "MIN":
      case "MAX": {
        const xs = numbersOf(args);
        if (xs.length === 0) throw new SheetError(`${name} has no numbers to read.`);
        return name === "MIN" ? Math.min(...xs) : Math.max(...xs);
      }
      case "ABS":
        return Math.abs(evalAst(args[0]));
      case "ROUND":
        return roundHalfAway(evalAst(args[0]), evalAst(args[1]));
      case "SQRT": {
        const v = evalAst(args[0]);
        if (v < 0) throw new SheetError("SQRT needs a number that is not negative.");
        return Math.sqrt(v);
      }
      case "LN": {
        const v = evalAst(args[0]);
        if (v <= 0) throw new SheetError("LN needs a number above zero.");
        return Math.log(v);
      }
      case "EXP":
        return finite(Math.exp(evalAst(args[0])));
      case "POWER":
        return finite(evalAst(args[0]) ** evalAst(args[1]));
    }
  };

  const circularMessage = (cycle: string[]): string => {
    if (cycle.length === 1) return `Circular reference: ${cycle[0]} reads itself.`;
    const names = `${cycle.slice(0, -1).join(", ")} and ${cycle[cycle.length - 1]}`;
    return `Circular reference: ${names} read each other in a loop.`;
  };

  function evalCell(ref: string): CellResult {
    const done = results.get(ref);
    if (done) return done;
    const text = source.get(ref) ?? "";
    const refs = refsOf(text);
    const parsed = parseCellInput(text);
    let result: CellResult;
    if (parsed.kind === "empty") result = { value: null, error: null, refs };
    else if (parsed.kind === "error") result = { value: null, error: parsed.message, refs };
    else if (parsed.kind === "number") result = { value: parsed.value, error: null, refs };
    else {
      if (stack.length >= MAX_CHAIN_DEPTH) {
        throw new SheetError("The chain of cells that read each other is too long.");
      }
      stack.push(ref);
      onStack.add(ref);
      try {
        result = { value: finite(evalAst(parsed.ast)), error: null, refs };
      } catch (e) {
        if (e instanceof CircularError) {
          const circular = { value: null, error: circularMessage(e.cycle), refs };
          results.set(ref, circular);
          if (e.cycle[0] !== ref) throw e;
          result = circular;
        } else if (e instanceof SheetError) {
          result = { value: null, error: e.message, refs };
        } else throw e;
      } finally {
        stack.pop();
        onStack.delete(ref);
      }
    }
    results.set(ref, result);
    return result;
  }

  const out: Record<string, CellResult> = {};
  for (const ref of source.keys()) out[ref] = evalCell(ref);
  return out;
}
