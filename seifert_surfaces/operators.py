# Seifert Surfaces - operatori: preset, generazione (con barra di avanzamento) e annullamento
#
# La generazione da pannello e' un operatore modale: il calcolo (solo NumPy, modulo
# calcolo.py) e' un generatore che l'operatore fa avanzare a piccoli passi a ogni battito
# del timer (circa 40 ms di lavoro per battito), cosi' Blender resta reattivo; il timer
# aggiorna anche la barra nel pannello e nella barra di stato. Esc (nella vista 3D) o il
# pulsante "Cancel" interrompono il calcolo. Alla fine l'oggetto viene creato.
# Da script (bpy.ops.seifert_surfaces.genera()) il calcolo e' invece diretto, in una volta sola.

import math
import time

import bpy
from bpy.app.translations import pgettext_iface as iface_
from bpy.props import StringProperty

from . import calcolo, catalogo, core, oggetti
from .properties import CTX, istantanea

try:
    from bpy.app.translations import pgettext_rpt as _rpt
except ImportError:            # Blender piu' vecchi: stessi testi dell'interfaccia
    _rpt = iface_


def tr(testo):
    """Traduzione di un testo dell'interfaccia nel contesto dell'addon."""
    return iface_(testo, CTX)


def rpt_(testo):
    return _rpt(testo, CTX)

# chiave: (etichetta, famiglia, p, q, fili, ripetizioni)
PRESET = {
    "TRIFOGLIO": ("Trefoil", "TORO", 2, 3, "3", 2),
    "SALOMONE": ("Solomon's knot", "TORO", 2, 4, "3", 2),
    "CINQUEFOGLIO": ("Cinquefoil", "TORO", 2, 5, "3", 2),
    "HOPF": ("Hopf link", "TORO", 2, 2, "3", 2),
    "T34": ("Torus T(3,4)", "TORO", 3, 4, "3", 2),
    "T33": ("T(3,3) link", "TORO", 3, 3, "3", 2),
    "OTTO": ("Figure-eight", "LEMNISCATA", 2, 3, "3", 2),
    "BORROMEI": ("Borromean rings", "LEMNISCATA", 2, 3, "3", 3),
    "TURCO": ("Turk's head", "LEMNISCATA", 2, 3, "3", 4),
}

# stato della generazione in corso (letto dal pannello)
STATO = {"attivo": False, "x": 0.0, "testo": "", "annulla": False, "gettone": None, "battito": 0.0}

# Se Blender elimina l'operatore modale (per esempio aprendo un altro file) il calcolo
# resterebbe "attivo" per sempre: senza usare gestori globali, lo si riconosce dal
# battito del timer, che si ferma. Oltre questo tempo il calcolo e' considerato abbandonato.
TEMPO_BATTITO = 10.0

# tempo di calcolo concesso a ogni battito del timer (secondi)
BUDGET_PASSO = 0.04


def controlla_stato():
    """Chiude un calcolo abbandonato (operatore modale scomparso). True se l'ha chiuso."""
    if STATO["attivo"] and time.monotonic() - STATO["battito"] > TEMPO_BATTITO:
        STATO.update(attivo=False, x=0.0, testo="", annulla=True, gettone=None)
        return True
    return False


def _ridisegna(context):
    wm = context.window_manager
    for win in wm.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


def avvia(par):
    """Prepara il calcolo a passi e restituisce il generatore: a ogni next() il calcolo
    avanza di un poco; alla fine (StopIteration) il valore e' il risultato."""
    gettone = object()            # identifica questo calcolo
    STATO.update(attivo=True, x=0.0, testo="Starting", annulla=False, gettone=gettone,
                 battito=time.monotonic())

    def avanza(x, testo=None):
        if STATO["annulla"] or STATO["gettone"] is not gettone:
            raise core.Annullato()
        STATO["x"] = x
        if testo is not None:
            STATO["testo"] = testo

    return calcolo.calcola(par, avanza)


