// La única puerta hacia la API: todas las llamadas pasan por request(). Así se anota cada una en «Detrás de escena».

// ¿A qué API le hablo?
//   - En tu computador (localhost / 127.0.0.1): la de uvicorn en el puerto 8000.
//   - Publicada: la de Vercel. Esta URL NO es un secreto: cualquiera la ve en el navegador.
//   - Para probar otra: agrega ?api=https://otra-url al final de la dirección de la página.
const LOCAL_API = "http://127.0.0.1:8000";
const PUBLISHED_API = "https://cata-de-cafe-api.vercel.app";   // ← el dominio del proyecto de la API en Vercel

const isLocal = ["localhost", "127.0.0.1"].includes(location.hostname);
const API_URL = (new URLSearchParams(location.search).get("api") || (isLocal ? LOCAL_API : PUBLISHED_API)).replace(/\/$/, "");

// El token vive en sessionStorage: sobrevive a recargar la página, pero se borra al cerrar la pestaña.
const session = {
  get token() {
    return sessionStorage.getItem("token");
  },
  save(token) {
    sessionStorage.setItem("token", token);
  },
  clear() {
    sessionStorage.removeItem("token");
  },
};

// Quien quiera enterarse de cada llamada (la sección «Detrás de escena») se anota aquí.
const listeners = [];
const onRequest = (listener) => listeners.push(listener);

// request("POST", "/reservations", { json: {...}, auth: true }) → { status, ok, data, ms }
// Nunca lanza por un 4xx o 5xx: el código ES la respuesta y la página decide qué mostrar.
const request = async (method, path, { json, form, auth = false } = {}) => {
  const headers = {};
  let body;
  if (json !== undefined) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(json);
  } else if (form !== undefined) {
    body = new URLSearchParams(form);   // /token espera un formulario (OAuth2PasswordRequestForm)
  }
  if (auth && session.token) headers.Authorization = `Bearer ${session.token}`;

  const start = performance.now();
  let status = 0;
  let data = null;
  try {
    const response = await fetch(API_URL + path, { method, headers, body });
    status = response.status;
    const text = await response.text();
    data = text ? JSON.parse(text) : null;
  } catch (error) {
    data = { detail: error.message };   // status 0: no hubo respuesta (apagada, URL mala o CORS)
  }
  const result = { method, path, status, ok: status >= 200 && status < 300, data, ms: Math.round(performance.now() - start) };
  listeners.forEach((listener) => listener(result));
  return result;
};
