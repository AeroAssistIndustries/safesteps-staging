import sys
from PIL import Image
names=sys.argv[2:];cols=int(sys.argv[1]);ims=[Image.open(f'p_{n}.png').convert('RGBA') for n in names]
w=max(i.width for i in ims);h=max(i.height for i in ims);rows=-(-len(ims)//cols)
S=Image.new('RGB',(w*cols+8*(cols-1),h*rows+8*(rows-1)),'#f0f')
for k,i in enumerate(ims):
    bg=Image.new('RGBA',i.size,'#F4F6F8');bg.alpha_composite(i);S.paste(bg.convert('RGB'),((k%cols)*(w+8),(k//cols)*(h+8)))
S.save('p_sheet.png');print(S.size)
