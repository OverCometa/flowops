"use strict";
const labels = {
  done: "Completada",
  waiting: "En espera",
  pending: "En cola",
  dead: "Error",
};
const opts = {
  all: "Todas",
  active: "Activas",
  dead: "Errores",
  done: "Completadas",
  duplicates: "Con duplicados",
};
const kinds = {
  ...labels,
  queued: "Entrada",
  duplicate: "Duplicado",
  conflict: "Conflicto",
  repair: "Reparación",
  route: "Ruta",
};
function render() {
  const { counts: c, jobs, plans, modes } = state;
  $("metrics").innerHTML =
    metric(c.done, "Completadas", "done") +
    metric(c.pending + c.waiting, "Activas", "active") +
    metric(c.dead, "Cola de errores", "dead") +
    metric(c.duplicates, "Duplicados", "duplicates");
  if (view) {
    const events = jobs
      .flatMap((j) => j.events)
      .sort((a, b) => b.n - a.n)
      .filter((e) => filter === "all" || e.kind === filter);
    tools(
      "Eventos",
      {
        all: "Todos",
        duplicate: "Duplicados",
        conflict: "Conflictos",
        repair: "Reparaciones",
        dead: "Errores",
      },
      events.length,
    );
    if (
      !rows(
        events.map((e) => ({
          key: String(e.n),
          title: e.id,
          sub: "#" + e.n + " · " + clock(e.at) + " UTC",
          tag: pill(e.kind, kinds[e.kind]),
        })),
      )
    )
      return;
    const e = events.find((x) => String(x.n) === selected);
    $("detail").innerHTML =
      "<small>Evento #" +
      e.n +
      "</small><h2>" +
      e.note +
      '</h2><p class="intro">' +
      date(e.at * 1000) +
      " · Ciclo " +
      e.cycle +
      " · Intento " +
      e.attempt +
      '</p><button class="btn" id="open">Ver ejecución ' +
      e.id +
      " →</button>";
    $("open").onclick = () => {
      navigate(0, "all", e.id);
      $("detail").focus();
    };
    return;
  }
  const list = jobs.filter(
    (j) =>
      filter === "all" ||
      filter === j.state ||
      (filter === "active" && ["pending", "waiting"].includes(j.state)) ||
      (filter === "duplicates" && j.events.some((e) => e.kind === "duplicate")),
  );
  tools("Ejecuciones", opts, list.length);
  if (
    !rows(
      list.map((j) => ({
        key: j.id,
        title: j.id,
        sub: plans[j.plan][0],
        tag: pill(j.state, labels[j.state]),
      })),
    )
  )
    return;
  const j = list.find((i) => i.id === selected),
    [name, target, action] = plans[j.plan];
  const duplicates = j.events.filter((e) => e.kind === "duplicate").length;
  $("detail").innerHTML =
    '<div class="line"><small>' +
    name +
    "</small>" +
    pill(j.state, labels[j.state]) +
    "</div><h2>" +
    j.id +
    "</h2><p>" +
    j.ref +
    " · " +
    modes[j.mode] +
    " · Ciclo " +
    j.cycle +
    (j.note ? " · " + html(j.note) : "") +
    "</p>" +
    '<div class="pipeline"><div class="node done"><strong>01 · Entrada</strong>Validada</div>→<div class="node ' +
    (j.attempt ? "done" : "pending") +
    '"><strong>02 · Ruta</strong>' +
    target +
    '</div>→<div class="node ' +
    j.state +
    '"><strong>03 · Efecto</strong>' +
    (j.effect ? action : "Sin confirmar") +
    "</div></div>" +
    '<div class="line"><p>Intentos <strong>' +
    j.attempt +
    "/3</strong> · Efectos <strong>" +
    (j.effect ? 1 : 0) +
    "</strong> · Duplicados <strong>" +
    duplicates +
    '</strong></p><button class="btn" id="repeat">Repetir entrada</button></div>' +
    (j.state === "dead"
      ? '<div class="hint"><div class="line">En cola de errores<button class="primary" id="repair">Recuperar</button></div></div>'
      : j.effect
        ? '<div class="hint">' +
          j.effect.result +
          (j.state === "waiting" ? " · Confirmación pendiente" : "") +
          " · " +
          clock(j.effect.at) +
          " UTC</div>"
        : '<div class="hint">Próximo intento · ' +
          clock(j.due) +
          " UTC</div>") +
    "<h3>Historial · UTC</h3>" +
    j.events
      .slice()
      .reverse()
      .map(
        (e) =>
          '<div class="event"><span class="code">' +
          clock(e.at) +
          "</span><span>" +
          e.note +
          "</span>" +
          pill(e.kind, "C" + e.cycle + " · " + e.attempt) +
          "</div>",
      )
      .join("");
  $("repeat").onclick = async () => {
    try {
      await request("jobs", {
        id: j.id,
        ref: j.ref,
        plan: j.plan,
        mode: j.mode,
        note: j.note,
      });
      await refresh("Duplicado registrado. Se conserva la ejecución original.");
    } catch (e) {
      show(e.message);
    }
  };
  if ($("repair"))
    $("repair").onclick = () =>
      openForm(
        "Recuperar ejecución",
        "<p>Se simulará la reparación del destino de " +
          j.id +
          " y se encolará una vez más con la misma clave. El historial se conserva.</p>" +
          '<label for="reason">Motivo de recuperación</label><select id="reason" name="reason"><option value="available">Destino disponible</option><option value="mapping">Ruta corregida</option><option value="manual">Comprobación manual</option></select>',
        "Reencolar",
        async (data) => {
          try {
            await request("jobs/" + j.id + "/redrive", data);
          } catch (e) {
            if (e.status && e.status < 500) throw e;
            const existing = await request("jobs/" + encodeURIComponent(j.id));
            if (existing.cycle === 2)
              return {
                key: j.id,
                message: "Segundo ciclo confirmado al consultar la clave.",
              };
            throw Error(
              "Estado incierto. Consulta la ejecución antes de reencolar.",
            );
          }
          return {
            key: j.id,
            message: "Reparación simulada. Reentrada registrada.",
          };
        },
      );
}
function choices(values) {
  return Object.entries(values)
    .map(
      ([k, v]) =>
        '<option value="' +
        k +
        '">' +
        (Array.isArray(v) ? v[0] : v) +
        "</option>",
    )
    .join("");
}
function createNew() {
  const suffix = crypto.randomUUID().slice(0, 12);
  openForm(
    "Nueva ejecución",
    '<label for="plan">Flujo</label><select name="plan" id="plan">' +
      choices(state.plans) +
      '</select><label for="id">Clave de idempotencia</label><input name="id" id="id" value="evt-' +
      suffix +
      '" pattern="[a-zA-Z0-9_\\-]{3,40}" maxlength="40" required><label for="ref">Referencia sintética</label><input id="ref" name="ref" value="CASO-' +
      suffix +
      '" required pattern="[a-zA-Z0-9_\\-]{2,36}" maxlength="36"><p>Letras sin acentos, números, guion y guion bajo.</p><label for="note">Descripción del trabajo · opcional</label><input id="note" name="note" maxlength="240" placeholder="Ejemplo ficticio, sin datos privados"><label for="mode">Simular respuesta</label><select name="mode" id="mode">' +
      choices(state.modes) +
      "</select><p>Máximo de 3 intentos. Pausas de 1 y 2 segundos ante fallos temporales.</p>",
    "Encolar",
    async (data) => {
      let r;
      try {
        r = await request("jobs", data);
      } catch (e) {
        if (e.status && e.status < 500) throw e;
        let existing;
        try {
          existing = await request("jobs/" + encodeURIComponent(data.id));
        } catch {
          throw Error(
            "Estado incierto. Conserva la clave " +
              data.id +
              " y los mismos datos para volver a intentarlo.",
          );
        }
        if (
          !["id", "plan", "ref", "mode", "note"].every(
            (k) => existing[k] === data[k],
          )
        )
          throw Error(
            "Conflicto de clave. La ejecución registrada tiene otros datos.",
          );
        return {
          key: data.id,
          message:
            "Respuesta perdida. Confirmamos la misma entrada por su clave, sin reenviarla.",
        };
      }
      return {
        key: r.id,
        message:
          r.result === "new"
            ? "Entrada registrada."
            : "Duplicado registrado. Se conserva la ejecución original.",
      };
    },
  );
}
refresh();
setInterval(() => {
  if (!modal.open && !document.hidden) refresh("", true);
}, 800);
