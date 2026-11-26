// An illustrative four-pick 2/2 twill. Integer phases represent fully open sheds.
// Angles are relative to this demonstration, independently of the OEM's timing zero.
export const PICKS = 4;
export const PICKS_PER_SECOND = 0.7;
export function warpOnTop(end, pick) {
  return ((end - 1 - pick + PICKS) % PICKS + PICKS) % PICKS < 2;
}

export function shedFrame(phase) {
  const position = ((phase % PICKS) + PICKS) % PICKS;
  const pick = Math.floor(position);
  const fraction = position - pick;
  const next = (pick + 1) % PICKS;
  const rise = (1 - Math.cos(Math.PI * fraction)) / 2;
  const bankA = pick % 2 === 0 ? 1 - rise : rise;
  const heights = Array.from({length: PICKS}, (_, i) => {
    const start = Number(warpOnTop(i + 1, pick));
    const finish = Number(warpOnTop(i + 1, next));
    return start + (finish - start) * rise;
  });
  return {pick, next, heights, banks: [bankA, 1 - bankA], angle: Math.floor(fraction * 360)};
}
