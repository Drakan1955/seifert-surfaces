import math
import bpy
from bpy.props import (BoolProperty, EnumProperty, FloatProperty,
                       FloatVectorProperty, IntProperty, StringProperty)

# I testi sono in inglese; la traduzione italiana e' in seifert_i18n.py.
# Contesto di traduzione proprio: altrimenti per parole comuni ("Spread", "Flatten",
# "Presets"...) Blender userebbe le sue traduzioni invece delle nostre.
CTX = "Seifert"


_PARAMETRI = ("famiglia", "p", "q", "lem_fili", "lem_rip", "ampiezza", "treccia",
              "metodo_treccia", "ampiezza_treccia", "fase", "risoluzione", "iterazioni",
              "raggio", "appiattimento")


def istantanea(s):
    """Testo con i valori dei parametri del nodo e della superficie."""
    v = []
    for nome in _PARAMETRI:
        x = getattr(s, nome)
        v.append("%.6g" % x if isinstance(x, float) else str(x))
    return ";".join(v)


class SeifertSurfacesProperties(bpy.types.PropertyGroup):
    famiglia: EnumProperty(
        translation_context=CTX, name="Family",
        items=[("TORO", "Torus T(p,q)", "Torus knots and links: Milnor fiber of u^p - v^q"),
               ("LEMNISCATA", "Lemniscate", "Figure-eight knot, Borromean rings and relatives "
                "(lemniscate braids)"),
               ("TRECCIA", "Braid (any knot)",
                "Seifert surface of a closed braid: type the braid and get the knot")],
        default="TORO")
    treccia: StringProperty(translation_context=CTX, name="Braid", default="1 1 1",
                            description="Braid generators separated by spaces: 1 = first "
                                        "crossing, 2 = second, a minus sign reverses the "
                                        "crossing. Example: 1 -2 1 -2 is the figure-eight knot")
    metodo_treccia: EnumProperty(
        translation_context=CTX, name="Method",
        items=[("CAMPO", "Smooth field",
                "Smooth surface obtained like the presets (level set of a complex field): "
                "no self-intersections and the border always free"),
               ("BANDE", "Disks and bands",
                "Classic method: stacked disks joined by twisted bands, then relaxed")],
        default="CAMPO")
    ampiezza_treccia: FloatProperty(translation_context=CTX, name="Spread", default=0.6, min=0.25, max=0.8, step=5,
                                    description="Distance between the strands of the braid: "
                                                "high values open the surface, low values "
                                                "gather it around the central ring")
    p: IntProperty(translation_context=CTX, name="p (strands)", default=2, min=2, max=8,
                   description="Number of strands of the braid")
    q: IntProperty(translation_context=CTX, name="q (lobes)", default=3, min=2, max=16,
                   description="Number of lobes: rotational symmetry around the Z axis")
    lem_fili: EnumProperty(translation_context=CTX, name="Strands", items=[("3", "3", ""), ("5", "5", "")], default="3")
    lem_rip: IntProperty(translation_context=CTX, name="Repetitions", default=2, min=2, max=8,
                         description="With 3 strands: 2 = figure-eight knot, 3 = Borromean "
                                     "rings, 4 = Turk's head 8_18")
    ampiezza: FloatProperty(translation_context=CTX, name="Width", default=0.7, min=0.2, max=1.5, step=5,
                            description="Width of the braid. If the surface breaks apart, "
                                        "reduce it")
    fase: FloatProperty(translation_context=CTX, name="Phase", default=0.0, min=-math.radians(175),
                        max=math.radians(175), subtype='ANGLE',
                        description="Chooses the surface in the family arg F = constant. "
                                    "0 = the most compact; towards +-180 degrees it grows "
                                    "without limit")
    risoluzione: IntProperty(translation_context=CTX, name="Resolution", default=80, min=16, max=220,
                             description="Grid cells along the longest side")
    iterazioni: IntProperty(translation_context=CTX, name="Relaxation", default=15, min=1, max=500,
                            description="Smoothing passes of the mesh (the shape does not "
                                        "change, the triangles improve). With 'Disks and "
                                        "bands': more passes = softer, rounder shape. At least "
                                        "1 pass: with 0 some triangles would have zero area")
    raggio: FloatProperty(translation_context=CTX, name="Cut radius", default=6.0, min=2.0, max=40.0,
                          description="Beyond this distance the surface is cut")
    appiattimento: FloatProperty(translation_context=CTX, name="Flatten", default=0.0, min=0.0, max=0.7, step=5,
                                 subtype='FACTOR',
                                 description="Squashes the shape along Z (0 = unchanged). "
                                             "Useful for dome-shaped surfaces; it never "
                                             "creates self-intersections")
    dimensione: FloatProperty(translation_context=CTX, name="Size", default=2.0, min=0.01, max=1000.0,
                              subtype='DISTANCE', description="Largest dimension of the object")
    spessore: FloatProperty(translation_context=CTX, name="Thickness", default=0.03, min=0.0, max=1.0, subtype='DISTANCE',
                            description="0 = surface without thickness, with the two sides "
                                        "in different colors")
    suddivisione: IntProperty(translation_context=CTX, name="Subdivision", default=0, min=0, max=3)
    traforato: BoolProperty(translation_context=CTX, name="Openwork", default=False,
                            description="Lattice of irregular cells, Voronoi-like")
    celle: IntProperty(translation_context=CTX, name="Cells", default=700, min=50, max=20000,
                       description="Approximate number of cells of the lattice")
    filo: FloatProperty(translation_context=CTX, name="Wire thickness", default=0.03, min=0.001, max=1.0,
                        subtype='DISTANCE')
    bordo: BoolProperty(translation_context=CTX, name="Border tube", default=True,
                        description="Adds the knot as a tube along the border")
    raggio_bordo: FloatProperty(translation_context=CTX, name="Tube radius", default=0.03, min=0.001, max=1.0,
                                subtype='DISTANCE')
    colore_a: FloatVectorProperty(translation_context=CTX, name="Side A", subtype='COLOR', size=4, min=0, max=1,
                                  default=(0.80, 0.62, 0.05, 1.0))
    colore_b: FloatVectorProperty(translation_context=CTX, name="Side B", subtype='COLOR', size=4, min=0, max=1,
                                  default=(0.05, 0.25, 0.70, 1.0))
    nome_oggetto: StringProperty(translation_context=CTX, name="Name", default="Seifert")
    sostituisci: BoolProperty(translation_context=CTX, name="Overwrite", default=False,
                              description="Deletes the object previously generated with the "
                                          "same name and puts the new one in its place. "
                                          "Off: each generation adds a new object")
    # preset applicato e valori dei parametri in quel momento: il pulsante resta evidenziato
    # finche' nessun parametro cambia (nessun gestore: il confronto e' fatto nel disegno)
    preset_attivo: StringProperty(default="")
    # risultati dell'ultima generazione (testi gia' tradotti al momento della scrittura)
    info: StringProperty(default="")
    info2: StringProperty(default="")
    avviso: StringProperty(default="")
