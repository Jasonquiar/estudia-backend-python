// La página del café hablando con la API. Cada sección llama a una ruta y pinta lo que vuelve.
// El estado de la página (carta, usuario, mis reservas) siempre se vuelve a pedir a la API: la verdad está en la base.

const $ = (selector) => document.querySelector(selector);

// ===== Mensajes: con palabras y no solo con color (qué pasó, con su código) =====
const show = (box, type, text) => {
  const start = { error: "No se pudo: ", ok: "Listo: ", info: "" };
  box.className = `message ${type}`;
  box.textContent = start[type] + text;
};
// El mensaje de una respuesta de la API: «409 · Máximo 2 tazas por persona al día»
const showResult = (box, result, okText) => {
  if (result.ok) show(box, "ok", `${okText} (${result.status})`);
  else show(box, "error", `${result.status} · ${errorDetail(result.data) || statusText(result.status)}`);
};

// ===== Estado =====
let products = [];
let user = null;            // { email, role } o null
let currentFilter = "all";

// ===== La API está viva: GET /health =====
const checkHealth = async () => {
  const box = $("#api-status");
  const { ok, ms } = await request("GET", "/health");
  box.classList.toggle("up", ok);
  box.classList.toggle("down", !ok);
  box.lastChild.textContent = ok ? ` API en línea · respondió en ${ms} ms` : " La API no responde: revisa que esté encendida (ver «Detrás de escena»)";
};

// ===== La carta: GET /preparations =====
const createCard = ({ sku, name, description, price, reservable, cups_available: left }) => {
  const card = document.createElement("article");
  card.className = "product";

  const title = document.createElement("h3");
  title.textContent = name;

  const text = document.createElement("p");
  text.textContent = description;

  const value = document.createElement("p");
  value.className = "price";
  value.textContent = `${formatPrice(price)} la taza`;
  card.append(title, text, value);

  if (reservable) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "reserve";
    button.dataset.sku = sku;
    button.disabled = left === 0;
    button.textContent = left === 0 ? "Agotado hoy" : `Reservar · quedan ${left}`;
    card.append(button);
  } else {
    const walkIn = document.createElement("p");
    walkIn.textContent = "Pídela en la barra, sin reserva.";
    card.append(walkIn);
  }
  return card;
};

const renderProducts = () => {
  const list = products.filter((p) => currentFilter === "all" || (currentFilter === "reservable" ? p.reservable : !p.reservable));
  const productList = $("#product-list");
  productList.replaceChildren();
  if (list.length === 0) {
    const notice = document.createElement("p");
    notice.className = "empty";
    notice.textContent = products.length === 0 ? "La carta no llegó: la API no respondió." : "No hay preparaciones con ese filtro. Pulsa «Todas».";
    productList.append(notice);
    return;
  }
  list.forEach((product) => productList.append(createCard(product)));
};

const renderMethods = () => {
  const select = $("#method");
  const chosen = select.value;
  select.replaceChildren();
  products.filter((p) => p.reservable).forEach(({ sku, name, cups_available: left }) => {
    const option = document.createElement("option");
    option.value = sku;
    option.textContent = `${name} (quedan ${left})`;
    option.disabled = left === 0;
    select.append(option);
  });
  if (chosen) select.value = chosen;
};

const loadProducts = async () => {
  const result = await request("GET", "/preparations");
  products = result.ok ? result.data : [];
  renderProducts();
  renderMethods();
  const left = sumFor(products.filter((p) => p.reservable), "cups_available");
  $("#hero-cups").textContent = result.ok ? `${left} ${cupWord(left)}` : `${DAILY_CUPS} tazas`;
  $("#left").textContent = result.ok ? `Quedan ${left} de ${DAILY_CUPS} tazas con reserva para hoy.` : "";
};

$("#filters").addEventListener("click", (event) => {
  const button = event.target.closest("button[data-filter]");
  if (!button) return;
  $("#filters").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
  currentFilter = button.dataset.filter;
  renderProducts();
});

// Botones «Reservar» de las tarjetas: delegación, porque las tarjetas se vuelven a crear
$("#product-list").addEventListener("click", (event) => {
  const button = event.target.closest("button.reserve");
  if (!button) return;
  $("#method").value = button.dataset.sku;
  show($("#message"), "info", `Elegiste ${button.dataset.sku}. Escribe tu nombre, tu celular y cuántas tazas quieres.`);
  location.hash = "#booking";
  $("#name").focus();
});

