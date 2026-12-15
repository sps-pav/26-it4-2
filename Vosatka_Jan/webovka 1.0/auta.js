// ===== AUTA.JS – data o autech a kreslení obrázků =====
// Tento soubor používají obě stránky (index.html i auto.html).
// Pokud chceš přidat nebo změnit auto, stačí upravit seznam "auta" níž.

// Kategorie: vlevo "kód" (bez diakritiky), vpravo text, který uvidí návštěvník.
var kategorie = {
  vse: "Vše",
  luxusni: "Luxusní",
  osobni: "Osobní",
  suv: "SUV",
  dodavky: "Dodávky",
  sportovni: "Sportovní",
  pickupy: "Pick-upy"
};

// Seznam aut. Každé auto je jedna řádka mezi { }.
// Nové auto: zkopíruj řádku, změň údaje a dej mu nové unikátní id.
var auta = [
  {id:1,  nazev:"BMW 530d xDrive",        znacka:"BMW",           rok:2020, najezd:89000,  palivo:"Nafta",   prevodovka:"Automat", cena:1149000, barva:"#1b1f24", kategorie:"luxusni"},
  {id:2,  nazev:"Mercedes-Benz E 300 de", znacka:"Mercedes-Benz", rok:2021, najezd:64000,  palivo:"Hybrid",  prevodovka:"Automat", cena:1249000, barva:"#7a7f86", kategorie:"luxusni"},
  {id:3,  nazev:"Audi A8 50 TDI",         znacka:"Audi",          rok:2019, najezd:98000,  palivo:"Nafta",   prevodovka:"Automat", cena:1399000, barva:"#2a3b52", kategorie:"luxusni"},
  {id:4,  nazev:"Porsche Panamera 4",     znacka:"Porsche",       rok:2018, najezd:71000,  palivo:"Benzín",  prevodovka:"Automat", cena:1790000, barva:"#6b1f2a", kategorie:"luxusni"},
  {id:5,  nazev:"Lexus LS 500h",          znacka:"Lexus",         rok:2020, najezd:55000,  palivo:"Hybrid",  prevodovka:"Automat", cena:1590000, barva:"#cfd3d6", kategorie:"luxusni"},

  {id:6,  nazev:"Škoda Fabia 1.0 TSI",    znacka:"Škoda",         rok:2021, najezd:54000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:289000,  barva:"#b8322a", kategorie:"osobni"},
  {id:7,  nazev:"Škoda Octavia 2.0 TDI",  znacka:"Škoda",         rok:2019, najezd:118000, palivo:"Nafta",   prevodovka:"Manuál",  cena:379000,  barva:"#2f5d8a", kategorie:"osobni"},
  {id:8,  nazev:"Volkswagen Golf 1.5 TSI",znacka:"Volkswagen",    rok:2020, najezd:76000,  palivo:"Benzín",  prevodovka:"Automat", cena:419000,  barva:"#4a5560", kategorie:"osobni"},
  {id:9,  nazev:"Toyota Corolla 1.8 Hybrid",znacka:"Toyota",      rok:2021, najezd:62000,  palivo:"Hybrid",  prevodovka:"Automat", cena:449000,  barva:"#b9c0c4", kategorie:"osobni"},
  {id:10, nazev:"Hyundai i30 1.4 T-GDI",  znacka:"Hyundai",       rok:2020, najezd:69000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:319000,  barva:"#d9a441", kategorie:"osobni"},

  {id:11, nazev:"Hyundai Tucson 1.6 CRDi",znacka:"Hyundai",       rok:2018, najezd:132000, palivo:"Nafta",   prevodovka:"Automat", cena:399000,  barva:"#5b6b4a", kategorie:"suv"},
  {id:12, nazev:"Škoda Kodiaq 2.0 TDI",   znacka:"Škoda",         rok:2019, najezd:104000, palivo:"Nafta",   prevodovka:"Automat", cena:689000,  barva:"#3b4a3f", kategorie:"suv"},
  {id:13, nazev:"Toyota RAV4 2.5 Hybrid", znacka:"Toyota",        rok:2021, najezd:58000,  palivo:"Hybrid",  prevodovka:"Automat", cena:769000,  barva:"#8c9aa3", kategorie:"suv"},
  {id:14, nazev:"Škoda Enyaq iV 80",      znacka:"Škoda",         rok:2022, najezd:41000,  palivo:"Elektro", prevodovka:"Automat", cena:849000,  barva:"#1d7a8c", kategorie:"suv"},
  {id:15, nazev:"BMW X5 xDrive30d",       znacka:"BMW",           rok:2019, najezd:112000, palivo:"Nafta",   prevodovka:"Automat", cena:1099000, barva:"#23272b", kategorie:"suv"},

  {id:16, nazev:"Citroën Berlingo 1.5 BlueHDi",znacka:"Citroën",  rok:2021, najezd:72000,  palivo:"Nafta",   prevodovka:"Manuál",  cena:349000,  barva:"#c9a227", kategorie:"dodavky"},
  {id:17, nazev:"Renault Master L3H2",    znacka:"Renault",       rok:2018, najezd:158000, palivo:"Nafta",   prevodovka:"Manuál",  cena:389000,  barva:"#e8e8e4", kategorie:"dodavky"},
  {id:18, nazev:"Ford Transit Custom 2.0 TDCi",znacka:"Ford",     rok:2019, najezd:126000, palivo:"Nafta",   prevodovka:"Manuál",  cena:459000,  barva:"#d6dadc", kategorie:"dodavky"},
  {id:19, nazev:"Mercedes-Benz Sprinter 316 CDI",znacka:"Mercedes-Benz",rok:2019,najezd:141000,palivo:"Nafta",prevodovka:"Manuál",cena:629000,  barva:"#9aa3a8", kategorie:"dodavky"},
  {id:20, nazev:"Volkswagen Transporter T6 2.0 TDI",znacka:"Volkswagen",rok:2020,najezd:98000,palivo:"Nafta",prevodovka:"Automat",cena:1099000,barva:"#3c5f9a", kategorie:"dodavky"},

  {id:21, nazev:"Mazda MX-5 2.0",         znacka:"Mazda",         rok:2019, najezd:33000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:599000,  barva:"#8a1c1c", kategorie:"sportovni"},
  {id:22, nazev:"Audi TT 2.0 TFSI",       znacka:"Audi",          rok:2018, najezd:62000,  palivo:"Benzín",  prevodovka:"Automat", cena:749000,  barva:"#b8322a", kategorie:"sportovni"},
  {id:23, nazev:"Ford Mustang GT 5.0",    znacka:"Ford",          rok:2019, najezd:47000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:1099000, barva:"#1f6f43", kategorie:"sportovni"},
  {id:24, nazev:"BMW M2 Competition",     znacka:"BMW",           rok:2018, najezd:52000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:1349000, barva:"#2f5d8a", kategorie:"sportovni"},
  {id:25, nazev:"Porsche 911 Carrera",    znacka:"Porsche",       rok:2017, najezd:48000,  palivo:"Benzín",  prevodovka:"Automat", cena:2390000, barva:"#f2b705", kategorie:"sportovni"},

  {id:26, nazev:"Mitsubishi L200 2.2 DI-D",znacka:"Mitsubishi",   rok:2018, najezd:118000, palivo:"Nafta",   prevodovka:"Manuál",  cena:559000,  barva:"#8f2d2d", kategorie:"pickupy"},
  {id:27, nazev:"Isuzu D-Max 1.9 DDi",    znacka:"Isuzu",         rok:2020, najezd:79000,  palivo:"Nafta",   prevodovka:"Manuál",  cena:679000,  barva:"#4f6b3f", kategorie:"pickupy"},
  {id:28, nazev:"Toyota Hilux 2.4 D-4D",  znacka:"Toyota",        rok:2020, najezd:87000,  palivo:"Nafta",   prevodovka:"Automat", cena:799000,  barva:"#cfd3d6", kategorie:"pickupy"},
  {id:29, nazev:"Ford Ranger 2.0 EcoBlue",znacka:"Ford",          rok:2021, najezd:61000,  palivo:"Nafta",   prevodovka:"Automat", cena:959000,  barva:"#3a3f44", kategorie:"pickupy"},

  // ----- Nově přidaná auta -----
  {id:30, nazev:"Porsche Cayman S 2.7",        znacka:"Porsche",       rok:2014, najezd:78000,  palivo:"Benzín",  prevodovka:"Automat", cena:1290000, barva:"#cfd3d6", kategorie:"sportovni"},
  {id:31, nazev:"Nissan 370Z 3.7",             znacka:"Nissan",        rok:2015, najezd:69000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:649000,  barva:"#d9a441", kategorie:"sportovni"},
  {id:32, nazev:"Subaru BRZ 2.0",              znacka:"Subaru",        rok:2018, najezd:44000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:579000,  barva:"#1f4f8a", kategorie:"sportovni"},
  {id:33, nazev:"Toyota GR86 2.4",             znacka:"Toyota",        rok:2022, najezd:18000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:899000,  barva:"#b8322a", kategorie:"sportovni"},
  {id:34, nazev:"Honda Civic Type R 2.0 VTEC", znacka:"Honda",         rok:2018, najezd:58000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:849000,  barva:"#e8e8e4", kategorie:"sportovni"},
  {id:35, nazev:"Volkswagen Golf R 2.0 TSI",   znacka:"Volkswagen",    rok:2019, najezd:72000,  palivo:"Benzín",  prevodovka:"Automat", cena:889000,  barva:"#2a3b52", kategorie:"sportovni"},
  {id:36, nazev:"Mini John Cooper Works 2.0",  znacka:"Mini",          rok:2019, najezd:51000,  palivo:"Benzín",  prevodovka:"Automat", cena:649000,  barva:"#3a3f44", kategorie:"sportovni"},
  {id:37, nazev:"Chevrolet Corvette C7 6.2 V8",znacka:"Chevrolet",     rok:2016, najezd:39000,  palivo:"Benzín",  prevodovka:"Automat", cena:1990000, barva:"#8a1c1c", kategorie:"sportovni"},

  {id:38, nazev:"Mercedes-Benz S 350 d",       znacka:"Mercedes-Benz", rok:2018, najezd:124000, palivo:"Nafta",   prevodovka:"Automat", cena:1490000, barva:"#101820", kategorie:"luxusni"},
  {id:39, nazev:"Volvo S90 D5 AWD",            znacka:"Volvo",         rok:2019, najezd:96000,  palivo:"Nafta",   prevodovka:"Automat", cena:929000,  barva:"#9aa3a8", kategorie:"luxusni"},

  {id:40, nazev:"Nissan Note 1.2 Hřebec edice",znacka:"Nissan",        rok:2016, najezd:160000, palivo:"Benzín",  prevodovka:"Manuál",  cena:129000,  barva:"#3b2a20", kategorie:"osobni"},
  {id:41, nazev:"Kia Ceed 1.4 T-GDI",          znacka:"Kia",           rok:2020, najezd:52000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:339000,  barva:"#b9c0c4", kategorie:"osobni"},
  {id:42, nazev:"Opel Astra 1.6 CDTI",         znacka:"Opel",          rok:2017, najezd:138000, palivo:"Nafta",   prevodovka:"Manuál",  cena:239000,  barva:"#4a5560", kategorie:"osobni"},
  {id:43, nazev:"Mazda 3 2.0 Skyactiv-G",      znacka:"Mazda",         rok:2019, najezd:67000,  palivo:"Benzín",  prevodovka:"Automat", cena:399000,  barva:"#8a1c1c", kategorie:"osobni"},

  {id:44, nazev:"Kia Sportage 1.6 T-GDI",      znacka:"Kia",           rok:2020, najezd:71000,  palivo:"Benzín",  prevodovka:"Automat", cena:599000,  barva:"#5b6b4a", kategorie:"suv"},
  {id:45, nazev:"Mazda CX-5 2.2 Skyactiv-D",   znacka:"Mazda",         rok:2018, najezd:119000, palivo:"Nafta",   prevodovka:"Automat", cena:489000,  barva:"#8c9aa3", kategorie:"suv"},
  {id:46, nazev:"Suzuki Vitara 1.4 BoosterJet",znacka:"Suzuki",        rok:2019, najezd:63000,  palivo:"Benzín",  prevodovka:"Manuál",  cena:369000,  barva:"#d9a441", kategorie:"suv"},

  {id:47, nazev:"Opel Vivaro 2.0 CDTI",        znacka:"Opel",          rok:2019, najezd:121000, palivo:"Nafta",   prevodovka:"Manuál",  cena:419000,  barva:"#e8e8e4", kategorie:"dodavky"},

  {id:48, nazev:"Nissan Navara 2.3 dCi",       znacka:"Nissan",        rok:2018, najezd:109000, palivo:"Nafta",   prevodovka:"Manuál",  cena:579000,  barva:"#3a3f44", kategorie:"pickupy"},
  {id:49, nazev:"Volkswagen Amarok 3.0 TDI",   znacka:"Volkswagen",    rok:2019, najezd:98000,  palivo:"Nafta",   prevodovka:"Automat", cena:949000,  barva:"#1d7a8c", kategorie:"pickupy"},

  // ----- Audi, BMW a Mercedes -----
  {id:50, nazev:"Audi RS3 Sportback 2.5 TFSI", znacka:"Audi", rok:2018, najezd:61000, palivo:"Benzín", prevodovka:"Automat", cena:1099000, barva:"#7a7f86", kategorie:"sportovni"},
  {id:51, nazev:"Audi S3 Sedan 2.0 TFSI", znacka:"Audi", rok:2019, najezd:54000, palivo:"Benzín", prevodovka:"Automat", cena:789000, barva:"#2a3b52", kategorie:"sportovni"},
  {id:52, nazev:"Audi RS5 Coupé 2.9 TFSI", znacka:"Audi", rok:2018, najezd:66000, palivo:"Benzín", prevodovka:"Automat", cena:1349000, barva:"#2f5d8a", kategorie:"sportovni"},
  {id:53, nazev:"Audi R8 V10 5.2 FSI", znacka:"Audi", rok:2017, najezd:29000, palivo:"Benzín", prevodovka:"Automat", cena:2890000, barva:"#f2b705", kategorie:"sportovni"},
  {id:54, nazev:"Audi A6 Avant 50 TDI quattro", znacka:"Audi", rok:2019, najezd:91000, palivo:"Nafta", prevodovka:"Automat", cena:999000, barva:"#101820", kategorie:"luxusni"},
  {id:55, nazev:"Audi A4 Avant 2.0 TDI", znacka:"Audi", rok:2019, najezd:103000, palivo:"Nafta", prevodovka:"Automat", cena:579000, barva:"#cfd3d6", kategorie:"osobni"},
  {id:56, nazev:"Audi A3 Sportback 1.5 TFSI", znacka:"Audi", rok:2020, najezd:49000, palivo:"Benzín", prevodovka:"Manuál", cena:469000, barva:"#b9c0c4", kategorie:"osobni"},
  {id:57, nazev:"Audi Q5 2.0 TDI quattro", znacka:"Audi", rok:2019, najezd:98000, palivo:"Nafta", prevodovka:"Automat", cena:849000, barva:"#3b4a3f", kategorie:"suv"},
  {id:58, nazev:"Audi Q7 3.0 TDI quattro", znacka:"Audi", rok:2018, najezd:126000, palivo:"Nafta", prevodovka:"Automat", cena:1049000, barva:"#23272b", kategorie:"suv"},
  {id:59, nazev:"BMW M3 Competition", znacka:"BMW", rok:2018, najezd:52000, palivo:"Benzín", prevodovka:"Automat", cena:1799000, barva:"#1f6f43", kategorie:"sportovni"},
  {id:60, nazev:"BMW M4 Coupé 3.0", znacka:"BMW", rok:2017, najezd:58000, palivo:"Benzín", prevodovka:"Manuál", cena:1399000, barva:"#d9a441", kategorie:"sportovni"},
  {id:61, nazev:"BMW M5 4.4 V8", znacka:"BMW", rok:2019, najezd:41000, palivo:"Benzín", prevodovka:"Automat", cena:2290000, barva:"#101820", kategorie:"sportovni"},
  {id:62, nazev:"BMW Z4 M40i", znacka:"BMW", rok:2019, najezd:36000, palivo:"Benzín", prevodovka:"Automat", cena:1190000, barva:"#b8322a", kategorie:"sportovni"},
  {id:63, nazev:"BMW M240i xDrive", znacka:"BMW", rok:2019, najezd:62000, palivo:"Benzín", prevodovka:"Automat", cena:899000, barva:"#8c9aa3", kategorie:"sportovni"},
  {id:64, nazev:"Mercedes-Benz C 63 S AMG", znacka:"Mercedes-Benz", rok:2017, najezd:63000, palivo:"Benzín", prevodovka:"Automat", cena:1449000, barva:"#3a3f44", kategorie:"sportovni"},
  {id:65, nazev:"Mercedes-Benz AMG GT 4.0 V8", znacka:"Mercedes-Benz", rok:2018, najezd:32000, palivo:"Benzín", prevodovka:"Automat", cena:2690000, barva:"#8a1c1c", kategorie:"sportovni"},
  {id:66, nazev:"Mercedes-Benz A 45 S AMG", znacka:"Mercedes-Benz", rok:2020, najezd:41000, palivo:"Benzín", prevodovka:"Automat", cena:1199000, barva:"#e8e8e4", kategorie:"sportovni"},
  {id:67, nazev:"Mercedes-Benz E 63 S AMG", znacka:"Mercedes-Benz", rok:2018, najezd:74000, palivo:"Benzín", prevodovka:"Automat", cena:1749000, barva:"#2a3b52", kategorie:"sportovni"},
  {id:68, nazev:"Mercedes-Benz GLC 63 S AMG Coupé", znacka:"Mercedes-Benz", rok:2019, najezd:58000, palivo:"Benzín", prevodovka:"Automat", cena:1990000, barva:"#cfd3d6", kategorie:"suv"}
];

