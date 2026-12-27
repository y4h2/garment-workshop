import bpy,sys,os,math,json
from mathutils import Vector
from mathutils.geometry import convex_hull_2d
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","pipeline","lib")); import brc
brc.reset_scene(); arm,bodies,acts=brc.import_model(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","people","f_sim.glb")); arm.data.pose_position="REST"; bpy.context.view_layer.update()
J=lambda n:arm.matrix_world@arm.data.bones["mixamorig:"+n].head_local
for n in("Hips","Spine","Spine1","Spine2","Neck","Head","LeftShoulder","LeftArm","LeftForeArm","LeftHand","LeftUpLeg","LeftLeg","LeftFoot","LeftToeBase"): print("J",n,[round(x,3) for x in J(n)])
print([ (b.name,len(b.data.vertices)) for b in bodies],list(acts))
P=[]
for b in bodies:
    g={x.index:x.name for x in b.vertex_groups}
    for v in b.data.vertices:
        m=max(v.groups,key=lambda q:q.weight,default=None)
        if m and any(k in g[m.group] for k in("LeftArm","RightArm","ForeArm","Hand")): continue
        P.append(b.matrix_world@v.co)
print("height",max(p.z for p in P))
for i in range(0,34):
    z=1.56-.025*i; q=[Vector((p.x,p.y)) for p in P if abs(p.z-z)<.010]
    if len(q)<3: continue
    h=[q[k] for k in convex_hull_2d(q)]; per=sum((h[k]-h[k-1]).length for k in range(len(h)))
    xs=[p.x for p in q]; ys=[p.y for p in q]; f=min(q,key=lambda p:p.y)
    fr=sum((h[k]-h[k-1]).length for k in range(len(h)) if (h[k].y+h[k-1].y)/2<J("Spine1").y)
    print("z %.3f 围 %.1f 前半 %.1f 半宽 %.3f y %.3f..%.3f 最前点x %.3f"%(z,per*100,fr*100,max(xs),min(ys),max(ys),abs(f.x)))
# 上臂围
for t in(.15,.3,.5):
    a,b_=J("LeftArm"),J("LeftForeArm"); c=a.lerp(b_,t); q=[Vector((w.y,w.z)) for b in bodies for w in [b.matrix_world@v.co for v in b.data.vertices] if abs(w.x-c.x)<.012 and abs(w.z-c.z)<.09]
    h=[q[k] for k in convex_hull_2d(q)]; print("臂",t,round(sum((h[k]-h[k-1]).length for k in range(len(h)))*100,1))
# 肩线剖面：侧颈点竖直剖面前后长
for x0 in(.07,.09,.17):
    q=[Vector((p.y,p.z)) for p in P if abs(p.x-x0)<.012 and 1.08<p.z]
    h=[q[k] for k in convex_hull_2d(q)]; t=max(h,key=lambda p:p.y); s={1:0,-1:0}
    for k in range(len(h)):
        a,b_=h[k],h[k-1]; m=(a+b_)/2
        if min(a.y,b_.y)>1.10: s[1 if m.x>t.x else -1]+=(a-b_).length
    print("x",x0,"顶",round(t.y,3),"y",round(t.x,3),"前长到1.10 %.1f 后长 %.1f"%(s[-1]*100,s[1]*100))
