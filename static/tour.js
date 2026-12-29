"use strict";
(() => {
  const title = "¿Se duplicó el ticket cuando se perdió la confirmación?",
    intro =
      "Vas a registrar una consulta ficticia de Tienda Norte. El servidor simula perder el acuse después de guardar. Revisa la clave y la hora del efecto.",
    steps = [
      [
        "Crear ticket con fallo",
        "Espera unos segundos. Comprueba dos intentos y un solo efecto. En Historial deben verse la pérdida y la confirmación posterior.",
      ],
      [
        "Repetir la misma entrada",
        "El contador de duplicados debe aumentar. La hora del efecto y la clave deben permanecer iguales.",
      ],
      [
        "Cambiar la referencia sin cambiar la clave",
        "Debe aparecer un conflicto 409. En Auditoría, filtra Conflictos para ver el intento rechazado.",
      ],
    ],
    why =
      "Antes de reenviar una solicitud incierta se consulta su identidad. El resultado solo es válido dentro de esta base local.";
  let current = 0,
    code = crypto.randomUUID().slice(0, 7);
  const start = $("practice"),
    panel = document.createElement("section");
  panel.lang = "es";
  panel.id = "guide";
  panel.hidden = true;
  panel.setAttribute("aria-labelledby", "guideTitle");
  document.querySelector("main").prepend(panel);
  panel.innerHTML =
    '<div><small>PRÁCTICA · 2 A 3 MINUTOS · DATOS FICTICIOS</small><h2 id="guideTitle"></h2><p id="guideIntro"></p></div><div><p role="status" id="observed"></p><b id="guideCount"></b><p id="guideAction"></p><button id="execute"></button></div>';
  $("guideTitle").textContent = title;
  $("guideIntro").textContent = intro;
  const action = $("execute");
  function paintGuide() {
    $("guideCount").textContent =
      current === 3 ? "Por qué importa" : "Paso " + (current + 1) + " de 3";
    $("guideAction").textContent = current === 3 ? why : steps[current][1];
    action.textContent =
      current === 3 ? "Repetir recorrido" : steps[current][0];
  }
  start.onclick = () => {
    panel.hidden = !panel.hidden;
    start.textContent = panel.hidden ? "Probar demo" : "Cerrar guía";
    start.setAttribute("aria-expanded", String(!panel.hidden));
    if (!panel.hidden) {
      paintGuide();
      action.focus({ preventScroll: true });
      scrollTo(0, 0);
    }
  };
  async function step(i) {
    const id = "norte-" + code;
    const data = {
      id,
      plan: "handoff",
      mode: "lost",
      ref: i === 2 ? "CASO-DISTINTO" : "NORTE-202",
    };
    let result;
    try {
      result = (await request("jobs", data)).result;
    } catch (e) {
      if (i === 2 && e.status === 409) result = "409 · " + e.message;
      else throw e;
    }
    view = 0;
    filter = "all";
    selected = id;
    for (let j = 0; j < 18; j++) {
      const current = await request("jobs/" + id);
      if (current.state === "done") break;
      await new Promise((resolve) => setTimeout(resolve, 250));
    }
    await refresh("Consulta de prueba actualizada.");
    const job = state?.jobs.find((j) => j.id === id);
    if (!job?.effect || readError)
      throw Error("Todavía no se ha confirmado. Repite con la misma clave.");
    const duplicates = job.events.filter((e) => e.kind === "duplicate").length;
    return {
      ok:
        job.attempt === 2 &&
        job.ref === "NORTE-202" &&
        (i === 0 ||
          (i === 1 && result === "duplicate") ||
          (i === 2 && result.startsWith("409"))),
      text:
        (i === 2 ? result + " · " : "") +
        job.attempt +
        " intentos · 1 efecto a las " +
        clock(job.effect.at) +
        " UTC · " +
        duplicates +
        " duplicados.",
    };
  }
  action.onclick = async () => {
    if (current === 3) {
      current = 0;
      code = crypto.randomUUID().slice(0, 7);
      $("observed").textContent = "";
      paintGuide();
      return;
    }
    action.disabled = true;
    $("observed").textContent = "Comprobando el resultado…";
    try {
      const r = await step(current);
      $("observed").textContent =
        (r.ok
          ? "Paso " + (current + 1) + " verificado · "
          : "Resultado distinto del esperado · ") + r.text;
      if (r.ok) current++;
      paintGuide();
    } catch (e) {
      $("observed").textContent =
        e.message + " Revisa el estado antes de repetir.";
    } finally {
      action.disabled = false;
      action.focus({ preventScroll: true });
    }
  };
  if (location.hash === "#practica") start.click();
})();