// ----- Pomocné funkce na hezký zápis čísel -----
// 1149000 → "1 149 000 Kč"
function formatCeny(cislo) {
  return cislo.toLocaleString("cs-CZ") + " Kč";
}
// 89000 → "89 000 km"
function formatNajezdu(cislo) {
  return cislo.toLocaleString("cs-CZ") + " km";
}

// ----- Kreslení auta -----
// Fotky zatím nemáme, proto auto nakreslíme jako SVG obrázek.
// Každá kategorie má svůj tvar: telo = obrys karoserie, okna = okna,
// kola = vodorovná poloha kol, sirka = šířka plátna.
var tvary = {
  osobni:    {sirka:210, kola:[55,160],  vyskaKol:70, polomer:14, telo:"M10 70V58c0-6 3-9 9-10l34-7c8-10 20-17 34-17h34c14 0 24 7 32 16l36 8c8 2 11 5 11 11v11z", okna:"M70 40c6-8 14-13 24-13h30c8 0 14 5 20 14z"},
  luxusni:   {sirka:224, kola:[56,172],  vyskaKol:70, polomer:14, telo:"M6 70V60c0-6 3-9 9-10l42-9c14-11 28-17 46-17h28c16 0 28 8 40 19l36 7c6 2 8 4 8 9v11z", okna:"M78 42c8-8 16-15 26-16h26c10 1 20 8 28 18z"},
  suv:       {sirka:212, kola:[52,160],  vyskaKol:72, polomer:16, telo:"M10 74V50c0-6 3-9 9-10l30-6c8-12 18-18 30-18h66c10 0 18 4 24 14l22 8c8 3 12 6 12 12v24z", okna:"M62 36c6-8 12-12 20-12h64c6 0 12 4 16 12z"},
  dodavky:   {sirka:208, kola:[48,160],  vyskaKol:72, polomer:15, telo:"M8 72V30c0-6 4-10 10-10h128c6 0 10 2 14 8l22 18c10 3 18 6 18 14v12z", okna:"M152 28h8l20 17h-28z"},
  sportovni: {sirka:224, kola:[52,172],  vyskaKol:70, polomer:13, telo:"M6 70V62c0-5 3-8 9-9l50-8c14-9 28-13 44-13h24c12 0 22 5 32 14l40 8c8 1 12 4 12 9v7z", okna:"M88 45c10-7 18-11 28-11h14c8 0 14 4 22 11z"},
  pickupy:   {sirka:206, kola:[44,160],  vyskaKol:72, polomer:15, telo:"M8 72V44h86v-2h14c6-10 14-16 24-16h20c6 0 10 3 14 12l20 8c6 2 10 5 10 10v16z", okna:"M114 42c4-7 10-12 18-12h18c4 0 8 3 10 12z"}
};

