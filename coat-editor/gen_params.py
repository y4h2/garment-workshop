# 重新生成 params.json：python3 gen_params.py     显示值 = a*内部值 + b；d = 默认显示值
import json,os
def q(k,g,n,u,a,b,lo,hi,st,d,**x): return dict(k=k,g=g,n=n,u=u,a=a,b=b,min=lo,max=hi,step=st,d=d,**x)
E=os.path.dirname(os.path.abspath(__file__)); old=json.load(open(E+"/params.json")); coat=old["coat"] if isinstance(old,dict) else old
coat=[p for p in coat if p["k"] not in("hold","hold_hem")]; i=[p["k"] for p in coat].index("bend")
JKP=[q("jk","穿法","款式（0 大衣，1 西服）","",1,0,0,1,1,0)]; JKP+=[q("db","穿法","门襟（0 单排扣，1 双排扣）","",1,0,0,1,1,0),q("lap","穿法","驳领（0 平驳，1 戗驳）","",1,0,0,1,1,0)]; CUT=[q("cut","版型","前摆圆角","cm",100,0,0,16,.5,0)]; coat=[p for p in coat if p["k"] not in("jk","cut","db","lap")]
PL=[q("pl","公主线","剖公主线（0 不剖，1 剖）","",1,0,0,1,1,0),q("pl_in","公主线","前片收腰","cm",100,0,0,4,.1,3.2),q("plb_in","公主线","后片收腰","cm",100,0,0,5.5,.1,4.4),q("pl_fl","公主线","每条缝放摆","cm",100,0,0,8,.1,6),q("pl_x","公主线","前线离中线","cm",100,0,10,22,.1,12.5),q("plb_x","公主线","后线离中线","cm",100,0,8,18,.1,10.5)]
coat=[p for p in coat if p["k"] not in {q_["k"] for q_ in PL}]; i=[p["k"] for p in coat].index("bend")
coat[i:i]=[q("hold","布料","上身定型","",100,0,0,60,1,38),q("hold_hem","布料","下摆定型","",100,0,0,45,1,16)]
ch=dict(hem=q("hem","版型","衣长","cm",-100,162.5,70,124,.5,110.5),fx=q("fx","版型","叠门（每边过中线）","cm",-100,0,-4,10,.1,2.5),ua_x=q("ua_x","版型","胸围（扣上后）","cm",400,0,104,144,.4,116),waist_in=q("waist_in","版型","收腰（每边）","cm",100,0,0,6,.1,0),hem_x=q("hem_x","版型","下摆围","cm",400,0,104,190,1,130),arm_depth=q("arm_depth","袖子","袖窿深","cm",100,0,22,32,.2,24),cap_h=q("cap_h","袖子","袖山高","cm",100,0,11,20,.1,17.2),sp_x=q("sp_x","版型","肩宽","cm",200,0,42,56,.2,44.4),slope=q("slope","版型","肩线斜度","°",1,0,4,32,.5,23),pad=q("pad","版型","垫肩厚","mm",1000,0,0,45,1,10))
coat=[ch.get(p["k"],p) for p in coat if p["k"] not in("close","vent_lap","front_drop","roll_in")]; i=[p["k"] for p in coat].index("vent")+1
coat[i:i]=[q("vent_lap","版型","后开衩搭叠（每边）","cm",100,0,0,6,.1,2.5),q("front_drop","版型","前襟比侧缝长","cm",100,0,0,4,.1,2),q("roll_in","版型","领口收窄","%",100,0,0,100,5,100)]; i=[p["k"] for p in coat].index("arm_depth"); coat[i:i]=PL; i=[p["k"] for p in coat].index("vent"); coat[i:i]=CUT; coat[0:0]=JKP+[q("close","穿法","扣几颗扣子","颗",1,0,0,3,1,2)]
shirt=[q("sp_x","版型","肩宽","cm",200,0,38,54,.2,43),q("shoulder_slope","版型","肩线斜度","°",1,0,8,26,.5,20),q("ua_x","版型","胸围","cm",400,0,102,140,.4,116.8),q("hem_x","版型","腰部放量","cm",400,0,100,136,1,112),q("neck_front","版型","领口深","cm",100,0,5,12,.2,7),q("neck_w","版型","领口宽","cm",200,0,13.6,19,.2,15.2),
 q("arm_depth","袖子","袖窿深","cm",100,0,20,29,.2,23.5),q("cap_h","袖子","袖山高","cm",100,0,8,16,.1,11),q("sleeve_len","袖子","袖长","cm",100,0,14,58,.5,20),q("cuff_w","袖子","袖口围","cm",200,0,20,52,.4,48),
 q("shirt_bend","布料","硬度","",1,0,1,60,1,10,log=1),q("shirt_mass","布料","重量","",1,0,.1,.8,.05,.15)]
pants=[q("tr","版型","料子（0 牛仔裤，1 西裤）","",1,0,0,1,1,0),q("pants_hemc","版型","脚口围","cm",100,0,32,80,.5,45),q("pants_knee","版型","膝围比脚口多","cm",100,0,-4,16,.5,5.5),q("pants_thigh","版型","大腿松量","cm",100,0,3,20,.5,7),q("pants_ease","版型","臀围松量","cm",100,0,1,10,.5,2.5),q("pants_hem","版型","裤脚离地","cm",100,0,5,32,.5,10),q("amp","版型","腰部碎褶","mm",1000,0,0,4,.1,2.2),
 q("shirt_bend","布料","硬度","",1,0,.5,120,.5,60,log=1),q("shirt_mass","布料","重量","",1,0,.15,1,.05,.4)]
