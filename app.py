import os, sqlite3, json, math, secrets, time, re, hashlib, hmac
from datetime import datetime, date, timedelta
from functools import wraps
from contextlib import contextmanager
from io import BytesIO
from urllib.parse import urlencode
import requests
import qrcode
from werkzeug.middleware.proxy_fix import ProxyFix
from flask import Flask, request, redirect, url_for, session, flash, render_template_string, send_file, abort

BASE=os.path.dirname(os.path.abspath(__file__)); DB=os.path.join(BASE,'pureveggies.db')
app=Flask(__name__)
app.secret_key=os.getenv('SECRET_KEY','dev-secret-change-before-deploy')
if os.getenv('APP_ENV','development').lower()=='production':
 if not os.getenv('SECRET_KEY') or len(os.getenv('SECRET_KEY',''))<32 or os.getenv('SECRET_KEY')=='dev-secret-change-before-deploy':
  raise RuntimeError('Production requires a unique SECRET_KEY of at least 32 characters.')
 if not os.getenv('ADMIN_PASSWORD') or os.getenv('ADMIN_PASSWORD')=='change-me-now':
  raise RuntimeError('Production requires a unique ADMIN_PASSWORD.')
 if os.getenv('COOKIE_SECURE','0')!='1':
  raise RuntimeError('Production requires COOKIE_SECURE=1 and HTTPS.')
if os.getenv('TRUST_PROXY','0')=='1':
 app.wsgi_app=ProxyFix(app.wsgi_app,x_for=1,x_proto=1,x_host=0,x_port=0)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE','0')=='1', PERMANENT_SESSION_LIFETIME=timedelta(hours=12), MAX_CONTENT_LENGTH=2*1024*1024)
PRODUCTS=[
 ('potato','Potato (Aloo)','2 kg',50,'🥔','fresh'),('onion','Onion (Pyaaz)','1 kg',40,'🧅','fresh'),('tomato','Tomato (Tamatar)','500 g',25,'🍅','fresh'),
 ('carrot','Carrot (Gajar)','500 g',30,'🥕','fresh'),('cauliflower','Cut Cauliflower','500 g',35,'🥦','fresh'),('cabbage','Cabbage (Patta Gobhi)','1 piece',30,'🥬','fresh'),
 ('okra','Lady Finger (Bhindi)','500 g',35,'🫛','fresh'),('brinjal','Brinjal (Baingan)','500 g',30,'🍆','fresh'),('bottle-gourd','Bottle Gourd (Lauki)','1 piece',35,'🥒','fresh'),('cucumber','Cucumber (Kheera)','500 g',25,'🥒','fresh'),
 ('capsicum','Green Capsicum (Shimla Mirch)','500 g',35,'🫑','fresh'),('broccoli','Broccoli','1 piece',60,'🥦','fresh'),('peeled-garlic','Peeled Garlic','200 g',65,'🧄','ready'),('peeled-onion','Peeled Onion','250 g',35,'🧅','ready'),('diced-onion','Diced Onion','250 g',35,'🧅','ready'),('grated-ginger','Grated Ginger','100 g',30,'🫚','ready'),('peas','Peas (Matar ke Dane)','500 g',36,'🟢','fresh')]
PM={p[0]:p for p in PRODUCTS}
PM.update({
 'deal-potato-clearance-1kg':('deal-potato-clearance-1kg','Potato Stock-Clearance Deal','1 kg limited-time deal',10,'🥔','fresh'),
 'deal-potato-bulk-5kg':('deal-potato-bulk-5kg','Potato Bulk Pack','5 kg bulk deal',100,'🥔','fresh'),
 'deal-tomato-bulk-5kg':('deal-tomato-bulk-5kg','Tomato Bulk Pack','5 kg bulk deal',200,'🍅','fresh')
})
STANDARD_BASKETS={
 'essential': {'name':'Main Essentials Basket','weight':'4 kg everyday staples','price':149,'emoji':'🥔','contents':'Potato (2 kg), onion (1 kg) and tomato (1 kg)'},
 'salad': {'name':'Fresh Salad Basket','weight':'Fresh salad vegetables','price':199,'emoji':'🥗','contents':'Cucumber (500 g), carrot (500 g), cabbage (1 piece) and tomato (500 g) — for fresh salads and sides'},
 'mix': {'name':'Everyday Mix Basket','weight':'Everyday + salad mix','price':299,'emoji':'🧺','contents':'Potato (2 kg), onion (1 kg), tomato (500 g), carrot (500 g), cauliflower (1 piece) and cucumber (500 g)'}
}
PM={p[0]:p for p in PRODUCTS}
PM.update({
 'deal-potato-clearance-1kg':('deal-potato-clearance-1kg','Potato Stock-Clearance Deal','1 kg limited-time deal',10,'🥔','fresh'),
 'deal-potato-bulk-5kg':('deal-potato-bulk-5kg','Potato Bulk Pack','5 kg bulk deal',100,'🥔','fresh'),
 'deal-tomato-bulk-5kg':('deal-tomato-bulk-5kg','Tomato Bulk Pack','5 kg bulk deal',200,'🍅','fresh')
})

CSS='''*{box-sizing:border-box}body{margin:0;background:#fafbf6;color:#243128;font:15px/1.5 system-ui,Arial}.top{background:#123d2b;color:white;text-align:center;padding:8px}.nav{max-width:1150px;margin:auto;padding:18px;display:flex;justify-content:space-between;align-items:center}.brand{font-size:24px;font-weight:850;color:#123d2b;text-decoration:none}.brand-logo{display:block;width:210px;height:auto;max-height:44px;object-fit:contain;object-position:left center}.nav a{color:#123d2b;text-decoration:none;margin-left:15px}.nav nav{display:flex;align-items:center;justify-content:flex-end;gap:7px;flex-wrap:wrap}.nav nav a{margin-left:0;font-size:13px}.wrap{max-width:1150px;margin:15px auto 60px;padding:0 18px}footer{text-align:center;background:#123d2b;color:#e6eee6;padding:25px}.hero{position:relative;isolation:isolate;overflow:hidden;background:linear-gradient(105deg,#f0f7e9 0%,#e5f0dc 52%,#d6e8ca 100%);border:1px solid #dce9d4;border-radius:28px;padding:54px 48px;display:flex;justify-content:space-between;align-items:center;min-height:390px;margin:15px 0 35px;box-shadow:0 18px 45px #244b2b12}.hero:before{content:"";position:absolute;z-index:-1;width:430px;height:430px;border-radius:50%;background:#ffffff55;right:10%;top:-190px;filter:blur(2px)}.hero-copy{max-width:490px;position:relative;z-index:2}.hero h1{font-size:clamp(42px,5vw,64px);letter-spacing:-2px;line-height:.99;color:#123d2b;margin:12px 0 18px}.hero p{max-width:430px;font-size:17px;color:#526b58}.hero-art{width:54%;max-width:610px;position:absolute;right:0;bottom:0;top:0;display:flex;align-items:center;justify-content:flex-end}.hero-art img{width:100%;height:100%;object-fit:cover;object-position:70% center;mix-blend-mode:multiply;mask-image:linear-gradient(90deg,transparent 0%,#000 23%);animation:heroDrift 8s ease-in-out infinite;transform-origin:65% 60%}.eyebrow{color:#28734d;font-size:11px;letter-spacing:1.5px;font-weight:800;text-transform:uppercase}h2{color:#123d2b}.btn{display:inline-block;border:0;background:#123d2b;color:white;text-decoration:none;padding:11px 18px;border-radius:999px;font-weight:750;cursor:pointer}.btn.alt{background:#e9f0e5;color:#123d2b}.products{display:grid;grid-template-columns:repeat(5,1fr);gap:13px}.product,.panel,.stat{background:white;border:1px solid #e4e9e0;border-radius:15px;padding:14px}.product{transition:transform .28s ease,box-shadow .28s ease,border-color .28s ease}.product:hover{transform:translateY(-7px);box-shadow:0 16px 32px #1c482018;border-color:#c8ddc2}.product .emoji{transition:transform .35s ease}.product:hover .emoji{transform:scale(1.055) rotate(-2deg)}.emoji{height:100px;background:#f1f6ed;border-radius:12px;display:grid;place-items:center;font-size:55px}.product h3{font-size:14px;margin:9px 0 0}.muted,small{color:#68766b}.prodrow{display:flex;align-items:center;justify-content:space-between;margin-top:10px}.qty{display:flex;gap:6px;align-items:center}.qty button{border:0;background:#edf4e9;border-radius:7px;width:32px;height:32px;color:#123d2b;font-weight:bold;cursor:pointer;font-size:18px}.qty button:active{transform:scale(.95)}.checkout{display:grid;grid-template-columns:.65fr 1.35fr;gap:24px;margin-top:35px;padding:24px;background:white;border:1px solid #e4e9e0;border-radius:18px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}label{display:block;font-size:13px;font-weight:700;margin:8px 0}input,textarea,select{width:100%;padding:10px;border:1px solid #dfe5dc;border-radius:8px;margin-top:5px;font:inherit}textarea{min-height:75px}.wide{grid-column:1/-1}.flash{padding:12px;background:#fff2d6;border-radius:9px;margin-bottom:14px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}.stat small{display:block}.stat b{display:block;color:#123d2b;font-size:25px}.head{display:flex;justify-content:space-between;align-items:center;gap:15px}.tablewrap{overflow:auto;border:1px solid #e4e9e0;border-radius:12px;background:white}table{border-collapse:collapse;width:100%;min-width:1000px;font-size:12px}th,td{text-align:left;padding:10px;border-bottom:1px solid #e8ece5;vertical-align:top}th{background:#eff5eb;color:#123d2b}td small{display:block}.inlineform select{font-size:11px;padding:5px;margin:2px}.inlineform button{font-size:11px;padding:6px 9px;border:0;border-radius:6px;background:#123d2b;color:white}.notice{background:#f0f5ec;padding:13px;border-radius:10px;margin-top:15px}.narrow{max-width:650px;margin:25px auto}.line{display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid #e7ece5}.cart-nav{display:inline-flex;align-items:center;gap:6px;padding:8px 13px;border-radius:999px;background:#eaf2e5;font-weight:800}.cart-count{display:inline-grid;place-items:center;min-width:22px;height:22px;border-radius:50%;background:#123d2b;color:white;font-size:12px;padding:0 5px}.cart-layout{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,.8fr);gap:20px;align-items:start}.cart-item{display:grid;grid-template-columns:64px 1fr auto;gap:13px;align-items:center;padding:15px 0;border-bottom:1px solid #e8ece5}.cart-thumb{width:64px;height:64px;border-radius:14px;background:#f0f6ec;display:grid;place-items:center;font-size:34px}.cart-summary{position:sticky;top:18px}.cart-empty{text-align:center;padding:55px 20px}.cart-item .qty{justify-content:flex-end}.cart-item button.remove{border:0;background:transparent;color:#a33;cursor:pointer;font-weight:700}.step-label{font-size:11px;letter-spacing:1.3px;text-transform:uppercase;color:#28734d;font-weight:800}@media(max-width:800px){.cart-layout{grid-template-columns:1fr}.cart-summary{position:static}}.qr{text-align:center;background:#eff5eb;padding:20px;border-radius:14px;margin:18px 0}.qr img{width:210px;height:210px;background:white;padding:7px}.route li{padding:12px;border-bottom:1px solid #e5e9e0}.sub-qty{border:0;background:#edf4e9;border-radius:7px;width:32px;height:32px;color:#123d2b;font-weight:bold;cursor:pointer;font-size:18px}.flash{color:#473400}@media(max-width:850px){.products{grid-template-columns:repeat(3,1fr)}.checkout{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}}@keyframes heroDrift{0%,100%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(-8px,-9px,0) scale(1.025)}}@keyframes softRise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:translateY(0)}}.reveal{opacity:0;transform:translateY(22px);transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.2,1)}.reveal.is-visible{opacity:1;transform:translateY(0)}.btn{transition:transform .2s ease,box-shadow .2s ease}.btn:hover{transform:translateY(-2px);box-shadow:0 8px 18px #123d2b30}.eyebrow{display:inline-block}@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;transition-duration:.01ms!important}.reveal{opacity:1;transform:none}}@media(max-width:550px){.nav{align-items:flex-start;flex-direction:column;gap:12px}.nav nav{justify-content:flex-start}.nav nav a{font-size:12px;padding:5px 7px}.products{grid-template-columns:repeat(2,1fr)}.hero{padding:28px 24px 205px;min-height:520px;align-items:flex-start}.hero h1{font-size:42px}.hero-art{width:100%;height:245px;top:auto;right:0;bottom:0}.hero-art img{mask-image:linear-gradient(180deg,transparent 0%,#000 18%);object-position:70% 58%}.grid{grid-template-columns:1fr}.wide{grid-column:auto}.head{align-items:flex-start;flex-direction:column}.wrap{padding:0 12px}}
/* Premium produce-store refinement */
:root{--pv-forest:#123d2b;--pv-leaf:#2d7650;--pv-cream:#f7f8f2;--pv-line:#e7ecdf;--pv-ink:#243128}
body{background:linear-gradient(180deg,#fbfcf8 0%,#f5f7f0 100%);color:var(--pv-ink)}
.nav{max-width:1320px;padding:16px 22px}.brand{letter-spacing:-.8px}.nav nav a{padding:9px 11px;border-radius:999px;transition:background .2s,color .2s}.nav nav a:hover{background:#edf4e9}.nav nav a.active{color:#236b45;background:#eaf3e5;font-weight:900;box-shadow:inset 0 -2px 0 #2d7650}.nav nav .cart-nav{background:#123d2b;color:#fff;padding:9px 15px}.nav nav .cart-nav .cart-count{background:#fff;color:#123d2b}.nav nav .cart-nav.active{background:#123d2b;color:#fff;box-shadow:0 0 0 2px #b8d4b5,0 5px 14px #123d2b20}
.wrap{max-width:1320px}.products{grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}.pv-product{padding:0;overflow:hidden;border-radius:20px;border-color:#e8ecdf;box-shadow:0 5px 18px #244b2b08}.pv-product-art{height:174px;position:relative;display:grid;place-items:center;background:#fafbf9}.pv-product-art:after{content:'';position:absolute;width:112px;height:22px;bottom:17px;border-radius:50%;background:#21452a16;filter:blur(10px)}.pv-product-art .emoji{height:auto;background:transparent;font-size:92px;filter:drop-shadow(0 12px 10px #1d392326);z-index:1}.pv-product-art .product-photo{position:relative;z-index:1;width:100%;height:100%;object-fit:contain;padding:8px 12px;filter:drop-shadow(0 12px 10px #1d392326);transition:transform .35s ease}.pv-product:hover .product-photo{transform:scale(1.07)}.pv-fresh-tag{position:absolute;top:12px;left:12px;background:#fff;color:#26724b;border:1px solid #e3eddf;border-radius:999px;padding:5px 9px;font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.5px}.pv-fav{position:absolute;right:12px;top:10px;width:32px;height:32px;border:1px solid #e6ecdf;background:#ffffffdd;border-radius:50%;font-size:19px;color:#55705b;cursor:pointer}.pv-product-info{padding:15px 16px 17px}.pv-product-category{font-size:9px;letter-spacing:1px;font-weight:850;color:#6a8b6d}.pv-product h3{font-size:16px;line-height:1.3;min-height:42px;margin:6px 0 3px;color:#213b2b}.pv-pack{font-size:12px}.pv-price{font-size:19px;color:#123d2b}.pv-unit{font-size:10px}.pv-add-btn{border:0;border-radius:999px;background:#123d2b;color:#fff;font-weight:750;padding:9px 13px;cursor:pointer;white-space:nowrap;box-shadow:0 4px 10px #123d2b20;transition:transform .2s,background .2s}.pv-add-btn:hover{background:#236746;transform:translateY(-2px)}.pv-add-btn span{font-size:16px;margin-left:3px}.pv-stepper{display:flex;align-items:center;gap:10px;background:#edf4e9;padding:4px;border-radius:999px;color:#123d2b}.pv-stepper button{border:0;background:#fff;border-radius:50%;width:30px;height:30px;font-size:17px;color:#123d2b;cursor:pointer}.pv-stepper b{min-width:14px;text-align:center}.pv-product .prodrow{margin-top:14px}.pv-product:hover{transform:translateY(-5px);box-shadow:0 16px 32px #1c482018}.cart-layout .panel{border-radius:20px;box-shadow:0 8px 28px #1c48200a}.cart-summary{border-color:#dce8d5}.cart-item{grid-template-columns:72px minmax(0,1fr) auto}.cart-thumb{width:72px;height:72px;font-size:40px}.cart-summary .btn{width:100%;text-align:center}.cart-empty{border:1px dashed #cdddc7;border-radius:20px;background:#fff}.hero{box-shadow:0 18px 45px #244b2b0c}
@media(max-width:1000px){.products{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:650px){.products{grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}.pv-product-art{height:135px}.pv-product-art .emoji{font-size:72px}.pv-product-info{padding:12px}.pv-product h3{font-size:14px;min-height:36px}.pv-add-btn{font-size:11px;padding:8px 10px}.pv-price{font-size:17px}.nav{padding:13px}.nav nav{gap:3px}.nav nav a{padding:7px 8px}}
'''

