# Seifert Surfaces - traduzione italiana dell'interfaccia (bpy.app.translations)
#
# L'interfaccia dell'addon e' scritta in inglese; qui ci sono le traduzioni italiane.
# Ogni testo viene registrato nel contesto proprio dell'addon "Seifert" (usato da pannello,
# proprieta', operatori e messaggi, cosi' le traduzioni di Blender per parole comuni come
# "Spread" o "Flatten" non prendono il posto delle nostre) e, per sicurezza, anche nei
# contesti "*" e "Operator" (descrizioni/suggerimenti).

IT = {
    # --- pannello
    "Presets": "Preset",
    "Knot catalog": "Catalogo dei nodi",
    "Knot": "Nodo",
    "Surface": "Superficie",
    "Appearance": "Aspetto",
    "Method": "Metodo",
    "1, 2, 3 = crossings; minus reverses them": "1, 2, 3 = incroci; il meno li inverte",
    "Catalog: %s": "Catalogo: %s",
    "From a braid: the genus is that of this surface,":
        "Da treccia: il genere è quello di questa superficie,",
    "not always the smallest possible for the knot":
        "non sempre il minimo possibile per il nodo",
    "Esc in the 3D view also cancels": "Anche Esc nella vista 3D annulla",

    # --- operatori
    "Preset": "Preset",
    "Sets the parameters of the knot": "Imposta i parametri del nodo",
    "Generate surface": "Genera superficie",
    "Computes the Seifert surface and creates the object (Esc cancels a long computation)":
        "Calcola la superficie di Seifert e crea l'oggetto (Esc annulla un calcolo lungo)",
    "Cancel": "Annulla",
    "Stops the computation in progress": "Ferma il calcolo in corso",

    # --- proprieta'
    "Family": "Famiglia",
    "Torus T(p,q)": "Torico T(p,q)",
    "Torus knots and links: Milnor fiber of u^p - v^q":
        "Nodi e link torici: fibra di Milnor di u^p - v^q",
    "Lemniscate": "Lemniscata",
    "Figure-eight knot, Borromean rings and relatives (lemniscate braids)":
        "Nodo a otto, anelli borromei e parenti (trecce a lemniscata)",
    "Braid (any knot)": "Treccia (qualsiasi nodo)",
    "Seifert surface of a closed braid: type the braid and get the knot":
        "Superficie di Seifert di una treccia chiusa: si scrive la treccia e si ottiene il nodo",
    "Braid": "Treccia",
    "Braid generators separated by spaces: 1 = first crossing, 2 = second, a minus sign "
    "reverses the crossing. Example: 1 -2 1 -2 is the figure-eight knot":
        "Generatori della treccia separati da spazi: 1 = primo incrocio, 2 = secondo, un "
        "segno meno inverte l'incrocio. Esempio: 1 -2 1 -2 è il nodo a otto",
    "Smooth field": "Campo liscio",
    "Smooth surface obtained like the presets (level set of a complex field): no "
    "self-intersections and the border always free":
        "Superficie liscia ottenuta come i preset (livello di un campo complesso): senza "
        "autointersezioni e con il bordo sempre libero",
    "Disks and bands": "Dischi e bande",
    "Classic method: stacked disks joined by twisted bands, then relaxed":
        "Metodo classico: dischi impilati collegati da bande torte, poi rilassati",
    "Spread": "Ampiezza",
    "Distance between the strands of the braid: high values open the surface, low values "
    "gather it around the central ring":
        "Distanza tra i fili della treccia: valori alti aprono la superficie, valori bassi "
        "la rendono più raccolta attorno all'anello centrale",
    "p (strands)": "p (fili)",
    "Number of strands of the braid": "Numero di fili della treccia",
    "q (lobes)": "q (lobi)",
    "Number of lobes: rotational symmetry around the Z axis":
        "Numero di lobi: simmetria di rotazione attorno all'asse Z",
    "Strands": "Fili",
    "Repetitions": "Ripetizioni",
    "With 3 strands: 2 = figure-eight knot, 3 = Borromean rings, 4 = Turk's head 8_18":
        "Con 3 fili: 2 = nodo a otto, 3 = anelli borromei, 4 = testa di turco 8_18",
    "Width": "Larghezza",
    "Width of the braid. If the surface breaks apart, reduce it":
        "Larghezza della treccia. Se la superficie risulta spezzata, ridurla",
    "Phase": "Fase",
    "Chooses the surface in the family arg F = constant. 0 = the most compact; towards "
    "+-180 degrees it grows without limit":
        "Sceglie la superficie nella famiglia arg F = costante. 0 = la più compatta; verso "
        "+-180 gradi si allarga all'infinito",
    "Resolution": "Risoluzione",
    "Grid cells along the longest side": "Celle della griglia lungo il lato maggiore",
    "Relaxation": "Rilassamento",
    "Smoothing passes of the mesh (the shape does not change, the triangles improve). "
    "With 'Disks and bands': more passes = softer, rounder shape. At least 1 pass: with 0 "
    "some triangles would have zero area":
        "Passate di lisciatura della maglia (la forma non cambia, migliorano i triangoli). "
        "Con 'Dischi e bande': più passi = forma più morbida e rotonda. Almeno 1 passo: "
        "con 0 alcuni triangoli avrebbero area nulla",
    "Cut radius": "Raggio limite",
    "Beyond this distance the surface is cut": "Oltre questa distanza la superficie viene tagliata",
    "Flatten": "Appiattimento",
    "Squashes the shape along Z (0 = unchanged). Useful for dome-shaped surfaces; it never "
    "creates self-intersections":
        "Schiaccia la forma lungo Z (0 = invariata). Utile per le superfici a cupola; non "
        "crea mai autointersezioni",
    "Size": "Dimensione",
    "Largest dimension of the object": "Ingombro massimo dell'oggetto",
    "Thickness": "Spessore",
    "0 = surface without thickness, with the two sides in different colors":
        "0 = superficie senza spessore, con le due facce di colore diverso",
    "Subdivision": "Suddivisione",
    "Openwork": "Traforato",
    "Lattice of irregular cells, Voronoi-like": "Reticolo a celle irregolari, tipo Voronoi",
    "Cells": "Celle",
    "Approximate number of cells of the lattice": "Numero indicativo di celle del reticolo",
    "Wire thickness": "Spessore fili",
    "Border tube": "Bordo a tubo",
    "Adds the knot as a tube along the border": "Aggiunge il nodo come tubo lungo il bordo",
    "Tube radius": "Raggio tubo",
    "Side A": "Faccia A",
    "Side B": "Faccia B",
    "Name": "Nome",
    "Overwrite": "Sovrascrivi",
    "Deletes the object previously generated with the same name and puts the new one in "
    "its place. Off: each generation adds a new object":
        "Elimina l'oggetto generato in precedenza con lo stesso nome e mette al suo posto "
        "quello nuovo. Spento: ogni generazione aggiunge un nuovo oggetto",

    # --- preset e catalogo
    "Trefoil": "Trifoglio",
    "Solomon's knot": "Nodo di Salomone",
    "Cinquefoil": "Cinquefoglio",
    "Hopf link": "Link di Hopf",
    "Torus T(3,4)": "Torico T(3,4)",
    "T(3,3) link": "Link T(3,3)",
    "Figure-eight": "Nodo a otto",
    "Borromean rings": "Anelli borromei",
    "Turk's head": "Testa di turco",
    "Prime knots": "Nodi primi",
    "Torus knots": "Nodi torici",
    "Turk's heads": "Teste di turco",
    "Links and composites": "Link e composti",
    "3_1  Trefoil": "3_1  Trifoglio",
    "4_1  Figure-eight": "4_1  Nodo a otto",
    "5_1  Cinquefoil": "5_1  Cinquefoglio",
    "5_2  Three-twist": "5_2  Tre torsioni",
    "6_1  Stevedore": "6_1  Stevedore",
    "7_1  Septafoil": "7_1  Settefoglio",
    "k = 6  (3 rings)": "k = 6  (3 anelli)",
    "Whitehead link": "Link di Whitehead",
    "Chain of 3 rings": "Catena di 3 anelli",
    "Chain of 4 rings": "Catena di 4 anelli",
    "Square knot": "Nodo quadro",
    "Granny knot": "Nodo della nonna",

    # --- avanzamento
    "Starting": "Avvio",
    "Searching the extent": "Ricerca dell'ingombro",
    "Extracting the surface": "Estrazione della superficie",
    "Relaxing": "Rilassamento",
    "Border": "Bordo",
    "Alexander polynomial": "Polinomio di Alexander",
    "Surface from the field": "Superficie dal campo",
    "Checking the knot": "Verifica del nodo",
    "Building the surface": "Costruzione della superficie",
    "Reduced relaxation": "Rilassamento ridotto",
    "Invariants": "Invarianti",
    "Final checks": "Controlli finali",
    "Esc to cancel": "Esc per annullare",

    # --- risultati, avvisi ed errori
    "Genus %s  ·  borders: %d  ·  χ = %d  ·  %d faces":
        "Genere %s  ·  bordi: %d  ·  χ = %d  ·  %d facce",
    "The surface crosses itself at %d points": "La superficie si attraversa in %d punti",
    "The smooth field does not give a clean surface for this braid: the disks and bands "
    "method was used":
        "Con il campo liscio questa treccia non dà una superficie pulita: usato il metodo "
        "a dischi e bande",
    "Phase moved to %d degrees: with the chosen one the surface broke apart":
        "Fase spostata a %d gradi: con quella scelta la superficie si spezzava",
    "Relaxation reduced to %d passes: with more the surface touches the border or crosses "
    "itself":
        "Rilassamento ridotto a %d passi: con di più la superficie tocca il bordo o si "
        "attraversa",
    "Surface in %d pieces: reduce the width or change the phase":
        "Superficie in %d pezzi: ridurre l'ampiezza o cambiare la fase",
    "Cut by the cut radius: reduce the phase or increase the radius":
        "Tagliata dal raggio limite: ridurre la fase o aumentare il raggio",
    "The border tube touches itself: reduce the tube radius":
        "Il tubo del bordo tocca se stesso: ridurre il raggio del tubo",
    "Dual Mesh node not available: lattice of triangles":
        "Nodo Dual Mesh non disponibile: reticolo a triangoli",
    "Computation cancelled": "Calcolo annullato",
    "No surface found with these settings": "Nessuna superficie trovata con questi parametri",
    "Empty braid: type for example  1 1 1  (trefoil)":
        "Treccia vuota: scrivere ad esempio  1 1 1  (trifoglio)",
    "A braid cannot contain 0: the generators are 1, 2, 3...":
        "Nella treccia non si può usare 0: i generatori sono 1, 2, 3...",
    "Too many crossings (maximum %d)": "Troppi incroci (massimo %d)",
    "Too many strands (maximum %d)": "Troppi fili (massimo %d)",
    "Every generator from 1 to %d must appear at least once":
        "Ogni generatore da 1 a %d deve comparire almeno una volta",
}


def traduzioni():
    """Dizionario per bpy.app.translations.register."""
    voci = {}
    for en, it in IT.items():
        for ctx in ("Seifert", "*", "Operator"):
            voci[(ctx, en)] = it
    return {"it_IT": voci, "it": voci}
