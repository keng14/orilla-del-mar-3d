"""blender --background beachfront_condo.blend --python export_glb.py
Swaps the procedural Cycles materials for flat PBR ones (glTF cannot carry node graphs), then writes
beachfront_condo.glb (plain) and beachfront_condo_web.glb (Draco-compressed). The .blend is not modified."""
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
for m in bpy.data.materials:
    if 'pbr' not in m: continue
    r, g, b, rough, metal, alpha, emit = m['pbr']; t = m.node_tree; t.nodes.clear()
    o = t.nodes.new('ShaderNodeOutputMaterial'); p = t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(p.outputs[0], o.inputs[0]); i = p.inputs
    i['Base Color'].default_value = (r, g, b, 1); i['Roughness'].default_value = rough; i['Metallic'].default_value = metal; i['Alpha'].default_value = alpha
    if emit: i['Emission Color'].default_value = (r, g, b, 1); i['Emission Strength'].default_value = min(emit, 3)
if bpy.context.window: bpy.context.window.scene = bpy.data.scenes['Day']
kw = dict(export_format='GLB', use_active_scene=True, export_apply=False, export_cameras=True, export_lights=False, export_yup=True)
a, b = (os.path.join(HERE, f'beachfront_condo{s}.glb') for s in ('', '_web'))
bpy.ops.export_scene.gltf(filepath=a, **kw)
bpy.ops.export_scene.gltf(filepath=b, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, **kw)
for f in (a, b):     # round-trip check
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    tri = {me.name: sum(len(p.vertices) - 2 for p in me.polygons) for me in bpy.data.meshes}
    print('GLB', os.path.basename(f), round(os.path.getsize(f) / 1e6, 1), 'MB | objects', len(bpy.data.objects), '| unique tris', sum(tri.values()), '| drawn tris', sum(tri[o.data.name] for o in bpy.data.objects if o.type == 'MESH'))
