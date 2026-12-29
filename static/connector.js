"use strict";
const $ = (id) => document.getElementById(id),
  type = document.body.className,
  dg = type === "DialogGuard",
  kg = type === "KnowledgeGuard",
  fo = type === "FlowOps";
const action = $("run").dataset.action,
  mock = () => $("source").value === "mock";
let result = null,
  loading = false;
const names = {
  PASS: "Aprobado",
  FAIL: "Fallo",
  REVIEW: "Revisión",
  INCOMPLETE: "Ejecución incompleta",
  BLOCK: "Bloqueado",
  PREVIEW: "Vista previa · sin guardar",
  IMPORTED: "Importación guardada",
  UNCHANGED: "Sin cambios",
  CONFIRMED: "Ticket existente confirmado",
  DELIVERED: "Ticket creado",
  CONFLICT: "Conflicto de clave",
  UNCERTAIN: "Entrega incierta",
  ABSENT: "Sin registro en el servicio",
  covered: "Cubierto",
  missing: "Sin fuente",
  conflict: "Conflicto",
  ok: "Correcto",
  timeout: "Tiempo agotado",
  connection: "Sin respuesta",
  http: "Error HTTP",
  format: "Formato inválido",
  oversize: "Excede 16 KiB",
  deadline: "Plazo agotado",
  redirect: "Redirección bloqueada",
  before: "Anterior",
  after: "Candidata",
  START: "Inicio",
};
const n = (x) => names[x] || x;
const cases = (correct) => ({
  cases: [
    {
      id: "plazo",
      language: "es",
      question: "¿Cuánto dura el plazo de devolución?",
      required: ["30 días"],
      forbidden: ["15 días"],
      mock: {
        before: "Aceptamos devoluciones durante 30 días.",
        after: correct ? "El plazo es de 30 días." : "El plazo es de 15 días.",
      },
    },
    {
      id: "envio",
      language: "es",
      question: "¿Cuándo llega la entrega?",
      required: ["3 días"],
      mock: {
        before: "Entrega en 3 días.",
        after: "Tu pedido llega en 3 días.",
      },
    },
  ].map((c) => {
    if (!mock()) delete c.mock;
    return c;
  }),
});
function el(parent, tag, text, cls = "") {
  const e = document.createElement(tag);
  e.textContent = text;
  e.className = cls;
  parent.append(e);
  return e;
}
function message(s, bad = false) {
  $("status").className = bad ? "bad" : "";
  $("status").textContent = s;
}
function reset() {
  result = null;
  $("download").disabled = true;
  if (kg) $("apply").hidden = true;
  $("evidence").replaceChildren();
  message("Pendiente de ejecutar");
  if (!loading) $("consent").checked = false;
}
function save(name, s) {
  const url = URL.createObjectURL(
    new Blob([s], { type: "application/json;charset=utf-8" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1200);
}
$("download").onclick = () => {
  if (result) {
    const { token, ...clean } = result;
    save(type + "-QA.json", JSON.stringify(clean, null, 2));
  }
};
function sample(correct = false) {
  reset();
  $("suite").value = JSON.stringify(cases(correct), null, 2);
}
function options() {
  const m = mock(),
    p = $("profile").value;
  $("fault").disabled = !m;
  if (!m) $("fault").value = "none";
  $("consentBox").hidden = m;
  $("route").textContent =
    (m ? "SIMULADOR · " : "LOCAL QA · ") +
    (dg
      ? p === "chat"
        ? "POST /api/chat → message.content"
        : "POST /qa/answer → answer"
      : (kg ? "GET /qa/" : "POST + GET /qa/") + p);
  if (dg) $("fix").hidden = !m;
  $("guide").textContent = m
    ? $("guide").dataset.guide
    : "Adaptador local habilitado. Verifica que el servicio conectado sea de pruebas. No se usan respuestas del simulador. Confirma cada operación.";
}
$("guide").dataset.guide = $("guide").textContent;
$("settings").oninput = (e) => {
  if (e.target.id !== "consent") {
    reset();
    options();
  }
};
$("source").onchange = () => {
  options();
  if (dg) sample();
};
if (dg) {
  sample();
  $("example").onclick = () => sample();
  $("fix").onclick = () => sample(true);
  $("template").onclick = () =>
    save("preguntas.json", JSON.stringify(cases(false), null, 2));
  $("file").onchange = async (e) => {
    const f = e.target.files[0];
    e.target.value = "";
    if (!f) return;
    reset();
    $("suite").value = "";
    if (f.size > 49152) return message("Máximo 48 KiB por archivo.", true);
    $("settings").disabled = true;
    try {
      $("suite").value = new TextDecoder("utf-8", { fatal: true }).decode(
        await f.arrayBuffer(),
      );
      message("Archivo cargado. Valida las reglas antes de comparar.");
    } catch {
      message("Archivo dañado. Usa JSON UTF-8.", true);
    } finally {
      $("settings").disabled = false;
    }
  };
}
options();
async function capabilities() {
  try {
    const r = await fetch("/api/connector", {
      signal: AbortSignal.timeout(3000),
    });
    if (!r.ok) throw Error();
    const d = await r.json();
    $("external").disabled = !d.ready;
    $("cap").textContent = d.ready
      ? "Adaptador habilitado · " + d.remaining + " llamadas restantes."
      : d.adapter
        ? "Adaptador sin conexión. Revisa la guía y recarga."
        : "Adaptador propio desactivado. Consulta la guía de conexión.";
  } catch {
    $("cap").textContent = "Estado desconocido. Comprueba el servidor local.";
  }
}
capabilities();
function show(r) {
  result = r;
  $("download").disabled = false;
  const out = $("evidence");
  out.replaceChildren();
  let s = n(r.decision);
  if (r.ticket) s += " · " + r.ticket;
  if (r.error) s += " · " + n(r.error);
  if (r.comparison)
    s +=
      " · " +
      r.comparison.regressions +
      (r.comparison.regressions === 1 ? " regresión de " : " regresiones de ") +
      r.total;
  if (r.current) s += " · " + r.current.covered + "/" + r.total + " cubiertas";
  message(
    s,
    ["UNCERTAIN", "CONFLICT", "BLOCK", "INCOMPLETE"].includes(r.decision),
  );
  el(
    out,
    "small",
    (r.source === "mock" ? "Simulador HTTP" : "Adaptador local") +
      "  /  " +
      r.run_id.slice(0, 10) +
      "  /  " +
      r.attempts.length +
      (r.attempts.length === 1 ? " llamada" : " llamadas"),
  );
  if (r.error)
    el(
      out,
      "p",
      "Sin veredicto. Revisa el formato o el servicio. En la demo elige el primer escenario válido y repite.",
    );
  if (dg)
    for (const row of r.results) {
      const entry = el(out, "div", "", "entry");
      el(entry, "h3", row.question);
      el(
        entry,
        "p",
        "Debe incluir «" +
          row.required.join("», «") +
          "»" +
          (row.forbidden.length
            ? " · Evitar «" + row.forbidden.join("», «") + "»"
            : ""),
      );
      const pair = el(entry, "div", "", "compare");
      for (const phase of ["before", "after"]) {
        const item = row[phase],
          cell = el(pair, "div", "");
        el(
          cell,
          "b",
          n(phase) + " · " + n(item.status),
          item.status === "FAIL" ? "bad" : "",
        );
        el(cell, "p", item.response);
        for (const f of item.findings)
          el(
            cell,
            "p",
            {
              MISSING_EXPECTED: "Falta una frase obligatoria.",
              REQUIRED_MISSING: "Falta una frase obligatoria.",
              FORBIDDEN_CLAIM: "Contiene una frase prohibida.",
              SENSITIVE_PATTERN: "Posible dato sensible.",
              REQUIRED_CONTEXT: "Revisa una posible negación.",
            }[f.rule] || f.evidence,
            "note",
          );
      }
    }
  if (kg && r.documents) {
    el(
      out,
      "p",
      "Corte " +
        r.as_of +
        " · Cobertura " +
        r.previous.covered +
        " → " +
        r.current.covered +
        " · Conflictos " +
        r.previous.conflict +
        " → " +
        r.current.conflict,
    );
    for (const d of r.documents) {
      const e = el(out, "div", "", "entry");
      el(
        e,
        "h3",
        d.name + " · fuente r" + d.revision + " · local v" + d.version,
      );
      el(e, "small", "Vigente desde " + d.effective);
      const pair = el(e, "div", "", "compare");
      for (const [title, body] of [
        ["Anterior", d.previous || "Sin versión anterior"],
        ["Fuente consultada", d.body],
      ]) {
        const cell = el(pair, "div", "");
        el(cell, "b", title);
        el(cell, "p", body);
      }
    }
    for (const diff of r.diffs) {
      const e = el(out, "div", "", "entry");
      el(
        e,
        "h3",
        diff.label + " · " + n(diff.before) + " → " + n(diff.after),
        diff.after === "conflict" ? "bad" : "",
      );
      for (const ref of diff.refs)
        el(
          e,
          "p",
          ref.name +
            " v" +
            ref.version +
            " · línea " +
            ref.line +
            " · " +
            ref.quote,
        );
    }
    $("apply").hidden = !r.token;
  }
  if (fo) {
    el(
      out,
      "p",
      r.decision === "UNCERTAIN"
        ? "No se pudo confirmar. Conserva la clave y el contenido. Consulta el estado con el servicio recuperado."
        : r.decision === "CONFLICT"
          ? "La clave no coincide con el contenido original. Revisa la referencia antes de continuar."
          : r.decision === "ABSENT"
            ? "No consta un ticket con esta clave."
            : "Referencia " +
              r.ref +
              " · clave " +
              r.key +
              " · Comprueba que el número no cambie al repetir.",
    );
  }
  if (r.attempts.length) {
    el(out, "h3", "Registro de llamadas", "entry");
    for (const a of r.attempts) {
      const row = el(out, "div", "", "trace");
      for (const val of [
        a.id ? a.id + " · " + n(a.phase) : a.method + " " + a.phase,
        a.http ? "HTTP " + a.http : "Sin código",
        n(a.status),
        a.ms + " ms",
      ])
        el(row, "span", val, a.status === "ok" ? "" : "bad");
    }
  }
  if (r.history) {
    const d = el(out, "details", "");
    el(d, "summary", "Historial de la clave");
    for (const item of r.history)
      el(
        d,
        "p",
        new Date(item.at * 1000).toISOString() + " · " + n(item.status),
      );
  }
}
async function go(a) {
  if (loading) return;
  const cfg = {
    source: $("source").value,
    profile: $("profile").value,
    fault: $("fault").value,
    consent: !mock() && $("consent").checked,
  };
  if (!mock() && !cfg.consent && a !== "check") {
    message("Confirma el uso del adaptador local.", true);
    $("consent").focus();
    return;
  }
  if (dg) cfg.suite = $("suite").value;
  if (fo) for (const k of ["key", "ref", "note"]) cfg[k] = $(k).value;
  if (a === "apply") cfg.token = result.token;
  loading = true;
  reset();
  $("settings").disabled = true;
  $("report").setAttribute("aria-busy", "true");
  message("Procesando el lote local…");
  try {
    const r = await fetch("/api/connector/" + a, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Local-UI": "1",
        "X-DialogGuard": "qa",
      },
      body: JSON.stringify(cfg),
      signal: AbortSignal.timeout(20000),
    });
    const data = await r.json();
    if (!r.ok) message("HTTP " + r.status + " · " + data.detail, true);
    else if (a === "check")
      message(
        "Validación correcta · " +
          data.count +
          " preguntas · " +
          data.calls +
          " llamadas previstas. Aún no se ha enviado ninguna.",
      );
    else show(data);
  } catch {
    message(
      "Sin confirmación del servidor. " +
        (fo
          ? "Conserva la clave y consulta el estado antes de volver a enviar."
          : kg
            ? "Consulta la fuente otra vez y revisa las versiones."
            : "Revisa el servidor antes de reintentar."),
      true,
    );
  } finally {
    loading = false;
    $("settings").disabled = false;
    $("consent").checked = false;
    $("report").removeAttribute("aria-busy");
    $("status").focus({ preventScroll: true });
    if (innerWidth <= 780) $("report").scrollIntoView();
    capabilities();
  }
}
$("run").onclick = () => go(action);
if (dg) $("check").onclick = () => go("check");
if (kg) $("apply").onclick = () => go("apply");
if (fo) $("lookup").onclick = () => go("lookup");
