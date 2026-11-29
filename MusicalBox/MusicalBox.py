#-----------------------------------------------------------------------
# main.py — Générateur d'ambiance MIDI (Moteur générique & Interface)
# Matériel : uCompute / uComputeJr + uCompute Studio
#-----------------------------------------------------------------------

from machine import UART, SPI, Pin, ADC
import st7789 as st7789
import framebuf2
import time, utime
import random
import gc

#chargement des styles contenu dans le fichier styles_db.py
from styles_db_new import STYLES, GAMME_SOLO
gc.collect()


#machine.freq(133000000)
# --- ALLOCATION IMMÉDIATE DE LA RAM ÉCRAN (Avant l'import de styles_db) ---
gc.collect()
buffer_width = 240
buffer_height = 240
buffer = bytearray(buffer_width * buffer_height * 2)
fbuf = framebuf2.FrameBuffer(buffer, buffer_width, buffer_height, framebuf2.RGB565)



IS_Junior = True
VOLUME_GLOBAL   = 0.75  # Volume maître (0.0 à 1.0)
VOL_BASSE_CIBLE = 95
VOL_ACC_CIBLE   = 78
VOL_BATT_CIBLE  = 105

# --- CONFIGURATION DES BROCHES uCompute ---
_Boutons = 26
_ST7789_SCK = 2
_ST7789_MOSI = 3
_ST7789_RESET = 4
_ST7789_DC = 5
_TX_pin = 0

if not IS_Junior:
    _ST7789_BL = 6

# --- COULEURS & INITIALISATION MATÉRIELLE ---
Background = st7789.BLACK
CursorColor = st7789.WHITE
MenuColor = st7789.WHITE
LineColor = st7789.YELLOW
ErrorColor = st7789.RED

BTN_Analogue = ADC(_Boutons)
uart = UART(0, baudrate=31250, tx=Pin(_TX_pin))

spi0 = SPI(0, baudrate=40000000, polarity=1, phase=1, bits=8, firstbit=SPI.MSB, sck=Pin(_ST7789_SCK), mosi=Pin(_ST7789_MOSI))
if IS_Junior:
    display = st7789.ST7789(spi0, 240, 240, reset=Pin(_ST7789_RESET, Pin.OUT), dc=Pin(_ST7789_DC, Pin.OUT), rotation=1)
else:
    display = st7789.ST7789(spi0, 240, 240, reset=Pin(_ST7789_RESET, Pin.OUT), dc=Pin(_ST7789_DC, Pin.OUT), backlight=Pin(_ST7789_BL, Pin.OUT), rotation=1)

fbuf.fill(st7789.BLACK)
fbuf.large_text('Booting...', 50, 100, 2, st7789.WHITE)
display.blit_buffer(buffer, 0, 0, buffer_width, buffer_height)
utime.sleep(0.8)

# Génération automatique du menu à partir des clés de STYLES
MENU_ITEMS = ["Mode Random"] + list(STYLES.keys())

# =====================================================================
# 1. PRIMITIVES MIDI & EFFETS SPÉCIAUX
# =====================================================================
def send_msg(status, data1, data2=None):
    uart.write(bytes((status, data1, data2)) if data2 is not None else bytes((status, data1)))

def note_on(ch, note, vel=80):
    send_msg(0x90 | ch, note, max(0, min(127, int(vel))))

def note_off(ch, note):
    send_msg(0x80 | ch, note, 0)

def prog_change(ch, prog):
    send_msg(0xC0 | ch, prog)

def control_change(ch, cc, val):
    send_msg(0xB0 | ch, cc, max(0, min(127, int(val))))

def pitch_bend(ch, val=8192):
    send_msg(0xE0 | ch, val & 0x7F, (val >> 7) & 0x7F)

def all_notes_off():
    for ch in range(16):
        send_msg(0xB0 | ch, 123, 0)

def appliquer_volume_global(facteur, vol_solo):
    control_change(1, 7, VOL_BASSE_CIBLE * facteur)
    control_change(2, 7, VOL_ACC_CIBLE * facteur)
    control_change(3, 7, vol_solo * facteur)
    control_change(9, 7, VOL_BATT_CIBLE * facteur)
    vol_maitre = max(0, min(127, int(127 * facteur)))
    uart.write(bytes((0xF0, 0x7F, 0x7F, 0x04, 0x01, 0x00, vol_maitre, 0xF7)))

