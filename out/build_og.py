#!/usr/bin/env python3
"""Render og.png, the 1200x630 social card, from the hero in the built paths.html.

Run after build_paths_html.py. Needs Chrome (set CHROME to override the path).
"""
import os, subprocess, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
CHROME=os.environ.get("CHROME","/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

page=open(os.path.join(HERE,"paths.html")).read()
CSS="""<style>
body{width:1200px;height:630px;overflow:hidden}
main,#panel,#overlay,#hero .btn{display:none}
#hero{height:630px;border:0;outline:0}
#hero nav,.herogrid,#eras{max-width:none;padding-left:52px;padding-right:52px}
#hero nav{padding-top:40px;padding-bottom:0}
#hero .lockup{height:42px}
.herogrid{height:500px;min-height:0;grid-template-columns:560px 1fr;gap:20px}
.herotext{padding:40px 0 0}
#hero h1{font-size:88px;line-height:1.08;margin-bottom:20px}
.herogrid,.herotext{position:static}
.herotext p{position:absolute;z-index:2;left:52px;bottom:15px;max-width:none;font-size:26px;line-height:1.2}
#gbox{margin:-44px 0 150px}
#eras{position:absolute;left:0;right:0;bottom:0;height:62px}
#eras span{display:none}
</style></head>"""
def swap(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
page=swap(page,"</head>",CSS)
start,end=page.index("<p>Pick what matters"),page.index("</p>",page.index("<p>Pick what matters"))
page=page[:start]+"<p>50 ways to fund what matters, ranked by what you care about."+page[end:]

with tempfile.TemporaryDirectory() as t:
    f=os.path.join(t,"og.html"); open(f,"w").write(page)
    subprocess.run([CHROME,"--headless=new","--disable-gpu","--hide-scrollbars","--force-prefers-reduced-motion",
        "--user-data-dir="+os.path.join(t,"p"),"--window-size=1200,630","--virtual-time-budget=8000",
        "--screenshot="+os.path.join(HERE,"og.png"),"file://"+f],check=True,timeout=45,stderr=subprocess.DEVNULL)
print("wrote og.png")
