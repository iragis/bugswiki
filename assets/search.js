/* Client-side docs search + small UI helpers. No dependencies. */
(function () {
  "use strict";

  // ---- copy buttons ----
  document.addEventListener("click", function (e) {
    var btn = e.target.closest(".code-block .copy");
    if (!btn) return;
    var code = btn.parentElement.querySelector("code");
    navigator.clipboard.writeText(code.innerText).then(function () {
      btn.textContent = "Copied";
      setTimeout(function () { btn.textContent = "Copy"; }, 1600);
    });
  });

  // ---- mobile nav ----
  var toggle = document.querySelector(".menu-toggle");
  var sidebar = document.querySelector(".sidebar");
  if (toggle && sidebar) {
    toggle.addEventListener("click", function () {
      var open = sidebar.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  // ---- search ----
  var input = document.getElementById("search");
  var results = document.getElementById("results");
  if (!input || !results) return;

  var index = null;
  var loading = false;
  var selected = -1;

  function load() {
    if (index || loading) return Promise.resolve();
    loading = true;
    return fetch("/search-index.json")
      .then(function (r) { return r.json(); })
      .then(function (data) { index = data; loading = false; })
      .catch(function () { loading = false; });
  }

  input.addEventListener("focus", load);

  function score(page, terms) {
    var title = page.t.toLowerCase();
    var desc = page.d.toLowerCase();
    var total = 0;
    for (var i = 0; i < terms.length; i++) {
      var t = terms[i];
      var hit = 0;
      if (title.indexOf(t) === 0) hit += 60;
      else if (title.indexOf(t) > -1) hit += 40;
      if (desc.indexOf(t) > -1) hit += 12;
      if (page.k.indexOf(t) > -1) hit += 6;
      if (!hit) return 0; // every term must match somewhere
      total += hit;
    }
    return total;
  }

  function render(q) {
    if (!index) return;
    var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) { close(); return; }

    var hits = index
      .map(function (p) { return { p: p, s: score(p, terms) }; })
      .filter(function (x) { return x.s > 0; })
      .sort(function (a, b) { return b.s - a.s; })
      .slice(0, 8);

    if (!hits.length) {
      results.innerHTML = '<div class="empty">No matches. Try “install”, “remote”, “port 3773”…</div>';
    } else {
      results.innerHTML = hits.map(function (h) {
        return '<a href="' + h.p.u + '"><b>' + esc(h.p.t) + "</b><span>" + esc(h.p.d) + "</span></a>";
      }).join("");
    }
    selected = -1;
    results.classList.add("open");
  }

  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function close() {
    results.classList.remove("open");
    selected = -1;
  }

  var timer;
  input.addEventListener("input", function () {
    var q = input.value.trim();
    clearTimeout(timer);
    timer = setTimeout(function () {
      load().then(function () { render(q); });
    }, 90);
  });

  input.addEventListener("keydown", function (e) {
    var links = results.querySelectorAll("a");
    if (e.key === "Escape") { close(); input.blur(); return; }
    if (!links.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      selected += e.key === "ArrowDown" ? 1 : -1;
      if (selected < 0) selected = links.length - 1;
      if (selected >= links.length) selected = 0;
      links.forEach(function (a, i) { a.classList.toggle("sel", i === selected); });
    } else if (e.key === "Enter" && selected > -1) {
      e.preventDefault();
      window.location.href = links[selected].getAttribute("href");
    }
  });

  document.addEventListener("click", function (e) {
    if (!e.target.closest(".search-wrap")) close();
  });

  // "/" focuses search
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== input && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) {
      e.preventDefault();
      input.focus();
    }
  });
})();
