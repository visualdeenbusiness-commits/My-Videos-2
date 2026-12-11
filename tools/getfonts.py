import os, sys, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
d = sys.argv[1]; os.makedirs(d, exist_ok=True)
url = "https://github.com/google/fonts/raw/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf"
raw = os.path.join(d, "pjs_var.ttf"); urllib.request.urlretrieve(url, raw)
for name, w in (("PJS Medium", 500), ("PJS Bold", 700), ("PJS Black", 800)):
    f = instancer.instantiateVariableFont(TTFont(raw), {"wght": w})
    for rec in f["name"].names:
        if rec.nameID in (1, 16): rec.string = name
        elif rec.nameID in (2, 17): rec.string = "Regular"
        elif rec.nameID == 4: rec.string = name
        elif rec.nameID == 6: rec.string = name.replace(" ", "")
    f["OS/2"].usWeightClass = 400; f["OS/2"].fsSelection = (f["OS/2"].fsSelection & ~0x21) | 0x40
    f["head"].macStyle = 0
    f.save(os.path.join(d, name.replace(" ", "") + ".ttf"))
os.remove(raw); print(os.listdir(d))