class SEIFERTSURF_OT_preset(bpy.types.Operator):
    bl_idname = "seifert_surfaces.preset"
    bl_translation_context = CTX
    bl_label = "Preset"
    bl_description = "Sets the parameters of the knot"
    bl_options = {'INTERNAL'}
    key: StringProperty(options={'HIDDEN'})

    def execute(self, context):
        s = context.scene.seifert_surfaces
        self._applica(s)
        s.preset_attivo = self.key + "|" + istantanea(s)
        return {'FINISHED'}

    def _applica(self, s):
        s.fase = 0.0
        s.iterazioni = 15
        s.appiattimento = 0.0
        if self.key in catalogo.CATALOGO:
            _g, _e, parola, imp = catalogo.CATALOGO[self.key]
            s.famiglia = imp["famiglia"]
            if imp["famiglia"] == "TORO":
                s.p, s.q = imp["p"], imp["q"]
            elif imp["famiglia"] == "LEMNISCATA":
                s.lem_fili, s.lem_rip = imp["lem_fili"], imp["lem_rip"]
                s.ampiezza = 0.7
            else:
                s.treccia = parola
                s.metodo_treccia = "CAMPO"
                s.ampiezza_treccia = imp["ampiezza_treccia"]
                s.fase = imp["fase"]
                s.appiattimento = imp["appiattimento"]
            return
        _, fam, p, q, fili, rip = PRESET[self.key]
        s.famiglia = fam
        s.p, s.q, s.lem_fili, s.lem_rip = p, q, fili, rip
        s.ampiezza = 0.7


def _scrivi_info(s, info):
    """Testi del riquadro dei risultati e avvisi (gia' tradotti)."""
    g = info["genere"]
    gs = str(int(g)) if float(g).is_integer() else "%.1f" % g
    s.info = tr("Genus %s  ·  borders: %d  ·  χ = %d  ·  %d faces") % (
        gs, info["bordi"], info["chi"], info["facce"])
    s.info2 = ""
    if "alexander" in info:
        s.info2 = "Alexander: " + info["alexander"]
        if "determinante" in info:
            s.info2 += "  ·  det = %d" % info["determinante"]
    avvisi = []
    if info.get("autointersezioni"):
        avvisi.append(tr("The surface crosses itself at %d points") % info["autointersezioni"])
    if info.get("riserva"):
        avvisi.append(tr("The smooth field does not give a clean surface for this "
                             "braid: the disks and bands method was used"))
    elif (info.get("metodo") == "CAMPO"
          and abs(info.get("fase_usata", s.fase) - s.fase) > 1e-6):
        avvisi.append(tr("Phase moved to %d degrees: with the chosen one the surface "
                             "broke apart") % round(math.degrees(info["fase_usata"])))
    usate = info.get("iterazioni_usate")
    attese = 200 if info.get("riserva") else s.iterazioni
    if s.famiglia == "TRECCIA" and usate is not None and usate < attese:
        avvisi.append(tr("Relaxation reduced to %d passes: with more the surface "
                             "touches the border or crosses itself") % usate)
    if info["componenti"] > 1:
        avvisi.append(tr("Surface in %d pieces: reduce the width or change the phase")
                      % info["componenti"])
    if info["tocca_limite"]:
        avvisi.append(tr("Cut by the cut radius: reduce the phase or increase the radius"))
    if info.get("tubi_vicini"):
        avvisi.append(tr("The border tube touches itself: reduce the tube radius"))
    s.avviso = " | ".join(avvisi)
    return avvisi


