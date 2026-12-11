"""Every on-frame text of the ENHANCED English region video that is new in it (builder V2, December 10, 2026).

The renderer (build_video_region_enhanced.py) reads every new wording from here, so a wording change never touches
code; the French version will be a second file with the same names (strings_enhanced_fr.py). Texts drawn by the posted
frame code (header caption of the past years, status lines of the record, historical markers, strip legend, credits,
« the view is … wide ») stay in the posted modules (build_video_region.py, render_region_stills.py) and are not repeated
here, except where the enhanced video changes them (the fade-out caption and status line, the closing card).

STATUS of each wording, from region/PROTOCOL_region_video_enhanced.md and the brief:
  RULED       the owner's ruled wording (protocol sections 12 to 17);
  PROTOCOL    as proposed in the protocol and agreed with it (sections 1, 3, 6, 9: « agreed », section 12);
  PROVISIONAL a placeholder or a builder's wording, to be put to the owner on a still.
A no-break space (U+00A0) is used inside « 90 % » and « −55 % » so that a wrap never separates the number from its sign.
"""
NBSP = " "

# ---- the legend (top left of the map box), from the onset (frame 1964) on
LEGEND = {                                                     # PROTOCOL (section 1; point 2 agreed)
    "other": "gasoline, diesel and other",
    "hybrid": "hybrid (incl. plug-in)",
    "bev": "battery-electric",
}

# ---- the fuel status line under the legend (protocol section 1, table « Line on the frame »), by the year shown
FUEL_STATUS = [                                                # PROTOCOL (section 1; point 3 agreed)
    (2011, 2016, "fuel: inferred from make, model and model year (not recorded before 2017)"),
    (2017, 2022, "fuel: as recorded by the SAAQ"),
    (2023, 2024, "fuel: published by region; by municipality inferred, adjusted to the published regional counts"),
    (2025, 2025, "fuel: published by region; by municipality, the 2024 pattern adjusted to the published 2025 regional counts"),
]

# ---- no flash line anywhere: the sampled pulses of 2012-2025 and the legend's flash line are WITHDRAWN (section 21)

# ---- the onset line, markers' area, end of 2011 (protocol section 3; point 1 agreed)
ONSET_LINE = ("From 2011, colours show each vehicle's fuel. No vehicle-by-vehicle record was found before "
              "2011.")                                                                    # RULED (section 20, point 6)

# ---- the A-15 label of the wide view (moved to the owner's place, section 14)
A15 = "A-15"

# ---- names along the path (markers' area of the close views; section 7 and builder P's names_along_path.csv)
PLACE = "{municipality}"                                       # PROVISIONAL (format)
PLACE_IN_BOROUGH = "{borough}, {municipality}"                  # PROVISIONAL (format)
ROADS = {"Autoroute 15": "Autoroute 15", "Autoroute 40": "Autoroute 40", "Autoroute Décarie": "Autoroute Décarie",
         "rue Sherbrooke": "rue Sherbrooke", "avenue du Parc": "avenue du Parc"}             # as in the CSV

# ---- the fade-out (sections 6, 17, 19 and 20): the vehicles under 40 at the end of 2025, leaving at 40 at the latest
FADE_CAPTION = ("of the 2,562,510 vehicles under 40 years of age registered at the end of 2025, still in the picture "
                "in the model")                                                         # PROVISIONAL (section 19; coordinator)
FADE_STATUS = ""                     # the grey status line is DROPPED in the fade-out (section 20, point 7): drawn empty
FIXED_LINE = ("A model of how long the vehicles under 40 years of age registered at the end of 2025 would stay "
              "registered if none were added, each leaving the picture at 40 at the latest: not a forecast of the "
              "fleet.")                                                                   # PROVISIONAL (coordinator)
FADE_OPENING = ("From here no vehicle is added: each dot that disappears has left the register in the model, or "
                "reached 40 years of age.")                                                # PROVISIONAL (section 20, point 6)
STRIP_FUTURE = "model: the 2025 fleet under 40, no vehicle added (not a forecast)"          # PROVISIONAL (coordinator)
STRIP_LATEST5 = "fainter: the same model with the 2019–2024 departure rates"              # kept (17)

# ---- milestones in the fade-out, markers' area, « for orientation only » (section 17, point 4)
# PROVISIONAL: the coordinator's wordings of December 10, 2026 (replacing the brief's placeholders), each read on its
# official page by another reader; still to be ruled by the owner. One entry per year; a year may carry several lines,
# each drawn with its year in bold at its left, as the posted markers draw theirs (the coordinator's « 2040: … » is
# drawn « 2040 » in bold then the text, the posted markers' form, without the colon).
MILESTONES = [
    (2027, ["REM station at Montréal-Trudeau airport expected to open"]),
    (2030, [f"Montréal's target, greenhouse gases −55{NBSP}%"]),
    (2031, ["Blue line extension, 5 new metro stations, planned to open"]),
    (2035, [f"Québec's zero-emission target for new light vehicles: 80{NBSP}% (was 100{NBSP}%)"]),
    (2040, ["Montréal's Vision Zero goal: no road deaths or serious injuries",
            f"Canada's target, 90{NBSP}% electric vehicle sales"]),
]
# (the 2047 milestone, the life-table line for people born in 1950, is REMOVED: protocol section 28; the line is now the
#  third line of the last hold, for people born in 1969)
MILESTONES_HEAD = "for orientation only"            # shown above the milestones whenever one is shown (PROVISIONAL place)
MILESTONE_NOTE = "The model adds no vehicle: these dates do not change it."     # under the first milestone (RULED, 8 / 17.4)

