"""把大衣页面打成纯静态网站：python3 build_site.py [输出目录=../_site-coat]"""
import sys,os,shutil
D=os.path.dirname(os.path.abspath(__file__)); L=os.path.dirname(D); O=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else L+"/_site-coat"
os.makedirs(O+"/vendor",exist_ok=True)
for f in("app.js","draft.js","cloth.js","i18n.js"): shutil.copy(f"{D}/{f}",f"{O}/{f}")
shutil.copytree(D+"/data",O+"/data",dirs_exist_ok=True)
for f in os.listdir(L+"/vendor/three"): shutil.copy(f"{L}/vendor/three/{f}",f"{O}/vendor/{f}")
for f in("LICENSE","THIRD_PARTY.md"): shutil.copy(f"{L}/{f}",f"{O}/{f}")
h=open(D+"/index.html").read(); a='<html lang="zh">'; assert a in h
open(O+"/index.html","w").write(h.replace(a,'<html lang="en" data-static>').replace("<title>大衣工作台</title>",'<title>Coat workshop</title><meta name="description" content="Drag a point on a coat pattern and watch the coat change on the body, live in the browser."><meta property="og:title" content="Coat workshop"><meta property="og:description" content="Drag a point on a coat pattern and watch the coat change, live in the browser."><meta name="twitter:card" content="summary">'))
print(O,round(sum(os.path.getsize(os.path.join(r,f)) for r,_,F in os.walk(O) for f in F)/1e6,1),"MB")
