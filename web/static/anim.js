// Animations de l'appli, sans bibliothèque (marche hors connexion).
// Rien n'est caché en CSS en attendant ce script : s'il plante, la page reste normale.
(function () {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var EXPO = "cubic-bezier(.16,1,.3,1)",          // départ rapide, arrivée très douce
      DOUX = "cubic-bezier(.215,.61,.355,1)",
      VA_VIENT = "cubic-bezier(.455,.03,.515,.955)",
      REBOND = "cubic-bezier(.34,1.56,.64,1)";
  var tous = function (sel, racine) { return Array.prototype.slice.call((racine || document).querySelectorAll(sel)); };
  var anime = function (el, images, duree, delai, courbe) {
    return el.animate(images, { duration: duree, delay: delai || 0, easing: courbe || EXPO, fill: "backwards" });
  };

  // Première visite de la session : tout ; changement de page : contenu ; même page (période) : courbes seulement.
  var dejaVu = sessionStorage.getItem("anim-intro"), avant = sessionStorage.getItem("anim-page");
  var genre = !dejaVu ? "intro" : avant === location.pathname ? "meme" : "page";
  sessionStorage.setItem("anim-intro", "1");
  sessionStorage.setItem("anim-page", location.pathname);

  // --- Menu latéral (une fois par session, écrans larges) ---
  var aside = document.querySelector("aside");
  if (genre === "intro" && aside && matchMedia("(min-width: 1024px)").matches) {
    anime(aside, [{ transform: "translateX(-40px)", opacity: 0 }, { transform: "none", opacity: 1 }], 900);
    tous(":scope > a, nav a, :scope > div > *", aside).forEach(function (el, i) {
      anime(el, [{ transform: "translateX(-12px)", opacity: 0 }, { transform: "none", opacity: 1 }], 500, 150 + i * 22, DOUX);
    });
    var actif = aside.querySelector('nav [aria-current]');
    if (actif) pastille(actif, function (p, fin) {
      p.animate([{ transform: "scaleY(.4)", opacity: 0 }, { transform: "none", opacity: 1 }],
        { duration: 600, delay: 500, easing: REBOND, fill: "backwards" }).finished.then(fin, fin);
    });
  }

  // --- Cartes en cascade, lignes d'opérations ---
  if (genre !== "meme") {
    tous("main section").forEach(function (el, i) {
      anime(el, [{ transform: "translateY(26px) scale(.985)", opacity: 0 }, { transform: "none", opacity: 1 }], 800, i * 60);
    });
    tous("[data-ligne]").slice(0, 12).forEach(function (el, i) {
      anime(el, [{ transform: "translateY(12px)", opacity: 0 }, { transform: "none", opacity: 1 }], 550, 200 + i * 40, DOUX);
    });
  }

  // --- Courbes qui se dessinent, aire et pointillés qui apparaissent ---
  tous("[data-trace]").forEach(function (el) {
    var l = el.getTotalLength();
    anime(el, [{ strokeDasharray: l + " " + l, strokeDashoffset: l }, { strokeDasharray: l + " " + l, strokeDashoffset: 0 }],
      1200, el.closest(".w-28") ? 300 : 0, VA_VIENT);
  });
  tous("[data-fondu]").forEach(function (el) {
    anime(el, [{ opacity: 0 }, { opacity: 1 }], 900, +el.dataset.fondu, DOUX);
  });

  if (genre !== "meme") {
    // --- Barres qui poussent (depuis la ligne du zéro), barres horizontales, anneau ---
    tous("svg").forEach(function (svg) {
      tous("[data-barre]", svg).forEach(function (el, i) {
        anime(el, [{ transform: "scaleY(0)" }, { transform: "none" }], 1000, 150 + i * 40);
      });
    });
    tous("[data-barre-h]").forEach(function (el, i) {
      anime(el, [{ transform: "scaleX(0)" }, { transform: "none" }], 1000, 200 + (i % 12) * 60);
    });
    tous("[data-anneau]").forEach(function (el, i) {
      var fin = el.getAttribute("stroke-dasharray"), total = 2 * Math.PI * +el.getAttribute("r");
      anime(el, [{ strokeDasharray: "0 " + total }, { strokeDasharray: fin }], 1100, 200 + i * 90);
    });

    // --- Montants qui défilent jusqu'à leur valeur ---
    var euros = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
    tous("[data-compte]").forEach(function (el) {
      var cible = parseFloat(el.dataset.compte), texte = el.textContent, debut = performance.now(), duree = 1200;
      if (!isFinite(cible)) return;
      var pas = function (t) {
        var k = Math.min(1, (t - debut) / duree), e = 1 - Math.pow(1 - k, 3);
        if (k < 1) { el.textContent = euros.format(cible * e).replace("-", "−"); requestAnimationFrame(pas); }
        else el.textContent = texte; // le texte exact du serveur
      };
      requestAnimationFrame(pas);
    });
  }

  // --- Messages (comme des notifications) ; secousse si erreur ---
  tous("[data-toast]").forEach(function (el) {
    var a = anime(el, [{ transform: "translateY(30px) scale(.94)", opacity: 0 }, { transform: "none", opacity: 1 }], 500, 0, REBOND);
    if (el.getAttribute("role") === "alert") a.finished.then(function () {
      el.animate([{ transform: "translateX(0)" }, { transform: "translateX(-8px)" }, { transform: "translateX(7px)" },
        { transform: "translateX(-5px)" }, { transform: "translateX(3px)" }, { transform: "translateX(0)" }], { duration: 420, easing: DOUX });
    }, function () {});
  });

  // --- Infobulle des courbes : petit glissement à l'apparition ---
  window.animerBulle = function (b) {
    b.animate([{ opacity: 0, translate: "0 -4px" }, { opacity: 1, translate: "0 0" }], { duration: 250, easing: DOUX });
  };

  // --- Bouton du thème : petit rebond ---
  tous("[data-pop]").forEach(function (el) {
    el.parentElement.addEventListener("click", function () {
      tous("[data-pop]", el.parentElement).forEach(function (s) {
        s.animate([{ transform: "scale(.7)" }, { transform: "none" }], { duration: 550, easing: "cubic-bezier(.34,2,.64,1)" });
      });
    });
  });

  // --- Survol (souris seulement) : bouton aimanté, lignes qui se soulèvent ---
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var vers = function (el, x, y, duree) {
      var cs = getComputedStyle(el).translate, de = cs === "none" ? "0px 0px" : cs;
      if (el._anim) el._anim.cancel();
      el._anim = el.animate([{ translate: de }, { translate: x + "px " + y + "px" }], { duration: duree, easing: DOUX, fill: "forwards" });
    };
    tous("[data-aimant]").forEach(function (el) {
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect();
        vers(el, (e.clientX - r.left - r.width / 2) * 0.2, (e.clientY - r.top - r.height / 2) * 0.28, 500);
      });
      el.addEventListener("pointerleave", function () { vers(el, 0, 0, 500); });
    });
    tous("[data-lift]").forEach(function (el) {
      el.addEventListener("pointerenter", function () { vers(el, 0, -4, 450); });
      el.addEventListener("pointerleave", function () { vers(el, 0, 0, 500); });
    });
  }

  // --- Pastille qui glisse vers le lien cliqué (menu et périodes), puis on change de page ---
  function pastille(lien, jouer) {
    var boite = lien.parentElement, cs = getComputedStyle(lien), p = document.createElement("span");
    if (getComputedStyle(boite).position === "static") boite.style.position = "relative";
    p.style.cssText = "position:absolute;z-index:0;pointer-events:none;background:" + cs.backgroundColor +
      ";box-shadow:" + cs.boxShadow + ";border-radius:" + cs.borderRadius;
    var place = function (el) { return { left: el.offsetLeft + "px", top: el.offsetTop + "px", width: el.offsetWidth + "px", height: el.offsetHeight + "px" }; };
    Object.assign(p.style, place(lien));
    tous(":scope > a", boite).forEach(function (a) { a.style.position = "relative"; a.style.zIndex = 1; });
    lien.style.background = "transparent"; lien.style.boxShadow = "none";
    boite.insertBefore(p, boite.firstChild);
    jouer(p, function () { p.remove(); lien.style.background = ""; lien.style.boxShadow = ""; }, place);
  }
  tous("aside nav a, nav[aria-label='Période'] a").forEach(function (lien) {
    lien.addEventListener("click", function (e) {
      var actif = lien.parentElement.querySelector("[aria-current]");
      if (!actif || actif === lien || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      pastille(actif, function (p, fin, place) {
        var de = place(actif), a = place(lien);
        p.animate([de, a], { duration: 300, easing: "cubic-bezier(.65,0,.35,1)", fill: "forwards" });
      });
      setTimeout(function () { location.href = lien.href; }, 280);
    });
  });
})();
// Retour arrière depuis le cache du navigateur : repartir d'une page propre (pastille déplacée).
addEventListener("pageshow", function (e) { if (e.persisted) location.reload(); });
