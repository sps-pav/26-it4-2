# Penalty Simulator – hlavní soubor hry
# Autor: Jakub Pauk, IT4

import pygame # Knihovna pro tvorbu her (řeší grafiku, události, okno)
import sys    # Systémová knihovna (potřebná pro tvrdé ukončení programu)
import random
import os

pygame.init() # Inicializuje všechny moduly Pygame

okno = pygame.display.set_mode((960, 640))      # Vytvoří herní okno o rozměrech 960x640 pixelů
pygame.display.set_caption("Penalty Simulator") # Nápis v liště okna
font = pygame.font.SysFont("arial", 40)         # Načte systémový font Arial o velikosti 40
maly_font = pygame.font.SysFont("arial", 26)
hodiny = pygame.time.Clock()                    # Vytvoří objekt hodin pro hlídání rychlosti hry (FPS)

# --- OBRÁZKY ---
slozka = os.path.join(os.path.dirname(__file__), "obrazky")
obr_hriste = pygame.image.load(os.path.join(slozka, "hriste.png")).convert()
obr_brankar = pygame.image.load(os.path.join(slozka, "brankar.png")).convert_alpha()
obr_mic = pygame.image.load(os.path.join(slozka, "mic.png")).convert_alpha()

stav = "menu"

# --- BRÁNA ---
zony = [
    pygame.Rect(230, 120, 166, 200),
    pygame.Rect(396, 120, 168, 200),
    pygame.Rect(564, 120, 166, 200),
]

# --- TÝMY (název, zkratka, barva dresu) ---
tymy = [
    ("Sparta Praha", "SPA", (140, 20, 50)),
    ("Slavia Praha", "SLA", (240, 240, 240)),
    ("FC Barcelona", "BAR", (20, 60, 160)),
    ("Bayern Mnichov", "BAY", (220, 0, 40)),
    ("Borussia Dortmund", "BVB", (250, 210, 0)),
]
vybrany = 0
muj_tym = 0
souper = 1

# --- PROMĚNNÉ ZÁPASU ---
strilim = True
strela = None
brankar = 1
zprava = ""
cas_strely = 0

goly_hrac = 0
goly_pocitac = 0
strely_hrac = 0
strely_pocitac = 0

