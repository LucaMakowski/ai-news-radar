/* Trading News Radar — frontend for latest-trading.json */

const DATA_URL = "data/latest-trading.json";

const TOPIC_CONFIG = {
  all: { label: "All", emoji: "" },
  prediction_market: { label: "Prediction Markets", emoji: "🎯" },
  earnings: { label: "Earnings", emoji: "📊" },
  macro_event: { label: "Macro", emoji: "🏛️" },
  ceo_event: { label: "CEO Events", emoji: "👤" },
  merger_acquisition: { label: "M&A / IPO", emoji: "🤝" },
  regulatory: { label: "Regulatory", emoji: "⚖️" },
  market_move: { label: "Market Moves", emoji: "📉" },
  crypto_market: { label: "Crypto", emoji: "₿" },
  general_markets: { label: "General", emoji: "📰" },
};

const TRUSTED_SOURCES = new Set([
  "reuters", "cnbc", "marketwatch", "sec_edgar", "bloomberg",
  "wsj", "ft", "benzinga", "seekingalpha", "theblock",
  "coindesk", "cointelegraph", "yahoo_finance",
]);

const state = {
  allItems: [],
  filteredItems: [],
  topic: "all",
  query: "",
  source: "",
  labelCounts: {},
  generatedAt: null,
  statusDot: document.getElementById("statusDot"),
};

function fmtRelTime(isoStr) {
  if (!isoStr) return "";
  const d = new Date(isoStr);
  if (Number.isNaN(d.getTime())) return "";
  const diff = Date.now() - d.getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return `${days}d ago`;
}

function fmtAbsTime(isoStr) {
  if (!isoStr) return "";
  const d = new Date(isoStr);
  if (Number.isNaN(d.getTime())) return "";
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(d);
}

function scoreColor(score) {
  if (score >= 0.85) return "#3fb950";
  if (score >= 0.70) return "#d29922";
  return "#8b949e";
}

function renderBadge(label) {
  const cfg = TOPIC_CONFIG[label];
  const text = cfg ? (cfg.emoji ? `${cfg.emoji} ${cfg.label}` : cfg.label) : label;
  return `<span class="badge badge-${label}">${text}</span>`;
}

function renderSourceChip(siteId, source) {
  const trusted = TRUSTED_SOURCES.has(siteId);
  const cls = trusted ? "source-chip trusted" : "source-chip";
  return `<span class="${cls}">${escHtml(source || siteId)}</span>`;
}

function escHtml(s) {
  return (s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function buildCard(item) {
  const label = item.trading_label || "general_markets";
  const score = item.trading_score || 0;
  const siteId = item.site_id || "";
  const source = item.source || item.site_name || siteId;
  const ts = item.published_at || item.first_seen_at || item.last_seen_at || "";
  const relTime = fmtRelTime(ts);
  const absTime = fmtAbsTime(ts);
  const signals = (item.trading_signals || []).slice(0, 5);

  const signalHtml = signals.length
    ? `<div class="card-signals">${signals.map(s => `<span class="signal-tag">${escHtml(s)}</span>`).join("")}</div>`
    : "";

  const scoreHtml = `<span class="score-bar"><span class="score-dot" style="background:${scoreColor(score)}"></span>${Math.round(score * 100)}%</span>`;

  return `
    <article class="news-card">
      <div class="card-meta">
        ${renderBadge(label)}
        ${renderSourceChip(siteId, source)}
        ${scoreHtml}
        <time class="card-time" title="${escHtml(absTime)}">${escHtml(relTime || absTime)}</time>
      </div>
      <a class="card-title" href="${escHtml(item.url || "#")}" target="_blank" rel="noopener noreferrer">${escHtml(item.title || "(no title)")}</a>
      ${signalHtml}
    </article>`;
}

function applyFilters() {
  const q = state.query.toLowerCase();
  const topic = state.topic;
  const source = state.source;

  state.filteredItems = state.allItems.filter(item => {
    if (topic !== "all" && item.trading_label !== topic) return false;
    if (source && item.site_id !== source) return false;
    if (q) {
      const haystack = `${item.title} ${item.source} ${item.site_name} ${(item.trading_signals || []).join(" ")}`.toLowerCase();
      if (!haystack.includes(q)) return false;
    }
    return true;
  });
}

function render() {
  applyFilters();
  const list = document.getElementById("newsList");
  const resultCount = document.getElementById("resultCount");

  resultCount.innerHTML = `<strong>${state.filteredItems.length}</strong> items`;

  if (!state.filteredItems.length) {
    list.innerHTML = `
      <div class="empty-state">
        <svg width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" style="opacity:0.4">
          <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <p>No items match your filters.</p>
      </div>`;
    return;
  }

  list.innerHTML = state.filteredItems.map(buildCard).join("");
}

function buildTopicTabs() {
  const container = document.getElementById("topicTabs");
  const counts = { all: state.allItems.length, ...state.labelCounts };

  container.innerHTML = Object.entries(TOPIC_CONFIG)
    .map(([key, cfg]) => {
      const cnt = counts[key] || 0;
      if (key !== "all" && cnt === 0) return "";
      const active = state.topic === key ? "active" : "";
      const label = cfg.emoji ? `${cfg.emoji} ${cfg.label}` : cfg.label;
      return `<button class="topic-btn ${active}" data-topic="${key}">${label} <span class="count">${cnt}</span></button>`;
    })
    .join("");

  container.querySelectorAll(".topic-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      state.topic = btn.dataset.topic;
      container.querySelectorAll(".topic-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      render();
    });
  });
}

