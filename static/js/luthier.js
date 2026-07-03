document.addEventListener("DOMContentLoaded", () => {
  const btns       = document.querySelectorAll(".lu-instr-btn");
  const tiroInput  = document.querySelector('[name="tiro"]');
  const trastesInput = document.querySelector('[name="trastes"]');

  if (!btns.length) return;

  // Restaurar botón activo según los valores actuales del form (tras POST)
  if (tiroInput && trastesInput) {
    const curTiro    = String(parseFloat(tiroInput.value) || "");
    const curTrastes = String(parseInt(trastesInput.value, 10) || "");
    btns.forEach(btn => {
      if (btn.dataset.tiro === curTiro && btn.dataset.trastes === curTrastes) {
        btn.classList.add("lu-instr-active");
      }
    });
  }

  btns.forEach(btn => {
    btn.addEventListener("click", () => {
      btns.forEach(b => b.classList.remove("lu-instr-active"));
      btn.classList.add("lu-instr-active");
      if (tiroInput)    tiroInput.value    = btn.dataset.tiro;
      if (trastesInput) trastesInput.value = btn.dataset.trastes;
    });
  });
});
