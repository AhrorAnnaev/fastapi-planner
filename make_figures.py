from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess
ROOT=Path('/home/user/Annaev_NetworkTech'); A=ROOT/'assets'/'screenshots'; A.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(size,b=False,mono=False): return ImageFont.truetype(MONO if mono else (BOLD if b else FONT),size)
def wrap(draw,text,font,width):
 out=[]; cur=''
 for word in text.split():
  test=(cur+' '+word).strip()
  if draw.textbbox((0,0),test,font=font)[2] <= width: cur=test
  else:
   if cur: out.append(cur)
   cur=word
 if cur:out.append(cur)
 return out
def terminal(name,title,lines):
 W=1500; lineh=30; H=max(400,130+lineh*(len(lines)+2)); im=Image.new('RGB',(W,H),'#111827');d=ImageDraw.Draw(im)
 d.rounded_rectangle((18,18,W-18,H-18),radius=18,fill='#0b1220',outline='#475569',width=2)
 d.rounded_rectangle((18,18,W-18,76),radius=18,fill='#1f2937');d.rectangle((18,55,W-18,76),fill='#1f2937')
 for x,c in zip([48,78,108],['#ef4444','#f59e0b','#22c55e']):d.ellipse((x,40,x+16,56),fill=c)
 d.text((150,32),title,font=f(22,b=True),fill='#e5e7eb')
 y=100
 for line in lines:
  chunks=wrap(d,line,f(19,mono=True),W-100)
  for c in chunks:
   color='#a7f3d0' if c.lstrip().startswith(('✓','..','PASSED','INFO:')) else '#e5e7eb'
   d.text((55,y),c,font=f(19,mono=True),fill=color);y+=lineh
 im.save(A/name)
def code_card(name,title,path,start=1,end=34):
 lines=Path(path).read_text(encoding='utf-8').splitlines()[start-1:end]
 W=1500; pad=44; lh=28; H=118+lh*len(lines)+45; im=Image.new('RGB',(W,H),'#0f172a');d=ImageDraw.Draw(im)
 d.rounded_rectangle((20,20,W-20,H-20),radius=18,fill='#111827',outline='#334155',width=2)
 d.text((pad,38),title,font=f(23,b=True),fill='#f8fafc');d.line((pad,80,W-pad,80),fill='#334155',width=2)
 y=100
 for i,line in enumerate(lines,start):
  d.text((pad,y),f'{i:>3}',font=f(17,mono=True),fill='#64748b')
  d.text((pad+55,y),line[:120],font=f(17,mono=True),fill='#d1fae5' if any(k in line for k in ['class ','async def','DATABASE_URL','FROM ','services:']) else '#e2e8f0');y+=lh
 im.save(A/name)
