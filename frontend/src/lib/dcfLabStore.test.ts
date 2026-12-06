import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  STORED_LAB_VERSION,
  isStaleLab,
  labStorageKey,
  parseStoredLab,
  readStoredLab,
  writeStoredLab,
} from "./dcfLabStore";
import { dcfLabKey, isDcfLabForecast, postDcfLab } from "./api";
import { EndpointError } from "./useResource";

describe("parseStoredLab", () => {
  it("reads a version 1 entry", () => {
    const raw = JSON.stringify({ version: 1, baseYear: 2025, inputs: { revenueGrowth: 12, reinvestment: "salesToCapital" } });
    expect(parseStoredLab(raw)).toEqual({
      version: STORED_LAB_VERSION, baseYear: 2025, inputs: { revenueGrowth: 12, reinvestment: "salesToCapital" },
    });
  });
  it("refuses a missing, corrupt or other-version entry", () => {
    expect(parseStoredLab(null)).toBeNull();
    expect(parseStoredLab("{nope")).toBeNull();
    expect(parseStoredLab(JSON.stringify({ version: 2, baseYear: 2025, inputs: {} }))).toBeNull();
    expect(parseStoredLab(JSON.stringify({ version: 1, baseYear: "2025", inputs: {} }))).toBeNull();
    expect(parseStoredLab(JSON.stringify({ version: 1, baseYear: 2025, inputs: [] }))).toBeNull();
  });
  it("drops unknown keys and values that are not numbers or strings", () => {
    const raw = JSON.stringify({ version: 1, baseYear: null, inputs: { beta: 1.2, evil: 1, fadeYears: null, shares: true } });
    expect(parseStoredLab(raw)?.inputs).toEqual({ beta: 1.2 });
  });
});

describe("the stored lab", () => {
  beforeEach(() => writeStoredLab("TEST", null, null));

  it("writes under ifed.dcfLab.{ticker} and reads it back", () => {
    expect(labStorageKey("aapl")).toBe("ifed.dcfLab.AAPL");
    writeStoredLab("TEST", 2025, { highGrowthYears: 14 });
    expect(readStoredLab("TEST")).toEqual({ version: 1, baseYear: 2025, inputs: { highGrowthYears: 14 } });
  });

  it("removes the entry on reset or an empty set", () => {
    writeStoredLab("TEST", 2025, { highGrowthYears: 14 });
    writeStoredLab("TEST", 2025, {});
    expect(readStoredLab("TEST")).toBeNull();
    writeStoredLab("TEST", 2025, { beta: 1 });
    writeStoredLab("TEST", 2025, null);
    expect(readStoredLab("TEST")).toBeNull();
  });

  it("is stale only when both base years are known and differ", () => {
    const stored = { version: 1 as const, baseYear: 2024, inputs: {} };
    expect(isStaleLab(stored, 2025)).toBe(true);
    expect(isStaleLab(stored, 2024)).toBe(false);
    expect(isStaleLab(stored, null)).toBe(false);
    expect(isStaleLab(null, 2025)).toBe(false);
    expect(isStaleLab({ ...stored, baseYear: null }, 2025)).toBe(false);
  });
});

describe("the lab route helpers (mocked fetch)", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("posts only the body given and returns the forecast", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ rows: [], labChecks: { valuePerShare: 10 } }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);
    const r = await postDcfLab("aapl", { highGrowthYears: 14 });
    const [url, init] = fetchMock.mock.calls[0];
    expect(String(url)).toMatch(/\/api\/individual\/AAPL\/dcf-lab$/);
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body)).toEqual({ highGrowthYears: 14 });
    expect(isDcfLabForecast(r)).toBe(true);
  });

  it("turns a 422 into a sentence naming the field", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({
      detail: [{ loc: ["body", "highGrowthYears"], msg: "Input should be less than or equal to 30" }],
    }), { status: 422 })));
    const err = await postDcfLab("AAPL", { highGrowthYears: 31 }).catch((e: unknown) => e);
    expect(err).toBeInstanceOf(EndpointError);
    expect((err as EndpointError).status).toBe(422);
    expect((err as Error).message).toBe(
      "The server refused one of your numbers (highGrowthYears): Input should be less than or equal to 30.");
  });

  it("reports a server error with its status", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("x", { status: 500 })));
    await expect(postDcfLab("AAPL", {})).rejects.toThrow(/server said 500/);
  });

  it("tells a not-applicable reply from a forecast", () => {
    expect(isDcfLabForecast({ applicable: false, reason: "no" })).toBe(false);
  });

  it("keys the cache by ticker and body", () => {
    expect(dcfLabKey("aapl", { beta: 1 })).toBe('dcf-lab|AAPL|{"beta":1}');
    expect(dcfLabKey("AAPL", {})).not.toBe(dcfLabKey("AAPL", { beta: 1 }));
  });
});