CSS += r"""
/* Kaptron Fresh premium homepage experience */
.pv-home{--pv-dark:#123d2b;--pv-mint:#eaf2e5;overflow:hidden}
.pv-home .hero{min-height:560px;margin:22px 0 26px;padding:72px 6.2%;border:1px solid #e3eadc;border-radius:34px;background:radial-gradient(ellipse at 78% 40%,#e0edcf 0%,transparent 43%),linear-gradient(115deg,#f5f8ef 0%,#edf4e6 52%,#dcebcf 100%);box-shadow:0 24px 70px #1b45210d}
.pv-home .hero:before{width:540px;height:540px;right:5%;top:-160px;background:#ffffff65;filter:blur(8px)}
.pv-home .hero-copy{max-width:520px;z-index:3}
.pv-home .hero h1{font-size:clamp(52px,6.4vw,86px);letter-spacing:-4.5px;line-height:.96;font-weight:760;margin:22px 0;color:#123d2b}
.pv-home .hero p{font-size:18px;line-height:1.7;max-width:440px;color:#5b6c5e}
.pv-home .hero .eyebrow{display:inline-flex;align-items:center;gap:9px;padding:8px 13px;border:1px solid #dce8d5;border-radius:999px;background:#ffffffa8;letter-spacing:1.25px}
.pv-home .hero .eyebrow:before{content:'';width:7px;height:7px;border-radius:50%;background:#4e9a61;box-shadow:0 0 0 4px #4e9a611b}
.pv-home .hero-art{width:58%;right:-1%;filter:drop-shadow(0 24px 35px #244b2b18);perspective:900px}
.pv-home .hero-art img{object-fit:contain;object-position: right center;mix-blend-mode:multiply;mask-image:linear-gradient(90deg,transparent 0%,#000 12%);animation:pvHeroFloat 9s ease-in-out infinite;will-change:transform;filter:drop-shadow(0 22px 25px #214a2b20)}
.pv-home .hero-actions{display:flex;align-items:center;gap:13px;flex-wrap:wrap;margin-top:27px}
.pv-home .hero-actions .btn{padding:14px 21px;font-size:14px;box-shadow:0 9px 22px #123d2b20}
.pv-home .hero-note{font-size:12px;color:#6b7d6d;margin-top:17px;display:flex;gap:8px;align-items:center}
.pv-home .hero-note span{color:#28734d;font-weight:800}
.pv-home .float-note{position:absolute;z-index:4;right:7%;bottom:12%;padding:13px 17px;border-radius:17px;background:#ffffffdf;border:1px solid #ffffff;box-shadow:0 14px 38px #183c251b;backdrop-filter:blur(14px);animation:pvFloat 5.5s ease-in-out infinite}
.pv-home .float-note b{display:block;color:#123d2b;font-size:13px}.pv-home .float-note small{font-size:11px}
.pv-home .trust-row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:0 0 76px}
.pv-home .trust-item{display:flex;align-items:center;gap:12px;padding:17px 18px;border:1px solid #e8ecdf;border-radius:18px;background:#ffffffb8;transition:transform .25s,border-color .25s,box-shadow .25s}
.pv-home .trust-item:hover{transform:translateY(-4px);border-color:#cbdcc3;box-shadow:0 12px 28px #1c48200b}
.pv-home .trust-icon{width:42px;height:42px;flex:0 0 42px;display:grid;place-items:center;border-radius:14px;background:#edf4e8;font-size:20px}
.pv-home .trust-item b{display:block;color:#234532;font-size:13px}.pv-home .trust-item small{font-size:11px}
.pv-home .section-intro{text-align:center;max-width:650px;margin:0 auto 28px}.pv-home .section-intro h2{font-size:clamp(30px,4vw,46px);letter-spacing:-1.7px;line-height:1.05;margin:12px 0}.pv-home .section-intro p{color:#68776a;line-height:1.7}
.pv-home .category-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:0 0 78px}
.pv-home .category-card{position:relative;min-height:245px;overflow:hidden;padding:30px;border-radius:25px;border:1px solid #e3eadf;background:linear-gradient(120deg,#eff5e9,#e4efdb);transition:transform .35s,box-shadow .35s}
.pv-home .category-card:nth-child(2){background:linear-gradient(120deg,#f6f1e6,#eee7d7)}
.pv-home .category-card:hover{transform:translateY(-6px);box-shadow:0 20px 45px #1d442014}
.pv-home .category-card h3{font-size:29px;letter-spacing:-1px;color:#123d2b;margin:10px 0 5px}.pv-home .category-card p{max-width:290px;color:#637365;font-size:13px;line-height:1.6}
.pv-home .category-card .cat-art{position:absolute;right:20px;bottom:-10px;font-size:118px;filter:drop-shadow(0 12px 12px #1d392322);transition:transform .5s cubic-bezier(.2,.8,.2,1)}
.pv-home .category-card:hover .cat-art{transform:translateY(-10px) rotate(-5deg) scale(1.05)}
.pv-home .category-card .btn{margin-top:13px;position:relative;z-index:2;font-size:12px;padding:10px 15px}
.pv-home #shop{scroll-margin-top:24px}.pv-home #shop .head{padding:0 0 12px}.pv-home #shop .head h2{font-size:clamp(30px,4vw,42px);letter-spacing:-1.5px;margin:8px 0}.pv-home #shop .head p{max-width:720px;line-height:1.65}
.pv-home .products{margin-top:18px}.pv-home .pv-product{transition:transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s,border-color .35s}.pv-home .pv-product-art{height:190px}.pv-home .pv-product-art .emoji{transition:transform .45s cubic-bezier(.2,.8,.2,1)}.pv-home .pv-product:hover .pv-product-art .emoji{transform:translateY(-7px) scale(1.09) rotate(-4deg)}
.pv-home .story-band{position:relative;display:grid;grid-template-columns:1.1fr .9fr;gap:30px;align-items:center;margin:78px 0;padding:45px 48px;border-radius:28px;background:#153f2d;color:#fff;overflow:hidden}
.pv-home .story-band:after{content:'🥬';position:absolute;right:7%;top:-38px;font-size:230px;opacity:.13;transform:rotate(-18deg);pointer-events:none}
.pv-home .story-band h2{color:#fff;font-size:clamp(30px,4vw,46px);letter-spacing:-1.8px;line-height:1.05;margin:12px 0}.pv-home .story-band p{max-width:510px;color:#d4e2d5;line-height:1.7}.pv-home .story-band .eyebrow{color:#b5d7b8}.pv-home .story-points{position:relative;z-index:1;display:grid;gap:11px}.pv-home .story-point{padding:14px 16px;border:1px solid #ffffff20;background:#ffffff0b;border-radius:15px;backdrop-filter:blur(10px)}.pv-home .story-point b{display:block;font-size:13px}.pv-home .story-point small{color:#c4d7c6}
.pv-home .bottom-cta{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:30px 34px;margin:0 0 35px;border:1px solid #e2eadc;border-radius:23px;background:linear-gradient(110deg,#f2f7ec,#e8f1e1)}.pv-home .bottom-cta h2{margin:0 0 5px;font-size:27px;letter-spacing:-1px}.pv-home .bottom-cta p{margin:0;color:#68776a;font-size:13px}
@keyframes pvHeroFloat{0%,100%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(-10px,-13px,0) scale(1.025)}}
@keyframes pvFloat{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-9px) rotate(.5deg)}}
@media(max-width:900px){.pv-home .hero{min-height:500px;padding:54px 36px}.pv-home .hero-art{width:56%;opacity:.88}.pv-home .trust-row{grid-template-columns:repeat(2,1fr);margin-bottom:58px}.pv-home .story-band{padding:34px;grid-template-columns:1fr 1fr}}
@media(max-width:650px){.pv-home .hero{min-height:590px;padding:34px 25px 250px;border-radius:25px}.pv-home .hero h1{font-size:51px;letter-spacing:-2.8px}.pv-home .hero p{font-size:15px;max-width:340px}.pv-home .hero-art{width:100%;height:290px;top:auto;bottom:0;right:0;opacity:1}.pv-home .hero-art img{mask-image:linear-gradient(180deg,transparent 0%,#000 12%);object-fit:contain;object-position:center bottom}.pv-home .float-note{right:5%;bottom:8%;padding:10px 13px}.pv-home .trust-row{gap:8px;margin-bottom:54px}.pv-home .trust-item{padding:12px 10px;gap:8px}.pv-home .trust-icon{width:34px;height:34px;flex-basis:34px;font-size:16px}.pv-home .trust-item b{font-size:11px}.pv-home .trust-item small{font-size:10px}.pv-home .category-grid{grid-template-columns:1fr;gap:12px;margin-bottom:55px}.pv-home .category-card{min-height:220px;padding:24px}.pv-home .category-card .cat-art{font-size:100px;right:15px}.pv-home .pv-product-art{height:145px}.pv-home .story-band{grid-template-columns:1fr;padding:28px 23px;margin:55px 0}.pv-home .story-band:after{font-size:150px;right:-8%;top:8%}.pv-home .bottom-cta{align-items:flex-start;flex-direction:column;padding:25px}.pv-home .hero-actions{margin-top:20px}}
@media(prefers-reduced-motion:reduce){.pv-home .hero-art img,.pv-home .float-note{animation:none!important}.pv-home .category-card,.pv-home .trust-item,.pv-home .pv-product{transition:none!important}}
"""

CSS += r'''
/* Home page: distinct landing experience and first-order offer */
.welcome-offer-section{display:grid;grid-template-columns:1.1fr .9fr;gap:28px;align-items:center;margin:42px 0;padding:clamp(26px,5vw,58px);border-radius:30px;background:radial-gradient(circle at 82% 20%,#ffffff30 0 12%,transparent 13%),linear-gradient(120deg,#123d2b,#246447 62%,#387a50);color:#fff;overflow:hidden;position:relative;box-shadow:0 24px 60px #123d2b24}
.welcome-offer-section:after{content:"";position:absolute;width:340px;height:340px;border:1px solid #ffffff22;border-radius:50%;right:28%;top:-230px;box-shadow:0 0 0 34px #ffffff0b,0 0 0 70px #ffffff08;pointer-events:none}
.welcome-offer-copy,.welcome-offer-form{position:relative;z-index:1}.welcome-offer-copy .eyebrow{color:#d6edc9}.welcome-offer-copy h2{font-size:clamp(36px,5vw,58px);line-height:1.02;letter-spacing:-1.8px;color:#fff;margin:13px 0}.welcome-offer-copy p{max-width:480px;color:#e0eee2;font-size:16px}.offer-perks{display:flex;gap:18px;flex-wrap:wrap;margin-top:24px;color:#e6f3e4;font-size:13px;font-weight:700}.welcome-offer-form{background:#fff;color:#243128;border-radius:22px;padding:27px;box-shadow:0 18px 45px #09241630}.welcome-offer-form h3{font-size:22px;color:#123d2b;margin:8px 0}.offer-stamp{width:76px;height:76px;border-radius:50%;display:grid;place-content:center;text-align:center;background:#eaf3e3;color:#123d2b;font-size:21px;font-weight:900;line-height:1}.offer-stamp small{font-size:10px;letter-spacing:2px}.offer-legal{display:block;margin-top:12px;line-height:1.45;color:#788178;font-size:11px}.category-grid{margin-bottom:28px}.nav nav a[href="/"]{font-weight:800}.nav nav a[href="/"],.nav nav a[href="/vegetables"],.nav nav a[href="/ready-to-cook"],.nav nav a[href="/subscriptions"],.nav nav a[href="/updates"]{white-space:nowrap}
@media(max-width:700px){.welcome-offer-section{grid-template-columns:1fr;padding:25px 20px;gap:22px;margin:28px 0}.welcome-offer-copy h2{font-size:40px}.welcome-offer-form{padding:21px}.offer-perks{gap:9px;flex-direction:column}}

/* Compact, instantly understandable weekly subscription promotion */
.pv-home .weekly-save-card{display:grid;grid-template-columns:1.1fr .9fr;gap:28px;align-items:center;margin:62px 0;padding:clamp(25px,4.5vw,48px);border-radius:26px;background:linear-gradient(115deg,#f0f6e9 0%,#e5efdc 58%,#dcebd5 100%);border:1px solid #dce8d5;position:relative;overflow:hidden}
.pv-home .weekly-save-card:after{content:'🥬';position:absolute;right:4%;top:-42px;font-size:170px;opacity:.09;transform:rotate(-18deg);pointer-events:none}
.pv-home .weekly-save-main,.pv-home .weekly-save-steps{position:relative;z-index:1}
.pv-home .weekly-save-kicker{display:inline-block;color:#36734c;font-size:10px;font-weight:900;letter-spacing:1.7px}
.pv-home .weekly-save-main h2{margin:10px 0 9px;color:#123d2b;font-size:clamp(29px,4vw,43px);line-height:1.06;letter-spacing:-1.5px}
.pv-home .weekly-save-main h2 em{font-style:normal;color:#54815b}
.pv-home .weekly-save-main p{margin:0 0 19px;color:#5e705f;font-size:14px}
.pv-home .weekly-save-link{display:inline-flex;align-items:center;gap:12px;padding:12px 17px;border-radius:999px;background:#123d2b;color:#fff;text-decoration:none;font-size:13px;font-weight:800;transition:transform .2s,background .2s}
.pv-home .weekly-save-link:hover{transform:translateY(-2px);background:#236544}
.pv-home .weekly-save-steps{display:grid;grid-template-columns:1fr;gap:9px}
.pv-home .weekly-save-steps>div{display:flex;align-items:center;gap:13px;padding:12px 15px;border:1px solid #d6e4d0;background:#ffffffb8;border-radius:13px}
.pv-home .weekly-save-steps span{display:grid;place-items:center;width:27px;height:27px;flex:0 0 27px;border-radius:50%;background:#e6f0df;color:#36734c;font-size:10px;font-weight:900}
.pv-home .weekly-save-steps b{color:#294d35;font-size:13px}
@media(max-width:650px){.pv-home .weekly-save-card{grid-template-columns:1fr;gap:19px;margin:42px 0;padding:23px 19px;border-radius:21px}.pv-home .weekly-save-card:after{font-size:110px;right:-5%;top:-15px}.pv-home .weekly-save-main h2{font-size:34px}.pv-home .weekly-save-steps{grid-template-columns:1fr 1fr 1fr;gap:6px}.pv-home .weekly-save-steps>div{display:flex;flex-direction:column;align-items:flex-start;gap:7px;padding:10px 8px}.pv-home .weekly-save-steps b{font-size:10px;line-height:1.25}}
'''

CSS += r'''
/* Realistic produce artwork */
.pv-home .category-card .cat-art-image{width:225px;height:185px;right:2px;bottom:-8px;object-fit:contain;filter:drop-shadow(0 15px 14px #1d392326);opacity:.98;pointer-events:none}
.pv-home .category-card .cat-art-fresh{object-position:68% center}
.pv-home .category-card .cat-art-ready{object-position:32% center;transform:scale(.94)}
.pv-home .category-card:hover .cat-art-image{transform:translateY(-9px) rotate(-2deg) scale(1.04)}
@media(max-width:650px){.pv-home .category-card .cat-art-image{width:190px;height:150px;right:-4px;bottom:-5px;opacity:.9}.pv-home .category-card p{max-width:245px}}
'''


CSS += r'''
/* Catalogue polish: clear product photography and permanently visible names */
.products{align-items:stretch;gap:20px}
.pv-product{display:flex;flex-direction:column;min-width:0;background:#fff;border:1px solid #e5eadf;border-radius:20px;overflow:hidden;box-shadow:0 7px 22px rgba(25,60,35,.055)}
.pv-product-art{height:auto;aspect-ratio:1/1;min-height:170px;max-height:230px;flex:0 0 auto;position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden;background:linear-gradient(145deg,#fbfcf8 0%,#f1f5eb 100%);padding:12px}
.pv-product-art:after{width:58%;height:13px;bottom:17px;filter:blur(9px);background:#213c241b}
.pv-product-art .product-photo{display:block;width:100%;height:100%;max-width:100%;max-height:100%;object-fit:contain;object-position:center;padding:8px;filter:drop-shadow(0 8px 8px rgba(28,55,30,.12));z-index:1}
.pv-product-info{display:flex;flex-direction:column;flex:1 1 auto;min-width:0;padding:15px 16px 16px;background:#fff}
.pv-product-category{display:block;font-size:10px;line-height:1.35;letter-spacing:1.1px;font-weight:850;color:#66836a;min-height:14px}
.pv-product h3{display:block!important;visibility:visible!important;opacity:1!important;color:#183d29;font-size:17px;line-height:1.3;font-weight:800;letter-spacing:-.25px;margin:7px 0 5px;min-height:0;height:auto;overflow:visible;white-space:normal;overflow-wrap:anywhere}
.pv-product .pv-pack{display:block;color:#68766b;font-size:12px;line-height:1.4;min-height:17px}
.pv-product .prodrow{margin-top:auto;padding-top:14px;gap:8px;align-items:center;flex-wrap:wrap}
.pv-product .pv-price{font-size:19px;font-weight:850;color:#123d2b;white-space:nowrap}
.pv-product .pv-add-btn{font-size:12px;padding:9px 12px}
.pv-product .pv-fresh-tag{z-index:2;top:10px;left:10px;padding:5px 8px;font-size:9px;background:#fffefaed}
.pv-product .pv-fav{z-index:3;top:9px;right:9px}
.pv-home .category-card{padding-right:36%;}
.pv-home .category-card>*:not(img){position:relative;z-index:2}
.pv-home .category-card h3{display:block;color:#123d2b;text-shadow:0 1px 0 #ffffff80}
.pv-home .category-card p{max-width:100%;}
.pv-home .category-card .cat-art-image{z-index:1;width:38%;height:82%;right:2%;bottom:5%;object-fit:contain;object-position:center;opacity:1;filter:drop-shadow(0 13px 13px rgba(26,55,31,.16));}
.pv-home .category-card .cat-art-ready{object-position:center;transform:none;}
.pv-home .category-card:hover .cat-art-image{transform:translateY(-5px) scale(1.035)}
@media(max-width:1000px){.products{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:650px){.products{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.pv-product-art{min-height:0;max-height:none;padding:7px;aspect-ratio:1/1}.pv-product-art .product-photo{padding:5px}.pv-product-info{padding:11px 11px 12px}.pv-product h3{font-size:14px;line-height:1.3;margin:6px 0 4px}.pv-product-category{font-size:8px;letter-spacing:.8px}.pv-product .pv-pack{font-size:11px}.pv-product .prodrow{padding-top:11px;gap:7px}.pv-product .pv-price{font-size:16px}.pv-product .pv-add-btn{font-size:10px;padding:8px 9px}.pv-home .category-card{padding:22px 22px 175px;min-height:0;}
.pv-home .category-card h3{font-size:25px;max-width:100%;}
.pv-home .category-card p{max-width:100%;font-size:13px;}
.pv-home .category-card .cat-art-image{width:78%;height:155px;right:4%;bottom:2px;object-fit:contain;object-position:right bottom;}
}
'''


CSS += r"""
/* Kaptron Fresh premium retail system — aligned to the supplied storefront reference */
:root{--pv-green:#2f7d4a;--pv-deep:#123d2b;--pv-ink:#1c2b22;--pv-muted:#667168;--pv-line:#e7ebe6;--pv-soft:#f5f7f3}
body{background:#fff;color:var(--pv-ink);font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;letter-spacing:-.01em}
.top{background:#123d2b;padding:7px 16px;font-size:12px;letter-spacing:.02em}
.nav{max-width:1500px;padding:17px 34px;border-bottom:1px solid var(--pv-line);gap:24px}
.brand{font-size:27px;letter-spacing:-1.2px;color:#123d2b}.brand-logo{display:block;width:210px;height:auto;max-height:44px;object-fit:contain;object-position:left center}
.nav nav{gap:24px}.nav nav a{font-size:14px;font-weight:650;color:#26342b;padding:8px 0;border-bottom:2px solid transparent}
.nav nav a.active{color:var(--pv-green);border-color:var(--pv-green)}
.nav nav .cart-nav{background:#123d2b;color:white;border:0;padding:11px 16px;border-radius:9px}
.wrap{max-width:1500px;padding:0 34px;margin:0 auto 64px}
.hero{border:0;border-radius:0;box-shadow:none;background:#f3f5ef;min-height:365px;margin:16px 0 24px;padding:48px 42px}
.hero h1{color:#17231c;font-size:clamp(38px,4vw,58px);letter-spacing:-2.4px;line-height:1.04;font-weight:800}
.hero p{font-size:17px;line-height:1.55;color:#4e5a52}
.hero-art{width:53%;right:0;top:0;bottom:0;align-items:stretch}
.hero-art img{object-fit:cover;object-position:center;mix-blend-mode:normal;mask-image:linear-gradient(90deg,transparent 0%,#000 14%);animation:none}
.hero .btn{border-radius:9px;background:#2f7d4a;padding:13px 21px}
.hero .btn.alt{background:transparent;border:1px solid #aeb8af;color:#1b2c21}
.eyebrow{letter-spacing:1.25px;color:#34764d}
h2{color:#17231c;letter-spacing:-.8px}
.products{grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.product{border:1px solid var(--pv-line);border-radius:12px;padding:0;overflow:hidden;box-shadow:none}
.product:hover{transform:translateY(-3px);box-shadow:0 12px 28px #102b1710}
.product .pv-product-art{height:220px;background:#fafbf9;position:relative;overflow:hidden}
.product .product-photo{width:100%;height:100%;object-fit:contain;padding:15px;background:#fafbf9}
.product .pv-product-info{padding:14px 15px 16px}
.pv-product-category{font-size:10px;letter-spacing:1px;color:#778179;font-weight:800}
.product h3{font-size:16px;font-weight:750;color:#17231c;margin:8px 0 3px}
.pv-price{font-size:18px;color:#15251b}
.pv-fresh-tag{background:#eef5e9;color:#287447;border:0;font-size:10px}
.pv-fav{background:white;border:1px solid #e5e9e4}
.pv-add-btn{background:#2f7d4a;border-radius:8px;padding:10px 13px;font-size:12px}
.pv-stepper{border:1px solid #dce5dc;border-radius:8px;padding:4px}
.pv-stepper .qty-btn{background:#f2f5f0}
.category-grid{gap:18px}
.category-card{border-radius:14px;border:1px solid var(--pv-line);box-shadow:none;background:#f5f7f2;padding:28px}
.category-card h3{font-size:27px;letter-spacing:-.8px}
.category-card .btn{border-radius:8px}
.pv-home .hero{min-height:365px}
.pv-home .hero-copy{max-width:540px}
.pv-home .hero-art img{object-fit:cover;object-position:center}
.pv-home-products{padding:16px 0 28px}
.pv-shelf-head{display:flex;align-items:end;justify-content:space-between;gap:20px;margin:12px 0 16px}
.pv-shelf-head h2{font-size:29px;margin:5px 0 1px}
.pv-shelf-head p{margin:0;color:#69736c}
.pv-view-all{color:#145d32;text-decoration:none;font-weight:750;font-size:14px}
.pv-shelf-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.pv-shelf-card{border:1px solid var(--pv-line);border-radius:13px;overflow:hidden;background:white;min-width:0}
.pv-shelf-photo{height:170px;background:#fafbf9;position:relative;padding:8px}
.pv-shelf-photo img{width:100%;height:100%;object-fit:contain}
.pv-shelf-tag{position:absolute;top:10px;left:10px;background:#edf5e8;color:#267143;border-radius:20px;padding:4px 8px;font-size:9px;font-weight:800;z-index:1}
.pv-shelf-info{padding:11px 12px 13px}
.pv-shelf-info h3{font-size:14px;margin:0 0 2px;color:#17231c}
.pv-shelf-info small{color:#707a72}
.pv-shelf-bottom{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:9px}
.pv-shelf-bottom>b{font-size:16px}
.pv-shelf-bottom .pv-add-btn{font-size:11px;padding:8px 9px;white-space:nowrap}
footer{margin-top:50px}
@media(max-width:1100px){.pv-shelf-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.nav{padding:14px 20px}.wrap{padding:0 20px}}
@media(max-width:760px){.nav{align-items:flex-start;flex-direction:column;gap:10px}.nav nav{width:100%;justify-content:flex-start;gap:15px;overflow-x:auto;flex-wrap:nowrap;padding-bottom:4px}.nav nav a{white-space:nowrap}.wrap{padding:0 14px}.hero{padding:30px 24px;min-height:520px;align-items:flex-start}.hero-copy{max-width:100%}.hero-art{top:auto;left:0;right:0;width:100%;height:235px;mask-image:none}.hero-art img{mask-image:linear-gradient(180deg,transparent 0%,#000 18%);object-position:center}.pv-home .hero{min-height:520px}.products{grid-template-columns:repeat(2,minmax(0,1fr))}.product .pv-product-art{height:170px}.pv-shelf-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.pv-shelf-photo{height:150px}.pv-shelf-head{align-items:flex-start}.pv-shelf-head h2{font-size:25px}.pv-shelf-bottom{align-items:flex-start;flex-direction:column}.category-card{min-height:320px}}
"""

