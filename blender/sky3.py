"""Extra times of day. usage: sky3.py <variant> W S out.exr   (variants: monte_sunset mesa_day fjell_day porto_day porto_sunset)"""
import sys,re
v,W,S,out=sys.argv[1:5]; mp,td=v.split('_'); src=open('/home/claude/race/blender/'+('sky.py' if mp=='monte' else 'sky2.py')).read()
def R(a,b,n=1):
    global src; assert src.count(a)>=1,a; src=src.replace(a,b)
sys.argv=['x',W,S,out]+({'monte':['.12'],'mesa':['.12','mesa'],'fjell':['.12','fjell'],'porto':['.12','fjell']}[mp])
if v=='monte_sunset':
    R("math.radians(145),math.radians(31)","math.radians(145),math.radians(9)"); R("(.50,.56,.68),(1.75,1.66,1.52)","(.46,.36,.44),(2.2,1.25,.78)"); R("cc,(.52,.57,.68)","cc,(.50,.36,.42)"); R("(1.25,1.25,1.25)","(1.75,1.0,.72)")
    R("(.50,.64,.86,1); e.inputs[1].default_value=.95","(.98,.60,.44,1); e.inputs[1].default_value=.72"); R("sl.energy=4.2; sl.color=(1,.93,.82)","sl.energy=4.6; sl.color=(1,.58,.30)"); R("sky.aerosol_density=.7","sky.aerosol_density=2.0")
elif v=='mesa_day':
    R("(168,13) if MESA","(168,44) if MESA"); R("(1.0,.62,.36,1) if MESA","(.78,.80,.86,1) if MESA"); R("((.62,.40,.36),(2.2,1.45,.85)) if MESA","((.62,.64,.72),(1.85,1.78,1.68)) if MESA"); R("(.66,.42,.38) if MESA","(.62,.62,.68) if MESA"); R("(1.7,1.15,.80) if MESA","(1.3,1.28,1.25) if MESA"); R("(1,.70,.42) if MESA","(1,.93,.82) if MESA"); R("sky.aerosol_density=2.6 if MESA","sky.aerosol_density=1.3 if MESA")
else:
    lo=td=='sunset'; R("else (200,11)",f"else ({'-60,7' if lo else '-60,38' if mp=='porto' else '200,27'})")
    if not lo:
        R("else (.80,.72,.82,1)","else (.55,.68,.88,1)"); R("((.56,.54,.68),(1.9,1.45,1.25))","((.54,.60,.72),(1.85,1.80,1.72))"); R("else (.56,.54,.66)","else (.55,.60,.70)"); R("else (1.5,1.15,1.05)","else (1.25,1.27,1.3)"); R("else (1,.80,.66)","else (1,.95,.86)"); R("else 1.1","else .8")
    else: R("((.56,.54,.68),(1.9,1.45,1.25))","((.48,.34,.44),(2.2,1.2,.75))"); R("else (.56,.54,.66)","else (.50,.36,.44)"); R("else (1.5,1.15,1.05)","else (1.8,1.0,.72)"); R("else 1.1","else 2.4")
    if mp=='porto': R("else: Z=Z*1.05","else: Z=Z*0-600"); R("(.72,.76,.84,1)","(.03,.06,.08,1)")
exec(compile(src,v,'exec'))
