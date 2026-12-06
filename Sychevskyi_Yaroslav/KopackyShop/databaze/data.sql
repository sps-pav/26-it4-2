-- Ukazkova data e-shopu. INSERT OR IGNORE zabrani duplicitam pri dalsim spusteni.
INSERT OR IGNORE INTO role(id,nazev) VALUES (1,'zakaznik'),(2,'admin'),(3,'spravce_skladu');
INSERT OR IGNORE INTO kategorie(id,nazev) VALUES (1,'Lisovky'),(2,'Turfy'),(3,'Salovky');
INSERT OR IGNORE INTO velikosti(id,cislo) VALUES (1,40),(2,41),(3,42),(4,43),(5,44),(6,45),(7,38),(8,39),(9,46);
INSERT OR IGNORE INTO produkty(id,nazev,znacka,popis,cena,kategorie_id,obrazek) VALUES
(1,'Mercurial Speed','Nike','Lehké a rychlé kopačky na přírodní trávu.',3290,1,'kopacky-1.svg'),
(2,'Predator Control','Adidas','Kopačky pro přesnou přihrávku a kontrolu míče.',2990,1,'kopacky-2.svg'),
(3,'Ultra Match','Puma','Lehký model pro rychlé změny směru.',2690,1,'kopacky-3.svg'),
(4,'Phantom Strike','Nike','Pohodlný střih a cit pro míč.',3190,1,'kopacky-4.svg'),
(5,'Copa Pure','Adidas','Měkký svršek a pohodlí při hře.',2490,1,'kopacky-5.svg'),
(6,'Future Ultimate','Puma','Flexibilní konstrukce pro kreativní hráče.',3390,1,'kopacky-6.svg'),
(7,'Tiempo Legend','Nike','Klasický pohodlný model na trávu.',2790,1,'kopacky-7.svg'),
(8,'X Crazyfast','Adidas','Lehké kopačky pro maximální tempo.',3090,1,'kopacky-8.svg'),
(9,'King Pro','Puma','Univerzální model s dobrým kontaktem s míčem.',2290,1,'kopacky-9.svg'),
(10,'Street Turf','Nike','Turfy s mnoha malými špunty na umělé povrchy.',2190,2,'kopacky-10.svg'),
(11,'Predator League TF','Adidas','Odolné turfy na umělé trávníky.',2390,2,'kopacky-11.svg'),
(12,'Future Play IT','Puma','Sálovky na halový fotbal.',1890,3,'kopacky-12.svg'),
(13,'Phantom GX Academy','Nike','Levnější model pro začátečníky na trávu.',2590,1,'kopacky-13.svg'),
(14,'Predator Accuracy','Adidas','Přesná střelba a kontrola míče.',3490,1,'kopacky-14.svg'),
(15,'Copa Mundial','Adidas','Klasika z kůže, drží tvar a dlouho vydrží.',3190,1,'kopacky-15.svg'),
(16,'Ultra Ultimate','Puma','Velmi lehké kopačky pro rychlé hráče.',3590,1,'kopacky-16.svg'),
(17,'Morelia Neo','Mizuno','Měkká kůže a pohodlí od prvního zápasu.',3890,1,'kopacky-17.svg'),
(18,'Rebula Cup','Mizuno','Pevná konstrukce a dobrý kontakt s míčem.',2890,1,'kopacky-18.svg'),
(19,'Velocita Elite','Umbro','Lehký model za rozumnou cenu.',2390,1,'kopacky-19.svg'),
(20,'Furon Pro','New Balance','Pohodlné kopačky pro celý zápas.',3290,1,'kopacky-20.svg'),
(21,'Tiempo Academy TF','Nike','Turfy pro trénink na umělce.',1990,2,'kopacky-21.svg'),
(22,'Copa Gloro TF','Adidas','Turfy s měkkým svrškem.',1790,2,'kopacky-22.svg'),
(23,'King Match TF','Puma','Levné turfy na každý trénink.',1590,2,'kopacky-23.svg'),
(24,'Morelia Sala IN','Mizuno','Sálovky z měkké kůže.',2190,3,'kopacky-24.svg'),
(25,'Mercurial Sala','Nike','Lehké sálovky pro rychlou hru v hale.',2290,3,'kopacky-25.svg'),
(26,'Predator Freak IN','Adidas','Sálovky pro přesnou přihrávku.',1990,3,'kopacky-26.svg');
INSERT OR IGNORE INTO produkt_velikost(produkt_id,velikost_id,sklad)
-- Každá kopačka má všechny velikosti; některé jsou vyprodané (sklad 0), aby filtr podle velikosti dával smysl.
SELECT p.id,v.id,CASE WHEN (p.id + v.cislo) % 4 = 0 THEN 0 ELSE 5 END FROM produkty p CROSS JOIN velikosti v;