CSS += r"""
/* 08 Dec full storefront refinement: clean retail hierarchy, consistent spacing and real product imagery */
:root{--pv-green:#2f7d4a;--pv-dark:#123d2b;--pv-ink:#17231c;--pv-muted:#68736b;--pv-border:#e6eae5;--pv-tint:#f5f7f3}
body{background:#fff;color:var(--pv-ink);font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;letter-spacing:0}
.top{background:var(--pv-dark);font-size:12px;padding:7px 16px}
.nav{max-width:1600px;width:100%;padding:14px clamp(18px,4vw,66px);min-height:68px;gap:28px;border-bottom:1px solid var(--pv-border);background:#fff}
.brand{display:flex;align-items:center;gap:8px;font-size:27px;letter-spacing:-1.3px;font-weight:850;color:#123d2b;white-space:nowrap}
.brand-leaf{display:inline-grid;place-items:center;width:31px;height:31px;color:#fff;background:linear-gradient(145deg,#8acb42,#2f7d4a);border-radius:10px 2px 10px 2px;font-size:19px;transform:rotate(-10deg)}
.nav nav{gap:clamp(12px,2vw,28px)}.nav nav a{font-size:13px;font-weight:650;color:#27332b;padding:9px 0;border-bottom:2px solid transparent}.nav nav a.active{color:var(--pv-green);border-color:var(--pv-green)}
.nav nav .cart-nav{background:#123d2b;color:#fff;border:0;border-radius:8px;padding:10px 15px}.cart-count{background:#fff;color:#123d2b}
.wrap{max-width:1600px;padding:0 clamp(18px,4vw,66px);margin:0 auto 60px}
.hero{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:center;min-height:370px;margin:0 0 22px;padding:44px clamp(24px,4vw,64px);border:0;border-radius:0;background:#f3f5ee;box-shadow:none}
.hero:before{display:none}.hero-copy{max-width:560px}.hero-kicker{display:inline-block;background:#e3efd9;color:#173f29;border-radius:99px;padding:7px 14px;font-size:13px;font-weight:700;letter-spacing:.01em}
.hero h1{max-width:570px;margin:16px 0 12px;color:#17231c;font-size:clamp(38px,4vw,60px);font-weight:820;letter-spacing:-2.2px;line-height:1.02;text-transform:none}
.hero p{max-width:500px;color:#4f5a52;font-size:17px;line-height:1.5;margin:0 0 19px}.hero-actions{display:flex;flex-wrap:wrap;gap:12px}.hero .btn{background:#2f7d4a;border-radius:999px;padding:13px 22px;font-size:14px}.hero .btn.alt{background:transparent;border:1px solid #b9c2b9;color:#1b2c21}.hero-benefits{display:flex;flex-wrap:wrap;gap:24px;margin-top:23px;color:#25392b;font-size:13px;font-weight:600}.hero-art{position:absolute;width:53%;right:0;top:0;bottom:0;display:flex;align-items:stretch;justify-content:flex-end}.hero-art img{width:100%;height:100%;object-fit:cover;object-position:center;mask-image:linear-gradient(90deg,transparent 0%,#000 13%);mix-blend-mode:normal;animation:none}
.trust-row{display:none}.pv-category-strip{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:12px;margin:20px 0 34px}.pv-category-tile{min-width:0;min-height:122px;padding:9px 8px 11px;border:1px solid transparent;border-radius:16px;background:#f5f6f3;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;text-decoration:none;color:#18231c;transition:border-color .18s,background .18s,transform .18s}.pv-category-tile:hover{border-color:#b7d2ad;background:#f1f7ed;transform:translateY(-2px)}.pv-category-tile.selected{border-color:#2f8746;background:#f0f7eb}.pv-category-tile img{width:100%;height:75px;object-fit:contain}.pv-category-tile b{font-size:12px;font-weight:700;text-align:center;line-height:1.2}
.pv-home-products{padding:0 0 28px}.pv-shelf-head{display:flex;align-items:end;justify-content:space-between;gap:20px;margin:0 0 15px}.pv-shelf-head h2{font-size:29px;font-weight:800;letter-spacing:-.8px;margin:3px 0}.pv-shelf-head p{font-size:14px;margin:0;color:#68736b}.pv-view-all{color:#145d32;text-decoration:none;font-weight:750;font-size:14px}
.pv-shelf-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}.pv-shelf-card{min-width:0;background:#fff;border:1px solid #e5e9e4;border-radius:14px;overflow:hidden;transition:box-shadow .18s,border-color .18s}.pv-shelf-card:hover{box-shadow:0 10px 24px #18382012;border-color:#d5dfd4}.pv-shelf-photo{height:176px;padding:8px;background:#fff}.pv-shelf-photo img{width:100%;height:100%;object-fit:contain}.pv-shelf-info{padding:10px 12px 13px}.pv-shelf-info h3{font-size:14px;font-weight:750;color:#17231c}.pv-shelf-info small{font-size:12px;color:#69736b}.pv-shelf-bottom{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:10px}.pv-shelf-bottom>b{font-size:16px;color:#17231c}.pv-shelf-bottom .pv-add-btn{background:#2f7d4a;border-radius:8px;font-size:11px;padding:8px 10px}
.products{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}.pv-product{padding:0;overflow:hidden;border:1px solid #e5e9e4;border-radius:14px;background:#fff;box-shadow:none}.pv-product:hover{transform:translateY(-3px);box-shadow:0 12px 26px #17391c12;border-color:#d7e2d5}.pv-product-art{height:220px;background:#fff;position:relative}.pv-product-art .product-photo{width:100%;height:100%;padding:12px;object-fit:contain;filter:none}.pv-product-info{padding:13px 15px 15px}.pv-product h3{min-height:0;margin:6px 0 3px;color:#17231c;font-size:15px;font-weight:750}.pv-product-category{color:#748078;font-size:9px;letter-spacing:.8px}.pv-pack{font-size:12px;color:#69736b}.pv-price{color:#17231c;font-size:18px}.pv-add-btn{background:#2f7d4a;border-radius:8px;box-shadow:none;padding:9px 12px;font-size:12px}.pv-fresh-tag{background:#edf5e8;color:#287447;border:0}.pv-fav{border-color:#e5e9e4;color:#24352a}
.panel,.checkout,.cart-layout .panel,.stat{border:1px solid #e5e9e4;border-radius:14px;box-shadow:none}.cart-summary{top:16px}.cart-empty{background:#fafbf9;border:1px dashed #d7dfd6}.category-card{border-radius:14px;box-shadow:none}.section-intro h2{font-size:32px;letter-spacing:-1px}.welcome-offer-section,.weekly-save-card,.bottom-cta{border-radius:14px;box-shadow:none}
footer{background:#123d2b;color:#e6eee6;margin-top:48px;padding:30px 18px}
@media(max-width:1150px){.pv-category-strip{grid-template-columns:repeat(4,minmax(0,1fr))}.pv-shelf-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:760px){.nav{align-items:flex-start;flex-direction:column;gap:10px;padding:13px 16px}.nav nav{width:100%;justify-content:flex-start;gap:16px;overflow-x:auto;flex-wrap:nowrap;padding-bottom:4px}.nav nav a{white-space:nowrap}.wrap{padding:0 14px}.hero{min-height:520px;padding:27px 22px 245px;align-items:flex-start}.hero h1{font-size:39px;letter-spacing:-1.5px}.hero p{font-size:15px}.hero-art{top:auto;left:0;right:0;bottom:0;width:100%;height:245px}.hero-art img{mask-image:linear-gradient(180deg,transparent 0%,#000 16%);object-position:center}.hero-benefits{gap:10px 16px;font-size:11px;margin-top:15px}.pv-category-strip{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:16px 0 26px}.pv-category-tile{min-height:108px;padding:7px 5px}.pv-category-tile img{height:66px}.pv-category-tile b{font-size:10px}.pv-shelf-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.pv-shelf-photo{height:145px}.pv-shelf-info{padding:9px}.pv-shelf-bottom{align-items:flex-start;flex-direction:column}.pv-shelf-bottom .pv-add-btn{width:100%}.products{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.pv-product-art{height:155px}.pv-product-info{padding:10px}.pv-product .prodrow{align-items:flex-start;flex-direction:column;gap:9px}.pv-product .pv-add-btn{width:100%}.pv-product .pv-price{font-size:16px}.pv-shelf-head h2{font-size:24px}.pv-shelf-head{align-items:flex-start}.hero .btn{font-size:12px;padding:11px 14px}}
@media(prefers-reduced-motion:reduce){.pv-category-tile,.pv-shelf-card,.pv-product{transition:none}}

"""

CSS += r'''
/* PUREVEGGIES HOME PAGE CONTENT UPDATE */
.pv-home .hero p{font-size:17px;line-height:1.45}
.pv-home .hero-benefits{gap:25px;margin-top:21px}
.pv-home .pv-category-section{margin:18px 0 34px}
.pv-home .pv-category-heading{display:flex;align-items:end;justify-content:space-between;gap:15px;margin:0 0 13px}
.pv-home .pv-category-heading .eyebrow{font-size:10px;letter-spacing:1.2px;color:#39744b;font-weight:850}
.pv-home .pv-category-heading h2{font-size:24px;line-height:1.2;margin:4px 0 0;color:#17231c;letter-spacing:-.6px}
.pv-home .pv-category-strip{margin:0;grid-template-columns:repeat(8,minmax(0,1fr));gap:12px}
.pv-home .pv-category-tile{min-height:126px}
.pv-home .pv-category-tile img{height:82px}
@media(max-width:1150px){.pv-home .pv-category-strip{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:760px){.pv-home .pv-category-strip{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.pv-home .pv-category-tile{min-height:105px}.pv-home .pv-category-tile img{height:65px}.pv-home .pv-category-heading h2{font-size:21px}}
@media(max-width:420px){.pv-home .pv-category-strip{grid-template-columns:repeat(2,minmax(0,1fr))}}
'''

CSS += r'''
/* FINAL REFERENCE-MATCHED RETAIL LAYOUT - overrides earlier experiments */
:root{--pv-green:#086331;--pv-dark:#123d2b;--pv-ink:#151d18;--pv-muted:#68716b;--pv-line:#e6e9e5}
html,body{background:#fff;color:var(--pv-ink)}
.top{display:none}
.nav{width:100%;max-width:1800px;min-height:68px;margin:0 auto;padding:10px clamp(28px,4vw,70px);display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:28px;border:0;border-bottom:1px solid #eceeeb;background:#fff}
.brand{font-size:28px;font-weight:850;letter-spacing:-1.35px;color:#123d2b;gap:9px}
.brand-leaf{position:relative;width:35px;height:31px;flex:0 0 35px;background:transparent;border-radius:0;transform:none;font-size:0}
.brand-leaf:before,.brand-leaf:after{content:"";position:absolute;width:17px;height:25px;top:1px;background:#16823d;border-radius:100% 0 100% 0;transform:rotate(-35deg)}
.brand-leaf:before{left:1px;background:#6cac37}.brand-leaf:after{right:1px;transform:scaleX(-1) rotate(-35deg);background:#2f7d4a}
.nav nav{display:flex;align-items:center;justify-content:flex-end;gap:clamp(15px,2vw,32px);flex-wrap:nowrap}
.nav nav a{margin:0;padding:9px 0;color:#202922;font-size:14px;font-weight:650;white-space:nowrap;border-bottom:2px solid transparent}
.nav nav a.active{color:#086331;border-color:#086331}
.nav nav .cart-nav{background:#075f31;color:#fff;border:0;border-radius:9px;padding:10px 15px}
.cart-count{background:#fff;color:#075f31}
.wrap{width:100%;max-width:1800px;margin:0 auto 55px;padding:0 clamp(28px,4vw,70px)}
.pv-home .hero,body .hero{border:0;border-radius:0;box-shadow:none;background:#f3f5ed;min-height:370px;height:370px;margin:0 0 20px;padding:38px clamp(28px,4vw,68px);display:flex;align-items:center;overflow:hidden}
.pv-home .hero:before,body .hero:before{display:none}
.pv-home .hero-copy{width:51%;max-width:660px;flex:0 0 51%;z-index:2}
.pv-home .hero-kicker{display:inline-block;background:#e2efd7;color:#173f29;border-radius:999px;padding:7px 14px;font-size:13px;font-weight:700;letter-spacing:0}
.pv-home .hero h1{width:100%;max-width:650px;margin:16px 0 10px;color:#151d18;font-size:clamp(38px,3.2vw,54px);font-weight:820;letter-spacing:-2px;line-height:1.04}
.pv-home .hero p{max-width:570px;margin:0 0 18px;color:#4f5a52;font-size:17px;line-height:1.45}
.pv-home .hero-actions{display:flex;gap:14px;flex-wrap:wrap;margin-top:0}
.pv-home .hero .btn{padding:13px 22px;border-radius:999px;background:#086331;font-size:14px;box-shadow:none}
.pv-home .hero .btn.alt{background:transparent;border:1px solid #bcc5bb;color:#17231c}
.pv-home .hero-benefits{display:flex;gap:22px;flex-wrap:wrap;margin-top:21px;font-size:13px;color:#26372c}
.pv-home .hero-art{position:absolute;right:0;top:0;bottom:0;width:53%;height:100%;max-width:none;display:block;overflow:hidden}
.pv-home .hero-art img{width:100%;height:100%;display:block;object-fit:cover;object-position:center 54%;mask-image:linear-gradient(90deg,transparent 0%,#000 10%);mix-blend-mode:normal;animation:none;transform:none}
.pv-home .pv-category-strip{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:14px;margin:20px 0 35px}
.pv-home .pv-category-tile{min-width:0;min-height:125px;padding:8px 7px 10px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;background:#f5f6f3;border:1px solid transparent;border-radius:15px;color:#17231c;text-decoration:none}
.pv-home .pv-category-tile.selected{background:#f0f7eb;border:1px solid #287b45}
.pv-home .pv-category-tile img{width:100%;height:82px;object-fit:contain}
.pv-home .pv-category-tile b{font-size:12px;font-weight:700;line-height:1.2;text-align:center}
.pv-home .pv-home-products{padding:0 0 28px;margin:0}
.pv-home .pv-shelf-head{display:flex;align-items:end;justify-content:space-between;gap:20px;margin:0 0 15px}
.pv-home .pv-shelf-head .eyebrow{display:none}
.pv-home .pv-shelf-head h2{margin:0 0 2px;font-size:29px;line-height:1.2;font-weight:800;letter-spacing:-.8px;color:#151d18}
.pv-home .pv-shelf-head p{margin:0;color:#66716a;font-size:14px}
.pv-home .pv-view-all{color:#145d32;font-size:14px;font-weight:750;text-decoration:none}
.pv-home .pv-shelf-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.pv-home .pv-shelf-card{min-width:0;background:#fff;border:1px solid #e5e8e5;border-radius:15px;overflow:hidden;box-shadow:none;transition:border-color .18s,box-shadow .18s}
.pv-home .pv-shelf-card:hover{border-color:#cbd9ca;box-shadow:0 8px 20px #1b3b2010}
.pv-home .pv-shelf-photo{height:190px;padding:7px 10px;background:#fff;position:relative}
.pv-home .pv-shelf-photo img{width:100%;height:100%;object-fit:contain;display:block}
.pv-home .pv-shelf-tag{position:absolute;top:10px;left:10px;background:#eaf4e5;color:#287447;border-radius:999px;padding:4px 8px;font-size:9px;font-weight:800;letter-spacing:.3px}
.pv-home .pv-shelf-info{padding:10px 13px 13px}
.pv-home .pv-shelf-info h3{margin:0 0 2px;color:#17231c;font-size:14px;font-weight:750;line-height:1.3}
.pv-home .pv-shelf-info small{color:#69736b;font-size:12px}
.pv-home .pv-shelf-bottom{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:8px}
.pv-home .pv-shelf-bottom>b{font-size:16px;color:#17231c}
.pv-home .pv-shelf-bottom .pv-add-btn{padding:9px 11px;background:#086331;color:#fff;border-radius:9px;font-size:11px;white-space:nowrap;box-shadow:none}
.pv-home .welcome-offer-section{margin-top:42px}
@media(max-width:1100px){.nav{gap:16px}.nav nav{gap:14px}.nav nav a{font-size:12px}.pv-home .pv-shelf-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.pv-home .hero{height:350px;min-height:350px}.pv-home .hero h1{font-size:clamp(36px,4vw,48px)}}
@media(max-width:760px){.nav{align-items:flex-start;flex-direction:column;gap:8px;padding:12px 18px}.nav nav{width:100%;justify-content:flex-start;gap:17px;overflow-x:auto;flex-wrap:nowrap}.nav nav a{font-size:12px}.wrap{padding:0 16px}.pv-home .hero{height:auto;min-height:540px;padding:27px 22px 245px;align-items:flex-start;margin-bottom:16px}.pv-home .hero-copy{width:100%;max-width:100%;flex:0 0 100%}.pv-home .hero h1{font-size:39px;letter-spacing:-1.5px;max-width:520px}.pv-home .hero p{font-size:15px}.pv-home .hero-art{top:auto;left:0;right:0;bottom:0;width:100%;height:245px}.pv-home .hero-art img{mask-image:linear-gradient(180deg,transparent 0%,#000 15%);object-position:center 55%}.pv-home .hero-benefits{gap:9px 15px;font-size:11px}.pv-home .pv-category-strip{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:15px 0 25px}.pv-home .pv-category-tile{min-height:106px;padding:7px 4px}.pv-home .pv-category-tile img{height:65px}.pv-home .pv-category-tile b{font-size:10px}.pv-home .pv-shelf-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.pv-home .pv-shelf-photo{height:145px}.pv-home .pv-shelf-info{padding:9px}.pv-home .pv-shelf-bottom{align-items:flex-start;flex-direction:column;gap:8px}.pv-home .pv-shelf-bottom .pv-add-btn{width:100%}.pv-home .pv-shelf-head h2{font-size:24px}.pv-home .pv-shelf-head{align-items:flex-start}}
@media(prefers-reduced-motion:reduce){.pv-home .hero-art img{animation:none!important}}

'''
CSS += r'''
/* Reference-style retail header: primary links left, delivery/search/account/cart right */
.pv-retail-header{max-width:1540px;margin:0 auto;min-height:78px;padding:12px 42px;display:flex;align-items:center;gap:0;border-bottom:1px solid #e9ece8;background:#fff;position:relative;z-index:100}
.pv-retail-header .brand{flex:0 0 auto;font-size:28px;white-space:nowrap;margin-right:68px;letter-spacing:-1.2px}
.pv-primary-nav{display:flex;align-items:center;gap:34px;white-space:nowrap}
.pv-nav-link{display:inline-flex;align-items:center;gap:7px;text-decoration:none;color:#17231c;font-size:15px;font-weight:650;padding:10px 0;border:0;background:none;white-space:nowrap}
.pv-nav-link:hover,.pv-nav-link.active{color:#2f7d4a}
.pv-shop-menu{position:relative}
.pv-chevron{font-size:17px;line-height:1;color:#506257}
.pv-shop-dropdown{display:none;position:absolute;top:calc(100% + 13px);left:-17px;min-width:205px;background:#fff;border:1px solid #e6ebe5;border-radius:12px;box-shadow:0 14px 32px #142d1b18;padding:8px;z-index:300}
.pv-shop-menu:hover .pv-shop-dropdown,.pv-shop-menu:focus-within .pv-shop-dropdown,.pv-shop-menu.open .pv-shop-dropdown{display:block}
.pv-shop-dropdown a{display:block;padding:11px 12px;text-decoration:none;color:#24352a;font-size:14px;border-radius:8px}
.pv-shop-dropdown a:hover{background:#f1f6ee;color:#2f7d4a}
.pv-header-spacer{flex:1 1 auto;min-width:30px}
.pv-delivery{display:flex;align-items:center;gap:10px;background:#f7f8f6;border:1px solid #e8ece7;border-radius:12px;padding:8px 13px;margin-right:32px;text-align:left;white-space:nowrap;color:#17231c;cursor:pointer}
.pv-delivery small{display:block;color:#68766b;font-size:10px;line-height:1.2}.pv-delivery b{font-size:13px;font-weight:750}.pv-pin{font-size:22px;color:#2f7d4a}
.pv-header-search{display:none;align-items:center;border:1px solid #dce4dc;border-radius:24px;padding:3px 5px 3px 13px;margin-right:14px;background:#fff}.pv-header-search.open{display:flex}.pv-header-search input{border:0!important;outline:0;width:165px;padding:7px 2px!important;margin:0!important;font-size:13px}.pv-header-search button{border:0;background:#2f7d4a;color:white;border-radius:50%;width:30px;height:30px;font-size:18px}
.pv-icon-button,.pv-login-button{border:0;background:transparent;color:#17231c;cursor:pointer;display:flex;align-items:center;justify-content:center;margin:0 13px;font-size:27px;line-height:1;white-space:nowrap}.pv-login-button{font-size:14px;gap:7px;margin:0 18px}.pv-user-icon{font-size:25px}.pv-cart-button{display:inline-flex;align-items:center;gap:7px;background:#2f7d4a;color:white;text-decoration:none;padding:11px 14px;border-radius:10px;font-size:14px;font-weight:750;white-space:nowrap}.pv-cart-button .cart-count{background:#fff;color:#2f7d4a}.pv-login-overlay{display:none;position:fixed;inset:0;background:#10291d99;z-index:1000;align-items:center;justify-content:center;padding:20px}.pv-login-overlay.open{display:flex}.pv-login-panel{background:white;border-radius:18px;padding:30px;width:min(100%,390px);position:relative;box-shadow:0 25px 80px #0003}.pv-login-panel h2{font-size:28px;margin:8px 0}.pv-login-panel label{margin-top:18px}.pv-login-panel .btn{width:100%;margin-top:14px}.pv-login-panel small{display:block;margin-top:12px}.pv-login-close{position:absolute;right:15px;top:12px;border:0;background:#f0f4ee;border-radius:50%;width:32px;height:32px;font-size:21px;cursor:pointer}
@media(max-width:1150px){.pv-retail-header{padding:12px 22px}.pv-retail-header .brand{margin-right:35px}.pv-primary-nav{gap:22px}.pv-delivery{margin-right:15px}.pv-icon-button{margin:0 8px}.pv-login-button{margin:0 10px}}
@media(max-width:900px){.pv-retail-header{flex-wrap:wrap;gap:10px;padding:12px 18px}.pv-retail-header .brand{margin-right:auto}.pv-header-spacer{display:none}.pv-primary-nav{order:3;width:100%;justify-content:flex-start;gap:26px;overflow:visible}.pv-delivery{margin:0 8px 0 auto}.pv-icon-button,.pv-login-button{margin:0 5px}.pv-header-search{position:absolute;right:150px;top:66px;z-index:150}}
@media(max-width:560px){.pv-retail-header{padding:11px 13px;min-height:auto}.pv-retail-header .brand{font-size:23px}.pv-delivery{order:4;width:100%;margin:2px 0 0;padding:7px 10px}.pv-primary-nav{gap:19px;overflow-x:auto;order:5;padding:3px 0 7px}.pv-nav-link{font-size:13px}.pv-login-text{display:none}.pv-login-button{margin:0 4px}.pv-icon-button{margin:0 4px}.pv-cart-button{padding:9px 10px}.pv-cart-button span{display:none}.pv-header-search{right:105px;top:54px}.pv-header-search input{width:130px}}
/* Prominent homepage benefit cards: visible, readable and treated as key trust signals */
.pv-home .trust-row{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin:22px 0 34px;padding:0}
.pv-home .trust-item{min-height:142px;display:flex;align-items:center;gap:16px;padding:22px 20px;border:1px solid #e2e9df;border-radius:16px;background:#fff;box-shadow:0 5px 18px rgba(28,62,35,.055);transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}
.pv-home .trust-item:hover{transform:translateY(-3px);border-color:#bfd4b9;box-shadow:0 12px 26px rgba(28,62,35,.09)}
.pv-home .trust-icon{width:58px;height:58px;flex:0 0 58px;display:grid;place-items:center;border-radius:16px;background:#edf5e8;color:#175b35;font-size:28px}
.pv-home .trust-item b{display:block;color:#173f29;font-size:16px;line-height:1.3;font-weight:800;margin-bottom:6px}
.pv-home .trust-item small{display:block;color:#657168;font-size:13px;line-height:1.45}
@media(max-width:1050px){.pv-home .trust-row{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.pv-home .trust-item{min-height:126px}}
@media(max-width:560px){.pv-home .trust-row{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin:16px 0 26px}.pv-home .trust-item{min-height:132px;align-items:flex-start;flex-direction:column;gap:10px;padding:14px 13px;border-radius:13px}.pv-home .trust-icon{width:44px;height:44px;flex-basis:44px;border-radius:12px;font-size:22px}.pv-home .trust-item b{font-size:13px;margin-bottom:3px}.pv-home .trust-item small{font-size:11px}}

/* 8 Dec product image correction */
.pv-product-art{height:238px!important;background:#fff!important;overflow:hidden}
.pv-product-art .product-photo{width:100%!important;height:100%!important;object-fit:contain!important;padding:0!important;transform:scale(1.08);filter:none!important}
.pv-product:hover .product-photo{transform:scale(1.15)}
.pv-shelf-photo{height:210px!important;background:#fff!important;overflow:hidden}
.pv-shelf-photo img{width:100%!important;height:100%!important;object-fit:contain!important;padding:0!important;transform:scale(1.08)}
@media(max-width:760px){.pv-product-art{height:175px!important}.pv-shelf-photo{height:160px!important}}

/* Product image framing: larger produce, clean studio crop, consistent image area */
.pv-product-art{height:238px!important;background:#fff!important;overflow:hidden}
.pv-product-art .product-photo{width:100%!important;height:100%!important;object-fit:contain!important;padding:0!important;transform:scale(1.08);filter:none!important}
.pv-product:hover .product-photo{transform:scale(1.15)}
.pv-shelf-photo{height:210px!important;background:#fff!important;overflow:hidden}
.pv-shelf-photo img{width:100%!important;height:100%!important;object-fit:contain!important;padding:0!important;transform:scale(1.08)}
@media(max-width:760px){.pv-product-art{height:175px!important}.pv-shelf-photo{height:160px!important}}


'''
CSS += r'''
/* Kaptron Fresh wordmark visibility — consistent across all storefront pages */
.brand{display:flex;align-items:center;flex:0 0 auto;min-width:max-content}
.brand .brand-logo,.brand-logo{
  display:block!important;
  width:clamp(230px,19vw,270px)!important;
  height:auto!important;
  max-height:58px!important;
  min-height:0!important;
  object-fit:contain!important;
  object-position:left center!important;
  flex:0 0 auto!important;
  opacity:1!important;
  visibility:visible!important;
}
@media(max-width:760px){
  .brand .brand-logo,.brand-logo{width:clamp(190px,48vw,225px)!important;max-height:49px!important}
}
@media(max-width:420px){
  .brand .brand-logo,.brand-logo{width:184px!important;max-height:42px!important}
}
'''