def reset_synthetiseur():
    for ch in range(16):
        send_msg(0xB0 | ch, 123, 0)
        send_msg(0xB0 | ch, 121, 0)
        send_msg(0xB0 | ch, 91, 0)
        send_msg(0xB0 | ch, 10, 64)
        send_msg(0xB0 | ch, 11, 127)
        pitch_bend(ch, 8192)
    uart.write(bytes((0xF0, 0x7E, 0x7F, 0x09, 0x01, 0xF7)))
    time.sleep(0.1)

def break_solo_batterie(croche, duree, accord):
    if croche == 0:
        for n in accord: note_off(2, n)
        for n in range(25, 60): note_off(1, n)
        note_on(9, 49, 115)
    pattern = ((38, 40), (38,), (50, 48), (47, 45), (43, 41), (38, 45), (41, 38), (49, 57))
    note_on(9, 36, random.randint(105, 125))
    for p in pattern[croche]:
        note_on(9, p, random.randint(108, 127))
    time.sleep(duree)

def break_larsen_fuzz(croche, duree, accord):
    if croche == 0:
        couper_solo()
        prog_change(3, 30)
        pitch_bend(3, 8192)
        note_on(3, 88, 115)
    base_bend = 8192 + (croche * 1024)
    for pas in range(4):
        pitch_bend(3, min(16383, base_bend + (pas * 256)))
        time.sleep(duree / 4)
    if croche == 7:
        note_off(3, 88)
        pitch_bend(3, 8192)

BREAKS_DISPONIBLES = {
    "solo_batterie": break_solo_batterie,
    "larsen_fuzz":   break_larsen_fuzz
}

# =====================================================================
# 2. MOTEUR RYTHMIQUE UNIVERSEL (Piloté par données)
# =====================================================================
etat_groove = {"pas_loop": 0, "note_acc": None, "note_basse": None}

def reset_etat_groove():
    etat_groove["pas_loop"] = 0
    etat_groove["note_acc"] = None
    etat_groove["note_basse"] = None

def jouer_groove_generique(cfg, croche, est_temps_fort, fond, accord, etape=4, idx_mesure=0):
    n1, n2, n3, n4 = accord
    pas_cycle = etat_groove["pas_loop"] % 5

    # A. Batterie
    if etape >= cfg.get("etape_batt", 1):
        if idx_mesure == 0 and croche == 0 and cfg.get("crash_grille", False):
            note_on(9, 49, 115)
        for note_p, croches_p, v_fort, v_faible in cfg.get("batterie", ()):
            if croche in croches_p:
                note_on(9, note_p, v_fort if est_temps_fort else v_faible)
    elif etape == 1 and cfg.get("clic_loop", False) and pas_cycle == 0:
        note_on(9, 42, 48)
    elif etape == 2 and cfg.get("clic_loop", False) and pas_cycle == 0:
        note_on(9, 36, 75)

    # B. Basse
    if etape >= cfg.get("etape_basse", 1):
        if cfg.get("basse_mode") == "loop_5":
            if etat_groove["note_basse"] is not None:
                note_off(1, etat_groove["note_basse"])
                etat_groove["note_basse"] = None
            pat = (0, None, None, 1, 7)
            decal = pat[pas_cycle]
            if decal is not None:
                pitch_bend(1, 6144 if pas_cycle == 3 else 8192)
                note_on(1, fond + decal, 95 if pas_cycle == 0 else 82)
                etat_groove["note_basse"] = fond + decal
        else:
            pat = cfg.get("basse_pat", (0, None, None, None, 7, None, None, None))
            decal = pat[croche]
            if decal is not None:
                note_on(1, fond + decal, 95 if est_temps_fort else 78)

    # C. Accompagnement
    if etape >= cfg.get("etape_acc", 1):
        mode_acc = cfg.get("acc_mode", "plaque")
        if mode_acc == "plaque":
            if croche in cfg.get("acc_croches", (0, 3)):
                for n in accord:
                    note_off(2, n)
                    note_on(2, n, random.randint(45, 62))
        elif mode_acc == "alberti":
            motif = cfg.get("acc_motif", (0, 2, 1, 2, 0, 3, 1, 3))
            n = accord[motif[croche]]
            note_off(2, n)
            note_on(2, n, 58 if est_temps_fort else 46)
        elif mode_acc == "power_chord":
            if croche in cfg.get("acc_croches", (0, 3, 6)):
                for n in (n1, n3, n1 + 12):
                    note_off(2, n)
                    note_on(2, n, 102)
            elif cfg.get("palm_mute", False):
                for n in (n1, n3, n1 + 12): note_off(2, n)
                note_on(2, n1, 78)
        elif mode_acc == "riff_fuzz":
            if croche in (0, 3, 4):
                for n in (n1, n3, n1 + 12):
                    note_off(2, n)
                    note_on(2, n, 106)
            else:
                for n in (n1, n3, n1 + 12): note_off(2, n)
                motif = (n1, n2, n3, n4, n3, n2, n4, n3)
                note_off(2, motif[croche])
                note_on(2, motif[croche], 86)
        elif mode_acc == "berlin_seq":
            seq = (fond, fond + 7, n2 - 12, n3 - 12, fond + 12, n3 - 12, n2 - 12, fond + 7)
            for s in seq: note_off(1, s)
            note_on(1, seq[croche], 54 if est_temps_fort else 40)
            if croche == 0:
                for n in accord: note_on(2, n, 55)
        elif mode_acc == "loop_5":
            if etat_groove["note_acc"] is not None:
                note_off(2, etat_groove["note_acc"])
                etat_groove["note_acc"] = None
            motif = (n1, None, n2, n4, n3)
            note_l = motif[pas_cycle]
            if note_l is not None:
                pitch_bend(2, 6144 if pas_cycle == 3 else 8192)
                note_on(2, note_l, 84 if pas_cycle in (0, 3) else 68)
                etat_groove["note_acc"] = note_l

    etat_groove["pas_loop"] = (etat_groove["pas_loop"] + 1) % 40

