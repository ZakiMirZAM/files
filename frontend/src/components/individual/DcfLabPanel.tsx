import { useEffect, useMemo, useState, type ReactNode } from "react";
import { QualitativeBlock } from "../QualitativeBlock";
import { DefinitionLink, MetricTerm } from "./DefinitionsBlock";
import { cn } from "../../lib/cn";
import { plainName } from "../../lib/connectQuestions";
import { formatCurrency, formatPerShare } from "../../lib/format";
import {
  dcfLabKey,
  fetchDcfLabDefaults,
  isDcfLabForecast,
  isStoryForecast,
  postDcfLab,
  postStoryDcf,
  storyDcfKey,
} from "../../lib/api";
import { SLOW_ROUTE_TIMEOUT_MS, loadResource, messageFor, useResource } from "../../lib/useResource";
import { storyDcfBody } from "../../lib/story";
import { useStoredStory } from "../../lib/storyStore";
import {
  CHOICE_LABELS,
  LAB_FIELDS,
  LAB_GROUPS,
  LAB_REASON_QUESTIONS,
  buildLabReasonDeck,
  changedCount,
  defaultDisplay,
  displayBounds,
  fieldsOf,
  formatDisplay,
  formatLab,
  fromStory,
  isChanged,
  labBody,
  labErrorText,
  outOfBounds,
  parseLab,
  reasonGroupFor,
  ruleText,
  type LabField,
} from "../../lib/dcfLab";
import { useDcfLab, type DcfLabStore } from "../../lib/dcfLabStore";
import type {
  DcfLabDefaultsReady,
  DcfLabForecast,
  DcfLabInputName,
  DcfLabInputs,
  DcfLabResult,
  IndividualForecast,
  RuntimeGroup,
  StoryForecast,
  StoryInputCheck,
} from "../../lib/types";

export interface DcfLabPanelProps {
  /** The route ticker the requests are made for. */
  ticker: string;
  /** The key the reader's answers and stored numbers live under (the route ticker). */
  scopeKey: string;
  companyName: string;
  /** The model's forecast; a not-applicable one shows its reason and loads nothing. */
  forecast: IndividualForecast | null | undefined;
  /** The story's valuation, for "Load my story's numbers". When omitted the
   *  panel reads the stored story itself, through the same shared request
   *  StorySection makes. */
  storyForecast?: StoryForecast | null;
}

const MINUS = "−";
const DEBOUNCE_MS = 300;

/** One lab request, tagged with the body (as JSON) it priced. */
interface LabRun {
  for: string;
  state: "loading" | "ready" | "error";
  data?: DcfLabResult;
  error?: string;
}

const pct = (v: number | null | undefined, digits = 2): string => {
  if (v == null || !Number.isFinite(v)) return "n/a";
  const text = Math.abs(v * 100).toFixed(digits);
  return `${v < 0 && Number(text) !== 0 ? MINUS : ""}${text}%`;
};
const money = (v: number | null | undefined): string => (v == null ? "n/a" : formatCurrency(v));

/** The definitions the result labels open. */
const DEF = {
  growth: 188, revenue: 82, margin: 39, afterTax: 23, reinvestment: 47, fcf: 25, wacc: 183,
  presentValue: 513, terminal: 505, sumPv: 504, ev: 506, cash: 113, debt: 141, minority: 143,
  equity: 507, perShare: 508, failure: 894, mos: 509, price: 508,
} as const;

/**
 * "Your numbers": every DCF input loaded with the model's own number, each one
 * editable and resettable. The server prices the inputs the reader changed
 * (300 ms after the last edit) and returns the value, the year table and the
 * rule for each input it kept. Three reason fields sit under the inputs they
 * explain and save to the account.
 */
