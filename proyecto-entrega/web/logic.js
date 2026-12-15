// Funciones pequeñas que no tocan la página: se pueden probar en la consola (F12).
// Desde la entrega, las REGLAS del café (2 tazas, 50 al día, 8 cupos) las decide la API: aquí solo se ayuda a escribir bien.
const DAILY_CUPS = 50;
const CUPS_PER_PERSON = 2;

const formatPrice = (price) => `$${price.toLocaleString("es-CO")}`;
const cupWord = (n) => (n === 1 ? "taza" : "tazas");
const seatWord = (n) => (n === 1 ? "cupo" : "cupos");

// Suma un campo de una lista: sumFor(carta, "cups_available") = tazas que quedan.
const sumFor = (list, key) => list.reduce((total, item) => total + item[key], 0);

// Antes de llamar a la API: solo forma (lo mismo que valida schemas.py). Devuelve el problema o null.
const PHONE = /^3\d{9}$/;
const checkContact = (name, phone) => {
  if (name.length < 2) return "escribe tu nombre (mínimo 2 letras).";
  if (!PHONE.test(phone)) return "el celular son 10 dígitos y empieza por 3 (por ejemplo 3001234567).";
  return null;
};

// Qué significa cada código: la misma tabla que estudiamos en el E7 y el E8.
const STATUS_TEXT = {
  0: "Sin respuesta: la API está apagada, la URL está mal o CORS bloqueó la llamada",
  200: "OK: aquí está lo que pediste",
  201: "Created: se creó",
  204: "No Content: se borró, no hay nada que devolver",
  401: "Unauthorized: no sé quién eres (falta el token, es inválido o venció)",
  403: "Forbidden: sé quién eres, pero esto no te toca",
  404: "Not Found: eso no existe",
  409: "Conflict: los datos están bien, pero una regla del café lo rechaza",
  422: "Unprocessable: los datos no cumplen el contrato (schemas.py)",
  503: "Service Unavailable: la API no llega a la base de datos",
};
const statusText = (code) => STATUS_TEXT[code] || (code >= 500 ? "Error del servidor" : "Respuesta inesperada");
const statusFamily = (code) => (code === 0 ? "s0" : `s${String(code)[0]}`);   // s2 · s4 · s5 → el color del chip

// El detalle de un error de FastAPI: texto (404, 409, 401) o lista de campos (422).
const errorDetail = (data) => {
  if (!data || data.detail === undefined) return "";
  if (typeof data.detail === "string") return data.detail;
  return data.detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(" · ");
};

// Un JWT es cabecera.payload.firma en base64url: el payload se LEE sin la clave (firmado no es cifrado).
const readTokenPayload = (token) => {
  try {
    const base64 = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    return JSON.parse(atob(base64));
  } catch (error) {
    return null;
  }
};

// Visitas: cada una es un archivo visitas/<usuario>.json. Devuelve la visita o null si el texto no sirve.
const parseVisit = (text) => {
  try {
    const data = JSON.parse(text);
    const isText = (value) => typeof value === "string" && value.trim() !== "";
    if (!isText(data.alias) || !isText(data.preparation) || !isText(data.neighborhood)) return null;
    return {
      alias: data.alias.trim(),
      preparation: data.preparation.trim(),
      neighborhood: data.neighborhood.trim(),
      hour: isText(data.hour) ? data.hour.trim() : "",   // la hora es opcional
    };
  } catch (error) {
    return null;   // el texto no es JSON
  }
};

const isJsonFile = (item) => item.type === "file" && item.name.endsWith(".json");
