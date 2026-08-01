"use strict";

function extraerDigitos(texto) {
  return (texto || "").replace(/[^0-9]/g, "");
}

function esCapicua(valor, considerarCerosIniciales = true) {
  let s = String(valor);
  if (!considerarCerosIniciales) {
    s = s.replace(/^0+/, "") || "0";
  }
  return s === s.split("").reverse().join("");
}

function palindromoDesdeMitad(mitad, largo) {
  return Number(
    mitad +
      mitad
        .slice(0, Math.floor(largo / 2))
        .split("")
        .reverse()
        .join("")
  );
}

function vecinoInferior(n) {
  if (n < 10) return null;
  const s = String(n);
  const largo = s.length;
  const mitad = s.slice(0, Math.ceil(largo / 2));
  const candidato = palindromoDesdeMitad(mitad, largo);
  if (candidato < n) return candidato;
  const nuevaMitad = String(Number(mitad) - 1);
  if (nuevaMitad === "0" || nuevaMitad.length < mitad.length) {
    return Number("9".repeat(largo - 1));
  }
  return palindromoDesdeMitad(nuevaMitad, largo);
}

const INCREMENTAR_MAGNITUD = false;

function vecinoSuperior(n, largo, incrementarMagnitud) {
  const ancho = largo === undefined ? String(n).length : largo;
  const s = String(n);
  const largoDigitos = s.length;
  const mitad = s.slice(0, Math.ceil(largoDigitos / 2));
  const candidato = palindromoDesdeMitad(mitad, largoDigitos);
  let resultado;
  if (candidato > n) {
    resultado = candidato;
  } else {
    const nuevaMitad = String(Number(mitad) + 1);
    if (nuevaMitad.length > mitad.length) {
      resultado = Number("1" + "0".repeat(largoDigitos - 1) + "1");
    } else {
      resultado = palindromoDesdeMitad(nuevaMitad, largoDigitos);
    }
  }
  if (!incrementarMagnitud && String(resultado).length > ancho) return 0;
  return resultado;
}

function analizarCapicua(texto) {
  const digitos = extraerDigitos(texto);
  if (!digitos) return null;
  const ancho = digitos.length;
  const numero = Number(digitos);
  const capicua = esCapicua(digitos);
  if (capicua) {
    return { capicua: true, numero: digitos, inferior: null, superior: null };
  }
  const inferior = vecinoInferior(numero);
  const superior = vecinoSuperior(numero, ancho, INCREMENTAR_MAGNITUD);
  return {
    capicua: false,
    numero: digitos,
    inferior: inferior === null ? null : String(inferior).padStart(ancho, "0"),
    superior: String(superior).padStart(ancho, "0"),
    difInferior: inferior === null ? null : numero - inferior,
    difSuperior: superior - numero,
  };
}