// Funkce dostane auto a vrátí kód obrázku (text), který vložíme do stránky.
function kresliAuto(auto) {
  var t = tvary[auto.kategorie];   // vybereme tvar podle kategorie auta

  var svg = '<svg viewBox="0 0 ' + t.sirka + ' 90">';
  svg += '<ellipse cx="' + (t.sirka / 2) + '" cy="86" rx="' + (t.sirka / 2 - 12) + '" ry="3.5" fill="rgba(0,0,0,.18)"/>'; // stín
  svg += '<path d="' + t.telo + '" fill="' + auto.barva + '"/>';              // karoserie v barvě auta
  svg += '<path d="' + t.okna + '" fill="rgba(255,255,255,.55)"/>';          // okna

  // Projdeme obě kola a nakreslíme je (tmavý kruh + světlý střed)
  for (var i = 0; i < t.kola.length; i++) {
    svg += '<circle cx="' + t.kola[i] + '" cy="' + t.vyskaKol + '" r="' + t.polomer + '" fill="#14232b"/>';
    svg += '<circle cx="' + t.kola[i] + '" cy="' + t.vyskaKol + '" r="' + (t.polomer * 0.42) + '" fill="#cfd8dc"/>';
  }

  return svg + '</svg>';
}

// ----- Výbava podle kategorie -----
// Používá se v detailu auta i v rozšířeném hledání, proto je tady.
var vybava = {
  luxusni: ["Kožené sedačky s vyhříváním", "Adaptivní tempomat", "Panoramatické střešní okno", "Kamery kolem vozu", "Prémiový audiosystém"],
  osobni: ["Klimatizace", "Bluetooth a USB", "Parkovací senzory", "Vyhřívaná přední sedadla", "Tempomat"],
  suv: ["Vyšší světlá výška", "Tažné zařízení", "Couvací kamera", "Asistent jízdy v pruhu", "Střešní nosiče"],
  dodavky: ["Velký nákladový prostor", "Posuvné boční dveře", "Ochranný obklad ložné plochy", "Tažné zařízení", "Couvací kamera"],
  sportovni: ["Sportovní podvozek", "Sportovní sedačky", "Kola z lehké slitiny", "Výkonné brzdy", "Volitelné jízdní režimy"],
  pickupy: ["Pohon 4×4", "Uzávěrka diferenciálu", "Kryt ložné plochy", "Tažné zařízení", "Zesílené odpružení"]
};

