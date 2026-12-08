import json,glob,re,math,csv,collections
def mw(v):
    m=re.match(r'\s*([\d.]+)\s*(GW|MW|kW|W)?',(v or '').replace(',',''))
    if not m: return None
    return float(m[1])*{'GW':1000,'MW':1,'kW':.001,'W':1e-6}[m[2] or 'W']
def d(a,b,c,e): return math.hypot((b-e)*111.32*math.cos(math.radians(a)),(a-c)*110.57)
# land polygons for offshore test
pref=json.load(open('/home/claude/allmap/data/pref.json'))
polys=[]
for f in pref['features']:
    g=f['geometry'];cs=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for p in cs:
        r=p[0];xs=[x for x,y in r];ys=[y for x,y in r];polys.append((min(xs),max(xs),min(ys),max(ys),r))
def onland(la,lo):
    for x0,x1,y0,y1,r in polys:
        if not(x0<=lo<=x1 and y0<=la<=y1): continue
        ins=False;j=len(r)-1
        for i in range(len(r)):
            xi,yi=r[i];xj,yj=r[j]
            if (yi>la)!=(yj>la) and lo<(xj-xi)*(la-yi)/(yj-yi)+xi: ins=not ins
            j=i
        if ins: return True
    return False
OUT=[] # [cat, sub, name, operator, la, lo, MW, extra, src]
# ---- OSM plants
A=[];[A.extend(json.load(open(f))) for f in glob.glob('/home/claude/dl/osm/*.all.json')]
def cat_of(s):
    s=s.lower()
    if 'geothermal' in s: return '地熱',''
    if 'nuclear' in s: return None,None
    if 'coal' in s: return '火力','石炭'
    if 'gas' in s or 'lng' in s: return '火力','ガス'
    if 'oil' in s or 'diesel' in s: return '火力','石油'
    if 'biomass' in s or 'biogas' in s: return 'バイオマス・廃棄物','バイオマス'
    if 'waste' in s: return 'バイオマス・廃棄物','廃棄物'
    return None,None
for a in A:
    t=a[4];c,s=cat_of(t.get('plant:source',''))
    if not c: continue
    OUT.append([c,s,t.get('name:ja') or t.get('name') or '',t.get('operator',''),a[2],a[3],mw(t.get('plant:output:electricity')),'','O'])
# ---- GPPD supplement (thermal, geothermal, solar>=10)
G=[r for r in csv.DictReader(open('/home/claude/dl/gppd/g.csv')) if r['country']=='JPN']
fmap={'Coal':('火力','石炭'),'Gas':('火力','ガス'),'Oil':('火力','石油'),'Geothermal':('地熱',''),'Waste':('バイオマス・廃棄物','廃棄物'),'Biomass':('バイオマス・廃棄物','バイオマス')}
add=0;fill=0
for r in G:
    if r['primary_fuel'] not in fmap: continue
    c,s=fmap[r['primary_fuel']];la,lo,m=float(r['latitude']),float(r['longitude']),float(r['capacity_mw'])
    near=[o for o in OUT if o[0]==c and d(la,lo,o[4],o[5])<3]
    if near:
        o=min(near,key=lambda o:d(la,lo,o[4],o[5]))
        if not o[6]: o[6]=m;fill+=1
        if not o[2]: o[2]=r['name']
        continue
    OUT.append([c,s,r['name'],r['owner'],la,lo,m,'','G']);add+=1
print('gppd add',add,'fill',fill)
# drop tiny/unknown unnamed thermal
OUT=[o for o in OUT if o[2] or (o[6] and o[6]>=1)]
# ---- hydro (public suiryoku)
H=json.load(open('/home/claude/suiryoku/data/plants.json'))
for h in H:
    OUT.append(['水力','揚水' if h[0]=='p' else '一般',h[1],h[2],h[4],h[5],round(h[6]/1000,3) if h[6] else None,'',h[8]])
print(collections.Counter(h[0] for h in H))
# ---- nuclear
N=json.load(open('/home/claude/nuc/data/npp.json'))
for s in N['sites']:
    rs=[r for r in N['reactors'] if r[0]==s[0]]
    live=[r for r in rs if r[5] not in('廃止','計画中')];run=[r for r in rs if r[5]=='再稼働']
    sub='再稼働' if run else ('廃止' if all(r[5]=='廃止' for r in rs) else '停止・建設・計画')
    OUT.append(['原子力',sub,s[1],s[2],s[4],s[5],sum(r[3] for r in (live or rs)),f'{len(run)}/{len(rs)}基 再稼働','J'])
# ---- wind: cluster turbines
W=[];S=[]
for f in glob.glob('/home/claude/dl/osm/*.gen.json'):
    g=json.load(open(f));W+=g['wind'];S+=g['solar']
seen=set();uniq=[]
for w in W:
    k=(w[0],w[1])
    if k not in seen: seen.add(k);uniq.append(w)
