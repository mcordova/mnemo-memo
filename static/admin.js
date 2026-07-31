"use strict";

const state = { page: 1, perPage: 20 };

const $ = (id) => document.getElementById(id);
const toastEl = $("toast");
let toastTimer = null;

function toast(message) {
  toastEl.textContent = message;
  toastEl.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2500);
}

async function getJSON(url) {
  const resp = await fetch(url);
  if (!resp.ok) {
    const body = await resp.json().catch(() => ({}));
    throw new Error(body.detail || `HTTP ${resp.status}`);
  }
  return resp.json();
}

async function loadStats() {
  try {
    const s = await getJSON("/api/v1/stats");
    const coverage = Object.entries(s.coverage)
      .sort(([a], [b]) => a.localeCompare(b));
    const max = Math.max(...coverage.map(([, n]) => n), 1);
    $("stats").innerHTML = `
      <div class="stats-grid">
        <div class="stat"><div class="num">${s.word_count.toLocaleString("es-ES")}</div><div class="lbl">palabras</div></div>
        <div class="stat"><div class="num">${s.syllable_count.toLocaleString("es-ES")}</div><div class="lbl">sílabas</div></div>
        <div class="stat"><div class="num">${s.initial_sequences.toLocaleString("es-ES")}</div><div class="lbl">combinaciones</div></div>
      </div>
      <div class="coverage">
        ${coverage.map(([letter, n]) => `
          <div class="cover-row">
            <span class="letter">${letter}</span>
            <div class="cover-bar" style="width: ${Math.round((n / max) * 100)}%"></div>
            <span>${n}</span>
          </div>`).join("")}
      </div>`;
  } catch (err) {
    $("stats").innerHTML = `<p class="hint">No se pudieron cargar las estadísticas: ${err.message}</p>`;
  }
}

async function loadWords() {
  const q = $("q").value.trim();
  const initials = $("initials").value.trim();
  const params = new URLSearchParams({ page: state.page, per_page: state.perPage });
  if (q) params.set("q", q);
  if (initials) params.set("initials", initials);
  try {
    const data = await getJSON(`/api/v1/admin/words?${params}`);
    const rows = data.items.map((w) => `
      <tr data-id="${w.id}">
        <td class="word-cell">${w.word}</td>
        <td>${w.syllables.map((s) => `<span class="syllable-tag">${s}</span>`).join("")}</td>
        <td><strong>${w.initials}</strong></td>
        <td>
          <div class="actions">
            <button class="secondary edit-btn" data-id="${w.id}">Editar</button>
            <button class="danger delete-btn" data-id="${w.id}">Eliminar</button>
          </div>
        </td>
      </tr>`).join("");
    $("rows").innerHTML = rows || `<tr><td colspan="4">Sin resultados</td></tr>`;
    const pages = Math.max(1, Math.ceil(data.total / state.perPage));
    $("page-info").textContent = `Página ${data.page} de ${pages} (${data.total} palabras)`;
    $("prev").disabled = data.page <= 1;
    $("next").disabled = data.page >= pages;
  } catch (err) {
    $("rows").innerHTML = `<tr><td colspan="4">${err.message}</td></tr>`;
  }
}

async function addWord() {
  const word = $("new-word").value.trim();
  if (!word) return;
  try {
    const resp = await fetch("/api/v1/admin/words", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ word }),
    });
    if (!resp.ok) {
      const body = await resp.json().catch(() => ({}));
      throw new Error(body.detail || `HTTP ${resp.status}`);
    }
    toast(`Añadida «${word}»`);
    $("new-word").value = "";
    $("preview").textContent = "";
    state.page = 1;
    loadWords();
    loadStats();
  } catch (err) {
    toast(`Error: ${err.message}`);
  }
}

let previewTimer = null;
$("new-word").addEventListener("input", () => {
  clearTimeout(previewTimer);
  const word = $("new-word").value.trim();
  if (!word) {
    $("preview").textContent = "";
    return;
  }
  previewTimer = setTimeout(async () => {
    try {
      const r = await fetch(`/api/v1/syllabify/${encodeURIComponent(word)}`);
      if (!r.ok) {
        $("preview").textContent = "No se puede silabear esa palabra.";
        return;
      }
      const s = await r.json();
      $("preview").textContent =
        `Sílabas: ${s.syllables.join(" · ")}  →  iniciales ${s.initials}`;
    } catch {
      $("preview").textContent = "";
    }
  }, 250);
});

async function deleteWord(id, word) {
  if (!confirm(`¿Eliminar «${word}» del diccionario?`)) return;
  try {
    const resp = await fetch(`/api/v1/admin/words/${id}`, { method: "DELETE" });
    if (!resp.ok && resp.status !== 204) {
      const body = await resp.json().catch(() => ({}));
      throw new Error(body.detail || `HTTP ${resp.status}`);
    }
    toast(`Eliminada «${word}»`);
    loadWords();
    loadStats();
  } catch (err) {
    toast(`Error: ${err.message}`);
  }
}

function editSyllables(id, current) {
  const input = prompt("Sílabas separadas por guiones:", current.join("-"));
  if (input === null) return;
  const syllables = input
    .split("-")
    .map((s) => s.trim())
    .filter(Boolean);
  if (!syllables.length) return;
  fetch(`/api/v1/admin/words/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ syllables }),
  })
    .then(async (resp) => {
      if (!resp.ok) {
        const body = await resp.json().catch(() => ({}));
        throw new Error(body.detail || `HTTP ${resp.status}`);
      }
      toast("Sílabas actualizadas");
      loadWords();
    })
    .catch((err) => toast(`Error: ${err.message}`));
}

async function rebuild() {
  if (!confirm("Esto reindexará el diccionario completo desde el archivo fuente. ¿Continuar?")) return;
  $("rebuild-btn").disabled = true;
  $("rebuild-btn").textContent = "Reconstruyendo…";
  try {
    const resp = await fetch("/api/v1/admin/rebuild", { method: "POST" });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    toast(`Índice reconstruido: ${data.words_indexed} palabras`);
    loadWords();
    loadStats();
  } catch (err) {
    toast(`Error: ${err.message}`);
  } finally {
    $("rebuild-btn").disabled = false;
    $("rebuild-btn").textContent = "Reconstruir desde el archivo";
  }
}

$("add-btn").addEventListener("click", addWord);
$("filter-btn").addEventListener("click", () => { state.page = 1; loadWords(); });
$("q").addEventListener("keydown", (e) => { if (e.key === "Enter") { state.page = 1; loadWords(); } });
$("initials").addEventListener("keydown", (e) => { if (e.key === "Enter") { state.page = 1; loadWords(); } });
$("prev").addEventListener("click", () => { if (state.page > 1) { state.page--; loadWords(); } });
$("next").addEventListener("click", () => { state.page++; loadWords(); });
$("rebuild-btn").addEventListener("click", rebuild);

$("rows").addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const id = btn.dataset.id;
  const row = btn.closest("tr");
  const word = row.querySelector(".word-cell").textContent;
  if (btn.classList.contains("delete-btn")) deleteWord(id, word);
  if (btn.classList.contains("edit-btn")) {
    const syllables = Array.from(row.querySelectorAll(".syllable-tag")).map((el) => el.textContent);
    editSyllables(id, syllables);
  }
});

loadStats();
loadWords();
