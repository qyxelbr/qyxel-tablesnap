/* TableSnap popup controller — uses activeTab + scripting only (privacy-first). */

const statusEl = document.getElementById("status");
const listEl = document.getElementById("tableList");
const refreshBtn = document.getElementById("refreshBtn");
const bomToggle = document.getElementById("bomToggle");
const toastEl = document.getElementById("toast");

let activeTabId = null;
let toastTimer = null;

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("show"), 1800);
}

function downloadBlob(content, mime, filename) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/* Function injected into active tab to extract visible HTML tables */
function scrapeTablesInPage() {
  const tables = Array.from(document.querySelectorAll("table"));
  const out = [];
  tables.forEach((tbl, idx) => {
    const trs = Array.from(tbl.querySelectorAll("tr"));
    const rows = [];
    trs.forEach((tr) => {
      const cells = Array.from(tr.querySelectorAll("th, td")).map((c) =>
        (c.innerText || c.textContent || "").replace(/\s+/g, " ").trim()
      );
      if (cells.some((c) => c.length > 0)) rows.push(cells);
    });
    if (rows.length === 0) return;
    const cols = Math.max(...rows.map((r) => r.length));
    const caption = tbl.querySelector("caption")?.innerText?.trim() || "";
    out.push({
      index: idx,
      caption,
      rowCount: rows.length,
      colCount: cols,
      preview: rows[0].slice(0, 4).join(" | "),
      rows,
    });
  });
  return { title: document.title || "page", tables: out };
}

function highlightTableInPage(tableIndex, active) {
  const tables = Array.from(document.querySelectorAll("table"));
  tables.forEach((t, i) => {
    if (active && i === tableIndex) {
      t.dataset.tablesnapOldOutline = t.style.outline || "";
      t.style.outline = "3px solid #14532d";
      t.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } else if (t.dataset.tablesnapOldOutline !== undefined) {
      t.style.outline = t.dataset.tablesnapOldOutline;
      delete t.dataset.tablesnapOldOutline;
    }
  });
}

async function setHighlight(index, active) {
  if (!activeTabId) return;
  try {
    await chrome.scripting.executeScript({
      target: { tabId: activeTabId },
      func: highlightTableInPage,
      args: [index, active],
    });
  } catch (_) {}
}

function safeSlug(str) {
  return (str || "table")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 40) || "table";
}

function renderTables(pageTitle, tables) {
  listEl.innerHTML = "";
  if (!tables || tables.length === 0) {
    statusEl.textContent = "No HTML tables found on this page.";
    const empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = "Open any webpage with a data table (Wikipedia, finance, dashboards, reports) and click TableSnap to export it in 1 click.";
    listEl.appendChild(empty);
    return;
  }

  statusEl.textContent = `Found ${tables.length} ${tables.length === 1 ? "table" : "tables"} on this page:`;
  const slug = safeSlug(pageTitle);

  tables.forEach((t, displayIdx) => {
    const card = document.createElement("div");
    card.className = "card";
    card.addEventListener("mouseenter", () => setHighlight(t.index, true));
    card.addEventListener("mouseleave", () => setHighlight(t.index, false));

    const label = t.caption ? t.caption.slice(0, 32) : `Table #${displayIdx + 1}`;
    card.innerHTML = `
      <div class="card-top">
        <div class="card-title"></div>
        <span class="badge">${t.rowCount} × ${t.colCount}</span>
      </div>
      <div class="preview"></div>
      <div class="actions">
        <button class="btn primary" data-act="csv">CSV</button>
        <button class="btn" data-act="copy">Copy Sheets</button>
        <button class="btn" data-act="json">JSON</button>
      </div>
    `;
    card.querySelector(".card-title").textContent = label;
    card.querySelector(".preview").textContent = t.preview || "(empty header)";

    card.querySelector('[data-act="csv"]').addEventListener("click", () => {
      const csv = TableSnapUtils.rowsToCsv(t.rows, bomToggle.checked);
      downloadBlob(csv, "text/csv;charset=utf-8", `${slug}-table-${displayIdx + 1}.csv`);
      showToast("Downloaded CSV ✓");
    });

    card.querySelector('[data-act="copy"]').addEventListener("click", async () => {
      const tsv = TableSnapUtils.rowsToTsv(t.rows);
      try {
        await navigator.clipboard.writeText(tsv);
        showToast("Copied for Sheets / Excel ✓");
      } catch (_) {
        showToast("Clipboard permission denied");
      }
    });

    card.querySelector('[data-act="json"]').addEventListener("click", () => {
      const js = TableSnapUtils.rowsToJson(t.rows);
      downloadBlob(js, "application/json;charset=utf-8", `${slug}-table-${displayIdx + 1}.json`);
      showToast("Downloaded JSON ✓");
    });

    listEl.appendChild(card);
  });
}

async function scanActiveTab() {
  statusEl.textContent = "Scanning active tab…";
  listEl.innerHTML = "";
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab || !tab.id || !/^https?:\/\//i.test(tab.url || "")) {
      statusEl.textContent = "Cannot scan internal browser pages.";
      const empty = document.createElement("div");
      empty.className = "empty";
      empty.textContent = "Navigate to any regular http:// or https:// webpage containing a table, then reopen TableSnap.";
      listEl.appendChild(empty);
      return;
    }
    activeTabId = tab.id;
    const [{ result }] = await chrome.scripting.executeScript({
      target: { tabId: activeTabId },
      func: scrapeTablesInPage,
    });
    renderTables(result?.title, result?.tables || []);
  } catch (err) {
    statusEl.textContent = "Unable to inspect this tab.";
  }
}

refreshBtn.addEventListener("click", scanActiveTab);
window.addEventListener("unload", () => setHighlight(-1, false));
scanActiveTab();
