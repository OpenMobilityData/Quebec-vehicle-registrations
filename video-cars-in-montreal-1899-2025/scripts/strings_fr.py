"""The French texts of the video (« L'automobile à Montréal, 1899–2025 »). typo() applies French typography: a
narrow no-break space (U+202F) before ; : ? ! and inside guillemets; fmt_int() separates thousands with the same
space. The table tables/strings_en_fr.csv lists every text drawn, in both languages.

The video is an illustration; an interpolated value is a model, not a count and never a forecast."""
NNBSP = " "


def typo(s):
    for ch in ";:?!":
        s = s.replace(" " + ch, NNBSP + ch)
    return s.replace("« ", "«" + NNBSP).replace(" »", NNBSP + "»")


def fmt_int(n):
    return f"{n:,}".replace(",", NNBSP)


# ---- the texts
TITLE = "L'automobile à Montréal, 1899–2025"
SUB = "Un point pour chaque véhicule à moteur immatriculé sur l'île"
CAPTION = "véhicules à moteur immatriculés sur l'île de Montréal"
CAPTION_EARLY = "automobiles sur l'île de Montréal (valeur interpolée)"
SCALE = typo("un point = un véhicule ; les points se chevauchent là où ils sont nombreux")
PUBLISHED = typo("nombre publié en fin d'année : {kind}")
SUM_ROWS_HEAD = typo("somme des lignes publiées en fin d'année : ")
MODEL = "valeur interpolée (aucun dénombrement trouvé dans les sources consultées)"
KIND_SAAQ = "SAAQ, véhicules en circulation, 1998–2025"
WIDTH = typo("largeur de la vue : {w} km ; les points hors de la vue ne sont pas montrés")
BOROUGH = "arrondissement de Côte-des-Neiges–Notre-Dame-de-Grâce"
LEGEND_SOLID = typo("trait plein : nombre publié")
LEGEND_DASHED = typo("tirets : valeur interpolée")
LABEL_1 = typo("Illustration. Chaque point est placé au hasard près des bâtiments de l'île (ceux d'aujourd'hui), en "
               "proportion des immatriculations par secteur postal en 2024 et d'un taux modélisé par secteur de "
               "recensement ; une immatriculation situe un véhicule à l'adresse de son propriétaire, non là où il "
               "circule ou stationne ; les véhicules d'entreprise sont immatriculés à un siège social ou à un "
               "établissement ; là où un secteur postal compte plus d'immatriculations que ses ménages n'en "
               "expliquent, l'excédent est placé sur des bâtiments non résidentiels.")
LABEL_2 = typo("Entre les dénombrements publiés, le nombre est une interpolation (un modèle), non un dénombrement. Les "
               "dénombrements sont de plusieurs natures et ne forment pas une série unique. Avant 2011, les points "
               "sont répartis entre la municipalité de Montréal et les autres municipalités selon les logements "
               "d'aujourd'hui et la relation de 2011 (un modèle).")
SOURCE = typo("Sources : Québec, Annuaire statistique ; Bureau fédéral de la statistique ; Régie de l'assurance "
              "automobile ; SAAQ.")
CREDIT_MAP = typo("Fond : Ville de Montréal, données ouvertes (rôle d'évaluation foncière, limites municipales) ; rivage © "
                  "les contributeurs d'OpenStreetMap ; données cartographiques © les contributeurs d'OpenStreetMap.")
CLOSE_TEXT = typo("Illustration fondée sur des dénombrements officiels de véhicules à moteur immatriculés. Les valeurs "
                  "entre les dénombrements publiés sont interpolées. La position des points est illustrative : les "
                  "véhicules sont placés au hasard près des bâtiments, en proportion des immatriculations par secteur "
                  "postal en 2024 et d'un taux modélisé par secteur de recensement, et n'indiquent pas où un véhicule "
                  "est gardé, conduit ou stationné. Les événements historiques sont indiqués à titre de repères "
                  "seulement.")
CLOSE_SOURCES = typo("Sources : Québec, Annuaire statistique ; Bureau fédéral de la statistique ; Régie de l'assurance "
                     "automobile du Québec ; SAAQ. Logements et bâtiments : Ville de Montréal, rôle d'évaluation "
                     "foncière. Carte : © les contributeurs d'OpenStreetMap.")
