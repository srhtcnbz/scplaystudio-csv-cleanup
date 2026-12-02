// UI wiring for the demo page. My own demo project by scplaystudio.
(function () {
  function render(table, columns, rows) {
    table.textContent = "";
    var thead = table.createTHead().insertRow();
    columns.forEach(function (c) { var th = document.createElement("th"); th.textContent = c; thead.appendChild(th); });
    var tbody = table.createTBody();
    rows.forEach(function (r) {
      var tr = tbody.insertRow();
      columns.forEach(function (_, i) { tr.insertCell().textContent = r[i] == null ? "" : r[i]; });
    });
  }

  // Before: raw parsed rows, shown unmodified (blank rows included).
  var raw = CsvCleanup.parseCsv(window.SAMPLE_MESSY_CSV);
  var rawHeader = raw[0].map(function (h) { return h.replace(/﻿/g, ""); });
  render(document.getElementById("before"), rawHeader, raw.slice(1).map(function (r) {
    return r.map(function (c) { return c.replace(/ /g, "·"); }); // show spaces as dots
  }));

  var res = CsvCleanup.cleanRows(raw);
  render(document.getElementById("after"), res.columns, res.rows.map(function (r) {
    return res.columns.map(function (c) { return r[c]; });
  }));
  document.getElementById("after-note").textContent =
    (raw.length - 1) + " input rows → " + res.rows.length + " cleaned rows (empty rows and duplicates removed). In the before table, · marks a space.";

  var download = document.getElementById("download"), lastCsv = "";
  document.getElementById("file").addEventListener("change", function (e) {
    var f = e.target.files[0];
    if (!f) return;
    f.text().then(function (text) {
      var r = CsvCleanup.cleanRows(CsvCleanup.parseCsv(text));
      render(document.getElementById("custom"), r.columns, r.rows.map(function (row) {
        return r.columns.map(function (c) { return row[c]; });
      }));
      lastCsv = CsvCleanup.toCsv(r.columns, r.rows);
      download.hidden = false;
    });
  });
  download.addEventListener("click", function () {
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([lastCsv], { type: "text/csv" }));
    a.download = "cleaned.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });
})();
