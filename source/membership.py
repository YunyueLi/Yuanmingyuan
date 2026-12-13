# SPDX-License-Identifier: GPL-3.0-or-later
"""Build an object-to-collection lookup once. Reading users_collection per mesh
would otherwise walk every collection and scene for each of the ~24k objects."""
import bpy
def index():
    result={}
    for c in bpy.data.collections:
        for obj in c.objects:
            result.setdefault(obj,c.name)
    for sc in bpy.data.scenes:
        for obj in sc.collection.objects:
            result.setdefault(obj,sc.collection.name)
    return result
