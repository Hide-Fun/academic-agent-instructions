"""Read-only Blender check for intersecting organ surfaces. Run via runpy."""
from itertools import combinations

import bpy
from mathutils.bvhtree import BVHTree


def check(parents, obstacles=()):
    """Map child names to required parents. Report other surface intersections."""
    if not parents or isinstance(obstacles, str):
        raise ValueError("Pass a nonempty child-parent mapping and a list of obstacles.")
    if any(child == parent for child, parent in parents.items()):
        raise ValueError("A child cannot be its own parent.")
    names = set(parents) | set(parents.values()) | set(obstacles)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    trees = {}
    for name in sorted(names):
        obj = bpy.context.view_layer.objects.get(name)
        if obj is None or obj.type not in {'MESH', 'CURVE'}:
            raise ValueError(f"Expected a direct mesh or curve in the current view layer: {name}")
        ev = obj.evaluated_get(graph)
        mesh = ev.to_mesh()
        try:
            if mesh is None or not mesh.polygons:
                raise ValueError(f"No evaluated faces: {name}")
            world = ev.matrix_world.copy()
            trees[name] = BVHTree.FromPolygons(
                [world @ v.co for v in mesh.vertices],
                [f.vertices[:] for f in mesh.polygons],
            )
        finally:
            ev.to_mesh_clear()
    required = {tuple(sorted(pair)) for pair in parents.items()}
    found = set()
    for a, b in combinations(sorted(names), 2):
        if (a in parents or b in parents) and trees[a].overlap(trees[b]):
            found.add((a, b))
    return {
        'attached_surfaces': sorted(found & required),
        'missing_intersections': sorted(required - found),
        'other_intersections': sorted(found - required),
    }
