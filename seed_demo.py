import json, secrets
from datetime import datetime
from app import init_db, conn, PRODUCTS
init_db()
customers=[
('Aarav Sharma','9876501001','Sample flat, VIP Road, Zirakpur','140603',[('potato',2),('tomato',2)]),
('Simran Kaur','9876501002','Sample apartment, Dhakoli, Zirakpur','140603',[('onion',1),('carrot',2)]),
('Rahul Verma','9876501003','Sample house, Patiala Road, Zirakpur','140603',[('cucumber',2),('okra',1)]),
('Mehak Gill','9876501004','Sample tower, Lohgarh, Zirakpur','140603',[('potato',1),('cauliflower',1)]),
('Karan Singh','9876501005','Sample home, Gazipur Road, Zirakpur','140603',[('tomato',3),('brinjal',1)]),
('Priya Mehta','9876501006','Sample society, Peer Muchalla, Zirakpur','140603',[('onion',2),('cabbage',1)]),
('Ankit Bansal','9876501007','Sample flat, Ambala Highway, Zirakpur','140603',[('carrot',2),('bottle-gourd',1)]),
('Jasleen Dhillon','9876501008','Sample home, Singhpura, Zirakpur','140603',[('potato',2),('cucumber',1)]),
('Rohan Malhotra','9876501009','Sample apartment, Airport Road, Zirakpur','140603',[('okra',2),('tomato',1)]),
('Navneet Kaur','9876501010','Sample house, Baltana, Zirakpur','140603',[('cauliflower',1),('onion',1)]),]
with conn() as c:
 if c.execute('SELECT COUNT(*) FROM orders').fetchone()[0]: print('Orders already exist; demo seed skipped.')
 else:
  for n,(name,phone,address,pin,spec) in enumerate(customers,1):
   items=[]; sub=0
   for pid,q in spec:
    p=next(p for p in PRODUCTS if p[0]==pid); line=p[3]*q; sub+=line; items.append({'name':p[1],'pack':p[2],'qty':q,'price':p[3],'line':line,'emoji':p[4]})
   delivery=0 if sub>=499 else 30
   c.execute('INSERT INTO orders(code,public_token,created,name,phone,address,pincode,note,items,subtotal,delivery,total,method,status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(f'PV-DEMO-{n:03d}',secrets.token_urlsafe(24),datetime.now().strftime('%Y-%m-%d %H:%M:%S'),name,phone,address,pin,'DEMO DATA — fictional customer',json.dumps(items,ensure_ascii=False),sub,delivery,sub+delivery,'COD',['New','Confirmed','Preparing','New','Ready'][n%5]))
  print('Inserted 10 fictional demo orders.')