class SEIFERTSURF_OT_genera(bpy.types.Operator):
    bl_idname = "seifert_surfaces.genera"
    bl_translation_context = CTX
    bl_label = "Generate surface"
    bl_description = ("Computes the Seifert surface and creates the object "
                      "(Esc cancels a long computation)")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        controlla_stato()
        return not STATO["attivo"]

    # --- conclusione comune
    def _concludi(self, context, risultato):
        s = context.scene.seifert_surfaces
        V, T, anelli, info = risultato
        _ob, extra = oggetti.crea(context, s, V, T, anelli)
        avvisi = _scrivi_info(s, info) + [tr(x) for x in extra]
        if avvisi:
            self.report({'WARNING'}, " | ".join(avvisi))
        return {'FINISHED'}

    def _errore(self, e):
        if isinstance(e, core.Errore):
            msg = rpt_(e.testo) % e.valori if e.valori else rpt_(e.testo)
        else:
            msg = str(e)
        self.report({'ERROR'}, msg)
        return {'CANCELLED'}

    # --- da script: calcolo diretto
    def execute(self, context):
        par = calcolo.leggi(context.scene.seifert_surfaces)
        wm = context.window_manager
        wm.progress_begin(0, 100)
        try:
            risultato = core.esegui(
                calcolo.calcola(par, lambda x, t=None: wm.progress_update(int(x * 100))))
        except ValueError as e:
            return self._errore(e)
        finally:
            wm.progress_end()
        return self._concludi(context, risultato)

    # --- dal pannello: calcolo a passi, con barra di avanzamento
    def invoke(self, context, event):
        if context.window is None:
            return self.execute(context)
        self._calcolo = avvia(calcolo.leggi(context.scene.seifert_surfaces))
        self._esito = {}
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.05, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        # chiamato da Blender se l'operatore modale viene rimosso (es. apertura di un altro file)
        try:
            context.window_manager.event_timer_remove(self._timer)
        except Exception:
            pass
        try:
            self._calcolo.close()
        except Exception:
            pass
        STATO.update(attivo=False, x=0.0, testo="", annulla=True, gettone=None)

    def _pulisci(self, context):
        context.window_manager.event_timer_remove(self._timer)
        STATO.update(attivo=False, x=0.0, testo="", annulla=False, gettone=None)
        if context.workspace:
            context.workspace.status_text_set(None)
        _ridisegna(context)

    def _avanza(self):
        """Fa avanzare il calcolo per un breve tempo; se finisce registra l'esito."""
        fine = time.monotonic() + BUDGET_PASSO
        try:
            while time.monotonic() < fine:
                next(self._calcolo)
        except StopIteration as f:
            self._esito["risultato"] = f.value
        except core.Annullato:
            self._esito["annullato"] = True
        except Exception as e:          # noqa: BLE001 - riportato all'utente
            self._esito["errore"] = e

    def modal(self, context, event):
        if event.type == 'ESC' and event.value == 'PRESS':
            STATO["annulla"] = True
            return {'RUNNING_MODAL'}
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}
        STATO["battito"] = time.monotonic()
        if not self._esito:
            if STATO["annulla"]:
                self._calcolo.close()
                self._esito["annullato"] = True
            else:
                self._avanza()
        if not self._esito:
            if context.workspace:
                context.workspace.status_text_set(
                    "Seifert Surfaces: %s  %d%%  —  %s" % (
                        tr(STATO["testo"]), round(100 * STATO["x"]),
                        tr("Esc to cancel")))
            _ridisegna(context)
            return {'RUNNING_MODAL'}
        self._pulisci(context)
        if self._esito.get("annullato"):
            self.report({'INFO'}, rpt_("Computation cancelled"))
            return {'CANCELLED'}
        if "errore" in self._esito:
            return self._errore(self._esito["errore"])
        return self._concludi(context, self._esito["risultato"])


class SEIFERTSURF_OT_annulla(bpy.types.Operator):
    bl_idname = "seifert_surfaces.annulla"
    bl_translation_context = CTX
    bl_label = "Cancel"
    bl_description = "Stops the computation in progress"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        STATO["annulla"] = True
        return {'FINISHED'}