CSS += r'''
/* KAPTRON FRESH — shared page shell aligned with the homepage */
html{background:#fafbf6}
body{background:#fafbf6!important;color:#1c2b22!important;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Arial,sans-serif!important;font-size:15px;line-height:1.55}
/* Delivery announcement: visibly prominent on desktop, still compact on mobile */
.top{display:flex!important;align-items:center!important;justify-content:center!important;width:100%!important;box-sizing:border-box!important;background:#123d2b!important;color:#fff!important;text-align:center!important;padding:11px 18px!important;font-size:clamp(15px,1.15vw,18px)!important;line-height:1.3!important;font-weight:850!important;letter-spacing:.015em!important;min-height:46px!important;white-space:normal!important}
@media(max-width:600px){.top{font-size:14px!important;line-height:1.35!important;padding:9px 12px!important;min-height:40px!important}}
.pv-retail-header{width:100%!important;max-width:1800px!important;min-height:74px!important;margin:0 auto!important;padding:10px clamp(24px,4vw,70px)!important;display:flex!important;align-items:center!important;gap:0!important;background:#fafbf6!important;border-bottom:1px solid #e6ebe3!important;box-shadow:none!important}
.pv-retail-header .brand{margin:0 clamp(28px,4vw,72px) 0 0!important;min-width:max-content!important}
.pv-primary-nav{display:flex!important;align-items:center!important;gap:clamp(18px,2.1vw,34px)!important;white-space:nowrap!important}
.pv-nav-link{font-family:inherit!important;font-size:14px!important;font-weight:650!important;color:#214332!important;padding:10px 0!important}
.pv-header-spacer{flex:1 1 auto!important;min-width:18px!important}
.pv-delivery{margin-right:14px!important;background:#fff!important;border:1px solid #dfe7dc!important;border-radius:999px!important;padding:8px 13px!important}
.pv-header-search{display:flex!important;align-items:center!important;border-radius:999px!important;overflow:hidden!important;background:#fff!important;border:1px solid #dfe7dc!important;min-width:180px!important}.pv-header-search input{width:165px!important;padding:7px 10px!important;font-size:13px!important}.pv-header-search button{display:none!important}.pv-icon-button{display:none!important}
.pv-header-search input{border:0!important;background:transparent!important;margin:0!important;min-width:0!important}
.pv-login-button,.pv-cart-button{border-radius:999px!important;font-family:inherit!important}
.pv-cart-button{background:#123d2b!important;color:#fff!important}
.wrap{width:100%!important;max-width:1800px!important;margin:0 auto 60px!important;padding:0 clamp(24px,4vw,70px)!important}
footer{background:#123d2b!important;color:#e7eee7!important;font-family:inherit!important}
footer a{color:#e7eee7!important}
h1,h2,h3,h4{font-family:inherit!important;letter-spacing:-.035em}
h2{color:#123d2b!important}
.eyebrow,.step-label{color:#2f7d4a!important;letter-spacing:1.35px!important;font-weight:800!important}
.panel,.product,.stat{border-color:#e2e9dd!important;border-radius:18px!important;box-shadow:0 3px 14px rgba(22,55,34,.035)}
.btn{background:#123d2b!important;border-radius:999px!important;font-family:inherit!important}
.btn.alt{background:#edf4e8!important;color:#123d2b!important}
input,textarea,select{border:1px solid #dfe7dc!important;border-radius:10px!important;font-family:inherit!important}
.hero{background:linear-gradient(105deg,#f1f6eb 0%,#eaf2e3 55%,#dcebd3 100%)!important;border:1px solid #dfe9d8!important;border-radius:26px!important;box-shadow:0 12px 32px rgba(26,64,39,.055)!important}
.hero h1{color:#123d2b!important;font-weight:850!important;letter-spacing:-.045em!important}
.hero p{color:#596d5e!important}
.cart-summary{position:sticky;top:18px;align-self:start}
.cart-layout{align-items:start!important;gap:18px!important}
@media(max-width:1050px){
 .pv-retail-header{flex-wrap:wrap!important;gap:10px!important;padding:10px 22px!important}
 .pv-retail-header .brand{margin-right:auto!important}
 .pv-header-spacer{display:none!important}
 .pv-primary-nav{order:3!important;width:100%!important;gap:22px!important;overflow-x:auto!important;padding:3px 0 5px!important}
 .wrap{padding:0 22px!important}
}
@media(max-width:650px){
 .pv-retail-header{padding:9px 15px!important}
 .pv-primary-nav{gap:17px!important}
 .wrap{padding:0 15px!important}
 .cart-layout{grid-template-columns:1fr!important}
 .cart-summary{position:static}
}
/* A text-only page intro should be compact; reserve the large hero for imagery-led landing pages. */
.hero:not(:has(.hero-art)){min-height:0!important;height:auto!important;padding:34px clamp(24px,4vw,64px)!important;margin:18px 0 22px!important}
.hero:not(:has(.hero-art)) .hero-copy{max-width:760px!important}
.hero:not(:has(.hero-art)) h1{font-size:clamp(34px,4vw,52px)!important;line-height:1.05!important;margin:10px 0 10px!important}
.hero:not(:has(.hero-art)) p{font-size:16px!important;max-width:680px!important}
'''

BASE_HTML='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#123d2b"><link rel="icon" type="image/svg+xml" href="/static/kaptron-fresh-favicon.svg"><title>{{title or 'Kaptron Fresh'}}</title><style>'''+CSS+'''</style></head><body><div class="top">Order before 5 PM and get delivery next day 8–11 AM · Free delivery above ₹149</div><header class="pv-retail-header">
<a class="brand" href="/" aria-label="Kaptron Fresh home"><img src="/static/kaptron-fresh-logo.svg" alt="Kaptron Fresh" class="brand-logo"></a>
<nav class="pv-primary-nav" aria-label="Main navigation">
<div class="pv-shop-menu"><button class="pv-nav-link pv-shop-trigger" type="button" aria-expanded="false">Shop <span class="pv-chevron">⌄</span></button><div class="pv-shop-dropdown"><a href="/vegetables">Fresh Vegetables</a><a href="/ready-to-cook">Ready to Cook</a></div></div>
<a class="pv-nav-link {{ 'active' if request.path == '/subscriptions' else '' }}" href="/subscriptions">Subscriptions</a>
<a class="pv-nav-link {{ 'active' if request.path == '/updates' else '' }}" href="/updates">Offers</a>
<a class="pv-nav-link {{ 'active' if request.path == '/about' else '' }}" href="/about">About Us</a>
</nav>
<div class="pv-header-spacer"></div>
<button class="pv-delivery" type="button" id="pvDeliveryButton"><span class="pv-pin">⌖</span><span><small>Deliver to</small><b id="pvDeliveryLabel">Zirakpur</b></span><span class="pv-chevron">⌄</span></button>
<form class="pv-header-search" id="pvHeaderSearch" action="/vegetables" method="get"><input name="q" id="pvHeaderSearchInput" type="search" placeholder="Search vegetables" aria-label="Search vegetables"><button type="submit" aria-label="Submit search">⌕</button></form>
<button class="pv-icon-button" id="pvSearchToggle" type="button" aria-label="Search">⌕</button>
<button class="pv-login-button" id="pvLoginOpen" type="button"><span class="pv-user-icon">♙</span><span class="pv-login-text">Log in</span></button>
<a class="pv-cart-button {{ 'active' if request.path == '/cart' else '' }}" href="/cart" aria-label="Shopping cart">♧ <span>Cart</span><b id="navCartCount" class="cart-count">0</b></a>
</header>
<div class="pv-login-overlay" id="pvLoginOverlay" aria-hidden="true"><section class="pv-login-panel">
<button type="button" class="pv-login-close" id="pvLoginClose" aria-label="Close">×</button>
<span class="eyebrow">KAPTRON FRESH ACCOUNT</span><h2>Sign in with your phone</h2>
<p class="muted" id="pvLoginHelp">Enter your 10-digit mobile number. We will send a one-time password.</p>
<div id="pvPhoneStep"><label for="pvLoginPhone">Mobile number</label><input id="pvLoginPhone" inputmode="numeric" autocomplete="tel" maxlength="10" placeholder="10-digit mobile number"><button type="button" class="btn" id="pvLoginContinue">Send OTP</button></div>
<div id="pvOtpStep" style="display:none"><label for="pvLoginOtp">One-time password</label><input id="pvLoginOtp" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="Enter 6-digit OTP"><button type="button" class="btn" id="pvVerifyOtp">Verify & sign in</button><button type="button" class="btn alt" id="pvResendOtp" style="margin-left:8px">Resend OTP</button></div>
<p id="pvLoginStatus" class="muted" role="status" style="margin-top:12px"></p>
<small id="pvDemoHint">For local testing, demo OTP mode can be enabled in the project configuration. Live SMS requires an SMS provider.</small>
</section></div>
<div class="pv-login-overlay" id="pvDeliveryOverlay" aria-hidden="true"><section class="pv-login-panel">
<button type="button" class="pv-login-close" id="pvDeliveryClose" aria-label="Close">×</button><span class="eyebrow">DELIVERY LOCATION</span><h2>Where should we deliver?</h2>
<p class="muted">Enter your area and PIN code to save your delivery preference on this device.</p>
<label for="pvDeliveryAreaInput">Area / locality</label><input id="pvDeliveryAreaInput" placeholder="e.g. Zirakpur, VIP Road">
<label for="pvDeliveryPinInput">6-digit PIN code</label><input id="pvDeliveryPinInput" inputmode="numeric" maxlength="6" placeholder="e.g. 140603">
<button type="button" class="btn" id="pvDeliverySave">Save location</button><p id="pvDeliveryStatus" class="muted" role="status"></p>
</section></div><main class="wrap">{% with ms=get_flashed_messages() %}{% if ms %}<div class="flash">{% for m in ms %}<div>{{m}}</div>{% endfor %}</div>{% endif %}{% endwith %}{{body|safe}}</main><footer>Kaptron Fresh · Freshness, delivered daily · Zirakpur, Punjab · A consumer brand by Kaptron</footer>
<script>
(function(){
 const KEY='pureveggies_cart_v1', OLD='pureveggies_cart';
 function read(){try{let raw=localStorage.getItem(KEY);if(!raw&&localStorage.getItem(OLD)){raw=localStorage.getItem(OLD);localStorage.setItem(KEY,raw);}const v=JSON.parse(raw||'{}');return v&&typeof v==='object'&&!Array.isArray(v)?v:{};}catch(e){return {};}}
 function write(c){try{localStorage.setItem(KEY,JSON.stringify(c));}catch(e){console.error('Kaptron Fresh cart storage unavailable',e);}}
 function count(){return Object.values(read()).reduce((a,b)=>a+Math.max(0,Math.min(50,parseInt(b,10)||0)),0);}
 function paint(){const c=read(),n=document.getElementById('navCartCount');if(n)n.textContent=count();document.querySelectorAll('[data-product-id]').forEach(card=>{const id=card.dataset.productId,q=Math.max(0,Math.min(50,parseInt(c[id],10)||0)),slot=card.querySelector('[data-product-controls]');if(!slot)return;slot.innerHTML=q?`<div class="pv-stepper"><button type="button" class="qty-btn" data-id="${id}" data-delta="-1" aria-label="Remove one">−</button><b aria-live="polite">${q}</b><button type="button" class="qty-btn" data-id="${id}" data-delta="1" aria-label="Add one">+</button></div>`:`<button type="button" class="pv-add-btn" data-id="${id}" data-delta="1">Add to cart <span>＋</span></button>`;});}
 window.pvAddToCart=function(id,delta){if(!id)return;const c=read(),current=Math.max(0,Math.min(50,parseInt(c[id],10)||0)),next=Math.max(0,Math.min(50,current+(Number(delta)||0)));if(next)c[id]=next;else delete c[id];write(c);paint();window.dispatchEvent(new CustomEvent('pv:cart-updated',{detail:{cart:c}}));};
 document.addEventListener('click',e=>{const fav=e.target.closest('.pv-fav');if(fav){const card=fav.closest('[data-product-id]');if(!card)return;let saved=[];try{const v=JSON.parse(localStorage.getItem('pureveggies_wishlist_v1')||'[]');saved=Array.isArray(v)?v:[]}catch(err){}const id=card.dataset.productId;const active=saved.includes(id);saved=active?saved.filter(x=>x!==id):[...saved,id];localStorage.setItem('pureveggies_wishlist_v1',JSON.stringify(saved));fav.textContent=active?'♡':'♥';fav.setAttribute('aria-pressed',String(!active));fav.setAttribute('aria-label',(active?'Save ':'Remove from saved items: ')+id);return;}const b=e.target.closest('.qty-btn[data-id],.pv-add-btn[data-id]');if(b){e.preventDefault();window.pvAddToCart(b.dataset.id,Number(b.dataset.delta));}});
 function paintWishlist(){let saved=[];try{const v=JSON.parse(localStorage.getItem('pureveggies_wishlist_v1')||'[]');saved=Array.isArray(v)?v:[]}catch(err){}document.querySelectorAll('.pv-fav').forEach(btn=>{const id=btn.closest('[data-product-id]')?.dataset.productId,active=saved.includes(id);btn.textContent=active?'♥':'♡';btn.setAttribute('aria-pressed',String(active));});}paintWishlist();
 window.addEventListener('storage',paint);window.addEventListener('pv:cart-updated',paint);if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',paint,{once:true});else paint();
})();
</script>
<div id="pvWelcome" style="display:none;position:fixed;inset:0;background:#10291dcc;z-index:10000;align-items:center;justify-content:center;padding:18px"><section style="max-width:460px;width:100%;background:#fff;border-radius:24px;padding:28px;position:relative;box-shadow:0 25px 80px #0004"><button type="button" onclick="document.getElementById('pvWelcome').style.display='none';localStorage.setItem('pv_welcome_dismissed','1')" style="position:absolute;right:16px;top:12px;border:0;background:#edf4e9;border-radius:50%;width:34px;height:34px;cursor:pointer">×</button><span class="eyebrow">A fresh welcome gift</span><h2 style="font-size:34px;margin:8px 0">Get ₹50 OFF</h2><p class="muted">On your first order with Kaptron Fresh. Sign in and verify your mobile number to claim your welcome offer.</p><form method="post" action="/welcome-offer"><label>Mobile number<input name="phone" required inputmode="tel" pattern="[0-9+ -]{10,15}" maxlength="15" placeholder="Your 10-digit mobile number"></label><button class="btn" style="width:100%;margin-top:10px">Claim my ₹50 offer</button><small style="display:block;margin-top:10px">Sign in from My account to verify your mobile number before claiming an offer.</small></form><button class="btn alt" style="width:100%;margin-top:8px" onclick="document.getElementById('pvWelcome').style.display='none';localStorage.setItem('pv_welcome_dismissed','1')">Continue without offer</button></section></div>
<div id="pvConsent" style="display:none;position:fixed;z-index:9999;left:16px;right:16px;bottom:16px;max-width:760px;margin:auto;background:#fff;border:1px solid #dce5d8;box-shadow:0 8px 35px #183b2530;border-radius:16px;padding:18px">
 <b>Help us improve Kaptron Fresh</b><p style="margin:6px 0 12px;color:#58675c;font-size:13px">With your permission, we use anonymous website analytics to understand which pages and shopping steps are useful. This does not reveal your name or phone number. You can continue shopping if you decline.</p>
 <button class="btn" type="button" onclick="pvConsent(true)">Accept analytics</button> <button class="btn alt" type="button" onclick="pvConsent(false)">Decline</button> <a href="/privacy" style="margin-left:8px;color:#123d2b">Privacy details</a>
</div>
<script>
(function(){
 if(location.pathname.startsWith('/admin')) return;
 const params=new URLSearchParams(location.search);
  if(params.get('welcome')==='claimed'){localStorage.setItem('pv_welcome_claimed','1');const w=document.getElementById('pvWelcome');if(w)w.style.display='none';history.replaceState({},'',location.pathname);}
  if(!localStorage.getItem('pv_welcome_claimed') && !localStorage.getItem('pv_welcome_dismissed')){const w=document.getElementById('pvWelcome');if(w)window.setTimeout(()=>{if(!localStorage.getItem('pv_welcome_dismissed')&&!localStorage.getItem('pv_welcome_claimed'))w.style.display='flex';},4200);}
 const KEY='pv_analytics_consent_v1', ID='pv_visitor_id_v1';
 function visitorId(){let v=localStorage.getItem(ID);if(!v){v=(crypto.randomUUID?crypto.randomUUID():('pv-'+Date.now()+'-'+Math.random().toString(36).slice(2)));localStorage.setItem(ID,v);}return v;}
 window.pvConsent=function(yes){localStorage.setItem(KEY,yes?'granted':'denied');document.cookie='pv_analytics_consent='+(yes?'granted':'denied')+'; max-age=31536000; path=/; samesite=lax'+(location.protocol==='https:'?'; Secure':'');const banner=document.getElementById('pvConsent');if(banner)banner.style.display='none';if(yes){const lead=document.getElementById('leadVisitorId');if(lead)lead.value=visitorId();const checkout=document.getElementById('checkoutVisitorId');if(checkout)checkout.value=visitorId();window.pvTrack('page_view');if(location.pathname==='/subscriptions')window.pvTrack('view_subscriptions');}};
 window.pvTrack=function(eventName,extra){if(localStorage.getItem(KEY)!=='granted')return;const u=new URL(location.href);const payload={visitor_id:visitorId(),event:eventName,page:location.pathname,referrer:(()=>{try{return document.referrer?new URL(document.referrer).origin:'';}catch(e){return '';}})(),source:u.searchParams.get('utm_source')||'',medium:u.searchParams.get('utm_medium')||'',campaign:u.searchParams.get('utm_campaign')||'',extra:extra||{}};fetch('/track',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),keepalive:true}).catch(()=>{});};
 const consent=localStorage.getItem(KEY);if(consent)document.cookie='pv_analytics_consent='+consent+'; max-age=31536000; path=/; samesite=lax'+(location.protocol==='https:'?'; Secure':'');if(!consent){document.getElementById('pvConsent').style.display='block';}else if(consent==='granted'){window.pvTrack('page_view');if(location.pathname==='/subscriptions')window.pvTrack('view_subscriptions');}
 document.addEventListener('click',e=>{const q=e.target.closest('.qty-btn');if(q&&q.dataset.delta==='1')window.pvTrack('add_to_cart',{product_id:q.dataset.id});const a=e.target.closest('a[href]');if(a&&a.getAttribute('href')==='/subscriptions')window.pvTrack('view_subscriptions');});
 document.addEventListener('submit',e=>{if(e.target&&e.target.action&&e.target.action.includes('/checkout'))window.pvTrack('begin_checkout');});
 const leadId=document.getElementById('leadVisitorId');if(leadId&&localStorage.getItem(KEY)==='granted')leadId.value=visitorId();const checkoutId=document.getElementById('checkoutVisitorId');if(checkoutId&&localStorage.getItem(KEY)==='granted')checkoutId.value=visitorId();
})();
</script><script>
(function(){const reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;const targets=document.querySelectorAll('.hero,.panel,.product,.checkout,.head,.pv-motion,.trust-item,.category-card,.story-point');if(reduce||!('IntersectionObserver' in window)){targets.forEach(x=>x.classList.add('is-visible'));return;}targets.forEach((x,i)=>{x.classList.add('reveal');x.style.transitionDelay=(Math.min(i%5,4)*65)+'ms';});const io=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('is-visible');io.unobserve(e.target);}}),{threshold:.08});targets.forEach(x=>io.observe(x));})();
</script>
<script>
(()=>{
const $=id=>document.getElementById(id);
const shop=document.querySelector('.pv-shop-trigger'),wrap=document.querySelector('.pv-shop-menu');
if(shop&&wrap)shop.addEventListener('click',()=>{const v=wrap.classList.toggle('open');shop.setAttribute('aria-expanded',String(v));});
const toggle=$('pvSearchToggle'),form=$('pvHeaderSearch'),search=$('pvHeaderSearchInput');
if(toggle&&form)toggle.addEventListener('click',()=>{form.classList.toggle('open');if(form.classList.contains('open'))search.focus();});
function overlay(id,v){const el=$(id);if(el){el.classList.toggle('open',v);el.setAttribute('aria-hidden',String(!v));}}
$('pvLoginOpen')?.addEventListener('click',()=>overlay('pvLoginOverlay',true));
$('pvLoginClose')?.addEventListener('click',()=>overlay('pvLoginOverlay',false));
$('pvLoginOverlay')?.addEventListener('click',e=>{if(e.target.id==='pvLoginOverlay')overlay('pvLoginOverlay',false);});
const phone=$('pvLoginPhone'),otp=$('pvLoginOtp'),status=$('pvLoginStatus');
async function sendOtp(){const p=(phone.value||'').replace(/[^0-9]/g,'');if(!/^[6-9][0-9]{9}$/.test(p)){status.textContent='Enter a valid 10-digit Indian mobile number.';return;}
status.textContent='Sending OTP…';try{const r=await fetch('/customer/send-otp',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:p})});const d=await r.json();if(!r.ok)throw new Error(d.error||'Could not send OTP');$('pvPhoneStep').style.display='none';$('pvOtpStep').style.display='block';status.textContent=d.message||'OTP sent. Check your phone.';if(d.demo_otp){$('pvDemoHint').textContent='LOCAL DEMO OTP: '+d.demo_otp+' (development only; configure SMS credentials before launch).';}else{$('pvDemoHint').textContent='A one-time password has been sent by SMS.';}}catch(e){status.textContent=e.message;}}
$('pvLoginContinue')?.addEventListener('click',sendOtp);
$('pvResendOtp')?.addEventListener('click',sendOtp);
$('pvVerifyOtp')?.addEventListener('click',async()=>{const p=(phone.value||'').replace(/[^0-9]/g,'');const code=(otp.value||'').replace(/[^0-9]/g,'');if(!/^[0-9]{6}$/.test(code)){status.textContent='Enter the 6-digit OTP.';return;}status.textContent='Verifying…';try{const r=await fetch('/customer/verify-otp',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:p,otp:code})});const d=await r.json();if(!r.ok)throw new Error(d.error||'OTP verification failed');status.textContent='Signed in successfully.';$('pvLoginOpen').innerHTML='<span class="pv-user-icon">♙</span><span class="pv-login-text">My account</span>';setTimeout(()=>overlay('pvLoginOverlay',false),900);}catch(e){status.textContent=e.message;}});
const loc=$('pvDeliveryButton');
function loadLoc(){let v={};try{v=JSON.parse(localStorage.getItem('pv_delivery_location_v1')||'{}')}catch(e){};if(v.area){$('pvDeliveryLabel').textContent=v.pin?v.area+' · '+v.pin:v.area;} }
loc?.addEventListener('click',()=>{let v={};try{v=JSON.parse(localStorage.getItem('pv_delivery_location_v1')||'{}')}catch(e){};$('pvDeliveryAreaInput').value=v.area||'';$('pvDeliveryPinInput').value=v.pin||'';overlay('pvDeliveryOverlay',true);});
$('pvDeliveryClose')?.addEventListener('click',()=>overlay('pvDeliveryOverlay',false));
$('pvDeliveryOverlay')?.addEventListener('click',e=>{if(e.target.id==='pvDeliveryOverlay')overlay('pvDeliveryOverlay',false);});
$('pvDeliverySave')?.addEventListener('click',()=>{const area=$('pvDeliveryAreaInput').value.trim(),pin=$('pvDeliveryPinInput').value.trim(),msg=$('pvDeliveryStatus');if(!area){msg.textContent='Please enter your area or locality.';return;}if(!/^[0-9]{6}$/.test(pin)){msg.textContent='Please enter a valid 6-digit PIN code.';return;}localStorage.setItem('pv_delivery_location_v1',JSON.stringify({area,pin}));loadLoc();msg.textContent='Delivery preference saved on this device.';setTimeout(()=>overlay('pvDeliveryOverlay',false),800);});
loadLoc();
})();
</script></body></html>'''
def page(body,title='Kaptron Fresh',**ctx):
 token=session.setdefault('_csrf_token',secrets.token_urlsafe(32))
 rendered=render_template_string(body,**ctx)
 rendered=re.sub(r'(<form\b[^>]*>)', lambda m: m.group(1)+'<input type="hidden" name="_csrf_token" value="'+token+'">', rendered, flags=re.I)
 return render_template_string(BASE_HTML,body=rendered,title=title)

