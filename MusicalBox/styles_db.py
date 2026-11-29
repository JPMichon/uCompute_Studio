# =====================================================================
# GUIDE : COMMENT AJOUTER UN NOUVEAU STYLE DANS CE FICHIER
# =====================================================================
# Le menu de l'écran et le moteur MIDI lisent automatiquement ce fichier.
# Aucune modification n'est requise dans main.py !
#
# ÉTAPE 1 : DÉFINIR VOS ACCORDS (Optionnel si vous réutilisez une grille existante)
# Format d'un accord :
#   Nom = (Note_Basse, (Note_Acc1, Note_Acc2, Note_Acc3, Note_Acc4), (Notes_Cibles_Solo...))
#   * Note_Basse : Note MIDI grave de référence (ex: 36 = Do2, 33 = La1, 28 = Mi1).
#   * Tuple 4 notes : Les 4 notes de l'accord jouées par l'accompagnement (Canal 2).
#   * Tuple Cibles : Les notes privilégiées sur lesquelles le soliste (Canal 3) va se poser.
#
# ÉTAPE 2 : CRÉER UNE GRILLE (Suite d'accords)
# Format d'une grille (attention aux virgules entre les grilles !) :
#   GRILLES_MONSTYLE = (
#       (Accord1, Accord2, Accord3, Accord4),
#       (Accord1, Accord3, Accord2, Accord4),
#   )
#
# ÉTAPE 3 : AJOUTER LE STYLE DANS LE DICTIONNAIRE "STYLES" (Tout en bas)
# Copiez ce modèle à l'intérieur de STYLES = { ... } (sans oublier la virgule finale) :
#
#   "Nom Affiché": {   # Maximum 13 caractères pour tenir proprement à l'écran
#       # --- Paramètres obligatoires ---
#       "tempo": (0.18, 0.18),          # Durée en sec des croches (temps fort, contretemps).
#                                       # Plus grand = plus lent. Si égaux = binaire ; si fort > faible = swing.
#       "basse": 33,                    # Instrument General MIDI (0-127) pour la basse (Canal 1).
#       "acc": 4,                       # Instrument General MIDI (0-127) pour les accords (Canal 2).
#       "solistes": (66, 11, 24),       # Tuple d'instruments GM (Canal 3) choisis au hasard pour le solo.
#       "vol_solo": 95,                 # Volume cible du soliste (0 à 127).
#       "grilles": GRILLES_JAZZ,        # Variable contenant les grilles d'accords à utiliser.
#       "densite_solo": 0.45,           # Probabilité (0.0 à 1.0) que le soliste joue des notes de passage.
#
#       # --- Rythmique et accompagnement ---
#       # Batterie (Canal 9) : tuple de pistes (Note_Perc_GM, (Croches_0_a_7), Vel_Fort, Vel_Faible)
#       "batterie": (
#           (42, (0, 1, 2, 3, 4, 5, 6, 7), 60, 40), # Charley sur toutes les croches
#           (36, (0, 4), 85, 80),                   # Grosse caisse sur temps 1 et 3
#           (38, (2, 6), 90, 90)                    # Caisse claire sur temps 2 et 4
#       ),
#       # Basse : décalage en demi-tons par rapport à Note_Basse sur les 8 croches (None = silence)
#       "basse_pat": (0, None, None, None, 7, None, None, None),
#       # Mode d'accompagnement :
#       #   "plaque"      : joue tout l'accord sur les croches de "acc_croches"
#       #   "alberti"     : arpège note par note selon "acc_motif" (défaut: (0, 2, 1, 2, 0, 3, 1, 3))
#       #   "power_chord" : joue fondamentale + quinte + octave sur "acc_croches" (+ "palm_mute": True)
#       #   "riff_fuzz"   : alterne Power Chords sur temps forts et riff rapide sur contretemps
#       #   "berlin_seq"  : séquence basse synthé 8 pas + nappe longue sur croche 0
#       #   "loop_5"      : boucle asymétrique de 5 pas avec quarts de ton (style Angine de Poitrine)
#       "acc_mode": "plaque",
#       "acc_croches": (0, 3),
#
#       # --- Options facultatives ---
#       "gamme": GAMME_SOLO,            # Gamme imposée au soliste (défaut : GAMME_SOLO)
#       "perc_intro": 42,               # Note percussion pour les 4 coups de décompte (None = silence)
#       "glissando": True,              # Ajoute un léger pitch-bend à l'attaque des notes du solo
#       "var_tempo": False,             # Respiration organique (+/- 12%) du tempo à chaque grille
#       "finale": "jazz",               # "jazz" (cadence harmonique) ou "coupure_nette" (arrêt sec)
#       "mode_solo": "standard",        # "standard", "baroque" (trilles continus) ou "loop" (riff figé)
#       "crash_grille": False,          # Ajoute une cymbale Crash (49) au début de chaque grille
#       "palm_mute": False,             # Étouffe la corde grave entre les accords (pour "power_chord")
#       "break_final": ("solo_batterie", 0.25), # Break sur la dernière mesure ("solo_batterie" ou "larsen_fuzz")
#       "progressif": (25, 55, 95),     # Paliers (en sec) pour faire entrer les instruments un par un
#   },
#
# AIDE-MÉMOIRE INSTRUMENTS GENERAL MIDI (GM) :
#   Basses (Canal 1) : 32=Contrebasse, 33=Basse doigt, 34=Basse médiator, 36=Slap, 38/39=Synth Bass
#   Accords (Canal 2): 0=Piano, 4=Rhodes, 6=Clavecin, 16/18=Orgue, 24=Guitare Nylon, 25=Folk,
#                      27=Guitare Clean, 29=Overdrive, 30=Distorsion, 46=Harpe, 89/90=Pad Synthé
#   Solistes (Canal 3): 11=Vibraphone, 21=Accordéon, 22=Harmonica, 40=Violon, 48=Cordes, 59=Trompette bouchée,
#                       61=Cuivres, 62=Synth Brass, 65=Sax Alto, 66=Sax Ténor, 73=Flûte, 80/81=Lead Synthé
#   Batterie (Canal 9): 35/36=Grosse caisse, 37=Rimshot, 38/40=Caisse claire, 39=Clap, 41=Tom basse,
#                       42=Charley fermé, 46=Charley ouvert, 49/57=Crash, 51=Ride, 54=Tambourin, 70=Maracas, 81=Triangle
# =====================================================================


