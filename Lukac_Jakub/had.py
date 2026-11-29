import pygame  
import random   


VELIKOST_POLICKA = 20      
POCET_POLICEK = 25         
RYCHLOST = 10              

CERNA = (0, 0, 0)          
BILA = (255, 255, 255)
ZELENA = (0, 200, 0)
CERVENA = (220, 0, 0)


pygame.init()
okno = pygame.display.set_mode((VELIKOST_POLICKA * POCET_POLICEK,
                                VELIKOST_POLICKA * POCET_POLICEK))
hodiny = pygame.time.Clock()   
pismo = pygame.font.Font(None, 40)   



def nove_jidlo():
    while True:
        misto = (random.randint(0, POCET_POLICEK - 1),
                 random.randint(0, POCET_POLICEK - 1))
        if misto not in had:
            return misto




had = [(12, 12)]       
smer = "doprava"      
jidlo = nove_jidlo()    
skore = 0               

v_menu = True           


hra_bezi = True
while hra_bezi:

    if v_menu:
        for udalost in pygame.event.get():
            if udalost.type == pygame.QUIT:              
                hra_bezi = False
            if udalost.type == pygame.KEYDOWN:
                if udalost.key == pygame.K_RETURN:      
                    had = [(12, 12)]
                    smer = "doprava"
                    skore = 0
                    jidlo = nove_jidlo()
                    v_menu = False
                if udalost.key == pygame.K_ESCAPE:     
                    hra_bezi = False

        okno.fill(CERNA)
        okno.blit(pismo.render("HAD", True, ZELENA), (210, 150))
        okno.blit(pismo.render("ENTER = start", True, BILA), (155, 230))
        okno.blit(pismo.render("ESC = konec", True, BILA), (165, 280))
        pygame.display.set_caption("Skóre: " + str(skore)) 
        pygame.display.flip()
        hodiny.tick(RYCHLOST)
        continue       

  
    for udalost in pygame.event.get():
        if udalost.type == pygame.QUIT:          
            hra_bezi = False

        if udalost.type == pygame.KEYDOWN:       
            # Had se nesmí otočit přímo do sebe (např. z doprava na doleva)
            if udalost.key == pygame.K_UP and smer != "dolu":
                smer = "nahoru"
            elif udalost.key == pygame.K_DOWN and smer != "nahoru":
                smer = "dolu"
            elif udalost.key == pygame.K_LEFT and smer != "doprava":
                smer = "doleva"
            elif udalost.key == pygame.K_RIGHT and smer != "doleva":
                smer = "doprava"

    
    x, y = had[0]      

    if smer == "nahoru":
        y = y - 1
    elif smer == "dolu":
        y = y + 1
    elif smer == "doleva":
        x = x - 1
    elif smer == "doprava":
        x = x + 1

    nova_hlava = (x, y)

    if x < 0 or x >= POCET_POLICEK or y < 0 or y >= POCET_POLICEK or nova_hlava in had:
        v_menu = True
        continue       

    
    had.insert(0, nova_hlava)

    
    if nova_hlava == jidlo:
        skore = skore + 1       
        jidlo = nove_jidlo()    
    else:
        had.pop()              

    okno.fill(CERNA)   

    pygame.draw.rect(okno, CERVENA,
                     (jidlo[0] * VELIKOST_POLICKA, jidlo[1] * VELIKOST_POLICKA,
                      VELIKOST_POLICKA, VELIKOST_POLICKA))

    for policko in had:
        pygame.draw.rect(okno, ZELENA,
                         (policko[0] * VELIKOST_POLICKA, policko[1] * VELIKOST_POLICKA,
                          VELIKOST_POLICKA - 1, VELIKOST_POLICKA - 1))

    pygame.display.set_caption("Skóre: " + str(skore))  
    pygame.display.flip()      
    hodiny.tick(RYCHLOST)       

pygame.quit()