@app.after_request
def add_security_headers(response):
 response.headers.setdefault('X-Content-Type-Options','nosniff')
 response.headers.setdefault('X-Frame-Options','DENY')
 response.headers.setdefault('Referrer-Policy','strict-origin-when-cross-origin')
 response.headers.setdefault('Permissions-Policy','geolocation=(self), camera=(), microphone=()')
 response.headers.setdefault('Cross-Origin-Opener-Policy','same-origin')
 if request.path.startswith('/admin'): response.headers['Cache-Control']='no-store, max-age=0'
 if app.config.get('SESSION_COOKIE_SECURE'): response.headers.setdefault('Strict-Transport-Security','max-age=31536000; includeSubDomains')
 return response

@app.before_request
def protect_form_posts():
 if request.method == 'POST' and request.path not in ('/customer/send-otp','/customer/verify-otp','/track'):
  supplied=request.form.get('_csrf_token','')
  expected=session.get('_csrf_token','')
  if not supplied or not expected or not secrets.compare_digest(supplied,expected):
   abort(400, description='Your form session expired. Refresh the page and try again.')

@contextmanager
def conn():
 c=sqlite3.connect(DB,timeout=15)
 c.row_factory=sqlite3.Row
 try:
  c.execute('PRAGMA busy_timeout=15000')
  yield c
  c.commit()
 except Exception:
  c.rollback()
  raise
 finally:
  c.close()
def init_db():
 with conn() as c:
  c.execute('PRAGMA journal_mode=WAL')
  c.execute('''CREATE TABLE IF NOT EXISTS customer_otps(phone TEXT PRIMARY KEY, otp_hash TEXT NOT NULL, expires INTEGER NOT NULL, attempts INTEGER NOT NULL DEFAULT 0)''')
  c.execute('''CREATE TABLE IF NOT EXISTS otp_request_log(id INTEGER PRIMARY KEY, phone TEXT NOT NULL, ip TEXT NOT NULL, created INTEGER NOT NULL)''')
  c.execute('CREATE INDEX IF NOT EXISTS idx_otp_phone_created ON otp_request_log(phone,created)')
  c.execute('CREATE INDEX IF NOT EXISTS idx_otp_ip_created ON otp_request_log(ip,created)')
  c.execute('''CREATE TABLE IF NOT EXISTS admin_login_attempts(ip TEXT PRIMARY KEY, attempts INTEGER NOT NULL DEFAULT 0, window_start INTEGER NOT NULL, blocked_until INTEGER NOT NULL DEFAULT 0)''')
  c.execute('''CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, code TEXT UNIQUE, public_token TEXT, created TEXT, name TEXT, phone TEXT, address TEXT, pincode TEXT, note TEXT, items TEXT, subtotal REAL, delivery REAL, total REAL, method TEXT, payment TEXT DEFAULT 'Pending', status TEXT DEFAULT 'New', lat REAL, lon REAL, geostatus TEXT DEFAULT 'Not geocoded', discount REAL DEFAULT 0)''')
  cols=[r['name'] for r in c.execute('PRAGMA table_info(orders)').fetchall()]
  if 'discount' not in cols: c.execute('ALTER TABLE orders ADD COLUMN discount REAL DEFAULT 0')
  c.execute('''CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY,v TEXT)''')
  c.execute('''CREATE TABLE IF NOT EXISTS visitor_events(id INTEGER PRIMARY KEY, visitor_id TEXT NOT NULL, event TEXT NOT NULL, page TEXT, referrer TEXT, source TEXT, medium TEXT, campaign TEXT, created TEXT NOT NULL)''')
  c.execute('''CREATE TABLE IF NOT EXISTS customer_reviews(id INTEGER PRIMARY KEY, created TEXT NOT NULL, name TEXT NOT NULL, rating INTEGER NOT NULL, review TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending')''')
  c.execute('''CREATE TABLE IF NOT EXISTS contact_messages(id INTEGER PRIMARY KEY, created TEXT NOT NULL, name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT, subject TEXT, message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'New')''')
  c.execute('''CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, created TEXT NOT NULL, name TEXT NOT NULL, phone TEXT NOT NULL, pincode TEXT, interest TEXT, source_page TEXT, visitor_id TEXT, contact_consent INTEGER NOT NULL DEFAULT 0, offers_consent INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'New')''')
  c.execute('CREATE INDEX IF NOT EXISTS idx_visitor_events_created ON visitor_events(created)')
  c.execute('CREATE INDEX IF NOT EXISTS idx_visitor_events_visitor ON visitor_events(visitor_id)')
  c.execute('CREATE INDEX IF NOT EXISTS idx_leads_created ON leads(created)')
  c.execute('''CREATE TABLE IF NOT EXISTS subscriptions(id INTEGER PRIMARY KEY, code TEXT UNIQUE, created TEXT, name TEXT, phone TEXT, address TEXT, pincode TEXT, note TEXT, basket_type TEXT, basket_name TEXT, items TEXT, per_delivery REAL, deliveries INTEGER, frequency TEXT, delivery_days TEXT, start_date TEXT, discount REAL, total REAL, status TEXT DEFAULT 'Pending', payment TEXT DEFAULT 'Pending')''')
  sub_cols=[r['name'] for r in c.execute('PRAGMA table_info(subscriptions)').fetchall()]
  if 'lat' not in sub_cols: c.execute('ALTER TABLE subscriptions ADD COLUMN lat REAL')
  if 'lon' not in sub_cols: c.execute('ALTER TABLE subscriptions ADD COLUMN lon REAL')
  if 'geostatus' not in sub_cols: c.execute("ALTER TABLE subscriptions ADD COLUMN geostatus TEXT DEFAULT 'Not shared'")
  defaults={'upi_id':os.getenv('UPI_ID',''),'business':'Kaptron Fresh','delivery_fee':'30','free_threshold':'149','depot_lat':'','depot_lon':'','contact_phone':'+91 9888344696, +91 9888344819','contact_email':'info@kaptronfresh.com','google_review_url':'','depot_address':'Opposite Hansa Industrial Park, Derabassi-Barwala Road, Derabassi, Punjab 140507, India'}
  for k,v in defaults.items(): c.execute('INSERT OR IGNORE INTO settings VALUES(?,?)',(k,v))
  c.execute("UPDATE settings SET v=? WHERE k='contact_phone' AND (v IS NULL OR TRIM(v)='')",(defaults['contact_phone'],))
  c.execute("UPDATE settings SET v=? WHERE k='contact_email' AND (v IS NULL OR TRIM(v)='')",(defaults['contact_email'],))
  c.execute("UPDATE settings SET v=? WHERE k='depot_address' AND (v IS NULL OR TRIM(v)='' OR v LIKE '%Bhagwan Pur%')",(defaults['depot_address'],))
  c.execute("UPDATE settings SET v='Kaptron Fresh' WHERE k='business' AND v='PureVeggies'")
  
  delivery_threshold_migrated=c.execute("SELECT v FROM settings WHERE k='kaptron_free_delivery_149_migrated'").fetchone()
  if not delivery_threshold_migrated:
   c.execute("UPDATE settings SET v='149' WHERE k='free_threshold'")
   c.execute("INSERT OR REPLACE INTO settings(k,v) VALUES('kaptron_free_delivery_149_migrated','1')")
  

def getset(k,default=''):
 with conn() as c:
  r=c.execute('SELECT v FROM settings WHERE k=?',(k,)).fetchone(); return r['v'] if r else default
def admin(fn):
 @wraps(fn)
 def w(*a,**kw):
  if not session.get('admin'): return redirect(url_for('login',next=request.path))
  return fn(*a,**kw)
 return w
def getorder(i):
 with conn() as c:r=c.execute('SELECT * FROM orders WHERE id=?',(i,)).fetchone()
 return dict(r) if r else None
def getorder_token(token):
 with conn() as c:r=c.execute('SELECT * FROM orders WHERE public_token=?',(token,)).fetchone()
 return dict(r) if r else None


@app.route('/customer/send-otp', methods=['POST'])
def customer_send_otp():
 data=request.get_json(silent=True) or {}
 phone=re.sub(r'\D','',str(data.get('phone','')))
 if not re.fullmatch(r'[6-9]\d{9}',phone): return {'error':'Enter a valid 10-digit Indian mobile number.'},400
 now=int(time.time()); ip=request.remote_addr or 'unknown'
 otp=f"{secrets.randbelow(1000000):06d}"
 otp_hash=hmac.new(app.secret_key.encode(),(phone+':'+otp).encode(),hashlib.sha256).hexdigest()
 with conn() as c:
  c.execute('DELETE FROM otp_request_log WHERE created < ?', (now-86400,))
  phone_count=c.execute('SELECT COUNT(*) n FROM otp_request_log WHERE phone=? AND created>?',(phone,now-900)).fetchone()['n']
  ip_count=c.execute('SELECT COUNT(*) n FROM otp_request_log WHERE ip=? AND created>?',(ip,now-3600)).fetchone()['n']
  if phone_count>=3:return {'error':'Too many OTP requests for this number. Please try again later.'},429
  if ip_count>=10:return {'error':'Too many OTP requests from this connection. Please try again later.'},429
  last_request=c.execute('SELECT created FROM otp_request_log WHERE phone=? ORDER BY created DESC LIMIT 1',(phone,)).fetchone()
  if last_request and last_request['created']>now-30:return {'error':'Please wait 30 seconds before requesting another OTP.'},429
  c.execute('INSERT INTO otp_request_log(phone,ip,created) VALUES(?,?,?)',(phone,ip,now))
  c.execute('INSERT OR REPLACE INTO customer_otps(phone,otp_hash,expires,attempts) VALUES(?,?,?,0)',(phone,otp_hash,now+300))
 sid=os.getenv('TWILIO_ACCOUNT_SID',''); token=os.getenv('TWILIO_AUTH_TOKEN',''); sender=os.getenv('TWILIO_FROM_NUMBER','')
 if sid and token and sender:
  try:
   resp=requests.post(f'https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json',auth=(sid,token),data={'From':sender,'To':'+91'+phone,'Body':f'Your Kaptron Fresh verification code is {otp}. It expires in 5 minutes.'},timeout=15)
   if resp.status_code>=300:
    with conn() as c:c.execute('DELETE FROM customer_otps WHERE phone=?',(phone,))
    return {'error':'SMS provider rejected the OTP request. Check Twilio settings.'},502
   return {'message':'OTP sent by SMS. It expires in 5 minutes.'}
  except Exception:
   with conn() as c:c.execute('DELETE FROM customer_otps WHERE phone=?',(phone,))
   return {'error':'Could not connect to the SMS provider. Please try again.'},502
 if os.getenv('OTP_DEMO_MODE','0')=='1':
  app.logger.warning('Kaptron Fresh local demo OTP issued for phone ending %s',phone[-4:])
  return {'message':'Local development mode: demo code generated. No SMS was sent.','demo_otp':otp}
 with conn() as c:c.execute('DELETE FROM customer_otps WHERE phone=?',(phone,))
 return {'error':'SMS login is not configured. Add Twilio credentials or enable local demo mode.'},503

@app.route('/customer/verify-otp', methods=['POST'])
def customer_verify_otp():
 data=request.get_json(silent=True) or {}
 phone=re.sub(r'\D','',str(data.get('phone',''))); otp=re.sub(r'\D','',str(data.get('otp','')))
 if not re.fullmatch(r'[6-9]\d{9}',phone) or not re.fullmatch(r'\d{6}',otp): return {'error':'Enter a valid phone number and 6-digit OTP.'},400
 with conn() as c:
  row=c.execute('SELECT * FROM customer_otps WHERE phone=?',(phone,)).fetchone()
  if not row or row['expires']<int(time.time()): return {'error':'OTP expired. Request a new one.'},400
  if row['attempts']>=5: c.execute('DELETE FROM customer_otps WHERE phone=?',(phone,)); return {'error':'Too many attempts. Request a new OTP.'},429
  expected=hmac.new(app.secret_key.encode(),(phone+':'+otp).encode(),hashlib.sha256).hexdigest()
  if not secrets.compare_digest(expected,row['otp_hash']):
   c.execute('UPDATE customer_otps SET attempts=attempts+1 WHERE phone=?',(phone,)); return {'error':'Incorrect OTP. Please try again.'},400
  c.execute('DELETE FROM customer_otps WHERE phone=?',(phone,))
 session['customer_phone']=phone; session.permanent=True
 return {'message':'Signed in successfully.','phone':phone}

def storefront_response():
 # Serve one shared storefront shell for every customer-facing landing page.
 # Flask continues to own POST endpoints, persistence and admin operations.
 token=session.setdefault('_csrf_token',secrets.token_urlsafe(32))
 with open(os.path.join(BASE, 'templates', 'gemini_storefront.html'),'r',encoding='utf-8') as f:
  html=f.read().replace('__PV_CSRF_TOKEN__',token)
 response=app.make_response(html)
 response.headers['Content-Type']='text/html; charset=utf-8'
 response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
 response.headers['Pragma'] = 'no-cache'
 return response