# =====================================================================
# 3. SOLISTE, TRANSITIONS & CLAVIER
# =====================================================================
note_solo_active = None
index_gamme = 6

def jouer_note_solo(note, vel, glissando=False):
    global note_solo_active
    if note_solo_active is not None:
        note_off(3, note_solo_active)
    if glissando:
        pitch_bend(3, 7400)
        note_on(3, note, vel)
        time.sleep(0.03)
        pitch_bend(3, 8192)
    else:
        pitch_bend(3, 8192)
        note_on(3, note, vel)
    note_solo_active = note

def couper_solo():
    global note_solo_active
    if note_solo_active is not None:
        note_off(3, note_solo_active)
        note_solo_active = None
        pitch_bend(3, 8192)

def read_keys():
    _read = BTN_Analogue.read_u16()
    if _read < 7000: return 'up'
    elif _read < 12000: return 'select'
    elif _read < 16000: return 'down'
    return 'null'

def touche_pressee():
    if read_keys() != 'null':
        utime.sleep_ms(20)
        return read_keys() != 'null'
    return False

def jouer_introduction(nom_style):
    cfg = STYLES[nom_style]
    reset_synthetiseur()
    reset_etat_groove()
    prog_change(1, cfg["basse"])
    prog_change(2, cfg["acc"])
    prog_change(3, random.choice(cfg["solistes"]))
    appliquer_volume_global(VOLUME_GLOBAL, cfg["vol_solo"])
    
    t_long, t_court = cfg["tempo"]
    perc_intro = cfg.get("perc_intro")
    if perc_intro is not None:
        for _ in range(4):
            if touche_pressee():
                return False
            note_on(9, perc_intro, 45)
            time.sleep(t_long + t_court)
            note_off(9, perc_intro)
    return True

def jouer_cadence_finale(nom_style):
    cfg = STYLES[nom_style]
    couper_solo()
    appliquer_volume_global(VOLUME_GLOBAL, cfg["vol_solo"])
    
    if cfg.get("finale") == "coupure_nette":
        if touche_pressee():
            all_notes_off()
            return False
        pitch_bend(1, 8192)
        pitch_bend(2, 8192)
        note_on(1, 28, 100)
        note_on(9, 36, 110)
        note_on(9, 49, 105)
        if cfg.get("acc_mode") == "loop_5":
            note_on(2, 52, 90)
        else:
            for n in (40, 47, 52):
                note_on(2, n, 100)
            note_on(9, 57, 100)
        time.sleep(0.50)
        all_notes_off()
        time.sleep(0.8)
        return True

    for basse, acc, pause in ((38, (53, 57, 60, 64), 0.35), (43, (53, 57, 59, 64), 0.45)):
        if touche_pressee():
            all_notes_off()
            return False
        note_on(1, basse, 75)
        for n in acc:
            note_on(2, n, 52)
        note_on(9, 51, 45)
        time.sleep(pause)
        note_off(1, basse)
        for n in acc:
            note_off(2, n)
        note_off(9, 51)

    note_on(1, 36, 80)
    note_on(9, 49, 55)
    note_on(9, 36, 60)
    for n in (48, 52, 55, 59, 62, 69, 76):
        note_on(2, n, 58)
        time.sleep(0.08)
    for _ in range(25):
        if touche_pressee():
            all_notes_off()
            return False
        time.sleep(0.1)
    all_notes_off()
    time.sleep(0.4)
    return True

