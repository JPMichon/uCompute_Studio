#
#  Studio BeatBox
#

from machine import Pin, SPI, UART, ADC
from machine import I2S
import st7789 as st7789
import framebuf2
import struct, utime, time


IS_Junior = True
# ---------------------------------------------------------------
# uCompute standard pins
_SSD1306_ADDR = 0x3C
_Buzzer = 11 # définition du  buzzer (GP11)
_MicroSD_Select = 13 # définition de la pin Select du SDCARD (GP13)
_SPI1_SCK = 14 # SPI1_shared Clock
_SPI1_MOSI = 15 # SPI1_shared MOSI
_SPI1_MISO = 12 # SPI1_shared MISO
_Led_System = 25 # définition du port  del systeme (GP25)
_I2C_SDA = 20 # définition de Data du I2C(0) (GP20)
_I2C_SCL = 21 # définition de SCL du I2C(0) (GP21)
_Boutons = 26 # définition du port analogue des boutons (GP26)
_ST7789_SCK = 2 # définition de la pin Clock du ST7789 (GP2) SPI0
_ST7789_MOSI = 3 # définition de la pin MOSI du ST7789 (GP3) SPI0
_ST7789_RESET = 4 # définition de la pin Reset du ST7789 (GP4)
_ST7789_DC = 5 # définition de la pinSelect du ST7789 (GP5)
# Definition des Pins pour le module ESP12f du addon-on modile
_Comm_TX = 8 # definition de la pin TX du add-on module
_Comm_RX = 9 # definition de la pin RX du add-on module
_Comm_EN = 12 # definition de la pin ENABLE du add-on module
_Comm_RST = 10 # definition de la pin RESET du add-on module
_TX_pin = 0 # definition de la pin TX
_RX_Pin = 1 # definition de la pin RX
_UART_Buffer = 1024 # taille du tampon de memoire pour le UART (512 ou 1024)

# --- CONFIGURATION MATÉRIELLE ---
if IS_Junior == True:
    _Neopixel = 6 # Gpio pour le connecteur neopixel
else:
    _ST7789_BL = 6 # définition de la pinBacklit du ST7789 (GP6)
    _MicroSD_Detect = 7 # détection de la présence d'une carte MicroSD (GP7)
    _Neopixel = 23 # Gpio pour le connecteur neopixel

# menu items
Menu_Items = ["Kick","Snar","Clap","HHat","OHat"]

# --- VARIABLES DU SÉQUENCEUR ---
MAX_PAS = 16
nb_pas = 4 # Valeur active (4 ou 16)

# Grille fixe de 5 instruments x 16 pas
grille = [[0 for _ in range(MAX_PAS)] for _ in range(len(Menu_Items))]

ligne_actuelle = 0   # 0..4 = Instruments, 5 = BPM, 6 = STEPS, 7 = RUN
colonne_actuelle = 0 # 0 = Colonne de gauche, 1..nb_pas = Partition
bpm = 120
is_running = False

# --- Configuration des couleurs ---
Background = st7789.BLACK
TexteColor = st7789.GREEN
BeatColor = st7789.BLUE
CursorColor = st7789.WHITE
MenuColor = st7789.WHITE
TitleColor = st7789.AQUA
LineColor = st7789.YELLOW
ErrorColor = st7789.RED

# set landscape screen
screen_width = 240
screen_height = 240
screen_rotation = 1


spi0 = SPI(0,baudrate=60000000,polarity=1,phase=1,bits=8,firstbit=SPI.MSB,sck=Pin(_ST7789_SCK),mosi=Pin(_ST7789_MOSI))

if IS_Junior == True:
    display = st7789.ST7789(spi0, screen_width, screen_height, reset=Pin(_ST7789_RESET, Pin.OUT), dc=Pin(_ST7789_DC, Pin.OUT), rotation=screen_rotation)
else:
    display = st7789.ST7789(spi0, screen_width, screen_height, reset=Pin(_ST7789_RESET, Pin.OUT), dc=Pin(_ST7789_DC, Pin.OUT), backlight=Pin(_ST7789_BL, Pin.OUT), rotation=screen_rotation)

# Initialisation du FrameBuffer
# Allocation de la mémoire pour le FrameBuffer 240x240 en RGB565 (16 bits / pixel)
# Consommation en RAM : 240 * 240 * 2 octets = 115 200 octets (LARGEMENT disponible sur RP2040/RP2350)
# FrameBuffer needs 2 bytes for every RGB565 pixel
buffer_width = 240
buffer_height = 240
buffer = bytearray(buffer_width * buffer_height * 2)

# Initialisation de l'objet FrameBuffer. 
# Si les couleurs apparaissent inversées, changez framebuf.RGB565 par sa variante d'inversion d'octets de votre carte
fbuf = framebuf2.FrameBuffer(buffer, buffer_width, buffer_height, framebuf2.RGB565)

