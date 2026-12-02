const actions = new Map(Object.entries({
  KeyA:"left", ArrowLeft:"left", KeyD:"right", ArrowRight:"right", Space:"fire",
  ShiftLeft:"shield", ShiftRight:"shield",
}));

export function bindInput({ arena, enabled, pause, firewall }) {
  const keys = new Set();
  const touches = new Map();
  let target = null;
  let pointer = null;
  const clear = () => { keys.clear(); touches.clear(); target = null; pointer = null; };
  function keydown(event) {
    if (event.code === "Escape" && !event.repeat) {
      if (pause()) event.preventDefault();
      return;
    }
    const action = actions.get(event.code);
    if (!enabled() || !action || event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.code === "Space" && event.target.closest("button,a")) return;
    event.preventDefault();
    keys.add(event.code);
    if (action === "shield" && !event.repeat) firewall();
  }
  window.addEventListener("keydown", keydown);
  window.addEventListener("keyup", event => keys.delete(event.code));
  window.addEventListener("blur", clear);
  function position(event) {
    const bounds = arena.getBoundingClientRect();
    target = (event.clientX - bounds.left) / bounds.width;
  }
  arena.addEventListener("pointerdown", event => {
    if (!enabled() || !event.isPrimary) return;
    pointer = event.pointerId;
    arena.setPointerCapture(pointer);
    position(event);
  });
  arena.addEventListener("pointermove", event => { if (event.pointerId === pointer) position(event); });
  for (const name of ["pointerup","pointercancel","lostpointercapture"]) {
    arena.addEventListener(name, event => {
      if (event.pointerId === pointer) { pointer = null; target = null; }
    });
  }
  for (const button of document.querySelectorAll("[data-input]")) {
    const action = button.dataset.input;
    button.addEventListener("pointerdown", event => {
      if (!enabled()) return;
      button.setPointerCapture(event.pointerId);
      if (action === "shield") firewall();
      else touches.set(event.pointerId, action);
    });
    if (action === "shield") button.addEventListener("click", event => {
      if (event.detail === 0 && enabled()) firewall();
    });
    else {
      button.addEventListener("keydown", event => {
        if (enabled() && ["Space","Enter"].includes(event.code)) {
          event.preventDefault();
          touches.set(button, action);
        }
      });
      button.addEventListener("keyup", event => {
        if (["Space","Enter"].includes(event.code)) touches.delete(button);
      });
      button.addEventListener("blur", () => touches.delete(button));
    }
    for (const name of ["pointerup","pointercancel","lostpointercapture"]) {
      button.addEventListener(name, event => touches.delete(event.pointerId));
    }
  }
  return {
    clear,
    pressed: action => [...keys].some(key => actions.get(key) === action) || [...touches.values()].includes(action),
    get target() { return target; },
  };
}