def storefront_content_response(body, title='Kaptron Fresh', **ctx):
 # Render server-backed confirmation content inside the same Kaptron Fresh storefront shell.
 token=session.setdefault('_csrf_token',secrets.token_urlsafe(32))
 rendered=render_template_string(body,**ctx)
 rendered=re.sub(r'(<form\b[^>]*>)', lambda m: m.group(1)+'<input type="hidden" name="_csrf_token" value="'+token+'">', rendered, flags=re.I)
 with open(os.path.join(BASE, 'templates', 'gemini_storefront.html'),'r',encoding='utf-8') as f:
  html=f.read().replace('__PV_CSRF_TOKEN__',token)
 html=html.replace('<div id="appRoot"></div>','<div id="appRoot">'+rendered+'</div>')
 html=html.replace('<title>Kaptron Fresh · Freshness, delivered daily · Zirakpur</title>', '<title>'+str(title).replace('<','&lt;').replace('>','&gt;')+' · Kaptron Fresh</title>')
 html=html.replace('<script>', '<script>window.__PV_SERVER_PAGE__=true;</script><script>',1)
 response=app.make_response(html)
 response.headers['Content-Type']='text/html; charset=utf-8'
 response.headers['Cache-Control']='no-store, no-cache, must-revalidate, max-age=0'
 response.headers['Pragma']='no-cache'
 return response

@app.route('/')
def home():
 return storefront_response()

@app.route('/cart')
def cart_page():
 return storefront_response()

