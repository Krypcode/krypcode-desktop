/**
 * Krypcode Desktop — UI Logic
 * Tabs: Generate, Builder, Translate + Thread sidebar
 */

// ══════════════════════════════════════════════
// Globals
// ══════════════════════════════════════════════

const CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
let currentGenMap = null;
let currentBuilderMap = null;

// ══════════════════════════════════════════════
// THREAD
// ══════════════════════════════════════════════

const thread = [];  // Array of { id, time, text }

// renderThread() takes the empty-state element out of the list while there are
// entries, so keep a reference to it: looking it up again would find nothing.
const threadEmpty = document.getElementById("thread-empty");

function formatTime(date) {
  return date.toLocaleTimeString(currentLanguage, { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

function addToThread(encryptedText) {
  const entry = {
    id: Date.now(),          // unique stable ID across sessions
    num: thread.length + 1,  // display number
    time: formatTime(new Date()),
    text: encryptedText,
  };
  thread.push(entry);
  renderThread();
  persistThread();
}

function renderThread() {
  const list = document.getElementById("thread-list");
  const count = document.getElementById("thread-count");
  const saveBtn = document.getElementById("thread-save-btn");
  const clearBtn = document.getElementById("thread-clear-btn");

  count.textContent = thread.length;

  if (thread.length === 0) {
    threadEmpty.style.display = "";
    list.innerHTML = "";
    list.appendChild(threadEmpty);
    saveBtn.disabled = true;
    clearBtn.disabled = true;
    return;
  }

  threadEmpty.style.display = "none";
  saveBtn.disabled = false;
  clearBtn.disabled = false;

  // Rebuild list (newest first)
  list.innerHTML = "";
  [...thread].reverse().forEach((entry) => {
    const el = document.createElement("div");
    el.className = "thread-entry";
    el.dataset.id = entry.id;

    const isLong = entry.text.length > 120;
    const displayText = isLong ? entry.text.slice(0, 120) + "…" : entry.text;

    el.innerHTML = `
      <div class="thread-entry-meta">
        <span class="thread-entry-num">#${entry.num}</span>
        <span class="thread-entry-time">${entry.time}</span>
      </div>
      <div class="thread-entry-text" id="ttext-${entry.id}">${displayText}</div>
      <div class="thread-entry-actions">
        <button class="btn btn-tertiary" data-i18n="btn.copy" onclick="copyThreadEntry(${entry.id})">${t("btn.copy")}</button>
        ${isLong ? `<button class="btn btn-tertiary" data-i18n="thread.expand" onclick="expandThreadEntry(${entry.id})">${t("thread.expand")}</button>` : ""}
        <button class="btn btn-tertiary" onclick="deleteThreadEntry(${entry.id})" style="color:#6b7280">✕</button>
      </div>
    `;
    list.appendChild(el);
  });
}

function persistThread() {
  window.pywebview.api.persist_thread(JSON.stringify(thread));
}

async function loadThread() {
  const json = await window.pywebview.api.load_thread();
  const saved = JSON.parse(json);
  if (saved && saved.length > 0) {
    thread.push(...saved);
    renderThread();
  }
}

function copyThreadEntry(id) {
  const entry = thread.find((e) => e.id === id);
  if (entry) navigator.clipboard.writeText(entry.text);
}

function expandThreadEntry(id) {
  const entry = thread.find((e) => e.id === id);
  if (!entry) return;
  const textEl = document.getElementById(`ttext-${id}`);
  const btn = textEl.nextElementSibling.querySelector("button:nth-child(2)");
  if (textEl.classList.contains("expanded")) {
    textEl.textContent = entry.text.slice(0, 120) + "…";
    textEl.classList.remove("expanded");
    if (btn) setText(btn, "thread.expand");
  } else {
    textEl.textContent = entry.text;
    textEl.classList.add("expanded");
    if (btn) setText(btn, "thread.collapse");
  }
}

function deleteThreadEntry(id) {
  const idx = thread.findIndex((e) => e.id === id);
  if (idx !== -1) {
    thread.splice(idx, 1);
    // Renumber display nums
    thread.forEach((e, i) => { e.num = i + 1; });
    renderThread();
    persistThread();
  }
}

// Save entire thread as plain text file
document.getElementById("thread-save-btn").addEventListener("click", async () => {
  if (thread.length === 0) return;
  const lines = thread.map((e) => `[${e.id}] ${e.time}\n${e.text}`).join("\n\n---\n\n");
  await window.pywebview.api.save_thread(lines);
});

document.getElementById("thread-clear-btn").addEventListener("click", () => {
  if (thread.length === 0) return;
  const confirmed = window.confirm(
    t(thread.length === 1 ? "thread.confirmClear.one" : "thread.confirmClear", { n: thread.length })
  );
  if (!confirmed) return;
  thread.length = 0;
  renderThread();
  persistThread();
});

// ══════════════════════════════════════════════
// Tab Navigation
// ══════════════════════════════════════════════

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  });
});