def box(draw,xy,text,fill='#e0f2fe',outline='#0369a1',font_size=23):
 x1,y1,x2,y2=xy;draw.rounded_rectangle(xy,16,fill=fill,outline=outline,width=3);lines=[]
 for para in text.split('\n'):lines += wrap(draw,para,f(font_size,b=True),x2-x1-32)
 total=len(lines)*(font_size+9);y=(y1+y2-total)//2
 for line in lines:draw.text(((x1+x2-draw.textbbox((0,0),line,font=f(font_size,b=True))[2])//2,y),line,font=f(font_size,b=True),fill='#0f172a');y+=font_size+9
def arrow(d,start,end,label=None):
 x1,y1=start;x2,y2=end;d.line((x1,y1,x2,y2),fill='#334155',width=4)
 import math
 ang=math.atan2(y2-y1,x2-x1);L=15
 p1=(x2-L*math.cos(ang-.5),y2-L*math.sin(ang-.5));p2=(x2-L*math.cos(ang+.5),y2-L*math.sin(ang+.5));d.polygon([end,p1,p2],fill='#334155')
 # Labels are placed inside the node cards to keep connectors legible.
def diagram(name,title,nodes,edges,wh=(1500,760)):
 im=Image.new('RGB',wh,'#f8fafc');d=ImageDraw.Draw(im);d.text((50,30),title,font=f(30,b=True),fill='#0f172a')
 for a,b,label in edges:arrow(d,nodes[a][0],nodes[b][0],label)
 for _,(center,text,color) in nodes.items():
  x,y=center;box(d,(x-130,y-58,x+130,y+58),text,fill=color)
 im.save(A/name)
# Actual executed test output (captured from pytest subprocess).
r=subprocess.run(['python3','-m','pytest','-q',str(ROOT/'project')],capture_output=True,text=True,cwd=str(ROOT/'project'))
terminal('pz11_pytest_output.png','Captured output: pytest -q',('$ python -m pytest -q',*r.stdout.strip().splitlines(),f'exit code: {r.returncode}'))
# Project tree excerpt from actual files.
paths=[]
for p in sorted((ROOT/'project').rglob('*')):
 if p.is_file() and '__pycache__' not in p.parts and '.pytest_cache' not in p.parts and p.suffix not in {'.pyc','.db'}:
  paths.append('project/'+p.relative_to(ROOT/'project').as_posix())
terminal('pz09_project_tree.png','Planner project tree (generated from prepared source)',('$ find project -type f | sort',*paths[:24]))
# Code excerpts from actual project source.
code_card('pz07_sqlmodel_code.png','SQLModel model used in PZ #7',ROOT/'project/app/models/sql_event.py',1,18)
code_card('pz07_sql_store.png','SQLite CRUD adapter',ROOT/'project/app/database/sql_store.py',1,35)
code_card('pz08_beanie_model.png','Beanie document model used in PZ #8',ROOT/'project/app/models/events.py',1,24)
code_card('pz08_mongo_connection.png','MongoDB / Beanie storage adapter',ROOT/'project/app/database/store.py',25,52)
code_card('pz12_dockerfile.png','Dockerfile prepared for Planner',ROOT/'project/Dockerfile',1,18)
code_card('pz12_compose.png','Docker Compose services',ROOT/'project/docker-compose.yml',1,26)
code_card('pz11_test_code.png','Automated CRUD test',ROOT/'project/tests/test_events.py',1,35)
code_card('lr02_ride_api.png','TaxiGo Ride service API module',ROOT/'TaxiGo/ride_service/app/main.py',1,43)
code_card('lr03_taxigo_model.png','TaxiGo Ride document model',ROOT/'TaxiGo/ride_service/app/models.py',1,38)
code_card('lr03_taxigo_db.png','TaxiGo MongoDB connection module',ROOT/'TaxiGo/ride_service/app/database.py',1,24)
# Architecture diagrams reflect documented boundaries.
nodes={
 'client':((140,350),'Пассажир /\nTaxiGo UI','#dbeafe'),
 'gateway':((430,350),'API Gateway /\nмаршрутизация','#e0e7ff'),
 'ride':((760,220),'Ride service\nзаказ / статус','#fef3c7'),
 'driver':((760,480),'Driver service\nпрофиль / доступность','#dcfce7'),
 'loc':((1090,220),'Location service\nGPS / ETA','#cffafe'),
 'pay':((1090,480),'Payment service\nоперация / статус','#fee2e2'),
 'ext':((1380,350),'Внешние системы\nкарты / платёж','#fce7f3')}
diagram('lr01_taxigo_architecture.png','TaxiGo — границы микросервисов',nodes,[('client','gateway',''),('gateway','ride',''),('gateway','driver',''),('ride','loc',''),('ride','pay',''),('loc','ext',''),('pay','ext','')],(1550,700))
# Simple ordered sequence with participant lanes.
def sequence_img(name,title,participants,messages):
 W=1500; top=130; bottom=700; im=Image.new('RGB',(W,760),'#ffffff');d=ImageDraw.Draw(im);d.text((40,28),title,font=f(29,b=True),fill='#111827')
 xs=[100+i*(W-200)//(len(participants)-1) for i in range(len(participants))]
 for x,n in zip(xs,participants):box(d,(x-80,top-50,x+80,top+10),n,fill='#dbeafe',font_size=17);d.line((x,top+10,x,bottom),fill='#94a3b8',width=2)
 y=top+45
 for src,dst,text in messages:
  x1=xs[src];x2=xs[dst];d.line((x1,y,x2,y),fill='#2563eb',width=3);direction=1 if x2>x1 else -1;d.polygon([(x2,y),(x2-direction*14,y-8),(x2-direction*14,y+8)],fill='#2563eb');d.text((min(x1,x2)+12,y-27),text,font=f(15),fill='#0f172a');y+=55
 im.save(A/name)
sequence_img('lr02_taxigo_sequence.png','TaxiGo — последовательность создания и оплаты поездки',['Пассажир','Ride','Driver','Payment','Шлюз'],[(0,1,'POST /rides + key'),(1,2,'поиск водителя'),(2,1,'driver_id'),(1,0,'ride_id/status'),(1,3,'RideCompleted'),(3,4,'оплата по token'),(4,3,'paid / declined'),(3,1,'событие платежа')])
# Database flow and conceptual schema
nodes2={'api':((180,280),'Ride API\nвалидация','#dbeafe'),'model':((500,280),'Beanie Ride\nмодель документа','#fef3c7'),'mongo':((850,280),'MongoDB\nrides collection','#dcfce7'),'index':((1180,150),'Индексы\npassenger_id / key','#e0e7ff'),'log':((1180,410),'status_history\nвложенный массив','#fce7f3')}
diagram('lr03_taxigo_db_flow.png','ЛР №3 — подключение базы данных к TaxiGo',nodes2,[('api','model','create / read / update'),('model','mongo','Motor + Beanie'),('mongo','index','запросы'),('mongo','log','состояния')],(1500,600))
# Extra diagrams used to illustrate PZ #9 modular layout and PZ #12 Compose topology.
nodes3={'main':((180,300),'FastAPI app\nmain.py','#dbeafe'),'router':((500,170),'APIRouter\nroutes/events.py','#e0e7ff'),'model':((500,430),'Pydantic / Beanie\nmodels/events.py','#fef3c7'),'store':((850,300),'Repository adapter\ndatabase/store.py','#dcfce7'),'db':((1200,300),'MongoDB\nplanner.events','#cffafe')}
diagram('pz09_modules.png','ПЗ №9 — разделение приложения на модули',nodes3,[('main','router',''),('main','model',''),('router','store',''),('model','store',''),('store','db','')],(1500,650))
nodes4={'api':((350,240),'API container\nFastAPI :8080','#dbeafe'),'mongo':((1050,240),'Database container\nMongoDB :27017','#dcfce7'),'vol':((1050,520),'Named volume\nmongo_data','#fef3c7'),'host':((350,520),'Host browser\nlocalhost:8080','#e0e7ff')}
diagram('pz12_compose_topology.png','ПЗ №12 — топология Docker Compose',nodes4,[('host','api',''),('api','mongo',''),('mongo','vol','')],(1400,700))
print('Generated figures:',len(list(A.glob('*.png'))))
if r.returncode: raise SystemExit(r.returncode)