# =====================================================================
# styles_db.py — Bibliothèque d'accords, grilles, gammes et styles
# =====================================================================

# --- 1. ACCORDS & GRILLES ---
# Jazz / Fusion / Bossa
Dm9    = (38, (53, 57, 60, 64), (62, 65, 69, 72, 76, 77))
G13    = (43, (53, 57, 59, 64), (62, 65, 67, 71, 74, 76))
Db9    = (37, (53, 56, 59, 63), (61, 65, 68, 71, 75, 77))
Cmaj9  = (36, (52, 55, 59, 62), (60, 64, 67, 71, 74, 76))
Am11   = (45, (55, 60, 62, 64), (60, 64, 67, 69, 72, 74))
A7alt  = (45, (55, 58, 61, 65), (61, 64, 67, 70, 73, 77))
Fmaj7  = (41, (53, 57, 60, 64), (60, 64, 65, 69, 72, 76))
Fsm7b5 = (42, (54, 57, 60, 64), (60, 64, 66, 69, 72, 76))
Em7    = (40, (55, 59, 62, 64), (62, 64, 67, 71, 74, 76))
Bm7b5  = (35, (53, 57, 59, 62), (59, 62, 65, 69, 71, 74))
E7b9   = (40, (53, 56, 59, 62), (59, 62, 65, 68, 71, 76))
Bb9    = (34, (53, 56, 60, 62), (60, 62, 65, 68, 72, 74))

# Blues
C7_bl  = (36, (52, 55, 58, 62), (60, 63, 64, 67, 70, 72))
F7_bl  = (41, (53, 57, 60, 63), (60, 63, 65, 67, 69, 72))
G7_bl  = (43, (53, 55, 59, 62), (62, 65, 67, 70, 71, 74))

# Baroque
C_bar  = (36, (48, 52, 55, 60), (60, 64, 67, 72, 76))
G_bar  = (43, (47, 50, 55, 59), (59, 62, 67, 71, 74))
Am_bar = (45, (48, 52, 57, 60), (60, 64, 69, 72, 76))
Em_bar = (40, (47, 52, 55, 59), (59, 64, 67, 71, 76))
F_bar  = (41, (48, 53, 57, 60), (60, 65, 69, 72, 77))
Dm_bar = (38, (50, 53, 57, 62), (62, 65, 69, 74, 77))
E7_bar = (40, (44, 50, 52, 56), (59, 64, 68, 71, 76))

