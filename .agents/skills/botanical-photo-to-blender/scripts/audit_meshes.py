"""Read-only Blender mesh audit. Import via runpy or run with Blender --python."""
import argparse
import json
import math
import sys
from pathlib import Path
import bpy
import bmesh


def renderable_objects(scene):
    result = set()
    def visit(layer):
        col = layer.collection
        if layer.exclude or col.hide_render:
            return
        result.update(o for o in col.objects if not o.hide_render)
        for child in layer.children:
            visit(child)
    visit(bpy.context.view_layer.layer_collection)
    return result


def component_volumes(bm):
    """Return volumes about component-local origins to reduce cancellation."""
    bm.faces.ensure_lookup_table()
    seen = set()
    result = []
    for face in bm.faces:
        if face.index in seen:
            continue
        stack = [face]
        seen.add(face.index)
        group = []
        while stack:
            f = stack.pop()
            group.append(f)
            for edge in f.edges:
                for neighbour in edge.link_faces:
                    if neighbour.index not in seen:
                        seen.add(neighbour.index)
                        stack.append(neighbour)
        origin = group[0].verts[0].co.copy()
        volume = 0.0
        for f in group:
            a = f.verts[0].co - origin
            for i in range(1, len(f.verts) - 1):
                b = f.verts[i].co - origin
                c = f.verts[i + 1].co - origin
                volume += a.dot(b.cross(c)) / 6.0
        result.append(volume)
    return result


def audit_object(obj, depsgraph, components=False):
    ev = obj.evaluated_get(depsgraph)
    mesh = None
    bm = None
    report = {'name': obj.name, 'issues': [], 'warnings': []}
    try:
        mesh = ev.to_mesh()
        if mesh is None:
            report['issues'].append('no_evaluated_mesh')
            return report
        report['vertices'] = len(mesh.vertices)
        report['faces'] = len(mesh.polygons)
        if not mesh.vertices or not mesh.polygons:
            report['issues'].append('empty_mesh')
            return report
        bad = sum(not all(math.isfinite(x) for x in v.co) for v in mesh.vertices)
        report['nonfinite_vertices'] = bad
        if bad:
            report['issues'].append('nonfinite_coordinates')
            return report
        bm = bmesh.new()
        bm.from_mesh(mesh)
        # Do not recalculate normals before testing orientation.
        report['boundary_edges'] = sum(e.is_boundary for e in bm.edges)
        report['nonmanifold_edges'] = sum(not e.is_manifold for e in bm.edges)
        report['inconsistent_winding_edges'] = sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
        report['zero_area_faces'] = sum(f.calc_area() == 0 for f in bm.faces)
        for key in ('boundary_edges', 'nonmanifold_edges', 'inconsistent_winding_edges', 'zero_area_faces'):
            if report[key]:
                report['issues'].append(key)
        if not report['nonmanifold_edges'] and not report['inconsistent_winding_edges']:
            volumes = component_volumes(bm) if components else [bm.calc_volume(signed=True)]
            report['volume_scope'] = 'connected_components' if components else 'whole_mesh'
            report['checked_volume_count'] = len(volumes)
            report['nonpositive_volumes'] = sum(v <= 0 for v in volumes)
            if report['nonpositive_volumes']:
                report['issues'].append('nonpositive_signed_volume')
        if obj.matrix_world.to_3x3().determinant() < 0:
            report['warnings'].append('mirrored_world_transform')
        return report
    except Exception as exc:
        report['issues'].append('audit_exception')
        report['error'] = str(exc)
        return report
    finally:
        if bm is not None:
            bm.free()
        if mesh is not None:
            ev.to_mesh_clear()


def audit_scene(collection=None, components=False, include_hidden=False):
    scene = bpy.context.scene
    if collection is not None:
        col = bpy.data.collections.get(collection)
        if col is None or col not in set(scene.collection.children_recursive) | {scene.collection}:
            raise ValueError(f'Collection is not in the active scene: {collection}')
        candidates = set(col.all_objects)
    else:
        candidates = set(scene.objects)
    if not include_hidden:
        candidates &= renderable_objects(scene)
    candidates = sorted((o for o in candidates if o.type in {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META'}),
                        key=lambda o: o.name)
    if not candidates:
        raise ValueError('No eligible geometry in the requested scope')
    dg = bpy.context.evaluated_depsgraph_get()
    rows = [audit_object(o, dg, components) for o in candidates]
    return {'scene': scene.name, 'collection': collection, 'checked_objects': len(rows),
            'objects_with_issues': sum(bool(r['issues']) for r in rows),
            'read_only': True, 'objects': rows,
            'limitations': 'No self-intersection, inter-object attachment or biological accuracy checks.'}


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--collection')
    p.add_argument('--components', action='store_true')
    p.add_argument('--include-hidden', action='store_true')
    p.add_argument('--output')
    a = p.parse_args(args)
    try:
        report = audit_scene(a.collection, a.components, a.include_hidden)
    except ValueError as exc:
        p.error(str(exc))
    content = json.dumps(report, ensure_ascii=False, indent=2)
    if a.output:
        target = Path(a.output).resolve()
        if target.suffix.lower() != '.json' or target.is_symlink():
            p.error('Output must be a non-symlink .json file')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')
    print(content)
    if report['objects_with_issues']:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
