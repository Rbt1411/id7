#!/usr/bin/env python3
"""Reference photo layout: clockwise open arcs, shared geometry for values and marks."""
import json, math, base64
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; APP=ROOT/'apps/custom_cluster'; F=APP/'hud/fonts'; widgets=[]
# Resample the template's licensed bitmap glyphs; no font binaries required.
def font(src,dst,h,chars=None):
 d=json.loads((F/(src+'.json')).read_text()); scale=h/d['cellHeight']; a=Image.frombytes('L',(d['width'],d['height']),base64.b64decode(d['alpha'])); gs={}; atlas=Image.new('L',(1024,h*4)); x=y=0
 for ch,g in d['glyphs'].items():
  if chars is not None and ch not in chars:continue
  w=round(g['w']*scale); gh=round(g['h']*scale)
  if x+w>1024:x=0;y+=h
  if w and gh:atlas.paste(a.crop((g['x'],g['y'],g['x']+g['w'],g['y']+g['h'])).resize((w,gh),Image.Resampling.LANCZOS),(x,y))
  gs[ch]=dict(x=x,y=y,w=w,h=gh,ox=round(g['ox']*scale),advance=round(g['advance']*scale));x+=w+1
 if src=='v_title' and '°' not in gs:
  deg=json.loads((F/'v_label.json').read_text()); ga=deg['glyphs']['°']; ar=Image.frombytes('L',(deg['width'],deg['height']),base64.b64decode(deg['alpha'])); sc=h/deg['cellHeight']; ww=round(ga['w']*sc)
  if x+ww>1024:x=0;y+=h
  atlas.paste(ar.crop((ga['x'],ga['y'],ga['x']+ga['w'],ga['y']+ga['h'])).resize((ww,h),Image.Resampling.LANCZOS),(x,y));gs['°']=dict(x=x,y=y,w=ww,h=h,ox=round(ga['ox']*sc),advance=round(ga['advance']*sc))
 atlas=atlas.crop((0,0,1024,y+h));d.update(cellHeight=h,baseline=round(d['baseline']*scale),size=round(d['size']*scale),width=1024,height=y+h,glyphs=gs,alpha=base64.b64encode(atlas.tobytes()).decode());(F/(dst+'.json')).write_text(json.dumps(d,separators=(',',':')))
font('gear','rt_hero',104,'0123456789PRND-'); font('ci_speed','rt_speed',105); font('scale','rt_scale',34);font('v_title','rt_info',31);font('v_title','rt_small',24);font('v_title','rt_tiny',19)
# Pixel coordinates estimated by normalizing the angled reference photograph.
L=[525,340,288,125]; R=[1390,340,288,180]; SPEED_MAX=330; SP=[235,235,SPEED_MAX//5,120]; SIDE=[176,510,91,1744]
widgets.append(dict(id='classic_background',type='rtbitmap',x=0,y=0,w=1920,h=640,iw=960,ih=320,z=0,own=True,file='faces/classic_m.json'))
widgets.append(dict(id='classic_pointers',type='rtpointers',x=0,y=0,w=1920,h=640,z=1,left=L,right=R,spans=SP,side=SIDE,speedMax=SPEED_MAX))
def text(id,x,y,w,s,f='rt_info',color='fg'):
 h=json.loads((F/(f+'.json')).read_text())['cellHeight'];widgets.append(dict(id=id,type='text',x=round(x-w/2),y=round(y-h/2),w=w,h=h,text=s,font=f,align='center',color=color,z=5,rate=100))
def marks(g,sweep,maximum,vals,id):
 cx,cy,r,start=g
 for v in vals:
  a=math.radians(start+sweep*v/maximum); rr=r-53
  text(id+str(v),cx+rr*math.cos(a),cy+rr*math.sin(a),90,str(v if id=='s' else v//1000),'rt_scale')
marks(L,SP[0],SPEED_MAX,list(range(0,331,30)),'s');marks(R,SP[1],6000,list(range(0,6001,1000)),'r')
text('speed_value',525,340,190,'{{speed}}','rt_speed');text('speed_unit',525,401,100,'km/h','rt_tiny');text('gear',1390,329,145,'{{stage}}','rt_hero')
text('speed_caption',816,219,72,'km/h','rt_tiny');text('rpm_caption',1059,212,120,'1/min x 1000','rt_tiny')
text('time',958,142,180,'{{time}}','v_title');text('ambient',958,219,170,'{{ambient}} {{u:temp}}','rt_info')
# The centre badge is shader-drawn; no fabricated traffic-sign or consumption readings.
text('fuel_word',143,407,112,'Diesel','rt_tiny');text('fuel_full',151,453,42,'1','rt_small');text('fuel_half',138,509,52,'1/2','rt_tiny');text('fuel_empty',166,571,36,'0','rt_small')
text('range',228,582,115,'{{range}}','rt_info');text('range_unit',228,606,70,'km','rt_tiny')
text('oil_hi',1771,453,78,'150','rt_tiny');text('oil_mid',1782,510,78,'100','rt_tiny');text('oil_low',1758,570,70,'50','rt_tiny');text('oil_unit',1772,407,80,'{{u:temp}}','rt_tiny')
text('avg_speed',861,610,240,'{{avgSpeed}} km/h','rt_info');text('oil_value',1096,610,220,'{{oil}} {{u:temp}}','rt_info');text('mode',1400,603,262,'{{mode}}','rt_tiny');text('gear_small',1568,601,50,'{{stage}}','rt_info')
# reserve OEM strip y>=640 (including original telltales and the gear box).
layout=dict(schemaVersion=2,name='classic_m',theme='mdash',widgets=widgets)
out=APP/'hud/layouts/classic_m.json';out.write_text(json.dumps(layout,indent=2)+'\n');print(out)
