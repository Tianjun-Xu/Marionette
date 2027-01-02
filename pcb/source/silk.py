# picture of names and marks with the pads under them, from the Gerbers
from gercheck import render
import numpy as np
from PIL import Image
for a,b,c,o in(('F_Silk.gto','F_Mask.gts','Edge_Cuts.gm1','silk_top.png'),('B_Silk.gbo','B_Mask.gbs','Edge_Cuts.gm1','silk_back.png')):
    s,m,e=render(a),render(b),render(c);im=np.zeros(s.shape+(3,),np.uint8);im[:]=(24,92,58);im[m]=(200,180,90);im[s]=(255,255,255);im[e]=(240,230,60);im=im[::-1]
    if 'back' in o: im=im[:,::-1]
    Image.fromarray(im).save(o)
