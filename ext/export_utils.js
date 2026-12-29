/**
 * Pure formatting helpers for TableSnap (CSV, TSV, JSON).
 * Zero network calls, zero external dependencies.
 */
(function (root) {
  function csvCell(val) {
    const s = String(val ?? "").replace(/\r?\n/g, " ").trim();
    if (/[",\n\r;]/.test(s)) {
      return '"' + s.replace(/"/g, '""') + '"';
    }
    return s;
  }

  function rowsToCsv(rows, includeBom = true) {
    const body = (rows || []).map((r) => r.map(csvCell).join(",")).join("\r\n");
    return (includeBom ? "\uFEFF" : "") + body;
  }

  function rowsToTsv(rows) {
    return (rows || [])
      .map((r) => r.map((v) => String(v ?? "").replace(/[\t\r\n]+/g, " ").trim()).join("\t"))
      .join("\n");
  }

  function rowsToJson(rows) {
    if (!rows || rows.length === 0) return "[]";
    if (rows.length === 1) return JSON.stringify(rows, null, 2);
    const headers = rows[0].map((h, i) => {
      const clean = String(h ?? "").trim();
      return clean || `col_${i + 1}`;
    });
    const objects = rows.slice(1).map((row) => {
      const obj = {};
      headers.forEach((h, i) => {
        obj[h] = row[i] !== undefined ? row[i] : "";
      });
      return obj;
    });
    return JSON.stringify(objects, null, 2);
  }

  const api = { csvCell, rowsToCsv, rowsToTsv, rowsToJson };
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    root.TableSnapUtils = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : window);
