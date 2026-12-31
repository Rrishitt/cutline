import cv2,numpy as np,csv
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n,face):return ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',n)
def t(x,y,s,n=25,col='#1e3d32',face='arial'):
 f=font(n,face);assert x+f.getlength(s)<1270,s
 d.text((x,y),s,font=f,fill=col)
rows=list(csv.DictReader(open('ledger.csv')))
def select(w,name):return next(r for r in rows if r['policy']=='Adaptive' and r['week']==str(w) and r['style']==name and r['store']=='Saket')
slides=[
('Launch only part of the collection','Week 1    /    All stores    /    Seed 41',['Adaptive launch','Seasonal launch','Deferred decision'],['1,611','6,300','4,689'],'The initial gap is not a saving. Reorders still count.'),
('Read the weekly buying desk','Week 3    /    Saket    /    Box tee',['Target','Opening + transit','Order for week 5'],['87','55 + 20','12'],'Subtract the pipeline so the same demand is not ordered twice.'),
('A sellout hides demand','Week 6    /    Saket    /    Box tee',['Available','Units sold','Requests in simulation'],['27','27','54'],'The buyer only knows that demand reached at least 27.'),
('Compare clearance prices','Week 6    /    Saket    /    Satin blouse',['Opening','In transit','Chosen discount'],['60','40','30%'],'Slower sales trigger a markdown and stop new orders.'),
('Reconcile the whole season','Overview    /    Seed 41    /    Adaptive vs Seasonal',['Total made','Closing stock','Contribution'],['5,200','279','INR 60.61L'],'Seasonal made 6,300 units and earned INR 56.45 lakh.'),
('Test whether it repeats','Experiments    /    500 matched seasons    /    vs Seasonal',['Mean production','Mean contribution','Both in one season'],['−2.54%','+5.21%','42%'],'The averages improve together. Most seasons miss at least one goal.'),
('Stress the supplier contract','Experiments    /    100 seasons    /    40% reorder premium',['Adaptive','Seasonal','Difference'],['INR 50.91L','INR 59.56L','−8.65L'],'Expensive reorders reverse the gain. Check supplier terms first.')]
assert select(3,'Box tee')['order']=='12' and select(6,'Satin blouse')['markdown']=='30'
out=cv2.VideoWriter('Demo.mp4',cv2.VideoWriter_fourcc(*'mp4v'),12,(1280,720))
for i,(title,sub,keys,vals,caption) in enumerate(slides):
 for frame in range(72):
  im=Image.new('RGB',(1280,720),'#f6f5ef');d=ImageDraw.Draw(im)
  d.rectangle((0,0,1280,88),fill='#1e3d32');t(58,21,'Cutline /',38,'white','georgiai');t(900,32,'SYNTHETIC SEASON     /     0'+str(i+1)+'   OF   07',19,'#daedba')
  t(60,144,sub,24);t(57,196,title,53,face='georgia')
  for j in range(3):
   x=60+391*j;u=max(0,min(1,(frame-6*j)/9));y=round(310+20*(1-u))
   d.rounded_rectangle((x,y,x+370,y+173),14,fill='white' if j!=2 else '#dceec1')
   t(x+22,y+24,keys[j],23)
   if u>0:t(x+22,y+74,vals[j],50,face='georgia')
  t(60,554,caption,30)
  d.rectangle((60,646,1215,651),fill='#dfe3db');d.rectangle((60,646,60+int(1155*(72*i+frame+1)/504),651),fill='#ba6546')
  out.write(cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR))
out.release()
cap=cv2.VideoCapture('Demo.mp4');assert int(cap.get(7))==504;cap.set(1,480);ok,img=cap.read();assert ok;cap.release()
print('42s verified')

