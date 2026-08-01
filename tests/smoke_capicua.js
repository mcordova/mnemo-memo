const fs = require("fs");
const path = require("path");
const vm = require("vm");

const code = fs.readFileSync(path.join(__dirname, "..", "static", "capicua.js"), "utf8");
const ctx = {};
vm.createContext(ctx);
vm.runInContext(code, ctx);

function assert(cond, msg) {
  if (!cond) throw new Error("falla: " + msg);
  console.log("ok: " + msg);
}

assert(ctx.extraerDigitos("1234 BCD") === "1234", "extraerDigitos 1234 BCD");
assert(ctx.extraerDigitos("0123 BCD") === "0123", "extraerDigitos 0123 BCD");
assert(ctx.extraerDigitos("BCD") === "", "extraerDigitos sin dígitos");
assert(ctx.esCapicua(1221) === true, "1221 es capicúa");
assert(ctx.esCapicua(5) === true, "5 es capicúa");
assert(ctx.esCapicua(1234) === false, "1234 no es capicúa");
assert(ctx.esCapicua("0550") === true, "0550 es capicúa con ceros iniciales");
assert(ctx.esCapicua("550") === false, "550 no es capicúa");
assert(ctx.esCapicua("0550", false) === false, "0550 sin considerar ceros iniciales");
assert(ctx.analizarCapicua("0550 BCD").capicua === true, "análisis capicúa 0550");
assert(ctx.vecinoInferior(1234) === 1221, "vecino inferior 1234");
assert(ctx.vecinoSuperior(1234) === 1331, "vecino superior 1234");
assert(ctx.vecinoInferior(9) === null, "sin vecino inferior 9");
assert(ctx.vecinoSuperior(9) === 0, "vecino superior 9 envuelve a 0");
assert(ctx.vecinoSuperior(9, 1, true) === 11, "vecino superior 9 con incremento");
assert(ctx.vecinoSuperior(9999, 4) === 0, "vecino superior 9999 envuelve a 0");
assert(ctx.vecinoSuperior(9999, 4, true) === 10001, "vecino superior 9999 con incremento");
assert(ctx.vecinoSuperior(999, 4) === 1001, "ancho con ceros iniciales 0999");
assert(ctx.vecinoSuperior(99, 2) === 0, "ancho 99 envuelve a 0");
assert(ctx.vecinoInferior(123) === 121, "vecino inferior 123");
assert(ctx.vecinoSuperior(123) === 131, "vecino superior 123");
assert(ctx.vecinoInferior(1000) === 999, "vecino inferior 1000");
assert(ctx.vecinoSuperior(1000) === 1001, "vecino superior 1000");
assert(ctx.vecinoSuperior(12) === 22, "vecino superior 12");
assert(ctx.analizarCapicua("123321 BCD").capicua === true, "análisis capicúa 123321");
assert(ctx.analizarCapicua("1234 BCD").capicua === false, "análisis no capicúa 1234");
assert(ctx.analizarCapicua("1234 BCD").difSuperior === 97, "diferencia superior 1234");
assert(ctx.analizarCapicua("0123 BCD").inferior === "0121", "análisis ancho 0123 inferior");
assert(ctx.analizarCapicua("0123 BCD").superior === "0131", "análisis ancho 0123 superior");
assert(ctx.analizarCapicua("0123 BCD").difSuperior === 8, "análisis ancho 0123 diferencia");
assert(ctx.analizarCapicua("BCD") === null, "sin parte numérica");

function makeEl(id) {
  return {
    id,
    value: "",
    hidden: false,
    className: "",
    textContent: "",
    innerHTML: "",
    checked: true,
    focus() {},
    listeners: {},
    addEventListener(ev, fn) { this.listeners[ev] = fn; },
    dispatch(ev) { if (this.listeners[ev]) this.listeners[ev](); },
  };
}

const els = {};
["plate", "go", "results", "status", "cards", "show-capicua", "show-words", "capicua", "filtro-aviso"].forEach((id) => {
  els[id] = makeEl(id);
});
const document = {
  getElementById(id) { return els[id]; },
  querySelectorAll() { return { forEach() {} }; },
};
const appCtx = {
  document,
  fetch: async () => ({ ok: true, json: async () => ({ mnemonic: { count: 0 } }) }),
  console,
  window: { speechSynthesis: null },
  setTimeout,
  encodeURIComponent,
};
vm.createContext(appCtx);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "static", "capicua.js"), "utf8"), appCtx);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "static", "app.js"), "utf8"), appCtx);

function render(numero) {
  els.capicua.innerHTML = "";
  appCtx.renderCapicua = vm.runInContext("renderCapicua", appCtx);
  appCtx.renderCapicua(numero);
  return els.capicua.innerHTML;
}

const html = render("1234 BCD");
assert(html.includes('class="vecino-linea cercano"'), "1234: línea anterior marcada como cercana");
assert(html.includes("(diferencia -13)"), "1234: diferencia negativa del anterior");
assert(html.includes("(diferencia 97)"), "1234: diferencia positiva del posterior");
assert(html.split("vecino-linea").length === 3, "1234: dos líneas de vecinos");

const htmlSup = render("1299 BCD");
assert(htmlSup.includes("(diferencia -78)"), "1299: diferencia negativa del anterior");
assert(htmlSup.includes("(diferencia 32)"), "1299: diferencia del posterior");
assert(/vecino-linea cercano" *>por arriba/.test(htmlSup), "1299: posterior es el más cercano");

const htmlSin = render("09 BCD");
assert(htmlSin.includes("sin vecino inferior por abajo"), "09: sin vecino inferior");
assert(htmlSin.includes("por arriba <strong>11</strong> (diferencia 2)"), "09: vecino posterior 11");
assert(/vecino-linea cercano" *>por arriba/.test(htmlSin), "09: posterior se resalta");

console.log("smoke capicua.js OK");
