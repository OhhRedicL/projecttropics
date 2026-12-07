/* =========================================================
   PENAL CODE PAGE
   Renders window.PT_PENAL (built from the CAD CSV by
   tools/build_penal_code.py) with search and class filters.
   ========================================================= */
(function () {
  "use strict";
  var data = window.PT_PENAL;
  var content = document.getElementById("pc-content");
  if (!data || !content) return;

  var money = function (n) { return n ? "$" + n.toLocaleString("en-US") : "&ndash;"; };
  var mins = function (n) { return n ? n + " min" : "&ndash;"; };
  var pts = function (n) { return n ? String(n) : "&ndash;"; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var pad = function (n) { return n < 10 ? "0" + n : String(n); };

  var total = 0, counts = { Felony: 0, Misdemeanor: 0, Infraction: 0 };
  data.chapters.forEach(function (ch) {
    ch.charges.forEach(function (c) { total++; if (counts[c.severity] !== undefined) counts[c.severity]++; });
  });
  document.getElementById("pc-total").textContent = total + " charges";
  if (data.updated) document.getElementById("pc-updated").textContent = "Updated " + data.updated;
  document.querySelectorAll(".pc-filter").forEach(function (b) {
    var n = counts[b.getAttribute("data-sev")];
    var span = b.querySelector(".pc-count");
    if (span && n !== undefined) span.textContent = n;
  });

  document.getElementById("pc-chapters").innerHTML = data.chapters.map(function (ch) {
    return '<a href="#ch-' + ch.num + '"><span class="pc-ch-num">' + pad(ch.num) + "</span>" + esc(ch.title) + "</a>";
  }).join("");

  content.innerHTML = data.chapters.map(function (ch) {
    return '<div class="rule-group pc-chapter" id="ch-' + ch.num + '">' +
      '<h2><span class="num">' + pad(ch.num) + "</span>" + esc(ch.title) + "</h2>" +
      '<table class="pc-table"><thead><tr><th scope="col">Code</th><th scope="col">Charge</th><th scope="col">Class</th><th scope="col" class="r">Fine</th><th scope="col" class="r">Jail</th><th scope="col" class="r">Points</th></tr></thead><tbody>' +
      ch.charges.map(function (c) {
        var sev = c.severity.toLowerCase();
        return '<tr data-sev="' + esc(c.severity) + '" data-search="' + esc((c.code + " " + c.name).toLowerCase()) + '">' +
          '<td class="pc-code" data-label="Code">' + esc(c.code) + "</td>" +
          '<td class="pc-name" data-label="Charge">' + esc(c.name) + "</td>" +
          '<td data-label="Class"><span class="sev sev-' + sev + '">' + esc(c.severity) + "</span></td>" +
          '<td class="r pc-num" data-label="Fine">' + money(c.fine) + "</td>" +
          '<td class="r pc-num" data-label="Jail">' + mins(c.jail) + "</td>" +
          '<td class="r pc-num" data-label="Points">' + pts(c.points) + "</td>" +
          "</tr>";
      }).join("") +
      "</tbody></table></div>";
  }).join("");

  var search = document.getElementById("pc-search");
  var empty = document.getElementById("pc-empty");
  var sevFilter = "all";
  function apply() {
    var q = search.value.trim().toLowerCase();
    var any = false;
    content.querySelectorAll(".pc-chapter").forEach(function (g) {
      var shown = 0;
      g.querySelectorAll("tbody tr").forEach(function (tr) {
        var ok = (sevFilter === "all" || tr.getAttribute("data-sev") === sevFilter) &&
          (!q || tr.getAttribute("data-search").indexOf(q) > -1);
        tr.hidden = !ok;
        if (ok) shown++;
      });
      g.hidden = shown === 0;
      var link = document.querySelector('#pc-chapters a[href="#' + g.id + '"]');
      if (link) link.hidden = shown === 0;
      if (shown) any = true;
    });
    empty.style.display = any ? "none" : "block";
  }
  search.addEventListener("input", apply);
  document.querySelectorAll(".pc-filter").forEach(function (b) {
    b.addEventListener("click", function () {
      sevFilter = b.getAttribute("data-sev");
      document.querySelectorAll(".pc-filter").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
      apply();
    });
  });
  document.querySelector(".pc-print").addEventListener("click", function () { window.print(); });
})();
