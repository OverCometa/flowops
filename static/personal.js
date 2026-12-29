"use strict";
(() => {
  if (location.search !== "?personal=1") return;
  $("practice").hidden = true;
  const panel = document.createElement("section");
  panel.lang = "es";
  panel.id = "personal";
  panel.innerHTML = `<small>MIS EJEMPLOS · SESIÓN LOCAL TEMPORAL</small><h2>Ensaya un trabajo local</h2><p>Pulsa Definir trabajo. Elige una ruta y completa la referencia, descripción, clave y modo de fallo. La descripción se conserva como texto y no se ejecuta. Sin conexiones externas.</p>
<div class="buttons"><button id="custom">Definir trabajo</button><button id="template">Plantilla JSON</button><label>Importar para revisar · máximo 8 KiB<input type="file" id="jobfile" accept=".json"></label></div><p>Con Sin fallos espera un intento. Con Confirmación perdida espera dos intentos y un efecto. Usa Repetir entrada para comprobar duplicados. Abre Auditoría para revisar el motivo de un rechazo.</p><p id="result" role="status" tabindex="-1"></p><p>Solo datos inventados. No escribas secretos ni información de clientes. Para limpiar la sesión, termina el iniciador con Intro y vuelve a abrir Mis ejemplos. Las descargas permanecen.</p>`;
  document.querySelector("main").prepend(panel);
  const result = $("result");
  function say(message) {
    result.textContent = message;
    result.focus({ preventScroll: true });
  }
  function download(name, txt) {
    const a = document.createElement("a");
    const url = URL.createObjectURL(
      new Blob([txt], { type: "text/plain;charset=utf-8" }),
    );
    a.href = url;
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  }
  $("custom").onclick = () => {
    if (!state)
      return say("Espera a que se cargue la vista o pulsa Actualizar.");
    createNew();
  };
  $("template").onclick = () =>
    download(
      "trabajo.json",
      JSON.stringify(
        {
          id: "consulta-72",
          ref: "PED-72",
          plan: "handoff",
          mode: "ok",
          note: "Consulta ficticia sobre envío",
        },
        null,
        2,
      ),
    );
  $("jobfile").onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    e.target.value = "";
    if (f.size > 8192) return say("Supera 8 KiB. Importa un solo trabajo.");
    let data;
    try {
      data = JSON.parse(
        new TextDecoder("utf-8", { fatal: true }).decode(await f.arrayBuffer()),
      );
    } catch {
      return say("JSON inválido. Comprueba la sintaxis y codificación UTF-8.");
    }
    if (
      !data ||
      Array.isArray(data) ||
      typeof data !== "object" ||
      Object.keys(data).some(
        (k) => !["id", "ref", "plan", "mode", "note"].includes(k),
      )
    )
      return say("Usa únicamente id, ref, plan, mode y note.");
    if (typeof data.id !== "string" || !/^[a-zA-Z0-9_-]{3,40}$/.test(data.id))
      return say(
        "id debe tener de 3 a 40 caracteres ASCII, números o guiones.",
      );
    if (typeof data.ref !== "string" || !/^[a-zA-Z0-9_-]{2,36}$/.test(data.ref))
      return say(
        "ref debe tener de 2 a 36 caracteres ASCII, números o guiones.",
      );
    if (
      !state ||
      typeof data.plan !== "string" ||
      !Object.hasOwn(state.plans, data.plan)
    )
      return say("plan debe ser handoff o return.");
    if (typeof data.mode !== "string" || !Object.hasOwn(state.modes, data.mode))
      return say("mode debe ser ok, lost, exhaust, permanent o temporary.");
    if (
      data.note !== undefined &&
      (typeof data.note !== "string" ||
        data.note.length > 240 ||
        /[\r\n]/.test(data.note))
    )
      return say("note admite una línea de hasta 240 caracteres.");
    say("Trabajo validado. Revisa los datos antes de encolarlo.");
    createNew();
    for (const [k, v] of Object.entries(data)) $(k).value = v;
  };
})();
