"use strict";

const plateInput = document.getElementById("plate");
const goButton = document.getElementById("go");
const results = document.getElementById("results");
const statusEl = document.getElementById("status");
const cardsEl = document.getElementById("cards");
const showCapicuaEl = document.getElementById("show-capicua");
const showWordsEl = document.getElementById("show-words");
const filtroAvisoEl = document.getElementById("filtro-aviso");

function updateSearchGate() {
  const ok = showCapicuaEl.checked || showWordsEl.checked;
  goButton.disabled = !ok;
  filtroAvisoEl.hidden = ok;
  if (!ok) results.hidden = true;
}

function normalizeLetters(text) {
  return (text || "").toUpperCase().replace(/[^A-ZÑ]/g, "");
}

function syllableChips(syllables) {
  return syllables
    .map((s) => {
      const head = s.slice(0, 1);
      const rest = s.slice(1);
      return `<span class="syllable"><span class="il">${head}</span>${rest}</span>`;
    })
    .join("");
}

function renderMatches(body) {
  if (!showWordsEl.checked) {
    statusEl.hidden = true;
    cardsEl.innerHTML = "";
    return;
  }
  statusEl.hidden = false;
  results.hidden = false;
  if (body.count === 0) {
    statusEl.className = "empty";
    statusEl.textContent =
      `No hay palabras para «${body.letters}». Puedes añadirla en el panel de administración.`;
    cardsEl.innerHTML = "";
    return;
  }
  statusEl.className = "";
  const modeLabel = body.mode === "exact" ? "coincidencia exacta" : "palabra más larga";
  statusEl.textContent = `${body.count} palabra${body.count > 1 ? "s" : ""} (${modeLabel})`;
  cardsEl.innerHTML = body.matches.map(renderCard).join("");
}

function renderCard(m) {
  return `
    <div class="card">
      <div>
        <div class="word">${m.word}</div>
        <div class="syllables">${syllableChips(m.syllables)}</div>
      </div>
      <div class="badges">
        <span class="badge ${m.match}">${m.match === "exact" ? "exacta" : "prefijo"}</span>
        <span class="badge prefix">${m.syllable_count} sílabas</span>
      </div>
      <button class="tts" title="Escuchar" aria-label="Escuchar ${m.word}" data-word="${m.word}">&#128266;</button>
    </div>`;
}

function renderCapicua(texto) {
  const panel = document.getElementById("capicua");
  if (!showCapicuaEl.checked) {
    panel.hidden = true;
    panel.innerHTML = "";
    return;
  }
  const res = analizarCapicua(texto);
  if (!res) {
    panel.hidden = true;
    panel.innerHTML = "";
    return;
  }
  panel.hidden = false;
  if (res.capicua) {
    panel.className = "capicua capicua-bien";
    panel.innerHTML =
      `<span class="capicua-num">${res.numero}</span> 🎉 ¡Capicúa!`;
    return;
  }
  panel.className = "capicua";
  const claseLinea = (cercano) => `vecino-linea${cercano ? " cercano" : ""}`;
  const lineas = [];
  if (res.inferior === null) {
    lineas.push(`<div class="vecino-linea">sin vecino inferior por abajo</div>`);
    lineas.push(
      `<div class="${claseLinea(true)}">por arriba <strong>${res.superior}</strong> (diferencia ${res.difSuperior})</div>`
    );
  } else {
    const cercanoEsInferior = res.difInferior <= res.difSuperior;
    lineas.push(
      `<div class="${claseLinea(cercanoEsInferior)}">por abajo <strong>${res.inferior}</strong> (diferencia -${res.difInferior})</div>`
    );
    lineas.push(
      `<div class="${claseLinea(!cercanoEsInferior)}">por arriba <strong>${res.superior}</strong> (diferencia ${res.difSuperior})</div>`
    );
  }
  panel.innerHTML =
    `<span class="capicua-num">${res.numero}</span> no es capicúa — ` +
    `<span class="vecinos">${lineas.join("")}</span>`;
}

async function search() {
  updateSearchGate();
  if (!showCapicuaEl.checked && !showWordsEl.checked) return;
  const input = plateInput.value;
  results.hidden = false;
  renderCapicua(input);
  const letters = normalizeLetters(input);
  if (!letters) {
    results.hidden = false;
    if (!showWordsEl.checked) {
      statusEl.hidden = true;
      statusEl.textContent = "";
    } else {
      statusEl.hidden = false;
      statusEl.className = "empty";
      statusEl.textContent = "Introduce las letras de la matrícula.";
    }
    cardsEl.innerHTML = "";
    return;
  }
  try {
    const trimmed = input.trim();
    const isLettersOnly = /^[A-Za-zÑñ]{1,8}$/.test(trimmed);
    const url = isLettersOnly
      ? `/api/v1/mnemo/${encodeURIComponent(trimmed.toUpperCase())}?origin=${encodeURIComponent(input)}`
      : `/api/v1/plates/${encodeURIComponent(input)}?include_mnemonic=true`;
    const resp = await fetch(url);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const body = await resp.json();
    renderMatches(body.mnemonic || body);
  } catch (err) {
    statusEl.className = "empty";
    statusEl.textContent = `Error al buscar: ${err.message}`;
    cardsEl.innerHTML = "";
  }
}

function speak(text) {
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = "es-ES";
  utterance.rate = 0.9;
  const esVoice = window.speechSynthesis
    .getVoices()
    .find((v) => v.lang && v.lang.toLowerCase().startsWith("es"));
  if (esVoice) utterance.voice = esVoice;
  window.speechSynthesis.speak(utterance);
}

goButton.addEventListener("click", search);
plateInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") search();
});
showCapicuaEl.addEventListener("change", search);
showWordsEl.addEventListener("change", search);

document.querySelectorAll("[data-example]").forEach((btn) => {
  btn.addEventListener("click", () => {
    plateInput.value = btn.dataset.example;
    search();
  });
});

cardsEl.addEventListener("click", (e) => {
  const tts = e.target.closest(".tts");
  if (tts) speak(tts.dataset.word);
});

updateSearchGate();
plateInput.focus();
