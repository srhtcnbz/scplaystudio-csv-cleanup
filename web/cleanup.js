// JavaScript port of csv_cleanup.py (same rules). My own demo project by scplaystudio.
(function () {
  var OUTPUT_COLUMNS = ["order_id", "order_date", "customer_name", "email", "city", "item", "quantity", "amount"];
  var ALIASES = { e_mail: "email", email_address: "email", qty: "quantity", customer: "customer_name",
    name: "customer_name", date: "order_date", orderid: "order_id", id: "order_id" };
  var MONTHS = { jan:1, feb:2, mar:3, apr:4, may:5, jun:6, jul:7, aug:8, sep:9, oct:10, nov:11, dec:12 };

  // Minimal RFC-4180-style parser (quotes, escaped quotes, CRLF).
  function parseCsv(text) {
    var rows = [], row = [], cell = "", inQ = false, i = 0, c;
    if (text.charCodeAt(0) === 0xFEFF) text = text.slice(1);
    for (; i < text.length; i++) {
      c = text[i];
      if (inQ) {
        if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else inQ = false; }
        else cell += c;
      } else if (c === '"') inQ = true;
      else if (c === ",") { row.push(cell); cell = ""; }
      else if (c === "\n" || c === "\r") {
        if (c === "\r" && text[i + 1] === "\n") i++;
        row.push(cell); rows.push(row); row = []; cell = "";
      } else cell += c;
    }
    if (cell !== "" || row.length) { row.push(cell); rows.push(row); }
    return rows;
  }

  function toCsv(columns, rows) {
    function esc(v) { return /[",\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
    return [columns.map(esc).join(",")].concat(rows.map(function (r) {
      return columns.map(function (c) { return esc(r[c]); }).join(",");
    })).join("\n") + "\n";
  }

  function normalizeHeader(h) {
    h = h.replace(/﻿/g, "").trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
    return ALIASES[h] || h;
  }
  function collapse(v) { return v.replace(/\s+/g, " ").trim(); }
  function titleCase(v) {
    return v.replace(/\p{L}+/gu, function (w) { return w.charAt(0).toUpperCase() + w.slice(1).toLowerCase(); });
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function validIso(y, m, d) {
    var dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d
      ? y + "-" + pad(m) + "-" + pad(d) : null;
  }
  function normalizeDate(v) {
    v = collapse(v);
    var m, r;
    if ((m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(v))) r = validIso(+m[1], +m[2], +m[3]);
    else if ((m = /^(\d{1,2})\/(\d{1,2})\/(\d{4}|\d{2})$/.exec(v))) {
      var y = +m[3]; if (m[3].length === 2) y += y < 69 ? 2000 : 1900; // same pivot as Python %y
      r = validIso(y, +m[1], +m[2]);
    } else if ((m = /^(\d{1,2}) ([A-Za-z]+),? (\d{4})$/.exec(v)) && MONTHS[m[2].slice(0, 3).toLowerCase()]) {
      r = validIso(+m[3], MONTHS[m[2].slice(0, 3).toLowerCase()], +m[1]);
    } else if ((m = /^([A-Za-z]+) (\d{1,2}), (\d{4})$/.exec(v)) && MONTHS[m[1].slice(0, 3).toLowerCase()]) {
      r = validIso(+m[3], MONTHS[m[1].slice(0, 3).toLowerCase()], +m[2]);
    }
    return r || v;
  }

  function cleanRows(rows) {
    if (!rows.length) return { columns: OUTPUT_COLUMNS.slice(), rows: [] };
    var header = rows[0].map(normalizeHeader);
    var columns = OUTPUT_COLUMNS.slice();
    header.forEach(function (h) { if (h && columns.indexOf(h) < 0) columns.push(h); });
    var seen = {}, out = [];
    rows.slice(1).forEach(function (raw) {
      if (!raw.some(function (c) { return c.trim() !== ""; })) return;
      var row = {};
      header.forEach(function (h, i) {
        if (h && i < raw.length && !(h in row)) row[h] = raw[i].trim();
      });
      ["customer_name", "city"].forEach(function (k) { if (k in row) row[k] = titleCase(collapse(row[k])); });
      if ("email" in row) row.email = row.email.toLowerCase();
      if (row.order_date) row.order_date = normalizeDate(row.order_date);
      var full = {};
      columns.forEach(function (c) { full[c] = row[c] || ""; });
      var key = JSON.stringify(columns.map(function (c) { return full[c]; }));
      if (seen[key]) return;
      seen[key] = true;
      out.push(full);
    });
    return { columns: columns, rows: out };
  }

  window.CsvCleanup = { parseCsv: parseCsv, toCsv: toCsv, cleanRows: cleanRows, normalizeDate: normalizeDate };
})();
