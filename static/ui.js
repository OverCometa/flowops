"use strict";
const $ = (id) => document.getElementById(id);
const html = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const clock = (t) => new Date(t * 1000).toISOString().slice(11, 19);
const date = (t) =>
  new Date(t).toLocaleString("es-CO", {
    dateStyle: "medium",
    timeStyle: "short",
  });
const pill = (s, l) => '<span class="pill ' + s + '">' + html(l) + "</span>";
let state,
  view = 0,
  filter = "all",
  selected = "",
  serial = 0,
  submitAction;
function show(text) {
  $("notice").textContent = text;
}
async function request(path, data) {
  let response;
  try {
    response = await fetch(
      "/api/" + path,
      data
        ? {
            method: "POST",
            signal: AbortSignal.timeout(10000),
            headers: { "Content-Type": "application/json", "X-Local-UI": "1" },
            body: JSON.stringify(data),
          }
        : { signal: AbortSignal.timeout(10000) },
    );
  } catch {
    throw Error(
      "Sin respuesta del servidor. Comprueba la conexión y consulta el estado antes de repetir.",
    );
  }
  let obj;
  try {
    obj = await response.json();
  } catch {
    throw Error("Respuesta inesperada. Comprueba el estado antes de repetir.");
  }

  if (!response.ok) {
    let err = Error(obj.detail || "Error de servicio");
    err.status = response.status;
    throw err;
  }
  return obj;
}
function paint() {
  const el = document.activeElement,
    focus = el?.id,
    token = el?.dataset.focus;
  $("first").setAttribute("aria-pressed", !view);
  $("second").setAttribute("aria-pressed", !!view);
  render();
  if (token)
    document
      .querySelector('[data-focus="' + CSS.escape(token) + '"]')
      ?.focus({ preventScroll: true });
  else if (focus && el !== $(focus)) $(focus)?.focus({ preventScroll: true });
}
let reading = 0,
  readError = false;
async function refresh(message = "", poll = false) {
  if (poll && reading) return;
  reading++;
  if (!poll) {
    $("desk").setAttribute("aria-busy", "true");
    show("Consultando datos…");
  }
  const seq = ++serial;
  try {
    const next = await request("state");
    if (seq !== serial) return;
    if (poll && JSON.stringify(state) === JSON.stringify(next) && !readError)
      return;
    if (readError) show("Conexión restablecida.");
    readError = false;
    state = next;
    paint();
    if (!poll) show(message);
  } catch (e) {
    if (seq !== serial) return;
    readError = true;
    show(
      e.status === 422
        ? e.message
        : "No se pudo actualizar. Comprueba la conexión local y pulsa Actualizar.",
    );
  } finally {
    reading--;
    if (!reading) $("desk").removeAttribute("aria-busy");
  }
}
function choose(key) {
  selected = key;
  paint();
  if (matchMedia("(max-width: 800px)").matches) {
    $("detail").focus({ preventScroll: true });
    $("detail").scrollIntoView();
  }
}
function navigate(v, f = "all", key = "") {
  if (!state) return;
  view = v;
  filter = f;
  selected = key;
  paint();
}
function metric(value, label, kind) {
  return (
    '<button class="metric ' +
    kind +
    '" data-focus="m' +
    kind +
    '" data-filter="' +
    kind +
    '"><span><b>' +
    value +
    "</b>" +
    label +
    "</span></button>"
  );
}
function tools(title, options, count) {
  $("tools").innerHTML =
    '<div class="line"><h2>' +
    title +
    ' <span class="count">' +
    count +
    '</span></h2><select id="filter" aria-label="Filtrar resultados">' +
    Object.entries(options)
      .map(
        ([k, l]) =>
          '<option value="' +
          k +
          '" ' +
          (filter === k ? "selected" : "") +
          ">" +
          l +
          "</option>",
      )
      .join("") +
    "</select></div>";
  $("filter").onchange = (e) => navigate(view, e.target.value);
}
function rows(items) {
  if (!items.some((r) => r.key === selected)) selected = items[0]?.key || "";
  $("rows").innerHTML =
    items
      .map(
        (r, i) =>
          '<button data-focus="row' +
          i +
          '" aria-pressed="' +
          (selected === r.key) +
          '" class="row" data-index="' +
          i +
          '"><span class="copy"><strong>' +
          html(r.title) +
          '</strong><span class="meta">' +
          html(r.sub) +
          "</span></span>" +
          r.tag +
          "</button>",
      )
      .join("") || '<p class="empty">Sin resultados para este filtro.</p>';
  $("rows").onclick = (e) => {
    let el = e.target.closest("[data-index]");
    if (el) choose(items[el.dataset.index].key);
  };
  if (!items.length) {
    $("detail").innerHTML =
      '<h2>Todo despejado</h2><p>Prueba otro filtro para seguir revisando.</p><button data-filter="all" class="btn">Ver todos</button>';
    return false;
  }
  return true;
}
function openForm(title, fields, action, handler) {
  $("modalTitle").textContent = title;
  $("fields").innerHTML = fields;
  $("submit").textContent = action;
  $("error").textContent = "";
  submitAction = handler;
  $("modalTitle").parentElement.parentElement.scrollTop = 0;
  $("modalTitle").closest("dialog").showModal();
}
const modal = document.querySelector("dialog");
$("cancel").onclick = $("close").onclick = () => modal.close();
$("form").onsubmit = async (e) => {
  e.preventDefault();
  if ($("submit").disabled) return;
  $("submit").disabled = true;
  $("cancel").disabled = $("close").disabled = true;
  modal.oncancel = (e) => e.preventDefault();
  $("error").textContent = "";
  try {
    const result = await submitAction(
      Object.fromEntries(new FormData(e.target)),
    );
    modal.close();
    view = result.view || 0;
    filter = "all";
    selected = result.key;
    await refresh(result.message);
    if (matchMedia("(max-width: 800px)").matches) $("detail").scrollIntoView();
    $("detail").focus({ preventScroll: true });
  } catch (error) {
    $("error").textContent = error.message;
    $("error").tabIndex = -1;
    $("error").focus();
  } finally {
    $("submit").disabled = false;
    $("cancel").disabled = $("close").disabled = false;
    modal.oncancel = null;
  }
};
$("first").onclick = () => navigate(0);
$("second").onclick = () => navigate(1);
$("refresh").onclick = () => refresh("Vista actualizada.");
$("new").onclick = () => {
  if (state) createNew();
};
document.addEventListener("click", (e) => {
  const m = e.target.closest("[data-filter]");
  if (m) navigate(0, m.dataset.filter);
});

$("form").oninput = () => {
  $("error").textContent = "";
};
