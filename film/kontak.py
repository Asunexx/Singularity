import sys,glob
from PIL import Image
n=int(sys.argv[1]);out=sys.argv[2];f=sys.argv[3:];w=960 if n<3 else 1920//n
im=[Image.open(x).convert("RGB") for x in f];h=int(w*9/16);r=-(-len(im)//n);S=Image.new("RGB",(w*n,h*r))
for i,x in enumerate(im):S.paste(x.resize((w,h),3),(i%n*w,i//n*h))
S.save(out,quality=90)
