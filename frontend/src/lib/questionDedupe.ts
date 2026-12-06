// Every question in a test must be unique (owner rule, 2026-11-15). The exact
// wording check let through repeats such as the same calculation with the same
// numbers and the same four choices, worded a little differently, which the
// parallel batches of a book test produced. rag/learn.py `is_repeat` applies the
// same rule on the server; keep the two in step.

const STOP = new Set([
  "the", "and", "for", "are", "was", "with", "that", "this", "what", "which", "who", "how", "why",
  "its", "his", "her", "their", "from", "into", "than", "then", "does", "did", "has", "have", "had",
  "would", "will", "can", "could", "should", "most", "best", "following", "statement", "statements",
  "true", "correct", "about", "when", "where", "is", "of", "to", "in", "a", "an", "on", "by", "or", "be",
]);

export interface QuestionShape {
  prompt: string;
  choices?: string[];
}

function words(text: string): string[] {
  return text.toLowerCase().match(/[a-z0-9]+(?:[.,][0-9]+)*/g) ?? [];
}

function contentWords(text: string): Set<string> {
  return new Set(words(text).filter((w) => /[0-9]/.test(w) || (w.length >= 3 && !STOP.has(w))));
}

function numbers(text: string): Set<string> {
  return new Set((text.match(/\d+(?:[.,]\d+)*/g) ?? []).map((n) => n.replace(/,/g, "")));
}

function jaccard(a: Set<string>, b: Set<string>): number {
  if (a.size === 0 && b.size === 0) return 1;
  let both = 0;
  for (const x of a) if (b.has(x)) both += 1;
  return both / (a.size + b.size - both);
}

function sameSet(a: Set<string>, b: Set<string>): boolean {
  return a.size === b.size && [...a].every((x) => b.has(x));
}

function choiceKey(choices: string[] | undefined): string {
  if (!choices || choices.length < 2) return "";
  return choices
    .map((c) => words(c).join(" "))
    .sort()
    .join("|");
}

interface Fingerprint {
  key: string;
  content: Set<string>;
  /** The content words without the numbers: the question's wording alone. */
  shape: Set<string>;
  nums: Set<string>;
  choices: string;
}

export function fingerprint(q: QuestionShape): Fingerprint {
  const content = contentWords(q.prompt);
  return {
    key: words(q.prompt).join(" "),
    content,
    shape: new Set([...content].filter((w) => !/[0-9]/.test(w))),
    nums: numbers(q.prompt),
    choices: choiceKey(q.choices),
  };
}

/**
 * True when `a` repeats `b`: the same wording, the same set of answer choices
 * (numeric, or with 30% of the wording shared), nearly the same wording (75% of
 * the content words shared), the same wording with only the numbers changed (80%
 * of the words other than numbers shared: a template), or the same input numbers
 * with similar wording (45%).
 */
export function isRepeatOf(a: Fingerprint, b: Fingerprint): boolean {
  if (!a.key || !b.key) return false;
  if (a.key === b.key) return true;
  const overlap = jaccard(a.content, b.content);
  // The same four choices: a repeat when they hold numbers (the same calculation),
  // or when the wording is also close. Word-only choice sets such as "rises / falls /
  // stays the same / cannot tell" can serve two different questions.
  if (a.choices && a.choices === b.choices && (/[0-9]/.test(a.choices) || overlap >= 0.3)) return true;
  if (overlap >= 0.75) return true;
  // A template: the same wording with new numbers dropped in (owner, 2026-11-15).
  const shapeUnion = new Set([...a.shape, ...b.shape]).size;
  if (shapeUnion >= 4 && jaccard(a.shape, b.shape) >= 0.8) return true;
  return a.nums.size > 0 && sameSet(a.nums, b.nums) && overlap >= 0.45;
}

/** Keeps track of the questions accepted so far and rejects repeats of them. */
export class UniqueQuestions {
  private kept: Fingerprint[] = [];

  /** Adds the question and returns true, or returns false when it repeats one already kept. */
  add(q: QuestionShape): boolean {
    const f = fingerprint(q);
    if (!f.key || this.kept.some((k) => isRepeatOf(f, k))) return false;
    this.kept.push(f);
    return true;
  }
}
