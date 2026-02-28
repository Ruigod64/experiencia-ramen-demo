(function () {
  // ---------- THEME ----------
  const root = document.documentElement;
  const btn = document.getElementById("themeToggle");
  const text = document.getElementById("themeText");
  const dot = btn ? btn.querySelector(".dot") : null;

  const STORAGE_THEME = "theme";
  const STORAGE_USER_SET = "theme_user_set"; // "1" cuando el usuario elige manualmente

  function setButtonUI(theme) {
    if (text) text.textContent = theme === "light" ? "Modo claro" : "Modo oscuro";
    if (btn) btn.setAttribute("aria-pressed", theme === "light" ? "true" : "false");
    if (dot) dot.style.filter = theme === "light" ? "brightness(1.05)" : "brightness(0.95)";
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    setButtonUI(theme);
  }

  function systemTheme() {
    const mql = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)");
    return mql && mql.matches ? "light" : "dark";
  }

  // 1) Arranque: si el usuario ya eligió, respeta eso; si no, usa sistema
  const saved = localStorage.getItem(STORAGE_THEME);
  const userSet = localStorage.getItem(STORAGE_USER_SET) === "1";
  applyTheme(userSet && saved ? saved : systemTheme());

  // 2) Click: toggle + guardar y marcar como manual
  if (btn) {
    btn.addEventListener("click", () => {
      const current = root.getAttribute("data-theme") || "dark";
      const next = current === "dark" ? "light" : "dark";
      localStorage.setItem(STORAGE_THEME, next);
      localStorage.setItem(STORAGE_USER_SET, "1");
      applyTheme(next);
    });
  }

  // 3) Si el usuario NO eligió manualmente, reacciona a cambios del sistema
  const mql = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)");
  if (mql && mql.addEventListener) {
    mql.addEventListener("change", () => {
      const userSetNow = localStorage.getItem(STORAGE_USER_SET) === "1";
      if (!userSetNow) applyTheme(systemTheme());
    });
  }

  // ---------- OPEN BADGE ----------
  const badge = document.getElementById("openBadge");
  if (badge) {
    const now = new Date();
    const minutes = now.getHours() * 60 + now.getMinutes();
    const open = 11 * 60;
    const close = 20 * 60 + 30;

    const isOpen = minutes >= open && minutes <= close;
    badge.textContent = isOpen ? "Abierto ahora (según tu hora)" : "Cerrado ahora (según tu hora)";
    badge.classList.remove("badge-open", "badge-closed");
    badge.classList.add(isOpen ? "badge-open" : "badge-closed");
  }

  // ---------- API INFO ----------
  fetch("/api/info")
    .then((r) => (r.ok ? r.json() : null))
    .then((data) => {
      if (!data) return;
      const el = document.getElementById("apiAddress");
      if (el && data.direccion) el.textContent = data.direccion;
    })
    .catch(() => {});

  // ---------- MOBILE NAV: show full header only at top ----------
  function updateNavTop(){
    if (window.innerWidth > 820) {
      document.body.classList.remove("nav-top");
      return;
    }
    if (window.scrollY < 10) document.body.classList.add("nav-top");
    else document.body.classList.remove("nav-top");
  }

  updateNavTop();
  window.addEventListener("scroll", updateNavTop, { passive: true });
  window.addEventListener("resize", updateNavTop);


})();