# Synthwave / Berlin
Am_sw  = (33, (57, 60, 64, 69), (64, 67, 69, 72, 76, 81))
F_sw   = (29, (53, 57, 60, 65), (60, 64, 65, 69, 72, 77))
C_sw   = (36, (55, 60, 64, 67), (60, 64, 67, 71, 72, 76))
G_sw   = (31, (55, 59, 62, 67), (59, 62, 67, 71, 74, 79))
Dm_sw  = (38, (53, 57, 62, 65), (62, 65, 69, 72, 74, 77))
Em_sw  = (40, (55, 59, 64, 67), (59, 64, 67, 71, 74, 76))

# New Age
Cadd9_na = (36, (52, 55, 62, 67), (60, 64, 67, 71, 74, 79))
G_na     = (31, (50, 55, 59, 67), (59, 62, 67, 71, 74, 79))
Am7_na   = (33, (52, 57, 60, 67), (60, 64, 67, 69, 72, 76))
Fmaj7_na = (29, (53, 57, 60, 64), (60, 64, 65, 69, 72, 76))

# Rock / Soft Rock / Heavy Metal
E5_rk    = (28, (40, 47, 52, 59), (64, 67, 71, 74, 76, 79))
G5_rk    = (31, (43, 50, 55, 62), (62, 67, 71, 74, 76, 79))
A5_rk    = (33, (45, 52, 57, 64), (64, 67, 69, 72, 76, 81))
C5_rk    = (36, (48, 55, 60, 67), (60, 64, 67, 71, 72, 76))
D5_rk    = (38, (50, 57, 62, 69), (62, 66, 69, 74, 76, 78))
F5_hm    = (29, (41, 48, 53, 60), (60, 64, 65, 69, 72, 77))
Bb5_hm   = (34, (46, 53, 58, 65), (62, 65, 69, 70, 74, 77))

# Celtique / Folk (Progressions modales Mixolydien & Dorien)
D_celt   = (38, (50, 57, 62, 66), (62, 66, 69, 74, 78)) # Ré Majeur ouvert
C_celt   = (36, (48, 55, 60, 64), (60, 64, 67, 72, 76)) # Do Majeur (VIIe degré modal !)
G_celt   = (31, (47, 55, 59, 62), (59, 62, 67, 71, 74)) # Sol Majeur
Am_celt  = (33, (48, 52, 57, 60), (60, 64, 69, 72, 76)) # La mineur
Em_celt  = (40, (47, 52, 55, 59), (59, 64, 67, 71, 76)) # Mi mineur

# Reggae / Dub (Accords Roots mineurs & majeurs chaleureux)
Am_reg   = (33, (57, 60, 64, 69), (60, 64, 69, 72, 76)) # La mineur
Dm_reg   = (38, (53, 57, 62, 65), (62, 65, 69, 74, 77)) # Ré mineur
Em_reg   = (40, (55, 59, 64, 67), (59, 64, 67, 71, 76)) # Mi mineur
G_reg    = (31, (55, 59, 62, 67), (59, 62, 67, 71, 74)) # Sol Majeur
C_reg    = (36, (52, 55, 60, 64), (60, 64, 67, 72, 76)) # Do Majeur
F_reg    = (29, (53, 57, 60, 65), (60, 65, 69, 72, 77)) # Fa Majeur


GRILLES_JAZZ      = ((Dm9, G13, Cmaj9, Am11), (Dm9, Db9, Cmaj9, A7alt), (Cmaj9, Bm7b5, E7b9, Am11), (Fmaj7, Fsm7b5, G13, Cmaj9), (Fmaj7, Em7, Dm9, Db9))
GRILLES_BLUES     = ((C7_bl, C7_bl, C7_bl, C7_bl, F7_bl, F7_bl, C7_bl, C7_bl, G7_bl, F7_bl, C7_bl, G7_bl),)
GRILLES_BAROQUE   = ((C_bar, G_bar, Am_bar, Em_bar, F_bar, C_bar, F_bar, G_bar), (Am_bar, Dm_bar, G_bar, C_bar, F_bar, Dm_bar, E7_bar, Am_bar))
GRILLES_SYNTHWAVE = ((Am_sw, F_sw, C_sw, G_sw), (Am_sw, Dm_sw, F_sw, G_sw), (F_sw, G_sw, Am_sw, Em_sw))
GRILLES_NEWAGE    = ((Cadd9_na, G_na, Am7_na, Fmaj7_na), (Am7_na, Fmaj7_na, Cadd9_na, G_na), (Fmaj7_na, G_na, Em7, Am7_na))
GRILLES_ROCK      = ((A5_rk, F5_hm, C5_rk, G5_rk), (E5_rk, G5_rk, A5_rk, C5_rk), (C5_rk, G5_rk, Am_bar, F5_hm))
GRILLES_METAL     = ((E5_rk, F5_hm, E5_rk, G5_rk), (E5_rk, G5_rk, A5_rk, Bb5_hm), (A5_rk, C5_rk, D5_rk, F5_hm))