# --- INITIALISATION ---
BTN_Analogue = machine.ADC(_Boutons) #Diviseur de tension des boutons

# Initialisation de l'UART0 à la norme MIDI (31 250 bauds) sur GP0
midi = UART(0, baudrate=31250, bits=8, parity=None, stop=1, tx=Pin(0))

# --- CONFIGURATION MIDI (Canal 10 = Percussions GM) ---
MIDI_NOTE_ON = 0x99   # Note On sur canal 10
MIDI_NOTE_OFF = 0x89  # Note Off sur canal 10
VELOCITE = 100        # Volume de frappe (0 à 127)

# Notes General MIDI : Kick=36, Snare=38, Clap=39, Closed HH=42, Open HH=46
NOTES_MIDI = [36, 38, 39, 42, 46]


# Pour faire cute, j'affiche un message pour les impatients 

fbuf.fill(st7789.BLACK) # Efface l'écran (le framefuffer)
fbuf.large_text('Booting', 60, 100, 2, st7789.WHITE)
display.blit_buffer(buffer, 0, 0, buffer_width, buffer_height)
utime.sleep(1)

# --- FONCTIONS ---

def read_keys():
    _read = BTN_Analogue.read_u16()
    _KeyPress='null'
    if _read < 7000: #UP
        _KeyPress='up'
    elif _read < 12000: #Select
        _KeyPress='select'
    elif _read < 16000: # Down
        _KeyPress='down'
    #print(str(_read))
    return _KeyPress

def jouer_note_midi(note):
    # Envoi du message Note On (3 octets)
    midi.write(bytes([MIDI_NOTE_ON, note, VELOCITE]))

def arreter_note_midi(note):
    # Envoi du message Note Off (3 octets)
    midi.write(bytes([MIDI_NOTE_OFF, note, 0]))
    
    
# ==============================================================================
# INTERFACE MENU SUR ÉCRAN ST7789
# ==============================================================================
def draw_Interface():
    fbuf.fill(Background)
    fbuf.large_text('Studio BeatBox', 8, 10, 2, TitleColor, Background)
    fbuf.rect(1, 1, 239, 30, LineColor)
    
# Calcul exact : 160 px est divisible par 4 (40 px) et par 16 (10 px)
    largeur_col = 160 // nb_pas
    x_debut = 76
    
    #  Affichage des instruments et de la grille (lignes 0 à 4)
    for i, item in enumerate(Menu_Items):
        y_pos = 40 + (20 * i)
        couleur = TexteColor if (ligne_actuelle == i and colonne_actuelle == 0) else MenuColor
        fbuf.large_text(item, 5, y_pos, 2, couleur, Background)
        
        for pas in range(nb_pas):
            x_pos = x_debut + (pas * largeur_col)
            # Case remplie si activée
            if grille[i][pas] == 1:
                fbuf.fill_rect(x_pos + 2, y_pos + 2, largeur_col - 4, 14, BeatColor)
                
            # Cadre blanc de sélection
            if ligne_actuelle == i and colonne_actuelle == pas + 1:
                fbuf.rect(x_pos + 1, y_pos, largeur_col - 2, 18, CursorColor)

    # Lignes verticales de la grille
    for pas in range(nb_pas + 1):
        x_line = x_debut + (pas * largeur_col)
        if x_line < 240 and (nb_pas == 4 or pas % 4 == 0):
            fbuf.line(x_line, 40, x_line, 140, LineColor)

    # Barre rouge de lecture en cours
    if is_running:
        x_lecture = x_debut + (pas_lecture * largeur_col)
        fbuf.fill_rect(x_lecture + 1, 33, largeur_col - 2, 4, ErrorColor)

    # Ligne de séparation sous les instruments
    fbuf.line(5, 142, 240, 142, LineColor)

    #  Affichage BPM (ligne 5)
    col_bpm = TexteColor if ligne_actuelle == 5 else MenuColor
    fbuf.large_text(f"BPM: {bpm}", 5, 148, 2, col_bpm, Background)

    #  Affichage STEPS (ligne 6)
    col_steps = TexteColor if ligne_actuelle == 6 else MenuColor
    fbuf.large_text(f"STEPS: {nb_pas}", 5, 172, 2, col_steps, Background)

    #  Affichage RUN / STOP (ligne 7)
    col_run = TexteColor if ligne_actuelle == 7 else MenuColor
    etat_txt = "RUN: ON" if is_running else "RUN: OFF"
    fbuf.large_text(etat_txt, 5, 196, 2, col_run, Background)

    # Aide en bas d'écran
    fbuf.line(5, 220, 240, 220, LineColor)
    if ligne_actuelle == 5: # contextualise l'aide pour la selection du BPM
        fbuf.large_text("-     v      +", 8, 225, 2, MenuColor)
        
    elif ligne_actuelle == 6: # contextualise l'aide pour la selection de la grille
        fbuf.large_text("      v   4/16", 8, 225, 2, MenuColor)
        
    elif ligne_actuelle == 7: # contextualise l'aide pour le RUN
        fbuf.large_text("      v On/Off", 8, 225, 2, MenuColor)
        
    elif colonne_actuelle == 0:
        fbuf.large_text("      v     >", 8, 225, 2, MenuColor)
    else:
        fbuf.large_text("<   On/Off   >", 8, 225, 2, MenuColor)
        
    display.blit_buffer(buffer, 0, 0, buffer_width, buffer_height)

    
    
