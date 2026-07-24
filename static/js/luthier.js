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

/* ── Compartir: copiar enlace / WhatsApp / Web Share API ── */
document.addEventListener("DOMContentLoaded", () => {
  const wrap = document.getElementById("lu-share");
  const btn = document.getElementById("lu-share-btn");
  const menu = document.getElementById("lu-share-menu");
  const copyBtn = document.getElementById("lu-share-copy");
  const waLink = document.getElementById("lu-share-wa");
  if (!wrap || !btn || !menu) return;

  function shareText() {
    return btn.dataset.shareText || document.title;
  }

  function closeMenu() {
    menu.hidden = true;
    btn.setAttribute("aria-expanded", "false");
  }

  function openMenu() {
    const url = window.location.href;
    if (waLink) waLink.href = "https://wa.me/?text=" + encodeURIComponent(shareText() + " " + url);
    menu.hidden = false;
    btn.setAttribute("aria-expanded", "true");
  }

  btn.addEventListener("click", () => {
    if (navigator.share) {
      navigator.share({ title: document.title, text: shareText(), url: window.location.href }).catch(() => {});
      return;
    }
    if (menu.hidden) openMenu(); else closeMenu();
  });

  if (copyBtn) {
    copyBtn.addEventListener("click", () => {
      const url = window.location.href;
      const original = copyBtn.textContent;
      const showCopied = () => {
        copyBtn.textContent = "¡Enlace copiado!";
        setTimeout(() => { copyBtn.textContent = original; }, 1800);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(showCopied).catch(() => window.prompt("Copiá el enlace:", url));
      } else {
        window.prompt("Copiá el enlace:", url);
      }
      closeMenu();
    });
  }

  document.addEventListener("click", (event) => {
    if (menu.hidden || wrap.contains(event.target)) return;
    closeMenu();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeMenu();
  });
});