# Lo-Fi Chill (Accords Jazz étendus & progressions nostalgiques)
GRILLES_LOFI = (
    (Fmaj7, Em7, Dm9, Cmaj9),          # Descente nostalgique classique Lo-Fi
    (Dm9, G13, Cmaj9, Am11),           # Boucle ii-V-I-vi détendue
    (Fmaj7, Bm7b5, E7b9, Am11),        # Couleur mélancolique façon Nujabes
    (Cmaj9, Am11, Fmaj7, G13)          # Boucle lumineuse "Study Beats"
)

GRILLES_CELTIQUE = (
    (D_celt, C_celt, G_celt, D_celt),     # Progression classique Reel Irlandais (Ré Mixolydien)
    (Am_celt, G_celt, Am_celt, Em_celt),  # Ballade / Gigue mineure (La Dorien)
    (G_celt, D_celt, C_celt, D_celt),     # Air festif traditionnel
    (D_celt, G_celt, Em_celt, C_celt)     # Progression folk celtique ample
)

GRILLES_REGGAE = (
    (Am_reg, Am_reg, Dm_reg, Em_reg),     # Progression Roots Reggae classique en mineur
    (C_reg, G_reg, Am_reg, F_reg),        # Progression solaire type "No Woman No Cry"
    (Am_reg, G_reg, F_reg, Em_reg),       # Descente Dub hypnotique
    (Dm_reg, Am_reg, Dm_reg, Em_reg)      # Ambiance King Tubby / Augustus Pablo
)

# --- 2. GAMMES ---
GAMME_BAROQUE = (57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81)
GAMME_SOLO    = (57, 60, 62, 63, 64, 67, 69, 71, 72, 74, 75, 76, 79, 81)
GAMME_ROCK    = (57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81)
GAMME_METAL   = (52, 53, 56, 57, 59, 60, 62, 64, 65, 68, 69, 71, 72, 76)
GAMME_CELTIQUE = (57, 59, 60, 62, 64, 66, 67, 69, 71, 72, 74, 76, 78, 79, 81)