// ══════════════════════════════════════════════
// Utility
// ══════════════════════════════════════════════

function renderCipherGrid(containerId, map) {
  const container = document.getElementById(containerId);
  container.innerHTML = "";
  for (const [char, code] of Object.entries(map)) {
    const cell = document.createElement("div");
    cell.className = "cipher-cell";
    cell.innerHTML =
      `<span class="cipher-char">${char}</span>` +
      `<span class="cipher-arrow">→</span>` +
      `<span class="cipher-code">${code}</span>`;
    container.appendChild(cell);
  }
}

function copyToClipboard(text, btnId) {
  const showSuccess = () => {
    const btn = document.getElementById(btnId);
    setText(btn, "btn.copied");
    btn.classList.add("copied");
    setTimeout(() => { setText(btn, "btn.copy"); btn.classList.remove("copied"); }, 1500);
  };

  // Primary: Clipboard API (may fail on file:// contexts)
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(showSuccess).catch(() => fallbackCopy(text, showSuccess));
  } else {
    fallbackCopy(text, showSuccess);
  }
}

// Messages may hold only English letters, digits and basic punctuation, the
// same rule as the web app. Any other character (Korean, accented letters...)
// has no code in a Cipher Map and would stay readable in the encrypted text,
// so it is removed as it is typed or pasted.
const ENGLISH_ONLY = /^[a-zA-Z0-9\s.,!?;:'"()\-]*$/;
const NOT_ENGLISH = /[^a-zA-Z0-9\s.,!?;:'"()\-]/g;

function keepEnglishOnly(textareaId, msgId) {
  const textarea = document.getElementById(textareaId);
  const msg = document.getElementById(msgId);
  let hideTimer = null;
  textarea.addEventListener("input", () => {
    if (ENGLISH_ONLY.test(textarea.value)) return;
    textarea.value = textarea.value.replace(NOT_ENGLISH, "");
    setText(msg, "msg.englishOnly");
    msg.className = "validation-msg error";
    clearTimeout(hideTimer);
    hideTimer = setTimeout(() => { msg.className = "validation-msg"; }, 3000);
  });
}

function fallbackCopy(text, onSuccess) {
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed";
  ta.style.left = "-9999px";
  document.body.appendChild(ta);
  ta.select();
  try {
    document.execCommand("copy");
    onSuccess();
  } catch { /* silent fail */ }
  document.body.removeChild(ta);
}

// ══════════════════════════════════════════════
// GENERATE TAB
// ══════════════════════════════════════════════

document.getElementById("gen-new-btn").addEventListener("click", async () => {
  const json = await window.pywebview.api.generate_map();
  currentGenMap = JSON.parse(json);

  document.getElementById("gen-empty").style.display = "none";
  document.getElementById("gen-map-display").style.display = "";
  document.getElementById("gen-encrypt-section").style.display = "";
  document.getElementById("gen-save-svg-btn").disabled = false;
  document.getElementById("gen-save-json-btn").disabled = false;
  document.getElementById("gen-result").style.display = "none";
  document.getElementById("gen-plaintext").value = "";

  renderCipherGrid("gen-cipher-grid", currentGenMap);
});

document.getElementById("gen-save-svg-btn").addEventListener("click", async () => {
  if (currentGenMap) await window.pywebview.api.save_svg(JSON.stringify(currentGenMap));
});

document.getElementById("gen-save-json-btn").addEventListener("click", async () => {
  if (currentGenMap) await window.pywebview.api.save_json(JSON.stringify(currentGenMap));
});

keepEnglishOnly("gen-plaintext", "gen-plaintext-msg");

document.getElementById("gen-encrypt-btn").addEventListener("click", async () => {
  const text = document.getElementById("gen-plaintext").value.trim();
  if (!text || !currentGenMap) return;

  const encoded = await window.pywebview.api.encode_text(text, JSON.stringify(currentGenMap));
  document.getElementById("gen-encrypted-output").textContent = encoded;
  document.getElementById("gen-result").style.display = "";
});

document.getElementById("gen-copy-btn").addEventListener("click", () => {
  copyToClipboard(document.getElementById("gen-encrypted-output").textContent, "gen-copy-btn");
});

document.getElementById("gen-add-thread-btn").addEventListener("click", () => {
  const text = document.getElementById("gen-encrypted-output").textContent;
  if (text) addToThread(text);
});

// ══════════════════════════════════════════════
// BUILDER TAB
// ══════════════════════════════════════════════

function initBuilderGrid() {
  const grid = document.getElementById("cb-grid");
  grid.innerHTML = "";
  for (const char of CHARS) {
    const cell = document.createElement("div");
    cell.className = "builder-cell";
    cell.dataset.char = char;
    cell.innerHTML =
      `<span class="builder-char">${char}</span>` +
      `<input type="text" class="builder-input" data-char="${char}" maxlength="4" ` +
      `placeholder="${t("cb.code")}" data-i18n-placeholder="cb.code" />`;
    grid.appendChild(cell);
  }
  grid.addEventListener("input", (e) => {
    if (e.target.classList.contains("builder-input")) {
      e.target.value = e.target.value.toLowerCase().replace(/[^a-z0-9]/g, "");
      validateBuilder();
    }
  });
}

function validateBuilder() {
  const inputs = document.querySelectorAll(".builder-input");
  const cells = [];  // { code, cell } for every well-formed code
  let allFilled = true;

  document.querySelectorAll(".builder-cell").forEach((c) => c.classList.remove("duplicate", "invalid"));

  inputs.forEach((input) => {
    const code = input.value.trim();
    if (!code) { allFilled = false; return; }
    if (!/^[a-z0-9]{2,4}$/.test(code)) {
      input.closest(".builder-cell").classList.add("invalid");
      allFilled = false; return;
    }
    cells.push({ code, cell: input.closest(".builder-cell") });
  });

  // Codes must be unique and must not start with another code (e.g. ab and
  // abc), otherwise the message cannot be decoded reliably.
  let hasDups = false;
  let hasPrefixes = false;
  for (let i = 0; i < cells.length; i++) {
    for (let j = i + 1; j < cells.length; j++) {
      const a = cells[i].code;
      const b = cells[j].code;
      if (a === b) hasDups = true;
      else if (a.startsWith(b) || b.startsWith(a)) hasPrefixes = true;
      else continue;
      cells[i].cell.classList.add("duplicate");
      cells[j].cell.classList.add("duplicate");
    }
  }

  const msg = document.getElementById("cb-validation");
  if (hasDups) {
    setText(msg, "cb.duplicate");
    msg.className = "validation-msg error";
  } else if (hasPrefixes) {
    setText(msg, "cb.prefix");
    msg.className = "validation-msg error";
  } else if (!allFilled) {
    const filled = [...inputs].filter((i) => i.value.trim()).length;
    setText(msg, "cb.count", { filled });
    msg.className = "validation-msg info";
  } else {
    setText(msg, "cb.valid");
    msg.className = "validation-msg valid";
  }

  const btn = document.getElementById("cb-proceed-btn");
  if (allFilled && !hasDups && !hasPrefixes) btn.classList.remove("btn-inactive");
  else btn.classList.add("btn-inactive");
}

// Random codes come from the Python side (app/cipher.py), the same
// secure, prefix-free generator the Generate tab uses.
document.getElementById("cb-random-fill").addEventListener("click", async () => {
  const inputs = [...document.querySelectorAll(".builder-input")];
  const used = inputs.map((i) => i.value.trim()).filter(Boolean);
  const empty = inputs.filter((i) => !i.value.trim());
  if (empty.length === 0) return;
  const codes = JSON.parse(await window.pywebview.api.random_codes(JSON.stringify(used), empty.length));
  if (!Array.isArray(codes)) return;
  empty.forEach((input, n) => { input.value = codes[n]; });
  validateBuilder();
});

document.getElementById("cb-random-all").addEventListener("click", async () => {
  const map = JSON.parse(await window.pywebview.api.generate_map());
  if (map.error) return;
  document.querySelectorAll(".builder-input").forEach((input) => {
    input.value = map[input.dataset.char];
  });
  validateBuilder();
});

document.getElementById("cb-reset").addEventListener("click", () => {
  document.querySelectorAll(".builder-input").forEach((i) => (i.value = ""));
  document.querySelectorAll(".builder-cell").forEach((c) => c.classList.remove("duplicate", "invalid"));
  document.getElementById("cb-validation").className = "validation-msg";
  document.getElementById("cb-proceed-btn").classList.add("btn-inactive");
});

document.getElementById("cb-proceed-btn").addEventListener("click", () => {
  if (document.getElementById("cb-proceed-btn").classList.contains("btn-inactive")) return;
  currentBuilderMap = {};
  document.querySelectorAll(".builder-input").forEach((input) => {
    currentBuilderMap[input.dataset.char] = input.value.trim().toLowerCase();
  });
  document.getElementById("cb-encrypt-section").style.display = "";
  document.getElementById("cb-result").style.display = "none";
  document.getElementById("cb-plaintext").value = "";
  document.getElementById("cb-plaintext").focus();
});

document.getElementById("cb-back-btn").addEventListener("click", () => {
  document.getElementById("cb-encrypt-section").style.display = "none";
});

keepEnglishOnly("cb-plaintext", "cb-plaintext-msg");

document.getElementById("cb-encrypt-btn").addEventListener("click", async () => {
  const text = document.getElementById("cb-plaintext").value.trim();
  if (!text || !currentBuilderMap) return;
  const encoded = await window.pywebview.api.encode_text(text, JSON.stringify(currentBuilderMap));
  document.getElementById("cb-encrypted-output").textContent = encoded;
  document.getElementById("cb-result").style.display = "";
});

document.getElementById("cb-save-svg-btn").addEventListener("click", async () => {
  if (currentBuilderMap) await window.pywebview.api.save_svg(JSON.stringify(currentBuilderMap));
});

document.getElementById("cb-save-json-btn").addEventListener("click", async () => {
  if (currentBuilderMap) await window.pywebview.api.save_json(JSON.stringify(currentBuilderMap));
});

document.getElementById("cb-copy-btn").addEventListener("click", () => {
  copyToClipboard(document.getElementById("cb-encrypted-output").textContent, "cb-copy-btn");
});

document.getElementById("cb-add-thread-btn").addEventListener("click", () => {
  const text = document.getElementById("cb-encrypted-output").textContent;
  if (text) addToThread(text);
});

// ══════════════════════════════════════════════
// TRANSLATE TAB
// ══════════════════════════════════════════════

let translateMap = null;

function updateTranslateStatus() {
  const hasMap = translateMap && Object.keys(translateMap).length > 0;
  const hasText = document.getElementById("tr-encoded-input").value.trim().length > 0;
  document.getElementById("tr-translate-btn").disabled = !(hasMap && hasText);
}

function tryParseTranslateMap() {
  const raw = document.getElementById("tr-map-input").value.trim();
  const status = document.getElementById("tr-map-status");
  if (!raw) { translateMap = null; status.className = "validation-msg"; updateTranslateStatus(); return; }
  try {
    const data = JSON.parse(raw);
    if (typeof data === "object" && !Array.isArray(data)) {
      translateMap = data;
      setText(status, "tr.loaded", { count: Object.keys(data).length });
      status.className = "validation-msg valid";
    } else throw new Error();
  } catch {
    translateMap = null;
    setText(status, "tr.invalid");
    status.className = "validation-msg error";
  }
  updateTranslateStatus();
}

document.getElementById("tr-map-input").addEventListener("input", tryParseTranslateMap);
document.getElementById("tr-encoded-input").addEventListener("input", updateTranslateStatus);

document.getElementById("tr-upload-btn").addEventListener("click", async () => {
  const json = await window.pywebview.api.load_json_file();
  if (!json) return;
  // A file the Python side could not read comes back as {"error": "..."};
  // a Cipher Map never has an "error" key.
  if ("error" in JSON.parse(json)) {
    const status = document.getElementById("tr-map-status");
    setText(status, "tr.fileError");
    status.className = "validation-msg error";
    return;
  }
  document.getElementById("tr-map-input").value = json;
  tryParseTranslateMap();
});

document.getElementById("tr-translate-btn").addEventListener("click", async () => {
  if (!translateMap) return;
  const encoded = document.getElementById("tr-encoded-input").value.trim();
  if (!encoded) return;
  const decoded = await window.pywebview.api.decode_text(encoded, JSON.stringify(translateMap));
  document.getElementById("tr-decoded-output").textContent = decoded;
  document.getElementById("tr-result").style.display = "";
});

document.getElementById("tr-copy-btn").addEventListener("click", () => {
  copyToClipboard(document.getElementById("tr-decoded-output").textContent, "tr-copy-btn");
});

// ══════════════════════════════════════════════
// Language
// ══════════════════════════════════════════════

document.getElementById("lang-select").addEventListener("change", (e) => {
  applyLanguage(e.target.value);
  window.pywebview.api.set_language(currentLanguage);
});

// ══════════════════════════════════════════════
// Init
// ══════════════════════════════════════════════
initBuilderGrid();

// The page stays hidden until its language is set (html.i18n-pending), so it
// does not flash English first. Show English if the bridge is slow to start.
setTimeout(() => {
  if (document.documentElement.classList.contains("i18n-pending")) applyLanguage("en");
}, 1500);

async function onBridgeReady() {
  applyLanguage(await window.pywebview.api.get_language());
  loadThread();
}

if (window.pywebview && window.pywebview.api) {
  onBridgeReady();
} else {
  window.addEventListener("pywebviewready", onBridgeReady);
}
