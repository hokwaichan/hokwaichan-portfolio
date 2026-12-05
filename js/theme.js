// Applies the saved light/dark choice before the page paints (loaded in <head>).
(() => {
  let t = 'dark';
  try { if (localStorage.getItem('theme') === 'light') t = 'light'; } catch (e) { /* storage blocked: stay dark */ }
  document.documentElement.dataset.theme = t;
})();
