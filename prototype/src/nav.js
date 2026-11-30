// D-pad navigation the way Kodi does it. Each focusable group (a row, a pill
// group, a list) remembers its own index, and leaving a group goes to an
// explicit neighbour (Kodi's <onup>/<ondown>/<onleft>/<onright>), never to
// whatever happens to be nearest on screen. Dialogs push a layer of their own
// groups and pop back to where focus was, like a Kodi dialog over a window.

const KEYS = {
  ArrowUp: 'up',
  ArrowDown: 'down',
  ArrowLeft: 'left',
  ArrowRight: 'right',
  Enter: 'select',
  Backspace: 'back', // Kodi's keyboard map: Backspace is Back
  Escape: 'back', // and Escape is PreviousMenu, which is Back here too
  i: 'info',
  c: 'context',
};

// Moving along a group's own axis; the other two directions leave it.
const STEP = {
  x: { left: -1, right: 1 },
  y: { up: -1, down: 1 },
};

export class Nav {
  constructor() {
    this.layers = [];
    this.pushLayer();
    this.onKeyDown = this.onKeyDown.bind(this);
    window.addEventListener('keydown', this.onKeyDown);
  }

  get layer() {
    return this.layers[this.layers.length - 1];
  }

  /**
   * Register a group in the top layer.
   * cfg: {
   *   el,                       the group's element; gets .has-focus
   *   items: () => Element[],   its focusable items; each gets .is-focused
   *   axis: 'x' | 'y',
   *   up, down, left, right,    neighbour group ids, or functions returning one
   *   index,                    the starting index (default 0)
   *   onFocus(index, item),     focus landed on an item (also on re-entry)
   *   onBlur(index, item),      focus left the group
   *   onSelect / onInfo / onContext (index, item),
   *   onKey(action, index, item) → true to consume an action before the default
   * }
   */
  add(id, cfg) {
    this.layer.groups.set(id, { axis: 'x', index: 0, ...cfg, id });
    return this;
  }

  group(id) {
    for (let i = this.layers.length - 1; i >= 0; i--) {
      const g = this.layers[i].groups.get(id);
      if (g) return g;
    }
    return null;
  }

  get current() {
    const layer = this.layer;
    return layer?.groups.get(layer.current) || null;
  }

  /** A layer for a dialog. `onBack` runs on Back; by default it pops the layer. */
  pushLayer({ onBack } = {}) {
    if (this.current) this.paint(this.current, false);
    this.layers.push({ groups: new Map(), current: null, onBack });
  }

  popLayer() {
    if (this.layers.length < 2) return;
    const top = this.layers.pop();
    for (const g of top.groups.values()) this.paint(g, false);
    if (this.current) this.focus(this.current.id);
  }

  /** Focus a group, at `index` or wherever it last was. */
  focus(id, index) {
    const next = this.layer.groups.get(id);
    if (!next) return;
    // An empty group can't take focus, so focus stays where it is.
    const items = next.items();
    if (!items.length) return;
    const prev = this.current;
    if (prev && prev !== next) {
      this.paint(prev, false);
      prev.onBlur?.(prev.index, prev.items()[prev.index]);
    }
    next.index = clamp(index ?? next.index, 0, items.length - 1);
    this.layer.current = id;
    this.paint(next, true);
    next.onFocus?.(next.index, items[next.index]);
  }

  /** Re-apply focus after a group's items changed. */
  refresh() {
    if (this.current) this.focus(this.current.id);
  }

  paint(g, on) {
    const items = g.items();
    g.el?.classList.toggle('has-focus', on);
    items.forEach((el, i) => el.classList.toggle('is-focused', on && i === g.index));
  }

  onKeyDown(e) {
    const action = KEYS[e.key];
    if (!action || e.ctrlKey || e.metaKey || e.altKey) return;
    e.preventDefault();
    this.dispatch(action);
  }

  dispatch(action) {
    const g = this.current;
    const item = g?.items()[g.index];
    if (g?.onKey?.(action, g.index, item)) return;

    if (action === 'back') {
      if (this.layer.onBack) this.layer.onBack();
      else if (this.layers.length > 1) this.popLayer();
      return;
    }
    if (!g) return;
    if (action === 'select') return g.onSelect?.(g.index, item);
    if (action === 'info') return g.onInfo?.(g.index, item);
    if (action === 'context') return g.onContext?.(g.index, item);

    const step = STEP[g.axis][action];
    if (step) {
      const next = g.index + step;
      if (next >= 0 && next < g.items().length) {
        this.paint(g, false);
        g.index = next;
        this.paint(g, true);
        g.onFocus?.(g.index, g.items()[g.index]);
        return;
      }
    }
    let to = g[action];
    if (typeof to === 'function') to = to();
    if (to) this.focus(to);
  }
}

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}
