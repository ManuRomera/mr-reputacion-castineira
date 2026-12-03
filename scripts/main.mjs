// MR- La reputación del señor Castiñeira: importación de la aventura, paquete de MR- Dirección, piel de CoC7 y portada del mundo.
const ID = "mr-reputacion-castineira";
const PACK = `${ID}.aventura`;
const t = (k) => game.i18n.localize(`MRC.${k}`);
const raiz = (x) => x?.[0] ?? x;

Hooks.once("init", () => {
  game.settings.register(ID, "piel", {
    name: "MRC.Ajustes.piel.Name", hint: "MRC.Ajustes.piel.Hint", scope: "client", config: true, type: Boolean, default: true,
    onChange: (v) => document.body.classList.toggle("mrc-piel-on", v)
  });
  game.settings.register(ID, "importada", { scope: "world", config: false, type: Boolean, default: false });
  // Piel: solo una clase en las ventanas nativas de CoC7; el CSS hace el resto.
  Hooks.on("renderActorSheet", (app, html) => raiz(app.element ?? html)?.classList?.add("mrc-piel"));
  Hooks.on("renderActorSheetV2", (app) => app.element?.classList.add("mrc-piel"));
  Hooks.on("renderChatMessageHTML", (_m, html) => { if (html.querySelector?.(".coc7, .chat-card, .roll-result, .dice-roll")) html.classList.add("mrc-piel"); });
  Hooks.on("renderApplicationV2", (app) => { if (app.element?.classList.contains("coc7")) app.element.classList.add("mrc-piel"); });
  Hooks.on("renderDialog", (app, html) => { const el = raiz(app.element ?? html); if (el?.classList?.contains("coc7")) el.classList.add("mrc-piel"); });
});

/** Vacío = sin escenas ni actores: entonces se importa sin preguntar. */
const mundoVacio = () => game.scenes.size <= 1 && !game.actors.size && !game.journal.size; // la escena de serie de un mundo nuevo no cuenta
const importada = () => game.settings.get(ID, "importada") || game.scenes.some((s) => s.flags?.[ID]?.slug);

async function importar({ preguntar = true } = {}) {
  const pack = game.packs.get(PACK);
  if (!pack) return ui.notifications.error(t("Importar.SinPack"));
  if (preguntar) {
    const ok = await foundry.applications.api.DialogV2.confirm({
      window: { title: t("Importar.Titulo"), icon: "fa-solid fa-file-import" },
      content: `<p>${t("Importar.Aviso")}</p>`, yes: { label: t("Importar.Si"), icon: "fa-solid fa-file-import" },
      no: { label: t("Importar.No"), icon: "fa-solid fa-xmark" }, rejectClose: false
    });
    if (!ok) { await game.settings.set(ID, "importada", true); return; }
  }
  ui.notifications.info(t("Importar.Empieza"));
  const [adv] = await pack.getDocuments();
  await adv.import({ dialog: false });
  await game.settings.set(ID, "importada", true);
  await ponerPortada();
  // Con MR- Dirección activa la portada ella, para que su música mande.
  const portada = game.scenes.find((s) => s.flags?.[ID]?.slug === "e00");
  const dir = game.modules.get("mr-direccion");
  if (portada) await (dir?.active && dir.api?.dispatch ? dir.api.dispatch("activate", portada.id) : portada.activate());
  ui.notifications.info(t("Importar.Hecho"));
  game.journal.find((j) => j.flags?.[ID]?.clave === "guia")?.sheet.render(true);
}

/** Primer plano: baldosa con los objetos delanteros (mesas, barras, sillas…) por encima de las fichas, para que los personajes
 *  queden detrás. Los mundos importados antes de la 1.2.0 no la tienen: se añade a cada escena del módulo que no la lleve. */
async function primerosPlanos() {
  let mapa;
  try { mapa = await (await fetch(`modules/${ID}/content/primer-plano-escenas.json`)).json(); } catch { return; }
  for (const scene of game.scenes) {
    const src = mapa[scene.flags?.[ID]?.slug];
    if (!src || scene.tiles.some((t) => t.flags?.[ID]?.primerPlano)) continue;
    await scene.createEmbeddedDocuments("Tile", [{
      texture: { src, alphaThreshold: 0.75 }, x: 0, y: 0, width: scene.width, height: scene.height, elevation: 0.5,
      locked: true, occlusion: { mode: 0, alpha: 0 }, restrictions: { light: false, weather: false }, flags: { [ID]: { primerPlano: true } }
    }]);
  }
}

/** Portada del mundo: si no tiene fondo ni descripción, pone los del módulo. Nunca pisa lo que haya. */
async function ponerPortada() {
  const cambios = {};
  if (!game.world.background) cambios.background = `modules/${ID}/assets/portada-mundo.webp`;
  if (!game.world.description?.trim()) cambios.description = t("DescripcionMundo");
  if (!Object.keys(cambios).length) return;
  try {
    await foundry.utils.fetchJsonWithTimeout(foundry.utils.getRoute("setup"), {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "editWorld", id: game.world.id, ...cambios })
    });
  } catch (e) { console.warn(`${ID} | portada del mundo:`, e); }
}

// MR- Dirección: el paquete con música, efectos, figuras, ayudas, motivos, relojes e hitos de cada escena.
let registrado = false;
async function registrarDireccion(api) {
  if (registrado || !api?.registerPack) return;
  try {
    api.registerPack(await (await fetch(`modules/${ID}/content/direccion-es.json`)).json());
    registrado = true;
  } catch (e) { console.error(`${ID} | no se pudo registrar el paquete de MR- Dirección`, e); }
}
Hooks.on("mrDireccion.ready", registrarDireccion);

Hooks.once("ready", async () => {
  document.body.classList.toggle("mrc-piel-on", game.settings.get(ID, "piel"));
  const dir = game.modules.get("mr-direccion");
  if (dir?.active && dir.api) await registrarDireccion(dir.api);
  game.modules.get(ID).api = { importar: () => importar({ preguntar: !mundoVacio() }) };
  if (!game.user.isGM) return;
  if (importada()) { await primerosPlanos(); return ponerPortada(); }
  await importar({ preguntar: !mundoVacio() });
});