W=uniq;n=len(W);par=list(range(n))
def fd(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
idx=collections.defaultdict(list)
for i,w in enumerate(W): idx[(int(w[0]*50),int(w[1]*50))].append(i)
for i,w in enumerate(W):
    gx,gy=int(w[0]*50),int(w[1]*50)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for j in idx[(gx+dx,gy+dy)]:
                if j>i and d(w[0],w[1],W[j][0],W[j][1])<1.5: par[fd(i)]=fd(j)
cl=collections.defaultdict(list)
for i in range(n): cl[fd(i)].append(W[i])
wf=0
for ms in cl.values():
    la=sum(m[0] for m in ms)/len(ms);lo=sum(m[1] for m in ms)/len(ms)
    caps=[mw(m[2]) for m in ms];known=[c for c in caps if c]
    cap=round(sum(known)/len(known)*len(ms),1) if known else None
    off=False
    nm=collections.Counter(m[3] for m in ms if m[3]).most_common(1);op=collections.Counter(m[4] for m in ms if m[4]).most_common(1)
    OUT.append(['風力','洋上' if off else '陸上',nm[0][0] if nm else '',op[0][0] if op else '',round(la,5),round(lo,5),cap,f'{len(ms)}基'+('' if known else '（出力不明）'),'O']);wf+=1
print('windfarms',wf,'turbines',n)
# ---- solar large: OSM area>=10ha or output>=10MW, plus GPPD Wiki-Solar>=10MW
sol=[]
for s in S:
    m=mw(s[5]);est=m if m else s[2]*0.6
    if est<10: continue
    sol.append(['太陽光','大規模',s[3],s[4],s[0],s[1],round(m,1) if m else None,f'敷地 約{s[2]:.0f}ha'+('' if m else f'（出力は推定 約{s[2]*0.6:.0f}MW）'),'O'])
for r in G:
    if r['primary_fuel']!='Solar' or float(r['capacity_mw'])<10: continue
    la,lo=float(r['latitude']),float(r['longitude'])
    near=[o for o in sol if d(la,lo,o[4],o[5])<2]
    if near:
        o=near[0]
        if not o[6]: o[6]=float(r['capacity_mw']);o[7]=o[7].split('（')[0]
        if not o[2]: o[2]=r['name']
        continue
    sol.append(['太陽光','大規模',r['name'],r['owner'],la,lo,float(r['capacity_mw']),'','G'])
OUT+=sol
DROP={'Aioi','Higashi Niigata Minato Power Plant','Shin Anegasaki Power Plant','Osaki power station','Tokuyama Central power station','火力発電所','大井火力発電所跡地','Kainan','Owase Mita','Tanagawa Daini','Itoigawa power station','Tosa Power Station','Mitsubishi Materials Kyushu Plant power station'}
OUT=[o for o in OUT if o[2] not in DROP and o[6]!=0]
for o in OUT:
    if o[2]=='糸魚川発電所' and not o[6]: o[6]=149.0
ded=[]
for o in OUT:
    if o[0] in('火力','地熱','バイオマス・廃棄物') and any(q[0]==o[0] and q[2]==o[2] and d(o[4],o[5],q[4],q[5])<1.5 for q in ded): continue
    ded.append(o)
OUT=ded
OUT=[o for o in OUT if o[2]!='Hachijojima']
for o in OUT:
    if o[2]=='Mori': o[2:4]=['森地熱発電所','北海道電力'];o[6]=25.0
    if o[2]=='九州電力 滝上発電所': o[2]='滝上発電所'
OUT.append(['地熱','','山葵沢地熱発電所','湯沢地熱',39.03,140.62,46.2,'2019年運転開始（位置は概略）','H'])
OUT.append(['地熱','','安比地熱発電所','安比地熱',39.93,140.98,14.9,'2024年運転開始（位置は概略）','H'])
OFF=[['能代港洋上風力発電所','秋田洋上風力発電',40.215,140.005,84.0,'4.2MW×20基・着床式・2022年12月運転開始'],
['秋田港洋上風力発電所','秋田洋上風力発電',39.765,140.040,54.6,'4.2MW×13基・着床式・2023年1月運転開始'],
['石狩湾新港洋上風力発電所','JERA',43.21112,141.25645,112.0,'8MW×14基・着床式・2024年1月運転開始'],
['北九州響灘洋上ウィンドファーム','ひびきウインドエナジー',33.975,130.755,220.0,'9.6MW×25基級・着床式・2026年3月運転開始'],
['五島洋上ウィンドファーム','五島フローティングウィンドファーム',32.76801,128.75777,16.8,'2.1MW×8基・浮体式・2026年1月運転開始'],
['銚子沖洋上風力発電所','東京電力RP',35.682,140.815,2.4,'1基・着床式（実証機を引き継ぎ）']]
OUT=[o for o in OUT if not(o[0]=='風力' and any(d(o[4],o[5],f[2],f[3])<2.2 for f in OFF))]
for f in OFF: OUT.append(['風力','洋上',f[0],f[1],f[2],f[3],f[4],f[5]+'（位置は概略）','H'])
for o in OUT:
    o[4]=round(o[4],5);o[5]=round(o[5],5)
    if o[6] is not None: o[6]=round(o[6],3)
json.dump(OUT,open('/home/claude/allmap/data/plants.json','w'),ensure_ascii=False,separators=(',',':'))
c=collections.Counter((o[0],o[1]) for o in OUT);print(sorted(c.items()))
m=collections.defaultdict(float)
for o in OUT: m[o[0]]+=o[6] or 0
print({k:round(v) for k,v in m.items()})
for o in OUT:
    if o[0]=='風力' and o[1]=='洋上': print(o)