// ===== La cuenta: POST /register, POST /token, GET /me =====
const renderUser = () => {
  const pill = $("#session-pill");
  $("#who").hidden = !user;
  $("#auth-forms").hidden = Boolean(user);
  pill.classList.toggle("in", Boolean(user));
  if (!user) {
    pill.textContent = "Iniciar sesión";
    return;
  }
  pill.textContent = `${user.email.split("@")[0]} · ${user.role}`;
  $("#who-email").textContent = user.email;
  $("#who-role").textContent = user.role === "barista" ? "barista" : "cliente";
  const payload = readTokenPayload(session.token);
  $("#who-exp").textContent = payload
    ? `Tu token dice sub=${payload.sub}, role=${payload.role} y vence a las ${new Date(payload.exp * 1000).toLocaleTimeString("es-CO")}. Lo leímos sin ninguna clave: firmado no es cifrado.`
    : "";
};

const loadMe = async () => {
  if (!session.token) {
    user = null;
  } else {
    const result = await request("GET", "/me", { auth: true });
    user = result.ok ? result.data : null;
    if (!result.ok) session.clear();   // vencido o inválido: se empieza de nuevo
  }
  renderUser();
  await loadMine();
};

const login = async (email, password) => {
  const box = $("#account-message");
  const result = await request("POST", "/token", { form: { username: email, password } });
  if (!result.ok) {
    showResult(box, result);
    return;
  }
  session.save(result.data.access_token);
  await loadMe();
  show(box, "ok", `entraste como ${user.email} (200).`);
};

$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  await login($("#login-email").value.trim(), $("#login-password").value);
  $("#login-password").value = "";
});

$("#register-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const email = $("#register-email").value.trim();
  const password = $("#register-password").value;
  const result = await request("POST", "/register", { json: { email, password } });
  if (!result.ok) {
    showResult($("#account-message"), result);
    return;
  }
  await login(email, password);   // recién creada: entrar de una vez
  $("#register-password").value = "";
});

// Pestañas Entrar / Crear cuenta
$(".tabs").addEventListener("click", (event) => {
  const tab = event.target.closest("[role=tab]");
  if (!tab) return;
  document.querySelectorAll(".tabs [role=tab]").forEach((t) => {
    const selected = t === tab;
    t.setAttribute("aria-selected", String(selected));
    $(`#${t.getAttribute("aria-controls")}`).hidden = !selected;
  });
});

$("#logout").addEventListener("click", () => {
  session.clear();
  user = null;
  renderUser();
  renderMine([]);
  show($("#account-message"), "info", "Cerraste sesión: la página olvidó el token.");
});

// ===== Reservar: POST /reservations =====
// Sin sesión no se bloquea el botón: se deja que la API responda 401, para verlo.
$("#booking-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const box = $("#message");
  const name = $("#name").value.trim();
  const phone = $("#phone").value.trim();
  const cups = Number($("#cups").value);
  const problem = checkContact(name, phone);
  if (problem) {
    show(box, "error", problem);
    (name.length < 2 ? $("#name") : $("#phone")).focus();
    return;
  }
  const sku = $("#method").value;
  const result = await request("POST", "/reservations", { json: { name, phone, sku, cups }, auth: true });
  if (result.status === 401) {
    show(box, "error", `401 · ${errorDetail(result.data)}. Inicia sesión arriba en «Tu cuenta».`);
    return;
  }
  showResult(box, result, `${cups} ${cupWord(cups)} de ${sku} a nombre de ${name}`);
  if (result.ok) await Promise.all([loadProducts(), loadMine()]);
});

// ===== Mis reservas: GET /reservations/mine · PATCH · DELETE =====
const renderMine = (list) => {
  const bookingList = $("#booking-list");
  const tastingList = $("#tasting-list");
  bookingList.replaceChildren();
  tastingList.replaceChildren();
  if (!user) {
    const item = document.createElement("li");
    item.className = "empty-item";
    item.textContent = "Inicia sesión para ver tus reservas.";
    bookingList.append(item);
    return;
  }
  const regular = list.filter((r) => r.kind !== "tasting");
  if (regular.length === 0) {
    const item = document.createElement("li");
    item.className = "empty-item";
    item.textContent = "Todavía no tienes reservas.";
    bookingList.append(item);
  }
  regular.forEach(({ id, name, sku, cups }) => {
    const item = document.createElement("li");
    item.className = "booking";
    const text = document.createElement("span");
    text.textContent = `${name} · ${cups} ${cupWord(cups)} de ${sku}`;
    const actions = document.createElement("span");
    actions.className = "booking-actions";
    const other = cups === 1 ? 2 : 1;
    actions.append(actionButton(`Cambiar a ${other}`, "patch", id, other), actionButton("Cancelar", "delete", id));
    item.append(text, actions);
    bookingList.append(item);
  });
  list.filter((r) => r.kind === "tasting").forEach(({ id, name }) => {
    const item = document.createElement("li");
    item.className = "booking";
    const text = document.createElement("span");
    text.textContent = `Tu cupo: ${name}`;
    item.append(text, actionButton("Liberar cupo", "delete", id));
    tastingList.append(item);
  });
};