function buildSourceSelect() {
  const sel = document.getElementById("sourceSelect");
  const sites = {};
  for (const item of state.allItems) {
    if (item.site_id) sites[item.site_id] = item.site_name || item.site_id;
  }
  const sorted = Object.entries(sites).sort(([, a], [, b]) => a.localeCompare(b));
  sorted.forEach(([id, name]) => {
    const opt = document.createElement("option");
    opt.value = id;
    opt.textContent = name;
    sel.appendChild(opt);
  });
  sel.addEventListener("change", () => {
    state.source = sel.value;
    render();
  });
}

function buildStats(payload) {
  const statsRow = document.getElementById("statsRow");
  const chips = [
    ["Items", payload.total_items],
    ["Sources", payload.site_count],
    ["Window", `${payload.window_hours}h`],
  ];
  statsRow.innerHTML = chips
    .map(([k, v]) => `<span class="stat-chip"><strong>${v}</strong> ${k}</span>`)
    .join("");
}

function buildSourceStatus(payload) {
  const statuses = payload.trading_source_statuses || [];
  if (!statuses.length) return;

  const wrap = document.getElementById("sourceStatusWrap");
  const list = document.getElementById("sourceStatusList");
  const head = document.getElementById("sourceStatusHead");
  const toggle = document.getElementById("sourceStatusToggle");
  wrap.style.display = "";

  list.innerHTML = statuses.map(s => {
    const ok = s.ok && !s.error;
    const cls = ok ? "source-ok" : "source-err";
    const icon = ok ? "✓" : "✗";
    return `<div class="source-row">
      <span class="${cls}">${icon}</span>
      <span>${escHtml(s.site_name || s.site_id)}</span>
      <span style="color:var(--text-dim)">${s.item_count || 0} items</span>
      ${s.error ? `<span style="color:var(--red);font-size:10px">${escHtml(s.error.slice(0, 80))}</span>` : ""}
    </div>`;
  }).join("");

  let open = false;
  head.addEventListener("click", () => {
    open = !open;
    list.style.display = open ? "" : "none";
    toggle.textContent = open ? "▾ hide" : "▸ show";
  });
}

async function init() {
  try {
    const resp = await fetch(DATA_URL);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const payload = await resp.json();

    state.allItems = payload.items || [];
    state.labelCounts = payload.label_counts || {};
    state.generatedAt = payload.generated_at || null;

    // Update header
    const updatedAt = document.getElementById("updatedAt");
    if (state.generatedAt) {
      updatedAt.textContent = `Updated ${fmtRelTime(state.generatedAt)} · ${fmtAbsTime(state.generatedAt)}`;
    }
    state.statusDot.style.display = state.allItems.length ? "" : "none";

    buildStats(payload);
    buildTopicTabs();
    buildSourceSelect();
    buildSourceStatus(payload);
    render();

    // Search
    document.getElementById("searchInput").addEventListener("input", e => {
      state.query = e.target.value.trim();
      render();
    });

  } catch (err) {
    document.getElementById("newsList").innerHTML = `
      <div class="empty-state">
        <p>Could not load trading data.</p>
        <p>${escHtml(String(err))}</p>
      </div>`;
    document.getElementById("updatedAt").textContent = "Error loading data";
    console.error("Trading news load error:", err);
  }
}

document.addEventListener("DOMContentLoaded", init);