# ---- the last hold, end of 2066 (section 20, points 3 and 6; section 28: the life-table line moved here as the third line)
LAST_LINES = [
    "End of 2066: the last vehicle of 2025 has left the picture.",                               # PROVISIONAL (coordinator)
    "In the record, half of new automobiles and light trucks leave the register by about 13 years of age, nine in ten "
    "by about 21.",                                                                              # RULED (section 20, point 6)
    f"At today's death rates, about 90{NBSP}% of people born in 1969 would no longer be alive.",  # RULED (section 28)
]
LIFE_LINE_OLD = "born in 1950"       # the withdrawn milestone's words: never drawn (asserted on every frame)

# ---- the closing card: the posted card with the new sentences (protocol section 9) and one more source
CLOSE_TEXT = ("The number shown is a published count where one was found. Outside the island of Montréal and Laval the "
              "municipalities themselves are counted only from 2011: earlier figures are estimates from counts of larger "
              "areas (counties, regions) or interpolations. An interpolated value is a model, not a count and never a "
              "forecast. Each dot's position is an illustration: dots are placed at random near today's buildings and do "
              "not show where a vehicle is kept, driven or parked. Historical events are shown for orientation only.")
#                                                         (the posted CLOSE_TEXT, unchanged; asserted equal at run time)
CLOSE_ADDED = ("From 2011 dot colours show fuel: inferred from make, model and model year to 2016, recorded from 2017, "
               "adjusted to published regional counts from 2023. After 2025 the video shows a model of how long the "
               "vehicles under 40 years of age registered at the end of 2025 would stay registered if none were added, "
               "each leaving the picture at 40 at the latest; it is not a forecast.")
#                 PROVISIONAL (protocol sections 9 and 22: the fade-out sentence names the vehicles under 40 and the exit at 40)
CLOSE_SOURCES = ("Sources: Québec, Annuaire statistique; Dominion Bureau of Statistics; Régie de l'assurance "
                 "automobile du Québec; SAAQ; Statistics Canada, table 13-10-0114-01 (life table, Québec, 2022–2024). "
                 "Buildings: Ville de Montréal and Québec (ministère des Affaires municipales et de l'Habitation), "
                 "assessment rolls. Map: © OpenStreetMap contributors.")
#                     the posted CLOSE_SOURCES with « Statistics Canada, table 13-10-0114-01 (life table, Québec,
#                     2022–2024) » added after « SAAQ » (the brief); PROVISIONAL placement
SIGNATURE = "OpenMobilityData MTL"                                                               # RULED (as posted)

# ---- the fuel segment (protocol section 24), whole territory, end of 2025: PROVISIONAL (builder V2)
# The big number = the dots drawn, so it is cumulative: the hybrid step's caption names both classes on the map.
SEG_CAPTION_BEV = "battery-electric vehicles registered in the 82 municipalities at the end of 2025"
SEG_CAPTION_HYBRID = "battery-electric and hybrid (incl. plug-in) vehicles registered in the 82 municipalities at the end of 2025"
SEG_CAPTION_ALL = "motor vehicles of every fuel registered in the 82 municipalities at the end of 2025"
SEG_ROW = "{label} {n} ({pct}" + NBSP + "%)"          # a row of the markers' area, e.g. « battery-electric 151,833 (5.9 %) »

# ---- the title card before the fade-out: RULED (protocol section 32, which replaces section 25, point 1)
# A title and ONE paragraph; section 25's bold line (CARD2_BOLD) is REMOVED (the renderer asserts it is absent).
# In CARD2_TEXT, *…* marks the words set in the italic face of the card's font (the owner's emphasis on « total »); the
# asterisks are never drawn. The space BEFORE each em dash is a no-break space (U+00A0, as in « 90 % » above) so that a
# line never begins with a dash; the renderer asserts that the text, with that space read as a plain space, is the
# protocol's section 32 wording character for character.
CARD2_TITLE = "How long will today's vehicles remain on the road?"
CARD2_TEXT = ("The next segment shows an estimate of the attrition over time of vehicles registered in 2025, based on "
              "their year of manufacture and a model derived from the SAAQ's records from 2011 to 2024. The segment is "
              "not a prediction of the *total* number of cars in the region" + NBSP + "— it just illustrates how the "
              "population of vehicles registered in 2025 might thin out over time. The model is based entirely on "
              "historical lifecycle data" + NBSP + "— it does not consider external factors such as future increases "
              "in vehicle operating costs or new regulatory constraints.")

# ---- the bar panel of the fuel segment (protocol section 27): the count above each bar (PROVISIONAL format, the ruled ending)
BAR_COUNT = "{n} ({pct}" + NBSP + "%)"          # e.g. « 151,833 (5.9 %) »; the class name under each bar is the legend's label