# --- 3. CATALOGUE DES STYLES ---
STYLES = {
    "Smooth Jazz": {
        "tempo": (0.29, 0.17), "basse": 32, "acc": 4, "solistes": (66, 65, 11),
        "vol_solo": 95, "grilles": GRILLES_JAZZ, "perc_intro": 51,
        "glissando": True, "densite_solo": 0.42,
        "batterie": ((51, (0, 2, 3, 4, 6, 7), 58, 38), (36, (0, 5), 62, 55), (37, (2, 6), 48, 48)),
        "basse_pat": (0, None, None, None, 7, None, None, -1),
        "acc_mode": "plaque", "acc_croches": (0, 3)
    },
    "Bossa Nova": {
        "tempo": (0.17, 0.17), "basse": 32, "acc": 24, "solistes": (73, 11, 24),
        "vol_solo": 90, "grilles": GRILLES_JAZZ, "perc_intro": 42,
        "var_tempo": True, "densite_solo": 0.42,
        "batterie": ((42, (0,1,2,3,4,5,6,7), 48, 36), (36, (0, 3, 4, 7), 65, 58), (37, (0, 3, 6), 58, 55)),
        "basse_pat": (0, None, None, 0, 7, None, None, 7),
        "acc_mode": "plaque", "acc_croches": (0, 2, 3, 5, 6)
    },
    "Piano Jazz": {
        "tempo": (0.21, 0.13), "basse": 32, "acc": 0, "solistes": (1, 11),
        "vol_solo": 95, "grilles": GRILLES_JAZZ, "perc_intro": 51,
        "var_tempo": True, "densite_solo": 0.55,
        "batterie": ((51, (0, 2, 3, 4, 6, 7), 55, 35), (44, (2, 6), 45, 45), (36, (0,), 45, 45)),
        "basse_pat": (0, None, 4, None, 7, None, 11, None),
        "acc_mode": "plaque", "acc_croches": (0, 5)
    },
    "Funk Fusion": {
        "tempo": (0.15, 0.15), "basse": 36, "acc": 7, "solistes": (81, 65, 4),
        "vol_solo": 92, "grilles": GRILLES_JAZZ, "perc_intro": 42,
        "glissando": True, "var_tempo": True, "densite_solo": 0.45,
        "batterie": ((42, (0,1,2,3,4,5,6,7), 65, 40), (36, (0, 3, 5), 78, 70), (38, (2, 6), 72, 72)),
        "basse_pat": (0, None, 12, 0, None, 12, None, 10),
        "acc_mode": "plaque", "acc_croches": (1, 3, 6)
    },
    "Blues": {
        "tempo": (0.26, 0.13), "basse": 32, "acc": 16, "solistes": (22, 66, 27),
        "vol_solo": 96, "grilles": GRILLES_BLUES, "perc_intro": 51,
        "glissando": True, "densite_solo": 0.45,
        "batterie": ((51, (0,1,2,3,4,5,6,7), 62, 40), (36, (0, 4), 70, 70), (38, (2, 6), 65, 65)),
        "basse_pat": (0, 0, 7, 7, 9, 9, 7, 7),
        "acc_mode": "plaque", "acc_croches": (0, 6)
    },
    "Lo-Fi Chill": {
        "tempo": (0.26, 0.19),          # Tempo lent (~67 BPM) avec balancement "J Dilla / Lo-Fi"
        "basse": 32,                    # Acoustic Bass (Contrebasse chaude et ronde)
        "acc": 4,                       # Electric Piano 1 (Rhodes doux)
        "solistes": (11, 73, 4),        # Vibraphone, Flûte douce, Rhodes mélodique
        "vol_solo": 82,                 # Volume feutré et reposant
        "grilles": GRILLES_LOFI,
        "gamme": GAMME_SOLO,
        "perc_intro": 37,               # Décompte discret au Rimshot
        "glissando": True,              # Simule le léger pleurage (wow/flutter) d'une cassette
        "var_tempo": True,              # Micro-variations humaines du tempo
        "densite_solo": 0.28,           # Laisse beaucoup d'espace et de silence entre les notes
        "batterie": (
            (42, (0, 2, 4, 6), 42, 28), # Charleston fermé très doux sur les temps
            (36, (0, 5), 68, 60),       # Grosse caisse Boom-Bap sourde et syncopée
            (37, (2, 6), 54, 54)        # Rimshot sec sur 2 et 4 (plus doux qu'une caisse claire)
        ),
        "basse_pat": (0, None, None, None, 7, None, 5, None), # Basse posée et minimaliste
        "acc_mode": "plaque",
        "acc_croches": (0, 5)           # Accords Rhodes plaqués avec une syncope douce
    },
    "Reggae Dub": {
        "tempo": (0.24, 0.20),          # Tempo Roots Reggae lent et chaloupé (~68 BPM)
        "basse": 33,                    # Electric Bass (finger) très ronde et profonde
        "acc": 27,                      # Electric Guitar (clean) pour le "Skank" sec
        "solistes": (22, 59, 73),       # Harmonica/Mélodica (façon Augustus Pablo), Trompette bouchée, Flûte
        "vol_solo": 88,
        "grilles": GRILLES_REGGAE,
        "gamme": GAMME_SOLO,
        "perc_intro": 37,               # Décompte 4 coups secs au Rimshot
        "glissando": True,              # Glissés expressifs sur les cuivres et mélodica
        "var_tempo": False,             # Groove profond et régulier
        "densite_solo": 0.26,           # Beaucoup d'espace façon Dub
        "batterie": (
            (42, (0, 2, 4, 6), 52, 35), # Charleston discret sur les temps
            (36, (4,), 105, 105),       # "One Drop" : Grosse caisse lourde uniquement sur le 3e temps !
            (37, (2, 4, 6), 88, 75),    # Rimshot sec (cross-stick) sur le skank et le One Drop
            (38, (4,), 78, 78)          # Caisse claire doublée sur le 3e temps
        ),
        "basse_pat": (0, None, 7, 12, None, 7, 5, None), # Ligne de basse Dub mélodique et syncopée
        "acc_mode": "plaque",
        "acc_croches": (2, 6)           # "Skank" : accords plaqués uniquement sur les temps 2 et 4 !
    },
    "Piano Baroque": {
        "tempo": (0.16, 0.16), "basse": 42, "acc": 6, "solistes": (0, 73, 68),
        "vol_solo": 92, "grilles": GRILLES_BAROQUE, "gamme": GAMME_BAROQUE,
        "var_tempo": True, "densite_solo": 0.65, "mode_solo": "baroque",
        "basse_pat": (0, None, None, None, 12, None, None, None),
        "acc_mode": "alberti"
    },
    "Krautrock": {
        "tempo": (0.38, 0.38), "basse": 81, "acc": 89, "solistes": (62, 52, 81),
        "vol_solo": 92, "grilles": GRILLES_SYNTHWAVE, "gamme": GAMME_BAROQUE,
        "glissando": True, "var_tempo": True, "densite_solo": 0.18, "phrase_fixe": "lyrique",
        "batterie": ((36, (0,), 45, 45),),
        "basse_pat": (None,)*8, "acc_mode": "berlin_seq"
    },
    "New Age": {
        "tempo": (0.45, 0.45), "basse": 89, "acc": 46, "solistes": (73, 75, 88),
        "vol_solo": 85, "grilles": GRILLES_NEWAGE, "gamme": GAMME_BAROQUE,
        "glissando": True, "var_tempo": True, "densite_solo": 0.20, "phrase_fixe": "lyrique",
        "batterie": ((81, (0,), 35, 35),),
        "basse_pat": (0, None, None, None, None, None, None, None),
        "acc_mode": "alberti", "acc_motif": (0, 1, 2, 3, 2, 1, 2, 3)
    },
    "Synthwave 80s": {
        "tempo": (0.14, 0.14),          # Tempo binaire rétro-futuriste (~107 BPM)
        "basse": 39,                    # Synth Bass 2 (basse analogique type Juno-106 / Oberheim)
        "acc": 90,                      # Pad 3 (polysynth) pour l'arpège synthétique 80s
        "solistes": (62, 81, 66),       # Synth Brass 1, Lead Sawtooth, Sax Ténor (touche Dreamwave !)
        "vol_solo": 98,
        "grilles": GRILLES_SYNTHWAVE,
        "gamme": GAMME_BAROQUE,
        "perc_intro": 37,               # Décompte 4 coups secs (Rimshot LinnDrum)
        "glissando": True,              # Portamento / bends expressifs sur les leads synthétiques
        "var_tempo": False,             # Horloge boîte à rythmes 80s implacable
        "densite_solo": 0.48,
        "finale": "coupure_nette",
        "crash_grille": True,
        "batterie": (
            (42, (1, 3, 5, 7), 78, 78), # Charleston ouvert/fermé en contretemps (style Disco/80s)
            (36, (0, 2, 4, 6), 108, 95),# Grosse caisse "Four-on-the-floor" sur tous les temps
            (38, (2, 6), 118, 118),     # Caisse claire Gated Reverb (snare + electric snare)
            (40, (2, 6), 110, 110)
        ),
        "basse_pat": (0, 0, 12, 0, 0, 0, 12, 0), # Basse synthé galopante avec sauts d'octave
        "acc_mode": "alberti",
        "acc_motif": (0, 1, 2, 3, 2, 1, 2, 3)    # Arpégiateur 80s continu sur les 8 croches
    },
    "Soft Rock": {
        "tempo": (0.19, 0.19), "basse": 33, "acc": 25, "solistes": (27, 66, 0),
        "vol_solo": 92, "grilles": GRILLES_ROCK, "gamme": GAMME_ROCK,
        "perc_intro": 42, "glissando": True, "densite_solo": 0.45,
        "batterie": ((42, (0,1,2,3,4,5,6,7), 48, 34), (36, (0, 4, 5), 65, 60), (38, (2, 6), 60, 60)),
        "basse_pat": (0, None, None, 0, 7, None, None, None),
        "acc_mode": "plaque", "acc_croches": (0, 3, 4, 6)
    },
    "Celtique": {
        "tempo": (0.16, 0.12),          # Balancement sautillant de gigue irlandaise (~107 BPM)
        "basse": 42,                    # Cello (Violoncelle en bourdon grave traditionnel)
        "acc": 46,                      # Orchestral Harp (Harpe celtique en arpège continu)
        "solistes": (40, 73, 21),       # Violin (Fiddle), Flute (Tin Whistle), Accordion
        "vol_solo": 98,
        "grilles": GRILLES_CELTIQUE,
        "gamme": GAMME_CELTIQUE,
        "var_tempo": False,              # Légère accélération/respiration de danse folk
        "densite_solo": 0.72,           # Mélodie très riche et ornementée
        "mode_solo": "baroque",         # Active les trilles et descentes rapides façon fiddle/flûte !
        "batterie": (
            (41, (0, 3, 4, 6), 88, 72), # Tom basse profond (imite le tambour Bodhrán irlandais !)
            (54, (2, 6), 65, 65),       # Tambourin sur les contretemps
            (37, (0, 4), 52, 45)),        # Frappe bois sèche
        "basse_pat": (0, None, None, 7, 0, None, 7, None), # Bourdon grave alternant fondamentale et quinte
        "acc_mode": "alberti",
        "acc_motif": (0, 2, 1, 3, 2, 3, 1, 2)             # Arpège de harpe celtique fluide
    },    
    "Rock": {
        "tempo": (0.15, 0.15), "basse": 34, "acc": 29, "solistes": (30, 29, 18),
        "vol_solo": 98, "grilles": GRILLES_ROCK, "gamme": GAMME_ROCK,
        "perc_intro": 42, "glissando": True, "densite_solo": 0.55, "finale": "coupure_nette",
        "batterie": ((42, (0,1,2,3,4,5,6,7), 70, 52), (36, (0, 3, 4), 88, 80), (38, (2, 6), 92, 92)),
        "basse_pat": (0, 0, 0, 0, 0, 0, 0, 0),
        "acc_mode": "power_chord", "acc_croches": (0, 2, 3, 5, 6)
    },
    "Heavy Metal": {
        "tempo": (0.12, 0.12), "basse": 34, "acc": 30, "solistes": (30, 81),
        "vol_solo": 105, "grilles": GRILLES_METAL, "gamme": GAMME_METAL,
        "perc_intro": 37, "glissando": True, "densite_solo": 0.68,
        "finale": "coupure_nette", "crash_grille": True,
        "break_final": ("solo_batterie", 0.25),
        "batterie": ((46, (0,2,4,6), 88, 65), (42, (1,3,5,7), 65, 65), (36, (0,1,2,3,4,5,6,7), 112, 98), (35, (0,2,4,6), 102, 90), (38, (2, 6), 120, 120), (40, (2, 6), 112, 112)),
        "basse_pat": (0, 0, 0, 0, 0, 0, 0, 0),
        "acc_mode": "power_chord", "acc_croches": (0, 3, 6), "palm_mute": True
    },
     "Bossa Lounge": {
        "tempo": (0.24, 0.24),          # Tempo lent, feutré et détendu (~62 BPM)
        "basse": 32,                    # Acoustic Bass (Contrebasse chaude et profonde)
        "acc": 4,                       # Electric Piano 1 (Rhodes doux et enveloppant)
        "solistes": (24, 73, 59),       # Guitare Nylon, Flûte douce, Trompette bouchée (façon Chet Baker)
        "vol_solo": 84,                 # Volume intime et reposant
        "grilles": GRILLES_JAZZ,        # Accords maj9, m11 et 13e typiques de la Bossa
        "gamme": GAMME_SOLO,
        "perc_intro": 70,               # Décompte discret aux Maracas / Shaker
        "glissando": True,              # Légers glissés expressifs sur la guitare nylon et le cuivre
        "var_tempo": False,              # Respiration naturelle et souple
        "densite_solo": 0.30,           # Laisse respirer les accords et le silence
        "batterie": (
            (70, (0, 1, 2, 3, 4, 5, 6, 7), 44, 28), # Maracas / Shaker continu très doux
            (36, (0, 3, 4, 7), 56, 48),             # Grosse caisse feutrée en pulsation Bossa
            (37, (0, 3, 6), 46, 42)),               # Rimshot léger (clave brésilienne)
        "basse_pat": (0, None, None, 0, 7, None, None, 7), # Basse Bossa souple (fondamentale -> quinte)
        "acc_mode": "plaque",
        "acc_croches": (0, 3, 6)        # Syncope brésilienne aérée (moins chargée que la Bossa rapide)
    }
}
