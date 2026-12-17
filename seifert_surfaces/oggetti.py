# Seifert Surfaces - creazione degli oggetti di Blender (mesh, materiali, tubo del bordo)

import numpy as np
import bpy


def materiale(nome, colore, due_facce=None):
    mat = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        return mat
    bsdf.inputs["Roughness"].default_value = 0.35
    for l in list(bsdf.inputs["Base Color"].links):
        nt.links.remove(l)
    bsdf.inputs["Base Color"].default_value = colore
    if due_facce is not None:
        for n in [n for n in nt.nodes if n.name.startswith("SeifertSurf_")]:
            nt.nodes.remove(n)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        geo.name = "SeifertSurf_geo"
        geo.location = (-500, 200)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.name = "SeifertSurf_mix"
        mix.data_type = 'RGBA'
        mix.location = (-300, 200)
        mix.inputs["A"].default_value = colore
        mix.inputs["B"].default_value = due_facce
        nt.links.new(geo.outputs["Backfacing"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    mat.diffuse_color = colore
    return mat


def gruppo_duale():
    nome = "SeifertSurf_Duale"
    ng = bpy.data.node_groups.get(nome)
    if ng:
        return ng
    ng = bpy.data.node_groups.new(nome, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    try:
        ng.is_modifier = True
    except (AttributeError, TypeError):
        pass
    ni = ng.nodes.new("NodeGroupInput")
    no = ng.nodes.new("NodeGroupOutput")
    nd = ng.nodes.new("GeometryNodeDualMesh")
    ni.location, nd.location, no.location = (-250, 0), (0, 0), (250, 0)
    nd.inputs[1].default_value = True          # Keep Boundaries
    ng.links.new(ni.outputs[0], nd.inputs[0])
    ng.links.new(nd.outputs[0], no.inputs[0])
    return ng


def rimuovi_precedente(nome):
    ob = bpy.data.objects.get(nome)
    if ob is None or not ob.get("seifert_surfaces"):
        return
    for o in list(ob.children) + [ob]:
        if o.get("seifert_surfaces"):
            dati = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if dati and dati.users == 0:
                (bpy.data.meshes if isinstance(dati, bpy.types.Mesh) else bpy.data.curves).remove(dati)


def crea(context, s, V, T, anelli):
    """Crea l'oggetto (e il tubo del bordo) con i parametri del pannello s.
    Restituisce (oggetto, avvisi aggiuntivi)."""
    avvisi = []
    nome = s.nome_oggetto.strip() or "Seifert"
    if s.sostituisci:
        rimuovi_precedente(nome)

    me = bpy.data.meshes.new(nome)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set("loop_start", np.arange(0, len(T) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(T), dtype=bool))
    me.update(calc_edges=True)
    me.validate()

    ob = bpy.data.objects.new(nome, me)
    ob["seifert_surfaces"] = True
    context.collection.objects.link(ob)

    ca, cb = tuple(s.colore_a), tuple(s.colore_b)
    if s.traforato:
        me.materials.append(materiale("SeifertSurf_A", ca))
        de = ob.modifiers.new("Decimate", 'DECIMATE')
        de.ratio = min(1.0, 2.0 * s.celle / max(len(T), 1))
        try:
            md = ob.modifiers.new("Cells", 'NODES')
            md.node_group = gruppo_duale()
        except (RuntimeError, TypeError, AttributeError):
            avvisi.append("Dual Mesh node not available: lattice of triangles")
        mw = ob.modifiers.new("Lattice", 'WIREFRAME')
        mw.thickness = s.filo
        mw.use_replace = True
        mw.use_boundary = True
        mw.use_even_offset = True
        ms = ob.modifiers.new("Subdivision", 'SUBSURF')
        ms.levels = ms.render_levels = max(1, s.suddivisione)
    else:
        if s.suddivisione:
            ms = ob.modifiers.new("Subdivision", 'SUBSURF')
            ms.levels = ms.render_levels = s.suddivisione
        if s.spessore > 0:
            me.materials.append(materiale("SeifertSurf_A", ca))
            me.materials.append(materiale("SeifertSurf_B", cb))
            so = ob.modifiers.new("Thickness", 'SOLIDIFY')
            so.thickness = s.spessore
            so.offset = 0.0
            so.use_even_offset = False      # dalla 0.5.0: "Even" creava punte in casi rari
            so.material_offset = 1
            so.material_offset_rim = 0
        else:
            me.materials.append(materiale("SeifertSurf_2facce", ca, due_facce=cb))

    if s.bordo and anelli:
        cu = bpy.data.curves.new(nome + "_bordo", 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = s.raggio_bordo
        cu.bevel_resolution = 4
        cu.use_fill_caps = False
        for a in anelli:
            P = V[np.asarray(a)]
            sp = cu.splines.new('POLY')
            sp.points.add(len(P) - 1)
            sp.points.foreach_set("co", np.c_[P, np.ones(len(P))].astype(np.float32).ravel())
            sp.use_cyclic_u = True
            sp.use_smooth = True
        cu.materials.append(materiale("SeifertSurf_Bordo", (0.55, 0.35, 0.15, 1.0)))
        ob_b = bpy.data.objects.new(nome + "_bordo", cu)
        ob_b["seifert_surfaces"] = True
        context.collection.objects.link(ob_b)
        ob_b.parent = ob

    for o in context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    context.view_layer.objects.active = ob
    return ob, avvisi
