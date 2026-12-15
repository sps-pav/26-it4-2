// ===== HLAVNI.JS – chování úvodní stránky (index.html) =====
// Tady se děje "kouzlo": filtrování aut a vykreslení karet.

// Si pamatujeme, která kategorie je zrovna vybraná. Na začátku "vše".
var vybranaKategorie = "vse";

// Zkratka: místo dlouhého document.getElementById("neco") napíšeme jen $("neco")
function $(id) {
  return document.getElementById(id);
}

// ----- Naplnění nabídek "Značka" a "Palivo" -----
// Vezme seznam aut a vrátí jen jedinečné hodnoty (každou značku jednou).
function jedinecneHodnoty(nazevUdaje) {
  var vysledek = [];
  for (var i = 0; i < auta.length; i++) {
    var hodnota = auta[i][nazevUdaje];
    if (vysledek.indexOf(hodnota) === -1) {   // ještě tam není? tak ji přidej
      vysledek.push(hodnota);
    }
  }
  return vysledek;
}

// Vloží do <select> první volbu ("Všechny...") a pak všechny hodnoty ze seznamu.
function naplnVyber(idVyberu, prvniVolba, hodnoty) {
  var html = '<option value="">' + prvniVolba + '</option>';
  for (var i = 0; i < hodnoty.length; i++) {
    html += '<option value="' + hodnoty[i] + '">' + hodnoty[i] + '</option>';
  }
  $(idVyberu).innerHTML = html;
}

// ----- Tlačítka kategorií -----
function vykresliKategorie() {
  var html = "";
  for (var kod in kategorie) {                // projde všechny kategorie
    var pocet = 0;
    for (var i = 0; i < auta.length; i++) {   // spočítá auta v kategorii
      if (kod === "vse" || auta[i].kategorie === kod) { pocet++; }
    }
    var trida = (kod === vybranaKategorie) ? "aktivni" : "";   // vybrané tlačítko zvýrazníme
    html += '<button class="' + trida + '" onclick="vyberKategorii(\'' + kod + '\')">' + kategorie[kod] + ' (' + pocet + ')</button>';
  }
  $("kategorie").innerHTML = html;
}

// Zavolá se po kliknutí na tlačítko kategorie
function vyberKategorii(kod) {
  vybranaKategorie = kod;
  vykresliKategorie();
  zobrazAuta();
}

// ----- Jedna karta auta (vrací kousek HTML jako text) -----
function vytvorKartu(a) {
  var odkaz = "auto.html?id=" + a.id;   // odkaz na detail, např. auto.html?id=7
  return '<article class="karta">' +
    '<a class="obrazek" href="' + odkaz + '"><span class="stitek">' + kategorie[a.kategorie] + '</span>' + kresliAuto(a) + '</a>' +
    '<div class="telo-karty">' +
      '<h3><a href="' + odkaz + '">' + a.nazev + '</a></h3>' +
      '<p class="udaje">' + a.rok + ' · ' + formatNajezdu(a.najezd) + ' · ' + a.palivo + ' · ' + a.prevodovka + '</p>' +
      '<div class="dole"><span class="cena">' + formatCeny(a.cena) + '</span><a class="tlacitko" href="' + odkaz + '">Detail</a></div>' +
    '</div>' +
  '</article>';
}

