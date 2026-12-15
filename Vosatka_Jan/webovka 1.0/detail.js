// ===== DETAIL.JS – stránka s detailem jednoho auta (auto.html) =====

// Texty podle kategorie a paliva (popis, výbava, kontrola).
// Zatím jsou obecné, můžeš je přepsat podle skutečných aut.
var popisy = {
  luxusni: "Reprezentativní vůz s tichou kabinou a bohatou výbavou.",
  osobni: "Praktické auto do města i na dojíždění, s nízkými náklady na provoz.",
  suv: "Prostorné auto s vyšším posedem, vhodné pro rodinu i výlety.",
  dodavky: "Spolehlivý pracovní vůz s velkým prostorem pro náklad.",
  sportovni: "Auto, které je radost řídit: svižné a přesné.",
  pickupy: "Odolný pracovní stroj s vysokou nosností."
};
var palivoText = {
  Nafta: "Úsporný naftový motor se hodí na dlouhé trasy.",
  Benzín: "Benzínový motor je svižný a nenáročný na údržbu.",
  Hybrid: "Hybridní pohon šetří palivo hlavně ve městě.",
  Elektro: "Elektrický pohon je tichý a levný na provoz."
};
var kontrola = ["Nájezd ověřen v databázích", "Kompletní servisní historie", "Kontrola karoserie a laku", "Diagnostika motoru a elektroniky", "Prohlídka brzd, podvozku a pneumatik"];

// Z pole textů vyrobí seznam odrážek <li>...</li>
function udelejSeznam(pole) {
  var html = "";
  for (var i = 0; i < pole.length; i++) {
    html += "<li>" + pole[i] + "</li>";
  }
  return html;
}

// 1) Z adresy zjistíme, které auto chce návštěvník vidět.
//    Adresa vypadá třeba takhle: auto.html?id=7  → id je 7
var id = Number(new URLSearchParams(window.location.search).get("id"));

// 2) V seznamu aut najdeme to s tímto id.
var auto = null;
for (var i = 0; i < auta.length; i++) {
  if (auta[i].id === id) {
    auto = auta[i];
  }
}

var misto = document.getElementById("detail");   // sem vložíme obsah stránky

if (auto === null) {
  // Auto s takovým id neexistuje
  misto.innerHTML = '<a class="zpet" href="index.html#nabidka">← Zpět na nabídku</a><h1>Auto nenalezeno</h1>';
} else {
  // 3) Najdeme ostatní auta ze stejné kategorie (pro odkazy dole)
  var podobna = "";
  for (var j = 0; j < auta.length; j++) {
    if (auta[j].kategorie === auto.kategorie && auta[j].id !== auto.id) {
      podobna += '<a href="auto.html?id=' + auta[j].id + '"><span>' + auta[j].nazev + '</span><strong>' + formatCeny(auta[j].cena) + '</strong></a>';
    }
  }

  // 4) Poskládáme celou stránku
  misto.innerHTML =
    '<a class="zpet" href="index.html#nabidka">← Zpět na nabídku</a>' +
    '<div class="detail-hlavni">' +
      '<div class="detail-obrazek">' + kresliAuto(auto) + '</div>' +
      '<div>' +
        '<span class="stitek" style="position:static">' + kategorie[auto.kategorie] + '</span>' +
        '<h1>' + auto.nazev + '</h1>' +
        '<div class="cena">' + formatCeny(auto.cena) + '</div>' +
        '<p>' + popisy[auto.kategorie] + ' ' + palivoText[auto.palivo] + ' Auto vám rádi ukážeme a vezmeme vás na zkušební jízdu.</p>' +
        '<a class="tlacitko" href="index.html?auto=' + auto.id + '#kontakt">Mám zájem o toto auto</a>' +
      '</div>' +
    '</div>' +
    '<div class="sloupce">' +
      '<div><h2>Parametry</h2><ul>' +
        '<li>Rok výroby: ' + auto.rok + '</li>' +
        '<li>Nájezd: ' + formatNajezdu(auto.najezd) + '</li>' +
        '<li>Palivo: ' + auto.palivo + '</li>' +
        '<li>Převodovka: ' + auto.prevodovka + '</li>' +
        '<li>Záruka: 6 měsíců</li>' +
      '</ul></div>' +
      '<div><h2>Výbava</h2><ul>' + udelejSeznam(vybava[auto.kategorie]) + '</ul></div>' +
      '<div><h2>Co jsme zkontrolovali</h2><ul>' + udelejSeznam(kontrola) + '</ul></div>' +
    '</div>' +
    '<h2>Další auta v kategorii ' + kategorie[auto.kategorie] + '</h2>' +
    '<div class="podobna">' + podobna + '</div>';

  // Název stránky v záložce prohlížeče
  document.title = auto.nazev + " – Autobazar Vozovna";
}