export function DcfLabPanel({ ticker, scopeKey, companyName, forecast, storyForecast }: DcfLabPanelProps) {
  const notApplicable = forecast?.applicable === false
    ? (forecast.notApplicableReason ?? forecast.reason ?? "A DCF does not apply to this company.")
    : null;
  const defaults = useResource(
    notApplicable ? null : `dcf-lab-defaults|${ticker.toUpperCase()}`,
    (s) => fetchDcfLabDefaults(ticker, s),
    { what: "model's numbers", timeoutMs: SLOW_ROUTE_TIMEOUT_MS },
  );
  const ready = defaults.state === "ready" && defaults.data?.applicable ? defaults.data : null;

  return (
    <div>
      <header className="mb-6">
        <h3 className="font-display text-xl md:text-2xl font-semibold text-white">Your numbers</h3>
        <p className="mt-2 text-sm text-white/85 leading-relaxed max-w-3xl">
          Every input starts at the model's own number. Change any of them and the site values the
          company on your numbers.
        </p>
        <DefinitionLink number={895} prominent className="mt-3">How this works</DefinitionLink>
      </header>

      {notApplicable && <p className="text-sm text-white/85">{notApplicable}</p>}
      {!notApplicable && defaults.state === "loading" && (
        <p className="text-sm text-white/85">Loading the model's numbers</p>
      )}
      {!notApplicable && defaults.state === "error" && (
        <div className="flex flex-wrap items-center gap-3">
          <p className="text-sm text-white/85">{defaults.error}</p>
          <button type="button" className="btn-outline" onClick={defaults.retry}>Try again</button>
        </div>
      )}
      {defaults.state === "ready" && defaults.data && !defaults.data.applicable && (
        <p className="text-sm text-white/85">{defaults.data.reason}</p>
      )}
      {ready && (
        <LabWorkbench
          ticker={ticker}
          scopeKey={scopeKey}
          companyName={plainName(companyName)}
          defaults={ready}
          storyForecast={storyForecast}
        />
      )}
    </div>
  );
}