// ----- Barvy -----
// Přesný odstín (kód) přepíšeme na jednoduchý název, podle kterého se dá filtrovat.
var barvy = {
  "#1b1f24":"Černá",    "#101820":"Černá",    "#23272b":"Černá",
  "#3a3f44":"Šedá",     "#4a5560":"Šedá",     "#7a7f86":"Šedá",
  "#8c9aa3":"Stříbrná", "#9aa3a8":"Stříbrná", "#b9c0c4":"Stříbrná", "#cfd3d6":"Stříbrná", "#d6dadc":"Stříbrná",
  "#e8e8e4":"Bílá",
  "#2a3b52":"Modrá",    "#2f5d8a":"Modrá",    "#3c5f9a":"Modrá",    "#1f4f8a":"Modrá",    "#1d7a8c":"Modrá",
  "#b8322a":"Červená",  "#8a1c1c":"Červená",  "#8f2d2d":"Červená",  "#6b1f2a":"Červená",
  "#5b6b4a":"Zelená",   "#3b4a3f":"Zelená",   "#1f6f43":"Zelená",   "#4f6b3f":"Zelená",
  "#f2b705":"Žlutá",    "#d9a441":"Žlutá",    "#c9a227":"Žlutá",
  "#3b2a20":"Hnědá"
};

// Vrátí název barvy auta, např. "Červená" (když kód neznáme, vrátí "Jiná")
function nazevBarvy(auto) {
  return barvy[auto.barva] || "Jiná";
}
