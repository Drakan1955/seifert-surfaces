import bpy
from bpy.app.translations import pgettext_iface as iface_

from . import catalogo
from .a_capo import scrivi
from .operators import PRESET, STATO, controlla_stato
from .properties import CTX, istantanea


def preset_attivo(s):
    """Chiave del preset applicato, finche' nessun parametro e' stato cambiato (altrimenti '')."""
    chiave, _, valori = s.preset_attivo.partition("|")
    return chiave if chiave and valori == istantanea(s) else ""


class SEIFERTSURF_MT_catalogo(bpy.types.Menu):
    bl_label = "Knot catalog"
    bl_idname = "SEIFERTSURF_MT_catalogo"
    bl_translation_context = CTX

    def draw(self, context):
        attivo = preset_attivo(context.scene.seifert_surfaces)
        riga = self.layout.row()
        for gruppo in catalogo.GRUPPI:
            col = riga.column()
            col.label(text=gruppo, text_ctxt=CTX)
            col.separator()
            for chiave, (g, etichetta, _parola, _imp) in catalogo.CATALOGO.items():
                if g == gruppo:
                    col.operator("seifert_surfaces.preset", text=etichetta, text_ctxt=CTX,
                                 depress=(chiave == attivo)).key = chiave


class SEIFERTSURF_PT_root(bpy.types.Panel):
    bl_label = "Seifert Surfaces"
    bl_idname = "SEIFERTSURF_PT_root"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Seifert"

    def draw(self, context):
        s = context.scene.seifert_surfaces
        lay = self.layout

        box = lay.box()
        box.label(text="Presets", text_ctxt=CTX, icon='PRESET')
        gr = box.grid_flow(row_major=True, columns=2, even_columns=True, align=True)
        attivo = preset_attivo(s)
        for k, v in PRESET.items():
            gr.operator("seifert_surfaces.preset", text=v[0], text_ctxt=CTX,
                        depress=(k == attivo)).key = k
        box.menu("SEIFERTSURF_MT_catalogo", text="Knot catalog", text_ctxt=CTX,
                 icon='OUTLINER_COLLECTION')

        box = lay.box()
        box.label(text="Knot", text_ctxt=CTX, icon='CURVE_BEZCIRCLE')
        box.prop(s, "famiglia", text="")
        col = box.column(align=True)
        if s.famiglia == "TORO":
            col.prop(s, "p")
            col.prop(s, "q")
        elif s.famiglia == "LEMNISCATA":
            col.prop(s, "lem_fili")
            col.prop(s, "lem_rip")
            col.prop(s, "ampiezza")
        else:
            col.prop(s, "treccia")
            scrivi(col, iface_("1, 2, 3 = crossings; minus reverses them", CTX))
            box.prop(s, "metodo_treccia", text="Method", text_ctxt=CTX)
            if s.metodo_treccia == "CAMPO":
                box.prop(s, "ampiezza_treccia")
        nome = catalogo.nome_voce(s)
        if nome:
            scrivi(box, iface_("Catalog: %s", CTX) % iface_(nome, CTX))

        box = lay.box()
        box.label(text="Surface", text_ctxt=CTX, icon='SURFACE_DATA')
        col = box.column(align=True)
        campo = s.famiglia != "TRECCIA" or s.metodo_treccia == "CAMPO"
        if campo:
            col.prop(s, "fase")
        col.prop(s, "risoluzione")
        col.prop(s, "iterazioni")
        if campo:
            col.prop(s, "raggio")
        col.prop(s, "appiattimento")

        box = lay.box()
        box.label(text="Appearance", text_ctxt=CTX, icon='MATERIAL')
        col = box.column(align=True)
        col.prop(s, "dimensione")
        col.prop(s, "suddivisione")
        box.prop(s, "traforato")
        if s.traforato:
            col = box.column(align=True)
            col.prop(s, "celle")
            col.prop(s, "filo")
        else:
            box.prop(s, "spessore")
        box.prop(s, "bordo")
        if s.bordo:
            box.prop(s, "raggio_bordo")
        row = box.row(align=True)
        row.prop(s, "colore_a", text="")
        if not s.traforato:
            row.prop(s, "colore_b", text="")

        box = lay.box()
        box.prop(s, "nome_oggetto")
        box.prop(s, "sostituisci")
        controlla_stato()
        if STATO["attivo"]:
            box.progress(factor=STATO["x"], type='BAR',
                         text="%s  %d%%" % (iface_(STATO["testo"], CTX),
                                              round(100 * STATO["x"])))
            r = box.row()
            r.scale_y = 1.5
            r.operator("seifert_surfaces.annulla", text="Cancel", text_ctxt=CTX, icon='CANCEL')
            scrivi(box, iface_("Esc in the 3D view also cancels", CTX))
        else:
            r = box.row()
            r.scale_y = 1.5
            r.operator("seifert_surfaces.genera", text="Generate surface", text_ctxt=CTX, icon='PLAY')
        if s.info:
            scrivi(box, s.info, 'INFO')
        if s.info2:
            scrivi(box, s.info2)
        if s.famiglia == "TRECCIA" and s.info:
            scrivi(box, iface_("From a braid: the genus is that of this surface,", CTX)
                   + " " + iface_("not always the smallest possible for the knot", CTX))
        if s.avviso:
            for riga in s.avviso.split(" | "):
                scrivi(box, riga, 'ERROR')