# 按部位选款式：每个选项只是把几根滑条拨到一组常用值，选完还能用滑条微调。面料那一行的硬度是用「布条伸出桌沿量下垂」对着真布校过的（pipeline/fabric_test.py）
O=lambda n,**p:dict(n=n,p=p)
opts=dict(
 coat=[dict(n="款式",o=[O("直筒大衣",jk=0,cut=0,close=2,sp_x=44.4,pad=10,slope=23,ua_x=116,waist_in=0,hem_x=130,hem=110.5,vent=93,front_drop=2,pl=0,sleeve_len=56.5,cuff_w=30,cap_h=17.2,arm_depth=24,bend=600,canvas=900,mass=1.8),
   O("西服",jk=1,cut=11,close=1,sp_x=44.8,pad=16,slope=20,ua_x=110,waist_in=1.5,hem_x=112,hem=76,vent=94,front_drop=1.5,pl=1,pl_in=2.8,plb_in=3.9,pl_fl=1.2,pl_x=19,plb_x=14.5,sleeve_len=57,cuff_w=27.2,cap_h=17.2,arm_depth=22.8,bend=350,canvas=900,mass=1.2)]),
  dict(n="扣子",o=[O("单排",db=0,fx=2.5),O("双排",db=1,fx=8.5,cut=0)]),dict(n="驳领",o=[O("平驳领",lap=0),O("戗驳领",lap=1)]),
  dict(n="门襟",o=[O("扣一颗",close=1),O("扣两颗",close=2),O("全扣上",close=3),O("敞开穿",close=0)]),
  dict(n="肩",o=[O("自然肩",sp_x=44.4,pad=10,slope=23),O("宽肩",sp_x=48,pad=25,slope=19),O("落肩",sp_x=52,pad=0,slope=26)]),
  dict(n="下摆",o=[O("直筒",hem_x=130,waist_in=0,pl=0),O("A 字",hem_x=160,waist_in=0,pl=0),O("收腰",hem_x=142,waist_in=4,pl=0),O("公主线收腰",hem_x=132,waist_in=2,pl=1,pl_in=3.2,plb_in=4.4,pl_fl=6,pl_x=12.5,plb_x=10.5)]),
  dict(n="衣长",o=[O("短款",hem=86,vent=105),O("及膝",hem=100,vent=96),O("长款",hem=110.5,vent=93)]),
  dict(n="领口",o=[O("窄 V",roll_in=100),O("宽 V",roll_in=0)]),
  dict(n="面料",o=[O("软呢",bend=130,canvas=400),O("带全衬",bend=600,canvas=900),O("硬挺",bend=1200,canvas=1800)])],
 shirt=[dict(n="袖长",o=[O("短袖",sleeve_len=20,cuff_w=48),O("七分袖",sleeve_len=40,cuff_w=30),O("长袖",sleeve_len=56,cuff_w=23)]),
  dict(n="领口",o=[O("小圆领",neck_front=7,neck_w=15.2),O("大圆领",neck_front=10,neck_w=18)]),
  dict(n="面料",o=[O("针织",shirt_bend=1),O("衬衫布",shirt_bend=3),O("厚棉",shirt_bend=10)])],
 pants=[dict(n="款式",o=[O("牛仔裤",tr=0,shirt_bend=60),O("西裤",tr=1,shirt_bend=25)]),dict(n="裤型",o=[O("直筒",pants_hemc=45,pants_knee=5.5,pants_thigh=7,pants_ease=2.5),O("收腿",pants_hemc=35,pants_knee=7.5,pants_thigh=5.5,pants_ease=2.5),O("阔腿",pants_hemc=68,pants_knee=2,pants_thigh=12,pants_ease=3)]),
  dict(n="裤长",o=[O("长裤",pants_hem=10),O("九分",pants_hem=16),O("七分",pants_hem=30)]),
  dict(n="面料",o=[O("卫裤针织",shirt_bend=4),O("薄棉",shirt_bend=10),O("西裤料",shirt_bend=25),O("牛仔",shirt_bend=60)])])
for g,rows in opts.items():                                        # 选项里的值必须落在滑条范围内
    R={p["k"]:p for p in dict(coat=coat,shirt=shirt,pants=pants)[g]}
    for r in rows:
        for o in r["o"]:
            for k,v in o["p"].items(): assert R[k]["min"]<=v<=R[k]["max"],(g,o["n"],k,v)
json.dump(dict(coat=coat,shirt=shirt,pants=pants,color=dict(coat="#80634d",shirt="#ede2cc",pants="#374765"),opts=opts,preset=[dict(n="直筒",p=dict(pants_hemc=45,pants_knee=5.5,pants_thigh=7,pants_ease=2.5)),dict(n="收腿",p=dict(pants_hemc=35,pants_knee=7.5,pants_thigh=5.5,pants_ease=2.5)),dict(n="阔腿",p=dict(pants_hemc=68,pants_knee=2,pants_thigh=12,pants_ease=3))]),open(E+"/params.json","w"),ensure_ascii=False,indent=0)