MARKERS = {
    (1906, "Québec begins registering motor vehicles"): "Début de l'immatriculation au Québec",
    (1908, "Ford Model T"): "Ford modèle T",
    (1912, "Sinking of the Titanic"): "Naufrage du Titanic",
    (1914, "First World War"): "Première Guerre mondiale",
    (1917, "Russian Revolution"): "Révolution russe",
    (1918, "Spanish flu"): "Grippe espagnole",
    (1924, "Montréal Forum opens"): "Ouverture du Forum de Montréal",
    (1929, "Stock market crash"): "Krach boursier",
    (1930, "Jacques-Cartier Bridge opens"): "Ouverture du pont Jacques-Cartier",
    (1931, "Montréal Botanical Garden"): "Jardin botanique de Montréal",
    (1939, "Second World War"): "Seconde Guerre mondiale",
    (1952, "Television arrives in Montréal"): "La télévision arrive à Montréal",
    (1955, "Richard Riot"): "Émeute Maurice Richard",
    (1959, "Last streetcars in Montréal"): "Derniers tramways à Montréal",
    (1962, "Champlain Bridge opens"): "Ouverture du pont Champlain",
    (1966, "Montréal métro opens"): "Ouverture du métro de Montréal",
    (1967, "Expo 67"): "Expo 67",
    (1969, "First crewed Moon landing"): "Premier alunissage habité",
    (1973, "Oil crisis"): "Choc pétrolier",
    (1976, "Montréal Olympics"): "Jeux olympiques de Montréal",
    (1980, "Québec referendum"): "Référendum québécois",
    (1987, "Montréal Protocol signed"): "Signature du Protocole de Montréal",
    (1993, "Canadiens win the Stanley Cup"): "Le Canadien remporte la coupe Stanley",
    (1995, "Québec referendum"): "Référendum québécois",
    (1998, "Ice storm"): "Crise du verglas",
    (2001, "September 11 attacks"): "Attentats du 11 septembre",
    (2002, "Municipal mergers"): "Fusions municipales",
    (2006, "Demergers"): "Défusions",
    (2009, "BIXI launched"): "Lancement de BIXI",
    (2012, "Student protests"): "Grève étudiante",
    (2015, "Turcot interchange rebuilt"): "Reconstruction de l'échangeur Turcot",
    (2020, "COVID-19 pandemic"): "Pandémie de COVID-19",
    (2023, "REM opens"): "Mise en service du REM",
}

# ---- the first automobile, the kinds of count, the base line of the whole-island frames
CAPTION_1899 = "automobile signalée dans les rues de Montréal"
FIRST = typo("21 novembre 1899 : la première automobile signalée dans les rues de Montréal (La Patrie, 22 novembre 1899)")
# the first automobile's line, wrapped by hand: no break inside the parenthesis, no orphan word
FIRST_LINES = [typo("21 novembre 1899 : la première automobile signalée"), "dans les rues de Montréal",
               "(La Patrie, 22 novembre 1899)"]
assert " ".join(FIRST_LINES) == FIRST
NO_COUNT = "aucun dénombrement trouvé dans les sources consultées"
KINDS = {
    "SAAQ, vehicles in circulation, 1998–2025": KIND_SAAQ,
    "Régie, vehicles in circulation, 1980–1988": "Régie, véhicules en circulation, 1980–1988",
    "by owner's address, 1957–1959": "selon l'adresse du propriétaire, 1957–1959",
    "county rows, 1941–1956": "lignes par comté, 1941–1956",
    "registrations by owner's place, 1915–1938": "immatriculations selon le lieu du propriétaire, 1915–1938",
}
SUM_ROWS = SUM_ROWS_HEAD + "immatriculations selon le lieu du propriétaire"
CREDIT = typo("Fond : Ville de Montréal, données ouvertes (rôle d'évaluation foncière, limites municipales) ; rivage © "
              "les contributeurs d'OpenStreetMap.")
YTICKS = ["0", "500" + NNBSP + "000", "1" + NNBSP + "000" + NNBSP + "000"]