# =====================================================================
# 4. AFFICHAGE DU MENU (Sans alternance de couleur)
# =====================================================================
MAX_LIGNES_VISIBLES = 6

def draw_menu(selected, scroll_offset, playing=False, style_en_cours=""):
    fbuf.fill(Background)
    if playing:
        fbuf.fill_rect(1, 1, 238, 30, st7789.GREEN)
        fbuf.large_text('EN LECTURE', 40, 8, 2, st7789.BLACK)
    else:
        fbuf.large_text('Choose Style', 24, 8, 2, MenuColor, Background)
        fbuf.rect(1, 1, 239, 30, LineColor)

    fin_liste = min(len(MENU_ITEMS), scroll_offset + MAX_LIGNES_VISIBLES)
    for idx_affiche, i in enumerate(range(scroll_offset, fin_liste)):
        nom = MENU_ITEMS[i]
        y = 40 + idx_affiche * 28
        if i == selected:
            cur_col = st7789.GREEN if playing else CursorColor
            fbuf.fill_rect(4, y - 3, 232, 24, cur_col)
            texte_affiche = style_en_cours[:13] if (playing and i == 0 and style_en_cours) else nom[:13]
            fbuf.large_text(">" + texte_affiche, 6, y, 2, st7789.BLACK)
        else:
            fbuf.large_text(" " + nom[:13], 6, y, 2, MenuColor, Background)

    if scroll_offset > 0:
        fbuf.large_text("^", 224, 34, 1, LineColor)
    if fin_liste < len(MENU_ITEMS):
        fbuf.large_text("v", 224, 202, 1, LineColor)

    fbuf.rect(0, 216, 240, 24, LineColor)
    if playing:
        fbuf.fill_rect(1, 217, 238, 22, ErrorColor)
        fbuf.large_text("TOUCHE = STOP", 16, 220, 2, st7789.WHITE)
    else:
        fbuf.large_text("Bas  Play Haut", 8, 220, 2, MenuColor)
    display.blit_buffer(buffer, 0, 0, buffer_width, buffer_height)

# =====================================================================
# 5. MOTEUR DE LECTURE GÉNÉRIQUE
# =====================================================================
def generer_riff_loop(gamme):
    riff = []
    idx = random.randint(2, len(gamme) - 4)
    for _ in range(7):
        if random.random() < 0.25:
            riff.append(None)
        else:
            idx = max(0, min(len(gamme) - 1, idx + random.choice((-1, 0, 1, 2))))
            bend = random.choice((6144, 10240)) if random.random() < 0.35 else 8192
            riff.append((gamme[idx], bend))
    return riff