const actionButton = (label, action, id, cups) => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "small";
  button.dataset.action = action;
  button.dataset.id = id;
  if (cups) button.dataset.cups = cups;
  button.textContent = label;
  return button;
};

const loadMine = async () => {
  if (!user) {
    renderMine([]);
    return;
  }
  const result = await request("GET", "/reservations/mine", { auth: true });
  renderMine(result.ok ? result.data : []);
};

// Un solo listener para los botones de las dos listas (delegación)
const onReservationAction = async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const { action, id, cups } = button.dataset;
  const box = button.closest("#tasting") ? $("#tasting-message") : $("#message");
  const result = action === "delete"
    ? await request("DELETE", `/reservations/${id}`, { auth: true })
    : await request("PATCH", `/reservations/${id}`, { json: { cups: Number(cups) }, auth: true });
  showResult(box, result, action === "delete" ? "reserva cancelada; las tazas vuelven a la carta" : `ahora son ${cups} ${cupWord(Number(cups))}`);
  await Promise.all([loadProducts(), loadMine(), loadTasting()]);
};
$("#booking-list").addEventListener("click", onReservationAction);
$("#tasting-list").addEventListener("click", onReservationAction);

// ===== La cata: GET /tasting · POST /reservations con kind=tasting =====
const loadTasting = async () => {
  const result = await request("GET", "/tasting");
  if (!result.ok) {
    $("#seats-left").textContent = "";
    return;
  }
  const { seats, left } = result.data;
  $("#seats-left").textContent = `Quedan ${left} de ${seats} ${seatWord(seats)} para el sábado.`;
  $("#hero-seats").textContent = `Sábado 10:00 a. m. · ${left} ${seatWord(left)}`;
};

$("#tasting-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const box = $("#tasting-message");
  const name = $("#tasting-name").value.trim();
  const phone = $("#tasting-phone").value.trim();
  const problem = checkContact(name, phone);
  if (problem) {
    show(box, "error", problem);
    return;
  }
  const result = await request("POST", "/reservations", { json: { kind: "tasting", name, phone, cups: 1 }, auth: true });
  if (result.status === 401) {
    show(box, "error", `401 · ${errorDetail(result.data)}. Inicia sesión en «Tu cuenta».`);
    return;
  }
  showResult(box, result, `cupo apartado para ${name}. Total: ${formatPrice(45000)}`);
  if (result.ok) await Promise.all([loadTasting(), loadMine()]);
});

// ===== Panel de la barista: GET /reservations =====
$("#load-all").addEventListener("click", async () => {
  const box = $("#barista-message");
  const table = $("#all-table");
  const result = await request("GET", "/reservations", { auth: true });
  table.hidden = !result.ok;
  if (!result.ok) {
    showResult(box, result);
    return;
  }
  show(box, "ok", `${result.data.length} reservas (200).`);
  const body = $("#all-body");
  body.replaceChildren();
  result.data.forEach(({ kind, name, phone, sku, cups, owner }) => {
    const row = document.createElement("tr");
    [kind === "tasting" ? "cata" : "regular", name, phone, sku || "—", cups, owner || "—"].forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.append(cell);
    });
    body.append(row);
  });
});

// ===== Detrás de escena: cada llamada, con su código =====
const MAX_LOG = 40;
onRequest(({ method, path, status, ms, data }) => {
  const log = $("#log");
  const item = document.createElement("li");
  item.className = "call";

  const chip = document.createElement("span");
  chip.className = `chip ${statusFamily(status)}`;
  chip.textContent = status === 0 ? "—" : status;

  const line = document.createElement("code");
  line.textContent = `${method} ${path}`;

  const time = document.createElement("span");
  time.className = "ms";
  time.textContent = `${ms} ms`;

  const meaning = document.createElement("p");
  const detail = status >= 400 || status === 0 ? errorDetail(data) : "";
  meaning.textContent = detail ? `${statusText(status)} → «${detail}»` : statusText(status);

  item.append(chip, line, time, meaning);
  log.prepend(item);
  while (log.children.length > MAX_LOG) log.lastChild.remove();
});

$("#clear-log").addEventListener("click", () => $("#log").replaceChildren());

// ===== Arranque =====
$("#api-url").textContent = API_URL;
$("#api-url").href = `${API_URL}/docs`;
$("#docs-link").href = `${API_URL}/docs`;
checkHealth();
loadProducts();
loadTasting();
loadMe();