// ----- Pomocná funkce pro hledání -----
// Převede text na malá písmena a odstraní diakritiku,
// takže "skoda" najde i "Škoda" a "GOLF" najde i "Golf".
function upravProHledani(text) {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

// ----- Rozšířené hledání: pomocné funkce -----
// Prázdné políčko = "bez omezení", proto vrátíme výchozí hodnotu
function cislo(text, vychozi) {
  if (text === "") { return vychozi; }
  return Number(text);
}

// Vykreslí zaškrtávátka pro všechny druhy výbavy (každou jen jednou)
function vykresliVybavu() {
  var vsechny = [];
  for (var kat in vybava) {
    for (var i = 0; i < vybava[kat].length; i++) {
      if (vsechny.indexOf(vybava[kat][i]) === -1) { vsechny.push(vybava[kat][i]); }
    }
  }
  var html = "";
  for (var j = 0; j < vsechny.length; j++) {
    html += '<label><input type="checkbox" value="' + vsechny[j] + '"> ' + vsechny[j] + '</label>';
  }
  $("vybava-box").innerHTML = html;
}

// Vrátí seznam názvů výbavy, které jsou zaškrtnuté
function zaskrtnutaVybava() {
  var pole = [];
  var krizky = $("vybava-box").getElementsByTagName("input");
  for (var i = 0; i < krizky.length; i++) {
    if (krizky[i].checked) { pole.push(krizky[i].value); }
  }
  return pole;
}

// Má auto VŠECHNU požadovanou výbavu? (výbava se bere podle kategorie auta)
function maVybavu(auto, potrebna) {
  for (var i = 0; i < potrebna.length; i++) {
    if (vybava[auto.kategorie].indexOf(potrebna[i]) === -1) { return false; }
  }
  return true;
}

// ----- Hlavní funkce: vybere auta podle filtrů a zobrazí je -----
function zobrazAuta() {
  var maxCena = Number($("cena").value);   // hodnota z posuvníku
  var znacka = $("znacka").value;          // "" znamená "všechny"
  var palivo = $("palivo").value;
  var hledany = upravProHledani($("hledani").value);   // co návštěvník napsal do řádku

  // Rozšířené hledání
  var rokOd = cislo($("rok-od").value, 0);
  var rokDo = cislo($("rok-do").value, 9999);
  var najezdOd = cislo($("najezd-od").value, 0);
  var najezdDo = cislo($("najezd-do").value, 99999999);
  var prevodovka = $("prevodovka").value;
  var barva = $("barva").value;
  var potrebnaVybava = zaskrtnutaVybava();
  var razeni = $("razeni").value;

  // Spočítáme zapnuté rozšířené filtry, číslo ukážeme na tlačítku
  var pocetFiltru = potrebnaVybava.length;
  if ($("rok-od").value !== "") { pocetFiltru++; }
  if ($("rok-do").value !== "") { pocetFiltru++; }
  if ($("najezd-od").value !== "") { pocetFiltru++; }
  if ($("najezd-do").value !== "") { pocetFiltru++; }
  if (prevodovka !== "") { pocetFiltru++; }
  if (barva !== "") { pocetFiltru++; }
  $("rozsirene-tlacitko").textContent = "Rozšířené hledání" + (pocetFiltru > 0 ? " (" + pocetFiltru + ")" : "");

  // Text vedle posuvníku
  $("cena-text").textContent = (maxCena >= 3000000) ? "Bez omezení" : formatCeny(maxCena);

  // 1) Vybereme auta, která splňují VŠECHNY podmínky (&& znamená "a zároveň")
  var vybrana = [];
  for (var i = 0; i < auta.length; i++) {
    var a = auta[i];
    var projde = a.cena <= maxCena
              && (vybranaKategorie === "vse" || a.kategorie === vybranaKategorie)
              && (znacka === "" || a.znacka === znacka)
              && (palivo === "" || a.palivo === palivo)
              && (hledany === "" || upravProHledani(a.nazev).indexOf(hledany) !== -1)
              && a.rok >= rokOd && a.rok <= rokDo
              && a.najezd >= najezdOd && a.najezd <= najezdDo
              && (prevodovka === "" || a.prevodovka === prevodovka)
              && (barva === "" || nazevBarvy(a) === barva)
              && maVybavu(a, potrebnaVybava);
    if (projde) {
      vybrana.push(a);
    }
  }

  // 2) Seřadíme je, pokud si návštěvník vybral řazení
  if (razeni === "cena-asc")        { vybrana.sort(function (a, b) { return a.cena - b.cena; }); }
  else if (razeni === "cena-desc")  { vybrana.sort(function (a, b) { return b.cena - a.cena; }); }
  else if (razeni === "rok-desc")   { vybrana.sort(function (a, b) { return b.rok - a.rok; }); }
  else if (razeni === "najezd-asc") { vybrana.sort(function (a, b) { return a.najezd - b.najezd; }); }

  // 3) Zobrazíme je
  var pocet = vybrana.length;
  if (pocet === 0) {
    $("nadpis-nabidky").textContent = "Nic jsme nenašli";
    $("mrizka").innerHTML = '<p class="prazdno">Zkuste zvýšit cenu nebo zrušit některý filtr.</p>';
  } else {
    var html = "";
    for (var k = 0; k < pocet; k++) {
      html += vytvorKartu(vybrana[k]);
    }
    var slovo = (pocet === 1) ? "auto" : (pocet < 5) ? "auta" : "aut";   // české skloňování
    $("nadpis-nabidky").textContent = pocet + " " + slovo + " v nabídce";
    $("mrizka").innerHTML = html;
  }
}

// ----- Formulář: tlačítko Odeslat -----
// Formulář zatím nikam nic neposílá, jen ukáže okno s potvrzením.
$("odeslat").onclick = function () {
  if ($("jmeno").value === "" || $("telefon").value === "") {
    alert("Vyplňte prosím jméno a telefon.");
    return;
  }
  alert("Poptávka odeslána. Ozveme se vám do jednoho pracovního dne.");
  $("jmeno").value = "";
  $("telefon").value = "";
  $("zprava").value = "";
};

// ----- Start stránky: tohle se spustí hned po načtení -----
naplnVyber("znacka", "Všechny značky", jedinecneHodnoty("znacka"));
naplnVyber("palivo", "Všechna paliva", jedinecneHodnoty("palivo"));

// Když se hodnota filtru změní, znovu vykreslíme auta
$("cena").oninput = zobrazAuta;
$("znacka").onchange = zobrazAuta;
$("palivo").onchange = zobrazAuta;
// ----- Našeptávač: návrhy, které se ukážou pod řádkem při psaní -----
var vybranyNavrh = -1;   // který návrh je označený šipkami (-1 = žádný)

function schovejNapovedu() {
  $("napoveda").hidden = true;
  vybranyNavrh = -1;
}

function zobrazNapovedu() {
  var hledany = upravProHledani($("hledani").value);
  if (hledany === "") {          // prázdný řádek = žádné návrhy
    schovejNapovedu();
    return;
  }

  // 1) Najdeme všechna auta, jejichž název obsahuje hledaný text
  var shody = [];
  for (var i = 0; i < auta.length; i++) {
    var kde = upravProHledani(auta[i].nazev).indexOf(hledany);   // kde v názvu se text shoduje
    if (kde !== -1) {
      // Je shoda na začátku slova? (třeba "au" na začátku "Audi", ale ne uprostřed "Renault")
      var naZacatku = (kde === 0 || auta[i].nazev.charAt(kde - 1) === " ");
      shody.push({ auto: auta[i], kde: kde, naZacatku: naZacatku });
    }
  }

  if (shody.length === 0) {      // nic se nenašlo = žádné návrhy
    schovejNapovedu();
    return;
  }

  // 2) Shody na začátku slova dáme dopředu (true se při odčítání chová jako 1, false jako 0)
  shody.sort(function (a, b) { return b.naZacatku - a.naZacatku; });

  // 3) Vezmeme prvních 6 a poskládáme z nich seznam
  var html = "";
  for (var j = 0; j < shody.length && j < 6; j++) {
    var nazev = shody[j].auto.nazev;
    var k = shody[j].kde;
    // Shodující se část názvu dáme do <strong>, ať je tučná
    var zvyrazneny = nazev.substring(0, k)
                   + "<strong>" + nazev.substring(k, k + hledany.length) + "</strong>"
                   + nazev.substring(k + hledany.length);
    html += '<li role="option" data-nazev="' + nazev + '">'
          + '<span>' + zvyrazneny + '</span>'
          + '<span class="napoveda-cena">' + formatCeny(shody[j].auto.cena) + '</span></li>';
  }
  $("napoveda").innerHTML = html;
  $("napoveda").hidden = false;
  vybranyNavrh = -1;
}

// Když klikneš na návrh: jeho název se vloží do řádku a seznam aut se vyfiltruje
function vyberNavrh(nazev) {
  $("hledani").value = nazev;
  schovejNapovedu();
  zobrazAuta();
}

// Při každém napsaném písmenku aktualizujeme auta i návrhy
$("hledani").oninput = function () {
  zobrazAuta();
  zobrazNapovedu();
};
$("hledani").onfocus = zobrazNapovedu;   // klik do řádku znovu ukáže návrhy

// Když z řádku odejdeš, návrhy schováme (s malým zpožděním, aby šlo na návrh kliknout)
$("hledani").onblur = function () {
  setTimeout(schovejNapovedu, 200);
};

// Kliknutí na některý návrh v seznamu
$("napoveda").onclick = function (e) {
  var li = e.target.closest("li");      // na který řádek seznamu se kliklo
  if (li) {
    vyberNavrh(li.getAttribute("data-nazev"));
  }
};

// Ovládání klávesnicí: šipky nahoru/dolů, Enter vybere, Esc zavře
$("hledani").onkeydown = function (e) {
  var polozky = $("napoveda").getElementsByTagName("li");
  if ($("napoveda").hidden || polozky.length === 0) { return; }

  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();                 // aby se kurzor v řádku nehýbal
    var posun = (e.key === "ArrowDown") ? 1 : -1;
    vybranyNavrh = (vybranyNavrh + posun + polozky.length) % polozky.length;
    for (var i = 0; i < polozky.length; i++) {
      polozky[i].className = (i === vybranyNavrh) ? "aktivni" : "";
    }
  } else if (e.key === "Enter" && vybranyNavrh >= 0) {
    e.preventDefault();
    vyberNavrh(polozky[vybranyNavrh].getAttribute("data-nazev"));
  } else if (e.key === "Escape") {
    schovejNapovedu();
  }
};