@app.route('/track', methods=['POST'])
def track_event():
 if request.cookies.get('pv_analytics_consent')!='granted': return {'ok':False,'error':'Analytics consent is required.'},403
 data=request.get_json(silent=True) or {}
 visitor=str(data.get('visitor_id',''))[:80]
 event=str(data.get('event',''))[:40]
 allowed={'page_view','add_to_cart','begin_checkout','view_subscriptions','order_complete','subscription_complete','lead_submit'}
 if not visitor or event not in allowed:return {'ok':False},400
 page_path=str(data.get('page',''))[:180]
 if not page_path.startswith('/') or page_path.startswith('/admin'):return {'ok':False},400
 ref=str(data.get('referrer',''))[:300]
 source=str(data.get('source',''))[:100]; medium=str(data.get('medium',''))[:100]; campaign=str(data.get('campaign',''))[:120]
 with conn() as c:c.execute('INSERT INTO visitor_events(visitor_id,event,page,referrer,source,medium,campaign,created) VALUES(?,?,?,?,?,?,?,?)',(visitor,event,page_path,ref,source,medium,campaign,datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
 return {'ok':True}

@app.route('/lead', methods=['POST'])
def capture_lead():
 name=request.form.get('name','').strip()[:80]; phone=request.form.get('phone','').strip()[:20]
 pin=request.form.get('pincode','').strip()[:6]; interest=request.form.get('interest','General updates').strip()[:60]
 source_page=request.form.get('source_page','/').strip()[:180]
 visitor=str(request.form.get('visitor_id',''))[:80]
 contact=request.form.get('contact_consent')=='yes'; offers=request.form.get('offers_consent')=='yes'
 import re
 if not name or not re.fullmatch(r'[0-9+ -]{10,15}',phone) or not contact:
  flash('Please enter a valid name and mobile number and agree to be contacted about this enquiry.');return redirect(request.referrer or '/')
 if pin and not re.fullmatch(r'[0-9]{6}',pin):pin=''
 if not source_page.startswith('/') or source_page.startswith('/admin'):source_page='/'
 with conn() as c:
  c.execute('INSERT INTO leads(created,name,phone,pincode,interest,source_page,visitor_id,contact_consent,offers_consent) VALUES(?,?,?,?,?,?,?,?,?)',(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),name,phone,pin,interest,source_page,visitor,1,1 if offers else 0))
  if visitor and request.cookies.get('pv_analytics_consent')=='granted':c.execute('INSERT INTO visitor_events(visitor_id,event,page,created) VALUES(?,?,?,?)',(visitor,'lead_submit',source_page,datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
 flash('Thank you! Your request has been received. The Kaptron Fresh team can contact you soon.')
 return redirect(request.referrer or '/')

@app.route('/feedback')
def feedback_page(): return storefront_response()

@app.route('/feedback/review', methods=['POST'])
def submit_customer_review():
 name=request.form.get('name','').strip()[:80]
 review=request.form.get('review','').strip()[:1200]
 try: rating=int(request.form.get('rating','5'))
 except Exception: rating=0
 if not name or len(review)<12 or rating not in range(1,6):
  flash('Please enter your name, select a rating and write at least 12 characters.'); return redirect('/feedback')
 with conn() as c:
  c.execute('INSERT INTO customer_reviews(created,name,rating,review,status) VALUES(?,?,?,?,?)',
   (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),name,rating,review,'Pending'))
 flash('Thank you for sharing your experience. Your review will appear on Kaptron Fresh after our team reviews it. To also share it on Google, use the Google review link on this page.')
 return redirect('/feedback?review=submitted')

@app.route('/feedback/contact', methods=['POST'])
def submit_contact_message():
 name=request.form.get('name','').strip()[:80]
 email=request.form.get('email','').strip()[:120]
 phone=request.form.get('phone','').strip()[:20]
 subject=request.form.get('subject','').strip()[:120]
 message=request.form.get('message','').strip()[:2000]
 if not name or not re.fullmatch(r'[^@\\s]+@[^@\\s]+\\.[^@\\s]+',email) or len(message)<10:
  flash('Please enter your name, a valid email address and a message of at least 10 characters.'); return redirect('/feedback')
 with conn() as c:
  c.execute('INSERT INTO contact_messages(created,name,email,phone,subject,message) VALUES(?,?,?,?,?,?)',
   (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),name,email,phone,subject,message))
 flash('Thank you. Your message has been sent to the Kaptron Fresh team.')
 return redirect('/feedback?contact=sent')

@app.route('/api/contact-details')
def public_contact_details():
 return {'phone':getset('contact_phone'),'phones':[p.strip() for p in getset('contact_phone').split(',') if p.strip()],'email':getset('contact_email'),'address':getset('depot_address'),'google_review_url':getset('google_review_url')}

@app.route('/api/public-reviews')
def public_reviews():
 with conn() as c:
  rows=c.execute("SELECT name,rating,review,created FROM customer_reviews WHERE status='Approved' ORDER BY id DESC LIMIT 12").fetchall()
 return {'reviews':[dict(r) for r in rows]}

@app.route('/privacy')
def privacy_page():
 return storefront_response()

def catalog_page(category):
 search_query=request.args.get('q','').strip()[:80]
 shown=[p for p in PRODUCTS if p[5]==category and (not search_query or search_query.casefold() in (p[0]+' '+p[1]).casefold())]
 heading='Ready to Cook' if category=='ready' else 'Fresh Vegetables'
 eyebrow='Convenient prep selections' if category=='ready' else 'Fresh picks for your kitchen'
 description=('Explore convenient pre-prepared ingredients for quicker everyday cooking.' if category=='ready' else 'Choose everyday vegetables for your kitchen. Browse the range, check clear pack prices and add what you need to your cart.')
 notice='<div class="notice"><b>Ready-to-cook preview catalogue:</b> These are planned product listings, not a claim that the items are currently being processed. Activate sales only after hygienic preparation, food-grade packaging, refrigeration, validated shelf life and applicable food-safety compliance are in place.</div>' if category=='ready' else ''
 body='''<section class="hero" style="min-height:250px;padding:34px"><div class="hero-copy"><span class="eyebrow">'''+eyebrow+'''</span><h1 style="font-size:clamp(38px,5vw,58px)">'''+heading+'''.</h1><p>'''+description+'''</p></div><div class="hero-art"><img src="/static/'''+ ("ready-to-cook-prepped.webp" if category=="ready" else "kaptron-fresh-hero.webp") + '''" alt="'''+ ("Peeled and chopped vegetables ready for cooking" if category=="ready" else "Fresh whole vegetables") + '''" loading="lazy"></div></section>
 <section id="shop" class="pv-motion"><div class="head"><div><p class="muted" style="margin:0 0 12px">See pack sizes and prices before adding items to your cart.</p><p><a class="btn alt" href="/vegetables">Vegetables</a> <a class="btn alt" href="/ready-to-cook">Ready to Cook</a> <a class="btn alt" href="/subscriptions">Subscription &amp; Save</a></p></div><input style="max-width:240px" id="search" value="{{search_query}}" placeholder="Search products" oninput="filterP()"></div>'''+notice+'''
 {% if not products %}<p class="notice">No matching products found. Try another vegetable name.</p>{% endif %}<div class="products">{% for p in products %}<article class="product pv-product" id="{{p[0]}}" data-product-id="{{p[0]}}" data-n="{{p[1]|lower}}"><div class="pv-product-art"><img class="product-photo" src="{{ ('/static/crop-' + p[0] + '.webp?v=20261209b') if p[0] in image_ids else ('/static/' + ({'capsicum':'render-capsicum','broccoli':'render-broccoli'}.get(p[0],'product-'+p[0])) + '.webp?v=20261209b') }}" alt="{{p[1]}}" loading="lazy"><span class="pv-fresh-tag">{{'Ready to Cook' if p[5]=='ready' else 'Fresh pick'}}</span><button class="pv-fav" type="button" aria-label="Save {{p[1]}}" title="Save for later">♡</button></div><div class="pv-product-info"><small class="pv-product-category">{{'READY TO COOK' if p[5]=='ready' else 'FRESH VEGETABLES'}}</small><h3>{{p[1]}}</h3><small class="pv-pack">{{p[2]}}</small><div class="prodrow"><div><b class="pv-price">₹{{p[3]}}</b><small class="pv-unit"> / pack</small></div><div data-product-controls><button type="button" class="pv-add-btn" data-id="{{p[0]}}" data-delta="1">Add to cart <span>＋</span></button></div></div></div></article>{% endfor %}</div></section>
 <script>function filterP(){const el=document.getElementById('search');if(!el)return;const q=el.value.toLowerCase();document.querySelectorAll('.product').forEach(x=>x.style.display=x.dataset.n.includes(q)?'':'none');}</script>'''
 return page(body,heading,products=shown,search_query=search_query,threshold=getset('free_threshold','99'),fee=getset('delivery_fee','30'),category=category,image_ids=set(['potato', 'onion', 'tomato', 'carrot', 'cauliflower', 'cabbage', 'okra', 'brinjal', 'bottle-gourd', 'cucumber', 'capsicum', 'peeled-garlic', 'peeled-onion', 'diced-onion', 'grated-ginger', 'peas']))

@app.route('/vegetables')
def vegetables_page(): return storefront_response()

@app.route('/about')
def about_page(): return storefront_response()

@app.route('/updates')
def updates_page(): return storefront_response()

@app.route('/offers')
def offers_page(): return storefront_response()

@app.route('/bulk-deals')
def bulk_deals_page(): return storefront_response()

@app.route('/welcome-offer',methods=['POST'])
def welcome_offer():
 phone=request.form.get('phone','').strip()[:20]
 phone_digits=re.sub(r'\D','',phone)
 if not re.fullmatch(r'[6-9]\d{9}',phone_digits): flash('Please enter a valid 10-digit Indian mobile number.'); return redirect('/')
 if session.get('customer_phone') != phone_digits:
  flash('Please verify this mobile number first using My account, then claim your welcome offer.'); return redirect('/')
 session['promo_phone']=phone_digits; session['welcome_claimed']=True
 flash('Welcome! Your ₹50 first-order offer is reserved for your verified mobile number.')
 return redirect('/?welcome=claimed')

@app.route('/build-basket')
def build_basket():
 return redirect('/vegetables')

@app.route('/ready-to-cook')
def ready_to_cook():
 return storefront_response()

@app.route('/standard-baskets')
def standard_baskets():
 return redirect('/subscriptions')

@app.route('/subscriptions', methods=['GET'])
def subscriptions_page():
 body='''<section class="hero"><div><span class="eyebrow">Subscription &amp; Save</span><h1>Fresh baskets,<br>on your schedule.</h1><p>Choose one of our three standard baskets or build a basket of your own. See the complete 4-week price and savings before entering your details.</p></div><div class="hero-art"><img src="/static/kaptron-fresh-hero.webp" alt="Fresh vegetables for weekly baskets" loading="lazy"></div></section>
 <form id="subForm" method="post" action="/subscribe" onsubmit="return prepareSubscription()">
 <section class="panel"><div class="head"><div><span class="eyebrow">Step 1</span><h2>Choose your basket</h2></div><span class="muted">Prices are estimates for testing</span></div>
 <div class="basket-grid">
 {% for key,b in baskets.items() %}<label class="basket-choice"><input type="radio" name="basket_id_choice" value="{{key}}" {% if loop.first %}checked{% endif %} onchange="selectStandard('{{key}}')"><div class="basket-icon">{{b.emoji}}</div><h3>{{b.name}}</h3><p>{{b.contents}}</p><div class="basket-price">₹{{b.price}} <small>/ delivery</small></div></label>{% endfor %}
 </div>
 <div class="custom-toggle"><label><input type="radio" name="basket_mode" value="standard" checked onchange="setBasketMode('standard')"> Choose a standard basket</label><label><input type="radio" name="basket_mode" value="custom" onchange="setBasketMode('custom')"> Build my own basket</label></div>
 <input type="hidden" name="basket_type" id="basketType" value="standard"><input type="hidden" name="basket_id" id="basketId" value="essential">
 <div id="customPicker" style="display:none"><h3>Build your customised fresh-vegetable basket</h3><p class="muted">Choose the quantities you want. Only fresh vegetables are included in subscriptions; peeled and chopped products remain in the separate Ready to Cook section.</p>{% if not products %}<p class="notice">No matching products found. Try another vegetable name.</p>{% endif %}<div class="products">{% for p in products %}<article class="product"><div class="emoji">{{p[4]}}</div><h3>{{p[1]}}</h3><small>{{p[2]}}</small><div class="prodrow"><b>₹{{p[3]}}</b><div class="qty"><button type="button" class="sub-qty" data-id="{{p[0]}}" data-delta="-1">−</button><span id="sq-{{p[0]}}">0</span><button type="button" class="sub-qty" data-id="{{p[0]}}" data-delta="1">+</button></div></div></article>{% endfor %}</div><p class="muted">Custom basket minimum: ₹199 per delivery.</p></div>
 <div class="notice" id="basketContents">{{baskets['essential'].contents}}</div></section>
 <section class="panel" style="margin-top:18px"><span class="eyebrow">Step 2</span><h2>Choose your delivery plan</h2><div class="plan-grid"><label class="plan-choice"><input type="radio" name="frequency" value="weekly" checked><b>Weekly</b><span>1 delivery per week</span><strong>0% discount</strong></label><label class="plan-choice"><input type="radio" name="frequency" value="twice"><b>Twice a week</b><span>2 deliveries per week</span><strong>5% discount</strong></label><label class="plan-choice"><input type="radio" name="frequency" value="daily"><b>Daily</b><span>7 deliveries per week</span><strong>10% discount</strong></label></div>
 <div class="estimate"><div><span class="eyebrow">Your estimated 4-week subscription</span><h2 id="estimateTotal">₹796</h2><p id="estimateBasis" class="muted">₹199 per delivery × 4 deliveries</p></div><div class="estimate-lines"><div><span>Basket per delivery</span><b id="perDelivery">₹199</b></div><div><span>Deliveries in 4 weeks</span><b id="deliveryCount">4</b></div><div><span>4-week subtotal</span><b id="subtotal">₹796</b></div><div><span>Subscription discount</span><b id="discountLine">₹0 (0%)</b></div><div class="estimate-final"><span>You pay for 4 weeks</span><b id="finalTotal">₹796</b></div><div><span>You save</span><b id="savings">₹0</b></div></div></div>
 <p class="muted">This is an estimate shown before personal details. The 4-week plan is billed as one estimated cycle; recurring automatic payments are not enabled in this version.</p>
 </section>
 <section class="panel" style="margin-top:18px"><span class="eyebrow">Step 3</span><h2>Delivery schedule</h2><div class="grid"><label>Start date<input type="date" name="start_date" min="{{today}}" value="{{today}}" required></label><label id="dayOne">Preferred delivery day<select name="day_one"><option>Monday</option><option>Tuesday</option><option>Wednesday</option><option>Thursday</option><option>Friday</option><option>Saturday</option><option>Sunday</option></select></label><label id="dayTwo" style="display:none">Second delivery day<select name="day_two"><option>Thursday</option><option>Monday</option><option>Tuesday</option><option>Wednesday</option><option>Friday</option><option>Saturday</option><option>Sunday</option></select></label></div></section>
 <section class="panel" style="margin-top:18px"><span class="eyebrow">Step 4</span><h2>Where should we deliver?</h2><p class="muted">Your price estimate above is available without entering personal details. We only ask for these details when you're ready to submit your subscription request.</p><div class="grid"><label>Full name<input name="name" required autocomplete="name"></label><label>Mobile number<input name="phone" required pattern="[0-9+ -]{10,15}" autocomplete="tel"></label><label class="wide">Delivery address<textarea name="address" required placeholder="Enter the recipient's home delivery address"></textarea></label><label>PIN code<input name="pincode" inputmode="numeric" pattern="[0-9]{6}" required></label><label>Notes / dislikes<input name="note" placeholder="e.g. no brinjal, prefer less potato"></label></div><input type="hidden" name="custom_cart" id="customCart"><button class="btn" type="submit">Continue with subscription request →</button><p class="muted">Your request will be reviewed and confirmed by the Kaptron Fresh team before activation.</p></section>
 </form>
 <style>.basket-grid,.plan-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:13px;margin:14px 0}.basket-choice,.plan-choice{display:block;border:1px solid #dfe7db;border-radius:14px;padding:16px;cursor:pointer;background:#fff}.basket-choice:has(input:checked),.plan-choice:has(input:checked){border:2px solid #28734d;background:#f5faf2}.basket-choice input,.plan-choice input,.custom-toggle input{width:auto;margin-right:6px}.basket-icon{font-size:36px;margin:8px 0}.basket-choice h3{margin:5px 0;color:#123d2b}.basket-choice p{min-height:64px;color:#68766b;font-size:13px}.basket-price{font-size:22px;font-weight:800;color:#123d2b}.basket-price small{font-size:12px;font-weight:500}.custom-toggle{display:flex;gap:22px;flex-wrap:wrap;margin:18px 0}.custom-toggle label{font-size:14px}.plan-choice b,.plan-choice span,.plan-choice strong{display:block}.plan-choice span{font-size:13px;color:#68766b;margin:6px 0}.plan-choice strong{color:#28734d}.estimate{display:grid;grid-template-columns:1fr 1.2fr;gap:20px;background:#f0f6ec;border-radius:15px;padding:20px;margin-top:20px}.estimate h2{font-size:36px;margin:4px 0}.estimate-lines>div{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid #dce7d7}.estimate-final{font-size:18px;font-weight:800;color:#123d2b}@media(min-width:1001px){#customPicker .products{grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}#customPicker .products>.product{min-width:0;padding:10px;border-radius:12px}#customPicker .products>.product .emoji{height:66px;font-size:36px;border-radius:9px}#customPicker .products>.product h3{font-size:13px;line-height:1.25;margin:7px 0 2px;min-height:33px}#customPicker .products>.product>small{font-size:11px}#customPicker .products>.product .prodrow{gap:5px;align-items:center;margin-top:8px}#customPicker .products>.product .prodrow>b{font-size:14px}#customPicker .products>.product .qty{gap:3px}#customPicker .products>.product .qty button{width:26px;height:28px;font-size:16px}}@media(max-width:700px){.basket-grid,.plan-grid,.estimate{grid-template-columns:1fr}.basket-choice p{min-height:0}}
 </style>
 <script>
 const subCart={};
 const subPrices={ {% for p in products %}"{{p[0]}}":{{p[3]}},{% endfor %} };
 const basketData={ {% for key,b in baskets.items() %}"{{key}}":{"price":{{b.price}},"contents":{{b.contents|tojson}}}, {% endfor %} };
 const planData={weekly:{count:4,discount:0},twice:{count:8,discount:0.05},daily:{count:28,discount:0.10}};
 let selectedBasket='essential';
 const money=n=>'₹'+Math.round(n).toLocaleString('en-IN');
 function selectStandard(key){selectedBasket=key;document.getElementById('basketId').value=key;document.getElementById('basketContents').textContent=basketData[key].contents;document.querySelector('input[name=\"basket_mode\"][value=\"standard\"]').checked=true;setBasketMode('standard');updateEstimate();}
 function setBasketMode(mode){document.getElementById('basketType').value=mode;const custom=mode==='custom';document.getElementById('customPicker').style.display=custom?'block':'none';document.getElementById('basketContents').style.display=custom?'none':'block';document.querySelectorAll('.basket-choice').forEach(x=>x.style.opacity=custom?'.55':'1');updateEstimate();}
 document.addEventListener('click',e=>{const b=e.target.closest('.sub-qty');if(!b)return;const id=b.dataset.id;subCart[id]=Math.max(0,Math.min(50,(subCart[id]||0)+Number(b.dataset.delta)));document.getElementById('sq-'+id).textContent=subCart[id];updateEstimate();});
 document.querySelectorAll('input[name="frequency"]').forEach(x=>x.addEventListener('change',()=>{syncDays();updateEstimate();}));
 function syncDays(){const f=document.querySelector('input[name="frequency"]:checked').value;document.getElementById('dayTwo').style.display=f==='twice'?'block':'none';document.getElementById('dayOne').style.display=f==='daily'?'none':'block';}
 function getPerDelivery(){if(document.getElementById('basketType').value==='standard')return basketData[selectedBasket].price;return Object.entries(subCart).reduce((sum,[id,q])=>sum+(subPrices[id]||0)*q,0);}
 function updateEstimate(){const f=document.querySelector('input[name="frequency"]:checked').value,p=planData[f],per=getPerDelivery(),subtotal=per*p.count,discount=subtotal*p.discount,total=subtotal-discount;document.getElementById('estimateTotal').textContent=money(total);document.getElementById('estimateBasis').textContent=money(per)+' per delivery × '+p.count+' deliveries over 4 weeks';document.getElementById('perDelivery').textContent=money(per);document.getElementById('deliveryCount').textContent=p.count;document.getElementById('subtotal').textContent=money(subtotal);document.getElementById('discountLine').textContent=money(discount)+' ('+(p.discount*100)+'%)';document.getElementById('finalTotal').textContent=money(total);document.getElementById('savings').textContent=money(discount);}
 function prepareSubscription(){const custom=document.getElementById('basketType').value==='custom',per=getPerDelivery();if(custom&&per<199){alert('Please build a customised basket worth at least ₹199 per delivery.');return false;}if(custom){document.getElementById('customCart').value=JSON.stringify(subCart);}else{document.getElementById('customCart').value='{}';}return true;}
 syncDays();selectStandard('essential');updateEstimate();
 </script>'''
 return storefront_response()
@app.route('/subscribe', methods=['POST'])
def subscribe():
 frequency=request.form.get('frequency','weekly')
 plans={'weekly':(4,0.0),'twice':(8,0.05),'thrice':(12,0.10),'daily':(28,0.15)}
 if frequency not in plans: frequency='weekly'
 deliveries,discount=plans[frequency]
 basket_type=request.form.get('basket_type','standard')
 items=[]; per_delivery=0.0; basket_name=''
 if basket_type=='custom':
  try: cart=json.loads(request.form.get('custom_cart','{}'))
  except Exception: cart={}
  if not isinstance(cart,dict): cart={}
  for pid,qty in cart.items():
   if pid not in PM or PM[pid][5] != 'fresh': continue
   try: qty=max(0,min(50,int(qty)))
   except Exception: qty=0
   if qty:
    p=PM[pid]; line=p[3]*qty; per_delivery+=line; items.append({'name':p[1],'pack':p[2],'qty':qty,'price':p[3],'line':line,'emoji':p[4], **({'contents':STANDARD_BASKETS[pid.replace('basket-','')]['contents']} if pid.startswith('basket-') and pid.replace('basket-','') in STANDARD_BASKETS else {})})
  basket_name='Custom basket'
  if per_delivery<149: flash('Custom subscription basket must be at least ₹149 per delivery.'); return redirect('/subscriptions')
 else:
  basket_type='standard'; key=request.form.get('basket_id','essential')
  if key not in STANDARD_BASKETS:key='essential'
  b=STANDARD_BASKETS[key]; basket_name=b['name']; per_delivery=float(b['price'])
  items=[{'name':b['name'],'pack':b['weight'],'qty':1,'price':per_delivery,'line':per_delivery,'emoji':b['emoji'],'contents':b['contents']}]
 name=request.form.get('name','').strip(); phone=request.form.get('phone','').strip(); address=request.form.get('address','').strip(); landmark=request.form.get('landmark','').strip(); maps_link=request.form.get('maps_link','').strip(); pin=request.form.get('pincode','').strip(); note=request.form.get('note','').strip(); start=request.form.get('start_date','')
 try: lat=float(request.form.get('lat','')) if request.form.get('lat','').strip() else None
 except ValueError: lat=None
 try: lon=float(request.form.get('lon','')) if request.form.get('lon','').strip() else None
 except ValueError: lon=None
 if lat is not None and not (-90 <= lat <= 90): lat=None
 if lon is not None and not (-180 <= lon <= 180): lon=None
 if (lat is None) != (lon is None): lat=lon=None
 pin_source='Customer confirmed map pin' if lat is not None and lon is not None else ('Google Maps share link provided' if maps_link else 'Not shared')
 map_coords=coords_from_google_maps_link(maps_link)
 if map_coords: lat,lon=map_coords; pin_source='Customer confirmed map pin'
 accuracy_raw=request.form.get('accuracy','').strip()
 try: accuracy_value=max(0,min(100000,float(accuracy_raw))) if accuracy_raw else None
 except ValueError: accuracy_value=None
 if accuracy_value is not None: note=(note+' · ' if note else '')+f'GPS accuracy at initial capture: approximately ±{round(accuracy_value)} m (customer confirmed pin on map)'
 if landmark: address += ' · Landmark: '+landmark
 if maps_link: note = (note+' · ' if note else '')+'Google Maps: '+maps_link[:500]
 try: start_obj=date.fromisoformat(start); valid_date=start_obj>=date.today()
 except Exception: valid_date=False
 phone_digits=re.sub(r'\D','',phone)
 if not name or not re.fullmatch(r'[6-9]\d{9}',phone_digits) or not address or not maps_link or not re.fullmatch(r'\d{6}',pin) or not valid_date:
  flash('Please enter a valid name, 10-digit Indian mobile number, delivery address, Google Maps share link, valid 6-digit delivery PIN code and a valid start date.'); return redirect('/subscriptions')
 valid_days={'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'}
 d1=request.form.get('day_one','Monday'); d2=request.form.get('day_two','Thursday')
 if d1 not in valid_days or d2 not in valid_days: flash('Choose valid delivery days.'); return redirect('/subscriptions')
 if frequency=='daily': days='Every day'
 elif frequency=='weekly': days=d1
 elif frequency=='twice':
  if d1==d2: flash('Choose two different delivery days.'); return redirect('/subscriptions')
  days=d1+', '+d2
 else:
  d3=request.form.get('day_three','Saturday')
  if d1==d2 or d1==d3 or d2==d3: flash('Choose three different delivery days.'); return redirect('/subscriptions')
  days=d1+', '+d2+', '+d3
 total=round(per_delivery*deliveries*(1-discount),2)
 code='PVS'+datetime.now().strftime('%y%m%d')+'-'+secrets.token_hex(8).upper()
 with conn() as c:
  c.execute('INSERT INTO subscriptions(code,created,name,phone,address,pincode,note,basket_type,basket_name,items,per_delivery,deliveries,frequency,delivery_days,start_date,discount,total,lat,lon,geostatus) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(code,datetime.now().strftime('%Y-%m-%d %H:%M:%S'),name,phone,address,pin,note,basket_type,basket_name,json.dumps(items,ensure_ascii=False),per_delivery,deliveries,frequency,days,start,discount,total,lat,lon,pin_source))
 return redirect(url_for('subscription_confirmation',code=code))

@app.route('/subscription/<code>')
def subscription_confirmation(code):
 with conn() as c: row=c.execute('SELECT * FROM subscriptions WHERE code=?',(code,)).fetchone()
 if not row: abort(404)
 sub=dict(row); items=json.loads(sub['items'])
 body='''<section class="panel narrow"><span class="eyebrow">Subscription request received</span><h1>Thank you, {{s.name}}!</h1><p>Reference: <b>{{s.code}}</b></p><div class="line"><span>Basket</span><b>{{s.basket_name}}</b></div><div class="line"><span>Frequency</span><b>{{s.frequency|title}}</b></div><div class="line"><span>Deliveries</span><b>{{s.deliveries}} over 4 weeks</b></div><div class="line"><span>Delivery days</span><b>{{s.delivery_days}}</b></div><div class="line"><span>Start date requested</span><b>{{s.start_date}}</b></div><div class="line"><span>Per delivery</span><b>₹{{'%.0f'|format(s.per_delivery)}}</b></div><div class="line"><span>Plan discount</span><b>{{(s.discount*100)|int}}%</b></div><div class="line"><span>4-week plan total</span><b>₹{{'%.0f'|format(s.total)}}</b></div><p><b>Delivery address:</b> {{s.address}}, {{s.pincode}}</p>{% if s.lat is not none and s.lon is not none %}<p><a target="_blank" rel="noopener" href="https://www.google.com/maps?q={{s.lat}},{{s.lon}}">📍 Open confirmed delivery pin in Google Maps ↗</a></p>{% endif %}<p class="notice">Your subscription is currently pending confirmation. The team will confirm delivery dates, basket contents and payment before activation. This version does not auto-charge or auto-dispatch future orders.</p><a class="btn" href="/vegetables">Continue shopping</a></section>'''
 return storefront_content_response(body,'Subscription '+code,s=sub)

def coords_from_google_maps_link(value):
 if not value:return None
 from urllib.parse import urlparse
 try:
  parsed=urlparse(value.strip())
  host=(parsed.hostname or '').lower()
  allowed=('google.com','www.google.com','maps.google.com','maps.app.goo.gl','goo.gl')
  if not any(host==h or host.endswith('.'+h) for h in allowed):return None
  text=value.strip()
  for pattern in (r'@(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)',r'!3d(-?\d+(?:\.\d+)?)!4d(-?\d+(?:\.\d+)?)',r'[?&](?:q|query|ll)=(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)'):
   m=__import__('re').search(pattern,text)
   if m:
    lat,lon=float(m.group(1)),float(m.group(2))
    if -90<=lat<=90 and -180<=lon<=180:return lat,lon
  # Do not fetch customer-supplied URLs from the server; short-link expansion can create SSRF risk.
 except Exception:pass
 return None

@app.route('/checkout',methods=['POST'])
def checkout():
 try: cart=json.loads(request.form.get('cart','{}'))
 except: cart={}
 if not isinstance(cart,dict): cart={}
 items=[]; sub=0
 for pid,qty in cart.items():
  if pid not in PM or PM[pid][5] not in ('fresh','ready'): continue
  try: qty=max(0,min(50,int(qty)))
  except: qty=0
  if qty:
   p=PM[pid]; line=p[3]*qty; sub+=line; items.append({'name':p[1],'pack':p[2],'qty':qty,'price':p[3],'line':line,'emoji':p[4], **({'contents':STANDARD_BASKETS[pid.replace('basket-','')]['contents']} if pid.startswith('basket-') and pid.replace('basket-','') in STANDARD_BASKETS else {})})
 name=request.form.get('name','').strip(); phone=request.form.get('phone','').strip(); address=request.form.get('address','').strip(); landmark=request.form.get('landmark','').strip(); maps_link=request.form.get('maps_link','').strip(); pin=request.form.get('pincode','').strip(); note=request.form.get('note','').strip(); method=request.form.get('method','UPI')
 if landmark: address += ' · Landmark: '+landmark
 slot_note='Delivery window: next day 8:00–11:00 AM when booked before 5:00 PM; later orders move to the following available delivery day.'
 note=(note+' · ' if note else '')+slot_note
 try: lat=float(request.form.get('lat','')) if request.form.get('lat','').strip() else None
 except ValueError: lat=None
 try: lon=float(request.form.get('lon','')) if request.form.get('lon','').strip() else None
 except ValueError: lon=None
 if lat is not None and not (-90 <= lat <= 90): lat=None
 if lon is not None and not (-180 <= lon <= 180): lon=None
 if (lat is None) != (lon is None): lat=lon=None
 pin_source='Customer confirmed map pin' if lat is not None and lon is not None else 'Not shared'
 accuracy_raw=request.form.get('accuracy','').strip()
 try: accuracy_value=max(0,min(100000,float(accuracy_raw))) if accuracy_raw else None
 except ValueError: accuracy_value=None
 if accuracy_value is not None: note=(note+' · ' if note else '')+f'GPS accuracy at initial capture: approximately ±{round(accuracy_value)} m (customer confirmed pin on map)'
 map_coords=coords_from_google_maps_link(maps_link)
 if map_coords:lat,lon=map_coords;pin_source='Google Maps share link provided (coordinates resolved)'
 elif maps_link:pin_source='Google Maps share link provided'
 if maps_link: note=(note+' · ' if note else '')+'Google Maps: '+maps_link[:500]
 phone_digits=re.sub(r'\D','',phone)
 if not items or not name or not re.fullmatch(r'[6-9]\d{9}',phone_digits) or not address or not maps_link or not re.fullmatch(r'\d{6}',pin):
  flash('Please add products and enter a valid name, 10-digit Indian mobile number, delivery address, Google Maps share link and valid 6-digit PIN code.'); return redirect('/cart')
 if method not in ('UPI','COD'): method='UPI'
 try: fee=max(0,float(getset('delivery_fee','30'))); threshold=max(0,float(getset('free_threshold','99')))
 except (TypeError,ValueError): fee,threshold=30.0,499.0
 delivery=0 if sub>=threshold else fee; discount=0
 promo_phone=session.get('promo_phone','')
 if promo_phone and promo_phone.replace(' ','').replace('+','').replace('-','')==phone.replace(' ','').replace('+','').replace('-',''):
  with conn() as c: used=c.execute('SELECT COUNT(*) n FROM orders WHERE REPLACE(REPLACE(REPLACE(phone," ",""),"+",""),"-","")=?',(phone.replace(' ','').replace('+','').replace('-',''),)).fetchone()['n']
  if not used: discount=min(50,sub)
 total=max(0,sub+delivery-discount)
 code='PV'+datetime.now().strftime('%y%m%d')+'-'+secrets.token_hex(6).upper(); token=secrets.token_urlsafe(24)
 with conn() as c:
  cur=c.execute('INSERT INTO orders(code,public_token,created,name,phone,address,pincode,note,items,subtotal,delivery,total,method,lat,lon,geostatus,discount) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(code,token,datetime.now().strftime('%Y-%m-%d %H:%M:%S'),name,phone,address,pin,note,json.dumps(items,ensure_ascii=False),sub,delivery,total,method,lat,lon,pin_source if lat is not None and lon is not None else 'Not shared',discount)); oid=cur.lastrowid
  if discount: session.pop('promo_phone',None)
  visitor=request.form.get('visitor_id','')[:80]
  if visitor and request.cookies.get('pv_analytics_consent')=='granted':c.execute('INSERT INTO visitor_events(visitor_id,event,page,created) VALUES(?,?,?,?)',(visitor,'order_complete','/order',datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
 return redirect(url_for('confirmation',token=token))

@app.route('/order/<token>')
def confirmation(token):
 o=getorder_token(token)
 if not o: abort(404)
 items=json.loads(o['items'])
 body='''<section class="panel narrow"><span class="eyebrow">Order received</span><h1>Thank you, {{o.name}}!</h1><p>Order reference: <b>{{o.code}}</b></p><h2>Order summary</h2>{% for i in items %}<div class="line"><span>{{i.emoji}} {{i.name}} · {{i.pack}} × {{i.qty}}{% if i.contents %}<small>{{i.contents}}</small>{% endif %}</span><b>₹{{i.line}}</b></div>{% endfor %}<div class="line"><span>Subtotal</span><b>₹{{o.subtotal}}</b></div><div class="line"><span>Delivery</span><b>₹{{o.delivery}}</b></div>{% if o.discount %}<div class="line"><span>First order offer</span><b>−₹{{o.discount}}</b></div>{% endif %}<div class="line"><b>Total</b><b>₹{{o.total}}</b></div><p><b>Deliver to:</b> {{o.address}}, {{o.pincode}}</p>{% if o.lat is not none and o.lon is not none %}<p><a target="_blank" rel="noopener" href="https://www.google.com/maps?q={{o.lat}},{{o.lon}}">Open delivery pin in Google Maps ↗</a></p>{% endif %}<p><b>Payment:</b> {{o.method}} · {{o.payment}}</p>{% if o.method=='UPI' %}<div class="qr"><h2>Scan to pay ₹{{'%.2f'|format(o.total)}}</h2>{% if upi %}<img src="{{url_for('qr',token=o.public_token)}}"><p>UPI ID: <b>{{upi}}</b></p>{% else %}<p>UPI QR is not enabled yet. Store admin must add UPI ID in settings.</p>{% endif %}<small>Payment is not automatically verified. Store confirms receipt manually.</small></div>{% endif %}<a class="btn" href="/vegetables">Continue shopping</a><script>localStorage.removeItem('pureveggies_cart_v1');const n=document.getElementById('navCartCount');if(n)n.textContent='0';</script></section>'''
 return storefront_content_response(body,'Order '+o['code'],o=o,items=items,upi=getset('upi_id'))

@app.route('/order/<token>/qr.png')
def qr(token):
 o=getorder_token(token); upi=getset('upi_id').strip()
 if not o: abort(404)
 if not upi: abort(404)
 data='upi://pay?'+urlencode({'pa':upi,'pn':getset('business','Kaptron Fresh'),'am':f"{o['total']:.2f}",'cu':'INR','tn':'Order '+o['code']})
 img=qrcode.make(data); b=BytesIO(); img.save(b,format='PNG'); b.seek(0); return send_file(b,mimetype='image/png')

@app.route('/admin/login',methods=['GET','POST'])
def login():
 ip=request.remote_addr or 'unknown'; now=int(time.time())
 if request.method=='POST':
  with conn() as c:
   row=c.execute('SELECT * FROM admin_login_attempts WHERE ip=?',(ip,)).fetchone()
   if row and row['blocked_until']>now:
    flash('Too many unsuccessful attempts. Please wait before trying again.')
    return page('''<section class="panel narrow"><h1>Admin login</h1><p class="notice">Login temporarily locked. Please wait and try again.</p><a href="/">Return to store</a></section>''','Admin login')
  configured=os.getenv('ADMIN_PASSWORD','change-me-now')
  if configured!='change-me-now' and secrets.compare_digest(request.form.get('password',''),configured):
   with conn() as c:c.execute('DELETE FROM admin_login_attempts WHERE ip=?',(ip,))
   session.clear(); session['admin']=True; session.permanent=True
   target=request.args.get('next','/admin')
   if not target.startswith('/') or target.startswith('//') or '\\' in target: target='/admin'
   return redirect(target)
  with conn() as c:
   row=c.execute('SELECT * FROM admin_login_attempts WHERE ip=?',(ip,)).fetchone()
   attempts=(row['attempts']+1) if row and now-row['window_start']<900 else 1
   window=row['window_start'] if row and now-row['window_start']<900 else now
   blocked=now+900 if attempts>=5 else 0
   c.execute('INSERT INTO admin_login_attempts(ip,attempts,window_start,blocked_until) VALUES(?,?,?,?) ON CONFLICT(ip) DO UPDATE SET attempts=excluded.attempts,window_start=excluded.window_start,blocked_until=excluded.blocked_until',(ip,attempts,window,blocked))
  flash('Incorrect password')
 return page('''<section class="panel narrow"><h1>Admin login</h1><form method="post"><label>Password<input name="password" type="password" required autocomplete="current-password"></label><button class="btn">Sign in</button></form><p class="muted">Set a unique ADMIN_PASSWORD and SECRET_KEY before deployment. The default local demo password is intentionally disabled.</p></section>''','Admin login')

@app.route('/admin/logout',methods=['POST'])
def logout(): session.clear(); return redirect('/')

@app.route('/admin')
@admin
def dashboard():
 with conn() as c:
  orders=[dict(r) for r in c.execute('SELECT * FROM orders ORDER BY id DESC LIMIT 500').fetchall()]
  subs=[dict(r) for r in c.execute('SELECT * FROM subscriptions ORDER BY id DESC LIMIT 200').fetchall()]
  n=c.execute('SELECT COUNT(*) n FROM orders').fetchone()['n']; sales=c.execute("SELECT COALESCE(SUM(total),0) x FROM orders WHERE status!='Cancelled'").fetchone()['x']; today=datetime.now().strftime('%Y-%m-%d'); ts=c.execute("SELECT COALESCE(SUM(total),0) x FROM orders WHERE status!='Cancelled' AND created LIKE ?",(today+'%',)).fetchone()['x']; pending=c.execute("SELECT COUNT(*) n FROM orders WHERE status NOT IN ('Delivered','Cancelled')").fetchone()['n']
 for o in orders:o['itemslist']=json.loads(o['items'])
 estimated_cost=sales*0.65; estimated_profit=sales-estimated_cost
 body='''<div class="head"><div><span class="eyebrow">Secure admin area</span><h1>Admin dashboard</h1></div><div><a class="btn alt" href="/admin/insights">Visitor insights &amp; leads</a> <a class="btn alt" href="/admin/settings">Settings</a> <form method="post" action="/admin/logout" style="display:inline"><button class="btn alt" type="submit">Log out</button></form></div></div><div class="stats"><div class="stat"><small>Total orders</small><b>{{n}}</b></div><div class="stat"><small>Recorded sales</small><b>₹{{'%.0f'|format(sales)}}</b></div><div class="stat"><small>Today's sales</small><b>₹{{'%.0f'|format(ts)}}</b></div><div class="stat"><small>Open orders</small><b>{{pending}}</b></div><div class="stat"><small>Estimated produce cost · 65%</small><b>₹{{'%.0f'|format(estimated_cost)}}</b></div><div class="stat"><small>Estimated gross profit · 35%</small><b>₹{{'%.0f'|format(estimated_profit)}}</b></div></div><p class="notice">Profit is an illustrative estimate using a 65% produce-cost assumption. It excludes labour, packaging, rent, fuel, wastage, payment fees, tax and other overheads. Configure actual purchase costs before using this for business decisions.</p><form id="routeForm" method="post" action="/admin/route"></form><div class="head"><div><h2>Orders</h2><small>Select up to 10 open orders for route planning.</small></div><button class="btn" form="routeForm">Plan selected route →</button></div><div class="tablewrap"><table><thead><tr><th>Select</th><th>Order/time</th><th>Customer</th><th>Delivery address</th><th>Items</th><th>Total</th><th>Payment</th><th>Status</th><th>Update</th></tr></thead><tbody>{% for o in orders %}<tr><td><input type="checkbox" form="routeForm" name="order_ids" value="{{o.id}}" {% if o.status in ['Delivered','Cancelled'] %}disabled{% endif %}></td><td><b>{{o.code}}</b><small>{{o.created}}</small></td><td><b>{{o.name}}</b><small>{{o.phone}}</small></td><td>{{o.address}}<small>{{o.pincode}} · {{o.geostatus}}</small>{% if o.lat is not none and o.lon is not none %}<small><a target="_blank" rel="noopener" href="https://www.google.com/maps?q={{o.lat}},{{o.lon}}">📍 Open customer location in Google Maps</a></small>{% endif %}</td><td>{% for i in o.itemslist %}<small>{{i.name}} × {{i.qty}}</small>{% endfor %}</td><td>₹{{'%.0f'|format(o.total)}}</td><td>{{o.method}} · {{o.payment}}</td><td>{{o.status}}</td><td><form class="inlineform" method="post" action="/admin/update/{{o.id}}"><select name="status">{% for s in ['New','Confirmed','Preparing','Ready','Out for delivery','Delivered','Cancelled'] %}<option {% if o.status==s %}selected{% endif %}>{{s}}</option>{% endfor %}</select><select name="payment">{% for s in ['Pending','Paid','Failed','Refunded'] %}<option {% if o.payment==s %}selected{% endif %}>{{s}}</option>{% endfor %}</select><button>Save</button></form></td></tr>{% else %}<tr><td colspan="9">No orders yet.</td></tr>{% endfor %}</tbody></table></div><h2 style="margin-top:30px">Subscription requests</h2><div class="tablewrap"><table><thead><tr><th>Reference</th><th>Customer</th><th>Basket</th><th>Plan</th><th>Start / days</th><th>4-week total</th><th>Status</th><th>Update</th></tr></thead><tbody>{% for s in subs %}<tr><td>{{s.code}}<small>{{s.created}}</small></td><td>{{s.name}}<small>{{s.phone}}</small><small>{{s.address}}</small>{% if s.lat is not none and s.lon is not none %}<small><a target="_blank" rel="noopener" href="https://www.google.com/maps?q={{s.lat}},{{s.lon}}">📍 Open confirmed delivery pin</a></small>{% endif %}</td><td>{{s.basket_name}}<small>₹{{'%.0f'|format(s.per_delivery)}} per delivery</small></td><td>{{s.frequency}} · {{s.deliveries}} deliveries<small>{{(s.discount*100)|int}}% discount</small></td><td>{{s.start_date}}<small>{{s.delivery_days}}</small></td><td>₹{{'%.0f'|format(s.total)}}</td><td>{{s.status}} · {{s.payment}}</td><td><form class="inlineform" method="post" action="/admin/subscription/{{s.id}}"><select name="status">{% for v in ['Pending','Confirmed','Active','Paused','Completed','Cancelled'] %}<option {% if s.status==v %}selected{% endif %}>{{v}}</option>{% endfor %}</select><select name="payment">{% for v in ['Pending','Paid','Failed','Refunded'] %}<option {% if s.payment==v %}selected{% endif %}>{{v}}</option>{% endfor %}</select><button>Save</button></form></td></tr>{% else %}<tr><td colspan="8">No subscription requests yet.</td></tr>{% endfor %}</tbody></table></div><div class="notice">Dispatch start: Kaptron Plastics & Metals, Bhagwan Pur, opposite Hansa Industrial Park, Dera Bassi (temporary test depot). The address is geocoded on first route attempt if coordinates are not saved yet. Road-time matrix uses public OSRM demo services; review the route in Google Maps before dispatch.</div>'''
 return page(body,'Admin dashboard',orders=orders,subs=subs,n=n,sales=sales,ts=ts,pending=pending,estimated_cost=estimated_cost,estimated_profit=estimated_profit)

@app.route('/admin/insights')
@admin
def admin_insights():
 with conn() as c:
  today=datetime.now().strftime('%Y-%m-%d')
  visitors=c.execute('SELECT COUNT(DISTINCT visitor_id) n FROM visitor_events').fetchone()['n']
  today_visitors=c.execute('SELECT COUNT(DISTINCT visitor_id) n FROM visitor_events WHERE created LIKE ?',(today+'%',)).fetchone()['n']
  pageviews=c.execute("SELECT COUNT(*) n FROM visitor_events WHERE event='page_view'").fetchone()['n']
  leads_count=c.execute('SELECT COUNT(*) n FROM leads').fetchone()['n']
  new_leads=c.execute("SELECT COUNT(*) n FROM leads WHERE status='New'").fetchone()['n']
  events=c.execute('SELECT event,COUNT(*) n FROM visitor_events GROUP BY event ORDER BY n DESC').fetchall()
  pages=c.execute("SELECT page,COUNT(*) n FROM visitor_events WHERE event='page_view' GROUP BY page ORDER BY n DESC LIMIT 10").fetchall()
  leads=[dict(r) for r in c.execute('SELECT * FROM leads ORDER BY id DESC LIMIT 200').fetchall()]
 body='''<div class="head"><div><span class="eyebrow">Growth & customer acquisition</span><h1>Visitor insights & leads</h1><p class="muted">Analytics include only visitors who accepted optional analytics. Lead details are provided voluntarily.</p></div><a class="btn alt" href="/admin">← Admin dashboard</a></div>
 <div class="stats"><div class="stat"><small>Unique opted-in visitors</small><b>{{visitors}}</b></div><div class="stat"><small>Visitors today</small><b>{{today_visitors}}</b></div><div class="stat"><small>Page views</small><b>{{pageviews}}</b></div><div class="stat"><small>Total leads · New</small><b>{{leads_count}} · {{new_leads}}</b></div></div>
 <h2>Tracked shopping actions</h2><div class="stats">{% for e in events %}<div class="stat"><small>{{e.event|replace('_',' ')|title}}</small><b>{{e.n}}</b></div>{% else %}<p>No opted-in analytics events yet.</p>{% endfor %}</div>
 <h2>Most viewed pages</h2><div class="tablewrap"><table style="min-width:400px"><thead><tr><th>Page</th><th>Views</th></tr></thead><tbody>{% for p in pages %}<tr><td>{{p.page}}</td><td>{{p.n}}</td></tr>{% else %}<tr><td colspan="2">No page views recorded.</td></tr>{% endfor %}</tbody></table></div>
 <h2 style="margin-top:28px">Customer leads</h2><div class="tablewrap"><table><thead><tr><th>Date</th><th>Name / phone</th><th>PIN</th><th>Interest</th><th>Source</th><th>Permissions</th><th>Status</th><th>Update</th></tr></thead><tbody>{% for l in leads %}<tr><td>{{l.created}}</td><td><b>{{l.name}}</b><small>{{l.phone}}</small></td><td>{{l.pincode or '—'}}</td><td>{{l.interest}}</td><td>{{l.source_page}}</td><td>Contact: Yes<small>Offers: {{'Yes' if l.offers_consent else 'No'}}</small></td><td>{{l.status}}</td><td><form class="inlineform" method="post" action="/admin/lead/{{l.id}}"><select name="status">{% for st in ['New','Contacted','Converted','Do not contact'] %}<option {% if l.status==st %}selected{% endif %}>{{st}}</option>{% endfor %}</select><button>Save</button></form></td></tr>{% else %}<tr><td colspan="8">No leads captured yet.</td></tr>{% endfor %}</tbody></table></div>
 <p class="notice">Visitor analytics are consent-based and anonymous. The system does not reveal the identity of someone who only browses. A lead becomes identifiable only after the visitor submits their details and agrees to be contacted.</p>'''
 return page(body,'Visitor insights',visitors=visitors,today_visitors=today_visitors,pageviews=pageviews,leads_count=leads_count,new_leads=new_leads,events=events,pages=pages,leads=leads)

@app.route('/admin/lead/<int:lid>',methods=['POST'])
@admin
def update_lead(lid):
 status=request.form.get('status','New')
 if status not in ['New','Contacted','Converted','Do not contact']:status='New'
 with conn() as c:c.execute('UPDATE leads SET status=? WHERE id=?',(status,lid))
 flash('Lead status updated');return redirect('/admin/insights')

@app.route('/admin/subscription/<int:sid>',methods=['POST'])
@admin
def update_subscription(sid):
 status=request.form.get('status','Pending'); payment=request.form.get('payment','Pending')
 if status not in ['Pending','Confirmed','Active','Paused','Completed','Cancelled']:status='Pending'
 if payment not in ['Pending','Paid','Failed','Refunded']:payment='Pending'
 with conn() as c:c.execute('UPDATE subscriptions SET status=?,payment=? WHERE id=?',(status,payment,sid))
 flash('Subscription updated');return redirect('/admin')

@app.route('/admin/update/<int:oid>',methods=['POST'])
@admin
def update(oid):
 if not getorder(oid): abort(404)
 status=request.form.get('status','New'); payment=request.form.get('payment','Pending')
 if status not in ['New','Confirmed','Preparing','Ready','Out for delivery','Delivered','Cancelled']: status='New'
 if payment not in ['Pending','Paid','Failed','Refunded']: payment='Pending'
 with conn() as c:c.execute('UPDATE orders SET status=?,payment=? WHERE id=?',(status,payment,oid))
 flash('Order updated'); return redirect('/admin')

@app.route('/admin/reviews', methods=['GET','POST'])
@admin
def admin_reviews():
 if request.method=='POST':
  rid=request.form.get('review_id','')
  action=request.form.get('action','')
  if action in ('Approved','Rejected'):
   with conn() as c: c.execute('UPDATE customer_reviews SET status=? WHERE id=?',(action,rid))
  return redirect('/admin/reviews')
 with conn() as c:
  rows=[dict(r) for r in c.execute('SELECT * FROM customer_reviews ORDER BY id DESC LIMIT 200').fetchall()]
 body='''<section class="panel"><span class="eyebrow">Customer voice</span><h1>Website review moderation</h1><p class="muted">Only approved reviews appear on the public Kaptron Fresh feedback page. Google reviews are managed separately in your Google Business Profile.</p>{% for r in rows %}<article class="panel" style="margin:12px 0;padding:16px"><b>{{r.name}}</b> · {{r.rating}}/5 · {{r.status}}<p>{{r.review}}</p><small>{{r.created}}</small><form method="post" style="display:flex;gap:8px;margin-top:10px"><input type="hidden" name="review_id" value="{{r.id}}"><button class="btn" name="action" value="Approved">Approve</button><button class="btn alt" name="action" value="Rejected">Reject</button></form></article>{% else %}<p>No customer reviews yet.</p>{% endfor %}<a href="/admin/reviews">Manage website reviews</a> · <p><a href="/admin/reviews">Manage customer reviews</a></p><a href="/admin">← Dashboard</a></section>'''
 return page(body,'Review moderation',rows=rows)

@app.route('/admin/settings',methods=['GET','POST'])
@admin
def settings():
 keys=['upi_id','business','delivery_fee','free_threshold','depot_address','depot_lat','depot_lon','contact_phone','contact_email','google_review_url']
 if request.method=='POST':
  with conn() as c:
   for k in keys:c.execute('INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v',(k,request.form.get(k,'').strip()))
  flash('Settings saved'); return redirect('/admin/settings')
 s={k:getset(k) for k in keys}
 body='''<section class="panel narrow"><span class="eyebrow">Configuration</span><h1>Store settings</h1><form method="post"><label>Business name<input name="business" value="{{s.business}}"></label><label>UPI ID / VPA<input name="upi_id" value="{{s.upi_id}}" placeholder="yourname@bank"></label><div class="grid"><label>Delivery fee ₹<input name="delivery_fee" type="number" value="{{s.delivery_fee}}"></label><label>Free delivery above ₹<input name="free_threshold" type="number" value="{{s.free_threshold}}"></label><label class="wide">Dispatch depot address<input name="depot_address" value="{{s.depot_address}}" placeholder="Business name, street, city, state, PIN, India"></label><label>Depot latitude<input name="depot_lat" value="{{s.depot_lat}}" placeholder="Auto-filled from depot address"></label><label>Depot longitude<input name="depot_lon" value="{{s.depot_lon}}" placeholder="Auto-filled from depot address"></label><label>Customer contact phone<input name="contact_phone" value="{{s.contact_phone}}" placeholder="+91 98XXXXXXXX"></label><label>Customer contact email<input name="contact_email" type="email" value="{{s.contact_email}}" placeholder="care@kaptronfresh.in"></label><label class="wide">Google Business Profile review link<input name="google_review_url" value="{{s.google_review_url}}" placeholder="Paste your Google 'write a review' link"></label></div><button class="btn">Save settings</button></form><p class="muted">The temporary dispatch address is Kaptron Plastics And Metals, Bhagwan Pur, opposite Hansa Industrial Park, Dera Bassi. If coordinates are blank, the route planner will try to geocode this address and save the result. Verify the pin before dispatch. UPI QR only initiates payment; the admin must verify the payment in the bank/UPI app.</p><a href="/admin">← Dashboard</a></section>'''
 return page(body,'Settings',s=s)

# Route planner: geocode selected order addresses, query road matrix, nearest-neighbour + 2-opt.
def hav(a,b):
 r=6371; p1,p2=math.radians(a[0]),math.radians(b[0]); dp=math.radians(b[0]-a[0]); dl=math.radians(b[1]-a[1]); h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2; return 2*r*math.asin(math.sqrt(h))
def geocode(addr,pin):
 try:
  r=requests.get('https://nominatim.openstreetmap.org/search',params={'q':f'{addr}, {pin}, India','format':'jsonv2','limit':1,'countrycodes':'in'},headers={'User-Agent':'KaptronFreshRoutePlanner/1.0 contact: admin@pureveggies.local'},timeout=15); r.raise_for_status(); d=r.json()
  if d:return (float(d[0]['lat']),float(d[0]['lon']))
 except Exception:pass
 return None
def matrix_road(coords):
 loc=';'.join(f'{lon},{lat}' for lat,lon in coords); r=requests.get('https://router.project-osrm.org/table/v1/driving/'+loc,params={'annotations':'duration,distance'},timeout=25); r.raise_for_status(); j=r.json()
 if j.get('code')!='Ok':raise RuntimeError('OSRM route matrix unavailable')
 return j['durations'],j['distances']
def optimise(m):
 # Nearest-neighbour initial route, followed by repeated best-improvement 2-opt.
 n=len(m); remaining=set(range(1,n)); route=[0]
 while remaining:
  last=route[-1]
  nxt=min(remaining,key=lambda j:m[last][j] if m[last][j] is not None else 1e12)
  route.append(nxt);remaining.remove(nxt)
 def cost(path):return sum((m[path[i]][path[i+1]] if m[path[i]][path[i+1]] is not None else 1e12) for i in range(len(path)-1))
 improved=True
 while improved:
  improved=False;best_cost=cost(route);best_route=route
  for i in range(1,n-1):
   for k in range(i+1,n):
    candidate=route[:i]+list(reversed(route[i:k+1]))+route[k+1:]
    candidate_cost=cost(candidate)
    if candidate_cost+0.01<best_cost:best_cost=candidate_cost;best_route=candidate
  if best_route is not route:route=best_route;improved=True
 return route

@app.route('/admin/route',methods=['POST'])
@admin
def route():
 ids=list(dict.fromkeys(request.form.getlist('order_ids')))[:10]; selected=[]
 for x in ids:
  try:o=getorder(int(x))
  except:o=None
  if o and o['status'] not in ('Delivered','Cancelled'):selected.append(o)
 try:
  depot=(float(getset('depot_lat')),float(getset('depot_lon')))
  if not (-90<=depot[0]<=90 and -180<=depot[1]<=180):raise ValueError('out of range')
 except Exception:
  depot_address=getset('depot_address','Kaptron Plastics And Metals, Bhagwan Pur, opposite Hansa Industrial Park, Dera Bassi, Punjab 140507, India')
  depot=(geocode(depot_address,'140507') or geocode('Opposite Hansa Industrial Park, Bhagwan Pur, Dera Bassi, Punjab 140507','140507')) if depot_address else None
  if depot:
   with conn() as c:
    c.execute('INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v',('depot_lat',str(depot[0])))
    c.execute('INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v',('depot_lon',str(depot[1])))
  else:
   flash('Could not find the Kaptron dispatch depot automatically. Check the depot address in Settings, or enter its exact latitude and longitude from Google Maps.');return redirect('/admin/settings')
 if not selected:flash('Select at least one order.');return redirect('/admin')
 coords=[depot]; valid=[]
 for o in selected:
  pos=(o['lat'],o['lon']) if o['lat'] is not None and o['lon'] is not None else geocode(o['address'],o['pincode'] or '')
  if pos:
   if o['lat'] is None:
    with conn() as c:c.execute("UPDATE orders SET lat=?,lon=?,geostatus='Geocoded' WHERE id=?",(pos[0],pos[1],o['id']))
   coords.append(pos);valid.append(o);time.sleep(1.05)
  else:
   with conn() as c:c.execute("UPDATE orders SET geostatus='Needs precise address' WHERE id=?",(o['id'],))
 if not valid:flash('Could not locate selected addresses. Add complete address and PIN code.');return redirect('/admin')
 provider='OSRM road-time estimate'
 try: durations,distances=matrix_road(coords); m=durations
 except Exception:
  provider='Straight-line fallback — approximate, not road travel time';m=[[hav(a,b)*2.5 for b in coords] for a in coords];distances=None
 for i in range(len(m)):
  for j in range(len(m)):
   if m[i][j] is None:m[i][j]=hav(coords[i],coords[j])*2.5
 order=optimise(m); stops=[valid[i-1] for i in order if i]; ordered_coords=[coords[i] for i in order]
 mins=sum(m[order[i]][order[i+1]] for i in range(len(order)-1))/60
 if distances:km=sum((distances[order[i]][order[i+1]] or 0) for i in range(len(order)-1))/1000
 else:km=sum(hav(ordered_coords[i],ordered_coords[i+1]) for i in range(len(ordered_coords)-1))
 maps='https://www.google.com/maps/dir/'+ '/'.join(f'{a},{b}' for a,b in ordered_coords)
 body='''<section class="panel"><span class="eyebrow">Delivery planning</span><h1>Suggested delivery sequence</h1><p><b>Starting point:</b> {{depot_address}}</p><p class="muted">{{provider}}</p><div class="stats"><div class="stat"><small>Stops</small><b>{{stops|length}}</b></div><div class="stat"><small>Estimated drive time</small><b>{{mins|round|int}} min</b></div><div class="stat"><small>Estimated distance</small><b>{{'%.1f'|format(km)}} km</b></div></div><ol class="route">{% for o in stops %}<li><b>{{loop.index}}. {{o.name}} · {{o.code}}</b><p>{{o.address}}, {{o.pincode}}</p><small>{{o.phone}}</small>{% if o.lat is not none and o.lon is not none %}<p><a target="_blank" rel="noopener" href="https://www.google.com/maps?q={{o.lat}},{{o.lon}}">Open exact customer pin ↗</a></p>{% endif %}</li>{% endfor %}</ol><a class="btn" target="_blank" rel="noopener" href="{{maps}}">Open route in Google Maps ↗</a><p class="muted">This is an optimisation estimate from the depot through the selected stops; it does not include a return to the depot. It is not a guaranteed globally shortest route and excludes live traffic, parking, building access and delivery windows. Check route before dispatch.</p><a href="/admin">← Back to dashboard</a></section>'''
 return page(body,'Delivery route',provider=provider,stops=stops,mins=mins,km=km,maps=maps,depot_address=getset('depot_address','Kaptron Plastics And Metals, Dera Bassi, Punjab, India'))

@app.route('/health')
def health():return {'status':'ok','service':'Kaptron Fresh'}

init_db()

if __name__=='__main__':
 app.run(host='127.0.0.1',port=int(os.getenv('PORT','5000')),debug=False)



CSS += r"""
/* Product imagery consistency fix — Dec 2026 */
.pv-product-art{background:#fafbf8!important}
.pv-product-art .product-photo{object-fit:contain!important;object-position:center!important;background:#fafbf8!important}
.kf-home-refined .kf-top-five .kf-shortcut-image{display:flex!important;align-items:center!important;justify-content:center!important;height:125px!important;min-height:125px!important;max-height:125px!important;flex:0 0 125px!important;overflow:hidden!important;padding:8px!important;background:#fafbf8!important}
.kf-home-refined .kf-top-five .kf-shortcut-image img{display:block!important;width:100%!important;height:100%!important;max-width:100%!important;max-height:100%!important;object-fit:contain!important;object-position:center!important}
.kf-home-refined .kf-top-five .kf-shortcut-meta{position:relative!important;z-index:2!important;display:flex!important;flex:0 0 auto!important;min-height:68px!important;background:#fff!important;overflow:visible!important}
.kf-home-refined .kf-top-five .kf-shortcut-meta b{display:block!important;line-height:1.3!important;white-space:normal!important;overflow-wrap:anywhere!important}
"""