function LabWorkbench({ ticker, scopeKey, companyName, defaults, storyForecast }: {
  ticker: string;
  scopeKey: string;
  companyName: string;
  defaults: DcfLabDefaultsReady;
  storyForecast?: StoryForecast | null;
}) {
  const store = useDcfLab(scopeKey, defaults.baseYear);
  // The text in each field while the reader types; cleared when the numbers
  // change from outside (a reset, the story's numbers).
  const [drafts, setDrafts] = useState<Partial<Record<DcfLabInputName, string>>>({});
  const setDraft = (key: DcfLabInputName, text: string | undefined) =>
    setDrafts((d) => {
      const next = { ...d };
      if (text === undefined) delete next[key];
      else next[key] = text;
      return next;
    });

  const body = useMemo(() => labBody(store.inputs, defaults), [store.inputs, defaults]);
  const bodyJson = JSON.stringify(body);
  const [sent, setSent] = useState<string | null>(null);
  useEffect(() => {
    const t = setTimeout(() => setSent(bodyJson), DEBOUNCE_MS);
    return () => clearTimeout(t);
  }, [bodyJson]);
  // Each run is tagged with the body it priced, so a result is shown only for
  // the numbers in the fields right now, never for the numbers before them.
  const [run, setRun] = useState<LabRun | null>(null);
  useEffect(() => {
    if (sent == null) return;
    let active = true;
    const sentBody = JSON.parse(sent) as DcfLabInputs;
    setRun({ for: sent, state: "loading" });
    loadResource(dcfLabKey(scopeKey, sentBody), (s) => postDcfLab(ticker, sentBody, s), undefined, SLOW_ROUTE_TIMEOUT_MS)
      .then(
        (data) => { if (active) setRun({ for: sent, state: "ready", data }); },
        (err: unknown) => {
          if (active) setRun({ for: sent, state: "error", error: messageFor(err, "valuation of your numbers").message });
        },
      );
    return () => {
      active = false;
    };
  }, [sent, scopeKey, ticker]);
  const current = run && run.for === bodyJson ? run : null;
  const pending = current == null || current.state === "loading";
  const settled = current?.state === "ready" ? current.data ?? null : null;
  const result = settled && isDcfLabForecast(settled) ? settled : null;
  const refused = settled && !isDcfLabForecast(settled) ? settled.reason : null;
  const error = current?.state === "error" ? labErrorText(current.error ?? "") : null;
  const checks = result?.labChecks.inputs;

  // The story's numbers: the prop, else the stored story through the shared request.
  const stored = useStoredStory(scopeKey);
  const storyBody = !storyForecast && stored ? storyDcfBody(stored.conversion.rows) : null;
  const ownStory = useResource(
    storyBody ? storyDcfKey(scopeKey, storyBody) : null,
    (s) => postStoryDcf(ticker, storyBody!, s),
    { what: "story valuation", timeoutMs: SLOW_ROUTE_TIMEOUT_MS },
  );
  const story = storyForecast
    ?? (ownStory.state === "ready" && ownStory.data && isStoryForecast(ownStory.data) ? ownStory.data : null);

  const loadStory = () => {
    if (!story) return;
    store.replace(fromStory(stored?.conversion.rows ?? [], story.storyChecks));
    setDrafts({});
  };
  const resetAll = () => {
    store.reset();
    setDrafts({});
  };

  const deck = useMemo(() => buildLabReasonDeck(companyName), [companyName]);
  const dataContext = JSON.stringify({
    company: companyName,
    yourNumbers: body,
    modelNumbers: defaults.inputs,
    modelValuePerShare: defaults.valuePerShare,
    valuePerShareOnYourNumbers: result?.labChecks.valuePerShare ?? null,
  });
  const reasonsUnder = (key: DcfLabInputName): ReactNode => {
    if (!LAB_REASON_QUESTIONS.some((q) => q.under === key)) return null;
    const groups: RuntimeGroup[] = reasonGroupFor(deck, key);
    if (groups.length === 0) return null;
    return (
      <div className="mt-3">
        <QualitativeBlock
          section="individual"
          scopeKey={scopeKey}
          groups={groups}
          storageSuffix="dcf-lab"
          hideHeader
          defaultOpen
          dataContext={dataContext}
        />
      </div>
    );
  };

  const changed = changedCount(store.inputs, defaults);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        {story && (
          <button type="button" className="btn-gold" onClick={loadStory}>Load my story's numbers</button>
        )}
        <button type="button" className="btn-outline" onClick={resetAll} disabled={changed === 0 && !store.stale}>
          Reset all to the model
        </button>
        <p className="text-sm text-white/85">
          {changed === 0 ? "All inputs are the model's numbers." : `You changed ${changed} of ${LAB_FIELDS.length} inputs.`}
        </p>
      </div>
      {store.stale && (
        <p className="text-sm text-gold leading-relaxed">
          {`Your numbers were typed against the FY${store.storedBaseYear} statements. The model now starts from FY${defaults.baseYear}. Reset all to the model to start from the new statements.`}
        </p>
      )}

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px] items-start">
        <div className="space-y-6 min-w-0">
          {LAB_GROUPS.map((group) => (
            <section key={group} className="panel-soft p-5">
              <h4 className="font-display text-lg font-semibold text-white mb-4">{group}</h4>
              <div className="space-y-5">
                {fieldsOf(group).map((field) => (
                  <div key={field.key}>
                    <FieldRow
                      field={field}
                      defaults={defaults}
                      store={store}
                      draft={drafts[field.key]}
                      setDraft={(t) => setDraft(field.key, t)}
                      check={pending ? undefined : checks?.[field.key]}
                    />
                    {reasonsUnder(field.key)}
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>

        <aside className="lg:sticky lg:top-4">
          <ResultHeader
            defaults={defaults}
            result={result}
            pending={pending}
            error={error}
            refused={refused}
          />
        </aside>
      </div>

      {result && <YearTable forecast={result} pending={pending} />}
      {result && <Bridge forecast={result} pending={pending} />}
    </div>
  );
}

function FieldRow({ field, defaults, store, draft, setDraft, check }: {
  field: LabField;
  defaults: DcfLabDefaultsReady;
  store: DcfLabStore;
  draft: string | undefined;
  setDraft: (text: string | undefined) => void;
  check: StoryInputCheck | undefined;
}) {
  const model = defaultDisplay(field, defaults);
  const mine = store.inputs[field.key];
  const changed = isChanged(field, store.inputs, defaults);
  const id = `dcf-lab-${field.key}`;

  const reset = () => {
    store.clearField(field.key);
    setDraft(undefined);
  };
  const onText = (text: string) => {
    setDraft(text);
    const n = parseLab(field, text);
    if (n == null) return;
    if (typeof model === "number" && formatDisplay(field, n) === formatDisplay(field, model) && field.key !== "wacc") {
      store.clearField(field.key);
    } else {
      store.setField(field.key, n);
    }
  };

  const flatOff = field.key === "wacc" && typeof mine !== "number";
  const shown = draft
    ?? (typeof mine === "number" ? formatDisplay(field, mine) : typeof model === "number" ? formatDisplay(field, model) : "");
  const typed = draft !== undefined ? parseLab(field, draft) : null;
  const invalid = draft !== undefined && draft.trim() !== "" && typed == null;
  const current = typeof mine === "number" ? mine : null;
  const outside = current != null && outOfBounds(field, current, defaults);
  const range = displayBounds(field, defaults);
  const kept = changed && check?.status === "kept" && check.rule !== "missingInput";

  return (
    <div className={cn("border-l-2 pl-3", changed ? "border-gold" : "border-transparent")}>
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <label htmlFor={id} className="text-sm text-white">
          <MetricTerm metric={field.label} resolve={field.def ? () => field.def! : undefined} asSpan />
        </label>
        {changed && <span className="text-sm text-gold">Changed</span>}
        <span className="text-sm text-white/85">{`Model: ${formatLab(field, defaults.inputs[field.key])}`}</span>
        {changed && (
          <button type="button" className="text-sm text-gold underline underline-offset-2" onClick={reset}>
            Reset
          </button>
        )}
      </div>

      {field.key === "wacc" && (
        <label className="mt-2 flex items-center gap-2 text-sm text-white">
          <input
            type="checkbox"
            checked={!flatOff}
            onChange={(e) => {
              if (e.target.checked && typeof model === "number") store.setField("wacc", model);
              else store.clearField("wacc");
              setDraft(undefined);
            }}
          />
          Use one flat rate for every year
        </label>
      )}

      {field.unit === "choice" ? (
        <select
          id={id}
          className="mt-2 w-full max-w-md rounded-md border border-white/15 bg-black/30 px-3 py-2 text-sm text-white"
          value={typeof mine === "string" ? mine : typeof model === "string" ? model : ""}
          onChange={(e) => {
            if (e.target.value === model) store.clearField(field.key);
            else store.setField(field.key, e.target.value);
          }}
        >
          {(defaults.choices[field.key as "reinvestment" | "endValue"] ?? []).map((c) => (
            <option key={c} value={c}>{CHOICE_LABELS[c] ?? c}</option>
          ))}
        </select>
      ) : !flatOff && (
        <div className="mt-2 flex items-center gap-2">
          <input
            id={id}
            type="text"
            inputMode="decimal"
            className={cn(
              "w-40 rounded-md border bg-black/30 px-3 py-2 font-mono text-sm text-white tabular-nums",
              invalid ? "border-gold" : "border-white/15",
            )}
            value={shown}
            onChange={(e) => onText(e.target.value)}
            onBlur={() => {
              if (!invalid) setDraft(undefined);
            }}
          />
          {field.suffix && <span className="text-sm text-white/85">{field.suffix}</span>}
        </div>
      )}

      <p className="mt-1 text-sm text-white/85 leading-snug">{field.help}</p>
      {invalid && <p className="mt-1 text-sm text-gold">Type a number. The last number you typed is still used.</p>}
      {outside && range && (
        <p className="mt-1 text-sm text-gold">
          {`The site accepts ${formatDisplay(field, range.min)} to ${formatDisplay(field, range.max)}${field.suffix ? ` ${field.suffix}` : ""}, so the nearest end of that range is used.`}
        </p>
      )}
      {kept && <p className="mt-1 text-sm text-gold leading-snug">{ruleText(check?.rule)}</p>}
    </div>
  );
}

function ResultHeader({ defaults, result, pending, error, refused }: {
  defaults: DcfLabDefaultsReady;
  result: DcfLabForecast | null;
  pending: boolean;
  error: string | null;
  refused: string | null;
}) {
  const c = result?.labChecks;
  const priceRefusal = result?.priceComparison?.applicable === false ? result.priceComparison.reason : null;
  const kept = c
    ? LAB_FIELDS.filter((f) => c.inputs[f.key]?.status === "kept" && c.inputs[f.key]?.rule !== "missingInput")
    : [];
  return (
    <div className="panel p-5 space-y-4" aria-busy={pending}>
      <h4 className="font-display text-lg font-semibold text-white">Value on your numbers</h4>
      {pending && <p className="text-sm text-white/85">Valuing your numbers</p>}
      {!pending && error && <p className="text-sm text-gold leading-relaxed">{error}</p>}
      {!pending && refused && <p className="text-sm text-gold leading-relaxed">{refused}</p>}
      {!pending && c && result && (
        <>
          <div>
            <p className="text-sm text-white">
              <MetricTerm metric="Value per share on your numbers" resolve={() => DEF.perShare} asSpan />
            </p>
            <p className="font-display text-4xl font-semibold text-gold mt-1">{formatPerShare(c.valuePerShare)}</p>
          </div>
          <dl className="space-y-2 text-sm">
            <Row label="The model's value per share" def={DEF.perShare}
              value={formatPerShare(c.modelValuePerShare ?? defaults.valuePerShare)} />
            <Row label="Current price" def={DEF.price}
              value={priceRefusal ? "not applicable" : formatPerShare(result.currentPrice)} />
            <Row label="Margin of safety" def={DEF.mos} value={pct(result.marginOfSafety, 1)} />
            <Row label="Share of value in the end value" def={DEF.terminal} value={pct(c.terminalShare, 1)} />
          </dl>
          {priceRefusal && <p className="text-sm text-white/85 leading-snug">{priceRefusal}</p>}
          {kept.length > 0 && (
            <div className="space-y-2 border-t border-white/10 pt-3">
              <h5 className="font-display text-lg font-semibold text-white">Numbers the site kept</h5>
              <ul className="space-y-2">
                {kept.map((f) => (
                  <li key={f.key} className="text-sm text-white/85 leading-snug">
                    <span className="text-white">{f.label}</span>
                    {`: ${ruleText(c.inputs[f.key]?.rule)}`}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function Row({ label, def, value, sign, strong }: {
  label: string; def: number; value: ReactNode; sign?: string; strong?: boolean;
}) {
  return (
    <div className="flex items-baseline justify-between gap-4">
      <dt className="text-sm text-white">
        {sign ? `${sign} ` : ""}
        <MetricTerm metric={label} resolve={() => def} asSpan />
      </dt>
      <dd className={cn("font-mono tabular-nums text-sm", strong ? "text-white font-semibold" : "text-white/90")}>{value}</dd>
    </div>
  );
}

const YEAR_COLUMNS: Array<{ label: string; def: number }> = [
  { label: "Revenue growth", def: DEF.growth },
  { label: "Revenue", def: DEF.revenue },
  { label: "Operating margin", def: DEF.margin },
  { label: "After-tax operating profit", def: DEF.afterTax },
  { label: "Reinvestment", def: DEF.reinvestment },
  { label: "Free cash flow", def: DEF.fcf },
  { label: "Cost of capital", def: DEF.wacc },
  { label: "Present value", def: DEF.presentValue },
];

function YearTable({ forecast: f, pending }: { forecast: DcfLabForecast; pending: boolean }) {
  return (
    <section className={cn("panel-soft p-5", pending && "opacity-40")} aria-busy={pending}>
      <h4 className="font-display text-lg font-semibold text-white mb-3">Year by year</h4>
      {f.rows.length === 0 ? (
        <p className="text-sm text-white/85 leading-relaxed">
          With no high-growth years and no fade years the company is valued as already stable, so the
          whole value is the end value.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="border-collapse text-sm w-full" style={{ minWidth: 860 }}>
            <thead>
              <tr>
                <th scope="col" className="text-left px-3 py-2 border-b border-gold/15">
                  <span className="text-sm font-medium text-white">Year</span>
                </th>
                {YEAR_COLUMNS.map(({ label, def }) => (
                  <th key={label} scope="col" className="text-right px-3 py-2 border-b border-gold/15 align-bottom">
                    <span className="text-sm font-medium text-white"><MetricTerm metric={label} resolve={() => def} asSpan /></span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {f.rows.map((r, i) => (
                <tr key={r.year}>
                  <th scope="row" className="text-left px-3 py-1.5 border-b border-white/[0.06] font-mono text-sm text-white font-normal">
                    {f.years[i] ?? f.baseYear + r.year}
                  </th>
                  {[pct(r.growth), money(r.revenue), pct(r.operatingMargin), money(r.ebitAfterTax),
                    money(r.reinvestment), money(r.fcff), pct(r.wacc), money(r.pvFcff)].map((v, j) => (
                    <td key={j} className="px-3 py-1.5 text-right border-b border-white/[0.05] tabular-nums font-mono text-sm text-white/90">
                      {v}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

function Bridge({ forecast: f, pending }: { forecast: DcfLabForecast; pending: boolean }) {
  const c = f.labChecks;
  const sale = c.endValue === "liquidation";
  return (
    <section className={cn("panel-soft p-5", pending && "opacity-40")} aria-busy={pending}>
      <h4 className="font-display text-lg font-semibold text-white mb-3">From the business to the value per share</h4>
      <dl className="space-y-2 max-w-xl">
        <Row label="Cost of capital, forecast years" def={DEF.wacc} value={pct(c.costOfCapital.wacc)} />
        <Row label="Cost of capital after growth ends" def={DEF.wacc} value={pct(c.waccStable)} />
        <Row label="Sum of the present values of the cash flows" def={DEF.sumPv} value={money(f.pvExplicit)} />
        <Row
          label={sale ? "Present value of the sale of the assets" : "Present value of the terminal value"}
          def={DEF.terminal}
          value={money(f.pvTerminal)}
        />
        <Row label="Enterprise value" def={DEF.ev} value={money(f.firmValue)} strong />
        <Row sign="+" label="Cash" def={DEF.cash} value={money(f.cash)} />
        <Row sign={MINUS} label="Gross debt" def={DEF.debt} value={money(f.grossDebt)} />
        <Row sign={MINUS} label="Minority interest" def={DEF.minority} value={money(f.minorityInterest)} />
        <Row sign="=" label="Equity value" def={DEF.equity} value={money(f.equityValue)} strong />
        <Row label="Value per share if the business survives" def={DEF.perShare}
          value={formatPerShare(c.valueIfItWorksPerShare)} />
        <Row label="Chance the business fails" def={DEF.failure} value={pct(c.failureProbability, 1)} />
        <Row label="What owners get per share if it fails" def={DEF.failure} value={formatPerShare(c.distressPerShare)} />
        <Row label="Value per share on your numbers" def={DEF.perShare} value={formatPerShare(c.valuePerShare)} strong />
      </dl>
    </section>
  );
}