def lancer_lecture(selected_index, scroll_offset):
    cle_style = MENU_ITEMS[selected_index]
    mode_random = (cle_style == "Mode Random")
    nom_style_actuel = random.choice(list(STYLES.keys())) if mode_random else cle_style

    draw_menu(selected_index, scroll_offset, playing=True, style_en_cours=nom_style_actuel)
    while read_keys() != 'null':
        utime.sleep_ms(20)
    utime.sleep_ms(150)

    try:
        duree_morceau_ms = random.randint(120, 180) * 1000
        # Calcule le tempo de base de ce 1er morceau (avec légère variation +/- 8%)
        base_long, base_court = STYLES[nom_style_actuel]["tempo"]
        facteur_drift = random.uniform(0.92, 1.08)
        t_long_drift = base_long * facteur_drift
        t_court_drift = base_court * facteur_drift

        bpm = round(60 / (t_long_drift + t_court_drift))
        print(">>> Démarrage :", nom_style_actuel, "| Tempo :", bpm, "BPM | Durée :", duree_morceau_ms // 1000, "sec")
        
        if not jouer_introduction(nom_style_actuel):
            return

        debut_morceau = time.ticks_ms()
        direction_baroque = 1
        global index_gamme
        grille_verrouillee = None
        riff_loop = []
        compteur_loop = 0

        while True:
            # Transition toutes les 2 à 3 minutes
            if time.ticks_diff(time.ticks_ms(), debut_morceau) >= duree_morceau_ms:
                print("... Cadence finale ...")
                if not jouer_cadence_finale(nom_style_actuel):
                    return
                if mode_random:
                    noms = [k for k in STYLES.keys() if k != nom_style_actuel]
                    nom_style_actuel = random.choice(noms)
                    draw_menu(selected_index, scroll_offset, playing=True, style_en_cours=nom_style_actuel)
                
                duree_morceau_ms = random.randint(120, 180) * 1000
                # Recalcule un NOUVEAU tempo pour le nouveau style ou le nouveau drift !
                base_long, base_court = STYLES[nom_style_actuel]["tempo"]
                facteur_drift = random.uniform(0.80, 1.08)
                t_long_drift = base_long * facteur_drift
                t_court_drift = base_court * facteur_drift

                bpm = round(60 / (t_long_drift + t_court_drift))
                print(">>> Nouveau drift :", nom_style_actuel, "| Tempo :", bpm, "BPM | Durée :", duree_morceau_ms // 1000, "sec")
                
                if not jouer_introduction(nom_style_actuel):
                    return
                debut_morceau = time.ticks_ms()
                grille_verrouillee = None
                riff_loop = []
                continue

            cfg = STYLES[nom_style_actuel]
            # Utilise le tempo verrouillé du drift en cours
            t_long, t_court = t_long_drift, t_court_drift
            if cfg.get("var_tempo", False):
                fluct = random.uniform(0.94, 1.06)
                t_long *= fluct
                t_court *= fluct

            if random.random() > 0.65:
                prog_change(3, random.choice(cfg["solistes"]))

            prog_paliers = cfg.get("progressif")
            if prog_paliers:
                sec = time.ticks_diff(time.ticks_ms(), debut_morceau) // 1000
                etape = 1
                for seuil in prog_paliers:
                    if sec >= seuil:
                        etape += 1
            else:
                etape = 4

            if cfg.get("verrouiller_grille", False):
                if grille_verrouillee is None:
                    grille_verrouillee = random.choice(cfg["grilles"])
                    riff_loop = generer_riff_loop(cfg.get("gamme", GAMME_SOLO))
                    compteur_loop = 0
                prog_actuelle = grille_verrouillee
            else:
                prog_actuelle = random.choice(cfg["grilles"])

            mode_solo = cfg.get("mode_solo", "standard")
            etape_solo_req = cfg.get("etape_solo", 1)
            mesure_repos = -1 if mode_solo == "loop" else random.choice((-1, len(prog_actuelle) - 1))
            break_cfg = cfg.get("break_final")
            for idx_mesure, (fond, accord, notes_cibles) in enumerate(prog_actuelle):
                fn_break = None
                if break_cfg and idx_mesure == len(prog_actuelle) - 1 and random.random() < break_cfg[1]:
                    fn_break = BREAKS_DISPONIBLES.get(break_cfg[0])

                en_solo = (idx_mesure != mesure_repos) and (etape >= etape_solo_req) and (fn_break is None)
                if not en_solo and fn_break is None:
                    couper_solo()

                phrase_type = cfg.get("phrase_fixe") or random.choice(("lyrique", "veloce", "arpège_accord"))
                gamme_active = cfg.get("gamme", GAMME_SOLO)

                for croche in range(8):
                    if touche_pressee():
                        return
                    est_temps_fort = (croche % 2 == 0)
                    duree = t_long if est_temps_fort else t_court

                    if fn_break == break_solo_batterie:
                        fn_break(croche, duree, accord)
                        for perc in (35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 57, 81):
                            note_off(9, perc)
                        continue
                    else:
                        jouer_groove_generique(cfg, croche, est_temps_fort, fond, accord, etape, idx_mesure)

                    if fn_break is not None:
                        fn_break(croche, duree, accord)
                    elif en_solo:
                        if mode_solo == "baroque":
                            if croche == 0:
                                note_cible = random.choice(notes_cibles)
                                if note_cible in gamme_active:
                                    index_gamme = gamme_active.index(note_cible)
                                if random.random() < 0.35 and index_gamme < len(gamme_active) - 1:
                                    for n_t in (note_cible, gamme_active[index_gamme + 1], note_cible):
                                        jouer_note_solo(n_t, random.randint(72, 85))
                                        time.sleep(duree / 3)
                                else:
                                    jouer_note_solo(note_cible, random.randint(75, 88))
                                    time.sleep(duree)
                            else:
                                if index_gamme >= len(gamme_active) - 2:
                                    direction_baroque = -1
                                elif index_gamme <= 1:
                                    direction_baroque = 1
                                elif random.random() < 0.15:
                                    direction_baroque *= -1
                                reps = 2 if (phrase_type == "veloce" and croche in (2, 3, 6, 7)) else 1
                                for _ in range(reps):
                                    index_gamme = max(0, min(len(gamme_active) - 1, index_gamme + direction_baroque))
                                    jouer_note_solo(gamme_active[index_gamme], random.randint(68, 84))
                                    time.sleep(duree / reps)

                        elif mode_solo == "loop":
                            pas_actuel = riff_loop[compteur_loop % len(riff_loop)]
                            compteur_loop += 1
                            if pas_actuel is None:
                                couper_solo()
                            else:
                                note_l, bend_l = pas_actuel
                                jouer_note_solo(note_l, random.randint(82, 98), glissando=False)
                                pitch_bend(3, bend_l)
                            time.sleep(duree)

                        else:
                            if croche in (0, 4) and random.random() > 0.2:
                                note_cible = random.choice(notes_cibles)
                                if note_cible in gamme_active:
                                    index_gamme = gamme_active.index(note_cible)
                                gliss = (croche == 0 and cfg.get("glissando", False) and random.random() > 0.5)
                                jouer_note_solo(note_cible, random.randint(72, 95), glissando=gliss)
                                time.sleep(duree)
                            elif phrase_type == "veloce" and croche in (2, 5, 6) and random.random() > 0.30:
                                for _ in range(2):
                                    index_gamme = max(0, min(len(gamme_active) - 1, index_gamme + random.choice((-1, 1))))
                                    jouer_note_solo(gamme_active[index_gamme], random.randint(65, 85))
                                    time.sleep(duree / 2)
                            elif phrase_type == "arpège_accord" and croche in (1, 2, 3, 5, 6):
                                jouer_note_solo(notes_cibles[croche % len(notes_cibles)], random.randint(68, 88))
                                time.sleep(duree)
                            else:
                                r = random.random()
                                if r < cfg["densite_solo"]:
                                    index_gamme = max(0, min(len(gamme_active) - 1, index_gamme + random.choice((-2, -1, 1, 2))))
                                    jouer_note_solo(gamme_active[index_gamme], random.randint(62, 85))
                                elif r > 0.85:
                                    couper_solo()
                                time.sleep(duree)
                    else:
                        time.sleep(duree)

                    for perc in (35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 57, 81):
                        note_off(9, perc)

                for n in accord:
                    note_off(2, n)
                for n in range(25, 60):
                    note_off(1, n)
    finally:
        couper_solo()
        all_notes_off()
        while read_keys() != 'null':
            utime.sleep_ms(20)

# =====================================================================
# 6. BOUCLE PRINCIPALE DU MENU
# =====================================================================
reset_synthetiseur()
selected_idx = 0
scroll_offset = 0
draw_menu(selected_idx, scroll_offset, playing=False)

while True:
    btn = read_keys()
    if btn != 'null':
        utime.sleep_ms(30)
        btn = read_keys()
        if btn == 'up':
            selected_idx = (selected_idx - 1) % len(MENU_ITEMS)
            if selected_idx < scroll_offset:
                scroll_offset = selected_idx
            elif selected_idx == len(MENU_ITEMS) - 1:
                scroll_offset = max(0, len(MENU_ITEMS) - MAX_LIGNES_VISIBLES)
            draw_menu(selected_idx, scroll_offset, playing=False)
        elif btn == 'down':
            selected_idx = (selected_idx + 1) % len(MENU_ITEMS)
            if selected_idx >= scroll_offset + MAX_LIGNES_VISIBLES:
                scroll_offset = selected_idx - MAX_LIGNES_VISIBLES + 1
            elif selected_idx == 0:
                scroll_offset = 0
            draw_menu(selected_idx, scroll_offset, playing=False)
        elif btn == 'select':
            lancer_lecture(selected_idx, scroll_offset)
            reset_synthetiseur()
            draw_menu(selected_idx, scroll_offset, playing=False)
        while read_keys() != 'null':
            utime.sleep_ms(20)
    utime.sleep_ms(20)