// Rozšířené hledání: naplníme nabídky a zaškrtávátka a nastavíme tlačítka
naplnVyber("prevodovka", "Všechny", jedinecneHodnoty("prevodovka"));
naplnVyber("barva", "Všechny barvy", ["Černá", "Bílá", "Šedá", "Stříbrná", "Červená", "Modrá", "Zelená", "Žlutá", "Hnědá"]);
vykresliVybavu();

// Tlačítko "Rozšířené hledání" panel rozbalí / zabalí
$("rozsirene-tlacitko").onclick = function () {
  var bylOtevreny = !$("rozsirene").hidden;
  $("rozsirene").hidden = bylOtevreny;
  this.setAttribute("aria-expanded", String(!bylOtevreny));
};

// Jakákoli změna v panelu (psaní, výběr, zaškrtnutí) = hned nové filtrování
$("rozsirene").oninput = zobrazAuta;

// Tlačítko "Zrušit rozšířené filtry" vymaže všechna pole v panelu
$("rozsirene-zrusit").onclick = function () {
  var pole = $("rozsirene").getElementsByTagName("input");
  for (var i = 0; i < pole.length; i++) {
    if (pole[i].type === "checkbox") { pole[i].checked = false; }
    else { pole[i].value = ""; }
  }
  $("prevodovka").value = "";
  $("barva").value = "";
  $("razeni").value = "";
  zobrazAuta();
};

vykresliKategorie();
zobrazAuta();

// Přišli jsme z detailu auta tlačítkem "Mám zájem"? Adresa pak obsahuje ?auto=ID.
// Zprávu ve formuláři předvyplníme názvem toho auta.
var idZAdresy = Number(new URLSearchParams(window.location.search).get("auto"));
for (var j = 0; j < auta.length; j++) {
  if (auta[j].id === idZAdresy) {
    $("zprava").value = "Dobrý den, zajímá mě vůz " + auta[j].nazev + ".";
  }
}