while True:                                    # Hlavní herní smyčka (běží pořád dokola, dokud hru nevypneš)
    for udalost in pygame.event.get():         # Zjistí všechny akce, co uživatel právě udělal (kliky, klávesy)

        if udalost.type == pygame.QUIT:        # Uživatel klikl na křížek okna
            pygame.quit()                      # Ukončí Pygame moduly
            sys.exit()                         # Tvrdě ukončí celý Python skript

        if udalost.type == pygame.KEYDOWN:     # Uživatel zmáčkl libovolnou klávesu

            # --- ENTER: menu -> můj tým -> soupeř -> hra ---
            if udalost.key == pygame.K_RETURN:
                if stav == "menu" or stav == "konec":
                    stav = "vyber"
                elif stav == "vyber":
                    muj_tym = vybrany
                    if muj_tym == 0:
                        vybrany = 1
                    else:
                        vybrany = 0
                    stav = "vyber_soupere"
                elif stav == "vyber_soupere" and vybrany != muj_tym:
                    souper = vybrany
                    stav = "hra"
                    strilim = True
                    strela = None
                    brankar = 1
                    zprava = "Vystřel: šipka VLEVO / DOLŮ / VPRAVO"
                    goly_hrac = 0
                    goly_pocitac = 0
                    strely_hrac = 0
                    strely_pocitac = 0

            if udalost.key == pygame.K_ESCAPE:
                if stav == "menu":
                    pygame.quit()
                    sys.exit()
                else:
                    stav = "menu"

            # --- VÝBĚR TÝMU (šipky nahoru / dolů) ---
            if stav == "vyber" or stav == "vyber_soupere":
                if udalost.key == pygame.K_UP and vybrany > 0:
                    vybrany = vybrany - 1
                if udalost.key == pygame.K_DOWN and vybrany < len(tymy) - 1:
                    vybrany = vybrany + 1

            # --- PENALTA (střelba nebo chytání) ---
            if stav == "hra" and strela is None:
                volba = None
                if udalost.key == pygame.K_LEFT:
                    volba = 0
                if udalost.key == pygame.K_DOWN:
                    volba = 1
                if udalost.key == pygame.K_RIGHT:
                    volba = 2

                if volba is not None:
                    pocitac = random.randint(0, 2)
                    cas_strely = pygame.time.get_ticks()

                    if strilim:
                        strela = volba
                        brankar = pocitac
                        strely_hrac = strely_hrac + 1
                        if strela == brankar:
                            zprava = "Brankář to chytil!"
                        else:
                            zprava = "GÓÓÓL!"
                            goly_hrac = goly_hrac + 1
                    else:
                        strela = pocitac
                        brankar = volba
                        strely_pocitac = strely_pocitac + 1
                        if strela == brankar:
                            zprava = "CHYTIL JSI TO!"
                        else:
                            zprava = "Dostal jsi gól."
                            goly_pocitac = goly_pocitac + 1

    # --- DALŠÍ PENALTA (samo po 1,5 sekundy) ---
    if stav == "hra" and strela is not None:
        if pygame.time.get_ticks() - cas_strely > 1500:
            if strely_hrac == 5 and strely_pocitac == 5:
                stav = "konec"
            else:
                strilim = not strilim
                strela = None
                brankar = 1
                if strilim:
                    zprava = "Vystřel: šipka VLEVO / DOLŮ / VPRAVO"
                else:
                    zprava = "Chytej: šipkou vyber, kam skočíš"

    # --- VYKRESLOVÁNÍ GRAFIKY ---
    if stav == "menu":
        okno.fill((0, 0, 0)) # Vybarví celé okno na černo (R=0, G=0, B=0)
        # Metoda render() vyrobí z textu obrázek. Metoda blit() ten obrázek vykreslí na souřadnice (X, Y).
        okno.blit(font.render("PENALTY SIMULATOR", True, (255, 200, 0)), (280, 180))    # Žlutý nadpis
        okno.blit(font.render("ENTER = Start", True, (255, 255, 255)), (350, 280))      # Bílý text
        okno.blit(font.render("ESC = Konec", True, (255, 255, 255)), (350, 340))        # Bílý text

    elif stav == "vyber" or stav == "vyber_soupere":
        okno.fill((0, 0, 0))
        if stav == "vyber":
            okno.blit(font.render("VYBER SVŮJ TÝM", True, (255, 200, 0)), (330, 60))
        else:
            okno.blit(font.render("VYBER SOUPEŘE", True, (255, 200, 0)), (335, 60))

        for i in range(len(tymy)):
            nazev = tymy[i][0]
            if stav == "vyber_soupere" and i == muj_tym:
                if i == vybrany:
                    okno.blit(font.render("> " + nazev + " (ty)", True, (110, 110, 110)), (300, 160 + i * 60))
                else:
                    okno.blit(font.render(nazev + " (ty)", True, (110, 110, 110)), (330, 160 + i * 60))
            elif i == vybrany:
                okno.blit(font.render("> " + nazev, True, (255, 200, 0)), (300, 160 + i * 60))
            else:
                okno.blit(font.render(nazev, True, (255, 255, 255)), (330, 160 + i * 60))

        okno.blit(maly_font.render("Šipky = výběr    ENTER = potvrdit    ESC = menu", True, (200, 200, 200)), (200, 560))

    elif stav == "hra":
        okno.blit(obr_hriste, (0, 0))

        if strilim:
            okno.blit(font.render("STŘÍLÍŠ TY", True, (255, 200, 0)), (380, 40))
        else:
            okno.blit(font.render("CHYTÁŠ TY", True, (255, 200, 0)), (385, 40))

        skore = tymy[muj_tym][1] + " " + str(goly_hrac) + " : " + str(goly_pocitac) + " " + tymy[souper][1]
        okno.blit(maly_font.render(skore, True, (255, 255, 255)), (20, 20))
        penalty = "Penalty: " + str(strely_hrac) + "/5 a " + str(strely_pocitac) + "/5"
        okno.blit(maly_font.render(penalty, True, (200, 200, 200)), (20, 55))

        for zona in zony:
            pygame.draw.rect(okno, (255, 255, 255), zona, 2)
        pygame.draw.line(okno, (255, 255, 255), (225, 110), (225, 320), 10)
        pygame.draw.line(okno, (255, 255, 255), (735, 110), (735, 320), 10)
        pygame.draw.line(okno, (255, 255, 255), (220, 115), (740, 115), 10)

        telo = obr_brankar.get_rect()
        telo.midbottom = zony[brankar].midbottom
        okno.blit(obr_brankar, telo)

        if strela is None:
            okno.blit(obr_mic, obr_mic.get_rect(center=(480, 540)))
        else:
            okno.blit(obr_mic, obr_mic.get_rect(center=zony[strela].center))

        okno.blit(maly_font.render(zprava, True, (255, 255, 255)), (230, 380))
        okno.blit(maly_font.render("ESC = menu", True, (200, 200, 200)), (20, 600))

    elif stav == "konec":
        okno.fill((0, 0, 0))

        if goly_hrac > goly_pocitac:
            vysledek = "VYHRÁL JSI!"
        elif goly_hrac < goly_pocitac:
            vysledek = "PROHRÁL JSI"
        else:
            vysledek = "REMÍZA"

        skore = tymy[muj_tym][0] + "  " + str(goly_hrac) + " : " + str(goly_pocitac) + "  " + tymy[souper][0]

        text = font.render(vysledek, True, (255, 200, 0))
        okno.blit(text, text.get_rect(center=(480, 200)))
        text = font.render(skore, True, (255, 255, 255))
        okno.blit(text, text.get_rect(center=(480, 280)))
        text = maly_font.render("ENTER = nový zápas    ESC = menu", True, (200, 200, 200))
        okno.blit(text, text.get_rect(center=(480, 400)))

    pygame.display.flip()   # Vezme všechno, co jsme teď nakreslili v paměti, a zobrazí to na monitoru
    hodiny.tick(60)         # Zpomalí smyčku tak, aby běžela maximálně 60x za vteřinu (60 FPS)
