# 女模特 A 字站姿 → 距离场 data/sdf.bin（int16，0.1mm）+ sdf.json。坐标用 three 的（y 朝上，脸朝 +z）
import bpy,sys,math,json,os,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","pipeline","lib")); import brc
D=os.path.dirname(os.path.abspath(__file__)); brc.reset_scene(); arm,bodies,_=brc.import_model(D+"/../people/f_sim.glb")
arm.animation_data.action=None
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
for pb in arm.pose.bones: pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
for sd,bn in((1,"mixamorig:LeftArm"),(-1,"mixamorig:RightArm")):
    pb=arm.pose.bones[bn]; bpy.context.view_layer.update(); h=arm.matrix_world@pb.head
    pb.matrix=arm.matrix_world.inverted()@Matrix.Translation(h)@Matrix.Rotation(math.radians(45)*sd,4,"Y")@Matrix.Translation(-h)@arm.matrix_world@pb.matrix
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
for b in bodies:
    if "Shoe" in b.name: continue
    e=b.evaluated_get(dg); m=e.to_mesh(); o=len(V); V+=[e.matrix_world@v.co for v in m.vertices]; F+=[tuple(o+i for i in p.vertices) for p in m.polygons]
T=BVHTree.FromPolygons(V,F); s=.0125; lo=(-.60,-.30,.02); n=(97,45,126); a=np.zeros(n[::-1],np.int16)   # blender x, y, z
from mathutils import Vector as W
for k in range(n[2]):
    for j in range(n[1]):
        for i in range(n[0]):
            p=W((lo[0]+i*s,lo[1]+j*s,lo[2]+k*s)); r=T.find_nearest(p,.16)
            if r[0] is None: a[k,j,i]=1600; continue
            d=r[3]*(1 if (p-r[0]).dot(r[1])>=0 else -1); a[k,j,i]=int(max(-1600,min(1600,d*1e4)))
a.tofile(D+"/data/sdf.bin"); json.dump(dict(s=s,lo=lo,n=n),open(D+"/data/sdf.json","w")); print("SDF",a.min(),a.max(),(a<0).mean())
