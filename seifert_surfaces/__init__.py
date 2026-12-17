# SPDX-License-Identifier: GPL-3.0-or-later
# Seifert Surfaces - Copyright (C) 2026 Drakan
#
# This program is free software: you can redistribute it and/or modify it under the terms
# of the GNU General Public License as published by the Free Software Foundation, either
# version 3 of the License, or (at your option) any later version.
# This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
# without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details: <https://www.gnu.org/licenses/>.

bl_info = {
    "name": "Seifert Surfaces",
    "author": "Drakan",
    "version": (1, 0, 1),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar (N) > Seifert",
    "description": "Seifert surfaces of knots and links (torus knots, figure-eight, "
                   "Borromean rings, any braid, knot catalog)",
    "category": "Add Mesh",
}

import bpy

from . import operators, panel, properties, seifert_i18n

classi = (
    properties.SeifertSurfacesProperties,
    operators.SEIFERTSURF_OT_preset,
    operators.SEIFERTSURF_OT_genera,
    operators.SEIFERTSURF_OT_annulla,
    panel.SEIFERTSURF_MT_catalogo,
    panel.SEIFERTSURF_PT_root,
)


def register():
    bpy.app.translations.register(__name__, seifert_i18n.traduzioni())
    for c in classi:
        bpy.utils.register_class(c)
    bpy.types.Scene.seifert_surfaces = bpy.props.PointerProperty(type=properties.SeifertSurfacesProperties)


def unregister():
    operators.STATO.update(annulla=True, gettone=None)
    del bpy.types.Scene.seifert_surfaces
    for c in reversed(classi):
        bpy.utils.unregister_class(c)
    bpy.app.translations.unregister(__name__)
