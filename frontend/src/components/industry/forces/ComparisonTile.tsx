// One figure for this industry beside the same figure for another one.
// The substitutes picker and the buyer and supplier tiles rendered byte-for-byte
// the same markup under two names.

interface ComparisonTileProps {
  label: string;
  focalName: string;
  focalValue: string;
  otherName: string;
  otherValue: string;
}

export function ComparisonTile({
  label,
  focalName,
  focalValue,
  otherName,
  otherValue,
}: ComparisonTileProps) {
  return (
    <div className="border-t border-white/[0.06] px-1 pt-2 pb-1">
      <p className="text-xs text-white/60 mb-1">{label}</p>
      <div className="text-sm font-mono text-white/80 space-y-0.5">
        <div className="flex justify-between">
          <span className="text-white/50 text-[0.6875rem] truncate max-w-[8rem]">{focalName}</span>
          <span>{focalValue}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-white/50 text-[0.6875rem] truncate max-w-[8rem]">{otherName}</span>
          <span>{otherValue}</span>
        </div>
      </div>
    </div>
  );
}
