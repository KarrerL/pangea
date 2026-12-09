/* ==========================================================================
   PANGEA : galerie des photos du dîner (/photos/)
   La liste des photos est dans /photos/photos.json, remplie par
   outils/ajouter-photos.py. Liste vide : la page affiche « Les photos arrivent ».
   ========================================================================== */
(() => {
  const galerie = document.querySelector("[data-galerie]");
  const vide = document.querySelector(".galerie-vide");
  const dlg = document.querySelector(".visionneuse");
  if (!galerie || !dlg) return;
  const img = dlg.querySelector("img"), legende = dlg.querySelector(".visionneuse-legende"),
        compteur = dlg.querySelector(".visionneuse-compteur"), telecharger = dlg.querySelector(".visionneuse-telecharger");
  let photos = [], courante = 0;

  const afficher = (i) => {
    courante = (i + photos.length) % photos.length;
    const p = photos[courante];
    img.src = p.grande; img.alt = p.legende || "Photo du dîner du monde";
    legende.textContent = p.legende || "";
    compteur.textContent = `${courante + 1} / ${photos.length}`;
    telecharger.href = p.grande;
    [photos[courante + 1], photos[courante - 1]].forEach((q) => { if (q) new Image().src = q.grande; });   // précharge les voisines
  };
  const ouvrir = (i) => { afficher(i); dlg.showModal(); document.body.classList.add("tiroir-ouvert"); };
  const fermer = () => dlg.close();
  dlg.addEventListener("close", () => document.body.classList.remove("tiroir-ouvert"));
  dlg.querySelector("[data-fermer-photo]").addEventListener("click", fermer);
  dlg.querySelector("[data-prec]").addEventListener("click", () => afficher(courante - 1));
  dlg.querySelector("[data-suiv]").addEventListener("click", () => afficher(courante + 1));
  dlg.addEventListener("click", (e) => { if (e.target === dlg) fermer(); });
  dlg.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") afficher(courante - 1);
    if (e.key === "ArrowRight") afficher(courante + 1);
  });
  // glisser du doigt sur mobile
  let x0 = null;
  dlg.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  dlg.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) afficher(courante + (dx < 0 ? 1 : -1));
  });

  fetch(galerie.dataset.galerie, { cache: "no-cache" })
    .then((r) => (r.ok ? r.json() : []))
    .catch(() => [])
    .then((liste) => {
      photos = Array.isArray(liste) ? liste.filter((p) => p && p.grande && p.miniature) : [];
      if (!photos.length) return;   // aucune photo : on garde le message d'attente
      vide.hidden = true; galerie.hidden = false;
      photos.forEach((p, i) => {
        const b = document.createElement("button");
        b.type = "button"; b.className = "galerie-photo";
        b.setAttribute("aria-label", `Agrandir la photo ${i + 1}${p.legende ? " : " + p.legende : ""}`);
        const m = document.createElement("img");
        m.src = p.miniature; m.alt = p.legende || ""; m.loading = "lazy"; m.decoding = "async";
        if (p.largeur && p.hauteur) { m.width = p.largeur; m.height = p.hauteur; }
        b.append(m);
        b.addEventListener("click", () => ouvrir(i));
        galerie.append(b);
      });
      const G = window.gsap;
      if (G && !matchMedia("(prefers-reduced-motion: reduce)").matches && window.ScrollTrigger) {
        G.utils.toArray(".galerie-photo").forEach((b) => G.from(b, { opacity: 0, y: 40, duration: 1.2, ease: "expo.out", scrollTrigger: { trigger: b, start: "top 92%" } }));
        window.ScrollTrigger.refresh();
      }
    });
})();
