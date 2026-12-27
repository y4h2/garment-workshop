# 网页的裁片 → look.py 的缝合入口。look.py 用 pattern=web:<mesh.json> 调到这里
import bpy,bmesh,json,math
def panels(path):
    m=json.load(open(path)); T=m["tri"]; me=bpy.data.meshes.new("PatternPanels"); me.from_pydata([tuple(v) for v in m["v"]],[tuple(p) for p in m["pairs"]],[tuple(T[i:i+3]) for i in range(0,len(T),3)])
    ul=me.uv_layers.new(name="Pattern"); uv=m["uv"]
    for l in me.loops: ul.data[l.index].uv=(uv[2*l.vertex_index],uv[2*l.vertex_index+1])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.join_triangles(bm,faces=bm.faces[:],angle_face_threshold=math.radians(12),angle_shape_threshold=math.radians(50)); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("PatternPanels",me); bpy.context.scene.collection.objects.link(o)
    for n,i in(("Cuff",m["cuff"]),("Hood",[]),("Torso",[])):
        g=o.vertex_groups.new(name=n)
        if i: g.add(i,1.0,"REPLACE")
    print("[web] 点",len(me.vertices),"面",len(me.polygons),"缝",len(m["pairs"])); return o,[tuple(p) for p in m["pairs"]]