# ------------------------------------------------------------------------------
# Main
# ------------------------------------------------------------------------------
pas_lecture = 0
dernier_tick = utime.ticks_ms()
derniere_touche = 'null'

# --- VARIABLES POUR L'APPUI LONG ET LA RÉPÉTITION ---
debut_appui_select = 0
appui_long_effectue = False
DELAI_APPUI_LONG = 400    # Temps avant la 1ère montée (en ms)
VITESSE_REPETITION = 250  # Vitesse des montées suivantes tant qu'on maintient (en ms)

draw_Interface()

while True:
    maintenant = utime.ticks_ms()
    ecran_a_rafraichir = False
    
    # --- GESTION DU TEMPS ET ENVOI MIDI ---
    if is_running:
        intervalle_ms = int(60000 / bpm)
        
        if utime.ticks_diff(maintenant, dernier_tick) >= intervalle_ms:
            dernier_tick = maintenant
            
            for inst in range(len(Menu_Items)):
                arreter_note_midi(NOTES_MIDI[inst])
                if grille[inst][pas_lecture] == 1:
                    jouer_note_midi(NOTES_MIDI[inst])
            
            pas_lecture = (pas_lecture + 1) % nb_pas
            ecran_a_rafraichir = True
    else:
        if pas_lecture != 0:
            pas_lecture = 0
            ecran_a_rafraichir = True

    # --- GESTION DES BOUTONS ---
    touche = read_keys()
    
    # Détection d'un nouvel appui
    if touche != 'null' and derniere_touche == 'null':
        if touche == 'select':
            debut_appui_select = maintenant
            appui_long_effectue = False
            
        elif colonne_actuelle == 0:
            if touche == 'up':
                if ligne_actuelle < 5:
                    colonne_actuelle = 1
                elif ligne_actuelle == 5: # BPM +
                    bpm = min(240, bpm + 5)
                elif ligne_actuelle == 6: # Basculer 4 <-> 16 pas
                    nb_pas = 16 if nb_pas == 4 else 4
                    pas_lecture = pas_lecture % nb_pas
                elif ligne_actuelle == 7: # RUN On/Off
                    is_running = not is_running
                    if is_running:
                        dernier_tick = maintenant
                        
            elif touche == 'down':
                if ligne_actuelle == 5: # BPM -
                    bpm = max(40, bpm - 5)
                elif ligne_actuelle == 6: # Basculer 4 <-> 16 pas
                    nb_pas = 16 if nb_pas == 4 else 4
                    pas_lecture = pas_lecture % nb_pas
                elif ligne_actuelle == 7: # RUN On/Off
                    is_running = not is_running
        else:
            if touche == 'down':
                colonne_actuelle -= 1
            elif touche == 'up':
                if colonne_actuelle < nb_pas:
                    colonne_actuelle += 1
                
        if touche != 'select':
            ecran_a_rafraichir = True

    # Gestion du maintien en boucle sur le bouton central ('select')
    elif touche == 'select' and derniere_touche == 'select':
        if colonne_actuelle == 0:
            # Si c'est la 1ère montée on attend DELAI_APPUI_LONG, sinon VITESSE_REPETITION
            delai_cible = VITESSE_REPETITION if appui_long_effectue else DELAI_APPUI_LONG
            
            if utime.ticks_diff(maintenant, debut_appui_select) >= delai_cible:
                ligne_actuelle = (ligne_actuelle - 1) % 8
                appui_long_effectue = True
                debut_appui_select = maintenant  # Réinitialise le chrono pour le cran suivant
                ecran_a_rafraichir = True

    # Détection du relâchement du bouton central ('select')
    elif touche == 'null' and derniere_touche == 'select':
        if not appui_long_effectue:
            if colonne_actuelle == 0:
                ligne_actuelle = (ligne_actuelle + 1) % 8
            else:
                pas_index = colonne_actuelle - 1
                grille[ligne_actuelle][pas_index] = 1 - grille[ligne_actuelle][pas_index]
            ecran_a_rafraichir = True

    derniere_touche = touche
    
    # refresh LCD ---
    if ecran_a_rafraichir:
        draw_Interface()
        
    utime.sleep_ms(10)
