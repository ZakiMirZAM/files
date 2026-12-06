import { useSyncExternalStore } from "react";
import { LAB_FIELDS, type LabState } from "./dcfLab";
import type { DcfLabInputName } from "./types";

/** The reader's "Your numbers" per company, in the module-store pattern of
 *  lib/storyStore.ts. Numbers live in browser storage, as the story does; the
 *  three reasons go to the account through QualitativeBlock.
 *
 *  Stored in display units (lib/dcfLab.ts), with the base year of the
 *  statements they were typed against: when the model moves to a newer fiscal
 *  year the entry is stale and the panel says so. */
// ponytail: device-local localStorage; move to Convex if the lab ever needs to follow the reader across devices.

export const STORED_LAB_VERSION = 1;

export interface StoredLab {
  version: typeof STORED_LAB_VERSION;
  baseYear: number | null;
  inputs: LabState;
}

export const labStorageKey = (ticker: string) => `ifed.dcfLab.${ticker.toUpperCase()}`;

const listeners = new Set<() => void>();
// This session's writes win over storage (private mode, node tests).
const overrides = new Map<string, StoredLab | null>();
const memo = new Map<string, { raw: string | null; value: StoredLab | null }>();
const KEYS = new Set<string>(LAB_FIELDS.map((f) => f.key));

function readRaw(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function writeRaw(key: string, value: string | null): void {
  try {
    if (value == null) localStorage.removeItem(key);
    else localStorage.setItem(key, value);
  } catch {
    // Persisting is a nicety; the in-memory override still works.
  }
}

/** A stored entry, or null when it is missing, corrupt or of another version.
 *  Unknown keys and values that are not a finite number or a string are dropped. */
export function parseStoredLab(raw: string | null): StoredLab | null {
  if (raw == null) return null;
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return null;
  }
  if (typeof parsed !== "object" || parsed === null) return null;
  const { version, baseYear, inputs } = parsed as Record<string, unknown>;
  if (version !== STORED_LAB_VERSION) return null;
  if (baseYear !== null && (typeof baseYear !== "number" || !Number.isFinite(baseYear))) return null;
  if (typeof inputs !== "object" || inputs === null || Array.isArray(inputs)) return null;
  const clean: LabState = {};
  for (const [k, v] of Object.entries(inputs as Record<string, unknown>)) {
    if (!KEYS.has(k)) continue;
    if ((typeof v === "number" && Number.isFinite(v)) || typeof v === "string") {
      clean[k as DcfLabInputName] = v;
    }
  }
  return { version: STORED_LAB_VERSION, baseYear, inputs: clean };
}

export function readStoredLab(ticker: string): StoredLab | null {
  const key = labStorageKey(ticker);
  if (overrides.has(key)) return overrides.get(key) ?? null;
  const raw = readRaw(key);
  const hit = memo.get(key);
  if (hit && hit.raw === raw) return hit.value;
  const value = parseStoredLab(raw);
  memo.set(key, { raw, value });
  return value;
}

/** Save the reader's numbers, or remove them (null or an empty set). */
export function writeStoredLab(ticker: string, baseYear: number | null, inputs: LabState | null): void {
  const key = labStorageKey(ticker);
  const entry = inputs && Object.keys(inputs).length > 0
    ? { version: STORED_LAB_VERSION, baseYear, inputs } as StoredLab
    : null;
  overrides.set(key, entry);
  writeRaw(key, entry ? JSON.stringify(entry) : null);
  listeners.forEach((l) => l());
}

/** True when the entry was typed against other statements than the model's now. */
export function isStaleLab(stored: StoredLab | null, baseYear: number | null | undefined): boolean {
  return stored != null && baseYear != null && stored.baseYear != null && stored.baseYear !== baseYear;
}

function subscribe(cb: () => void): () => void {
  listeners.add(cb);
  return () => listeners.delete(cb);
}

export interface DcfLabStore {
  inputs: LabState;
  /** The base year the stored numbers were typed against. */
  storedBaseYear: number | null;
  stale: boolean;
  setField: (key: DcfLabInputName, value: number | string) => void;
  clearField: (key: DcfLabInputName) => void;
  replace: (inputs: LabState) => void;
  reset: () => void;
}

const EMPTY: LabState = {};

/** The reader's numbers for one company. `baseYear` is the defaults' base year:
 *  every write is stamped with it, and `stale` compares against it. */
export function useDcfLab(ticker: string, baseYear?: number | null): DcfLabStore {
  const stored = useSyncExternalStore(subscribe, () => readStoredLab(ticker));
  const inputs = stored?.inputs ?? EMPTY;
  const year = baseYear ?? null;
  return {
    inputs,
    storedBaseYear: stored?.baseYear ?? null,
    stale: isStaleLab(stored, baseYear),
    setField: (key, value) => writeStoredLab(ticker, year, { ...readStoredLab(ticker)?.inputs, [key]: value }),
    clearField: (key) => {
      const next = { ...readStoredLab(ticker)?.inputs };
      delete next[key];
      writeStoredLab(ticker, year, next);
    },
    replace: (next) => writeStoredLab(ticker, year, next),
    reset: () => writeStoredLab(ticker, year, null),
  };
}
