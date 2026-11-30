// The fixed 1920×1080 canvas every Kodi skin draws on, scaled to the window
// and letterboxed, the way Kodi scales a 1080p skin to any screen.
export const STAGE_W = 1920;
export const STAGE_H = 1080;

export function fitStage(stage) {
  const fit = () => {
    const s = Math.min(window.innerWidth / STAGE_W, window.innerHeight / STAGE_H);
    const x = (window.innerWidth - STAGE_W * s) / 2;
    const y = (window.innerHeight - STAGE_H * s) / 2;
    stage.style.transform = `translate(${x}px, ${y}px) scale(${s})`;
  };
  window.addEventListener('resize', fit);
  fit();
}

/**
 * A Kodi list's movement: focus walks freely through the visible items and the
 * list scrolls only when focus would leave them. Returns the new first visible
 * index for a list showing `visible` items.
 */
export function listOffset(index, offset, visible) {
  if (index < offset) return index;
  if (index >= offset + visible) return index - visible + 1;
  return offset;
}

/**
 * A grouplist's scroll: the smallest move that brings `top`..`bottom` (content
 * coordinates) inside the window `lo`..`hi`, aligning the top when it can't fit.
 */
export function groupScroll(top, bottom, scroll, lo, hi) {
  if (bottom - top > hi - lo || top - scroll < lo) return top - lo;
  if (bottom - scroll > hi) return bottom - hi;
  return scroll;
}

/** offsetTop of `el` measured from `ancestor`, ignoring transforms. */
export function offsetWithin(el, ancestor) {
  let y = 0;
  for (let n = el; n && n !== ancestor; n = n.offsetParent) y += n.offsetTop;
  return y;
}

// The widest a focused card's label may be.
export const LABEL_MAX = 640;

/**
 * A row of cards `width` wide, `gap` apart, starting at the left safe margin.
 * Focus walks only over cards that sit wholly inside the safe margins (the next
 * one peeks past the right margin), and the label, one fixed width per row as
 * in a Kodi focusedlayout, fits beside the last such card.
 */
export function rowFit(width, gap, safeX) {
  const span = STAGE_W - 2 * safeX;
  const visible = Math.max(1, Math.floor((span + gap) / (width + gap)));
  const lastLeft = (visible - 1) * (width + gap);
  return { visible, labelWidth: Math.min(LABEL_MAX, Math.max(width, span - lastLeft)) };
}
