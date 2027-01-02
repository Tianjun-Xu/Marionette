import json,csv
T=json.load(open('tracks.json'));print('min track',min(s['w'] for s in T['segs']))
print([r for r in open('parts_list.csv',encoding='utf-8-sig')][1:8])
from gercheck import render
import numpy as np
from PIL import Image
o=[]
for c,m,s,fl in(('F_Cu.gtl','F_Mask.gts','F_Silk.gto',0),('B_Cu.gbl','B_Mask.gbs','B_Silk.gbo',1)):
    C,M,S,E=render(c),render(m),render(s),render('Edge_Cuts.gm1');im=np.zeros(C.shape+(3,),np.uint8);im[:]=(14,70,44);im[C]=(26,104,64);im[C&M]=(214,190,110);im[S]=(255,255,255);im[E]=(240,230,60);im=im[::-1]
    o.append(im[:,::-1] if fl else im)
Image.fromarray(np.concatenate(o,1)).resize((1900,int(1900*o[0].shape[0]/(2*o[0].shape[1])))).save('board_view.png')
