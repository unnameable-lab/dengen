# 名前のない発電所（主にOSMの風車群・太陽光の敷地）に、所在地から仮の名前を付ける
# 住所の代表点: Geolonia japanese-addresses（data/latest.csv）の町丁目の緯度経度。最も近い町丁目を採る
# 使い方: python3 scripts/name_fill.py <latest.csv>
import csv,json,math,re,sys
pts=[]
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
    try: la,lo=float(r['緯度']),float(r['経度'])
    except ValueError: continue
    oaza=re.sub(r'[一二三四五六七八九十〇0-9０-９]+丁目$','',r['大字町丁目名'])
    pts.append((la,lo,r['都道府県名'],r['市区町村名'],oaza))
grid={}
for p in pts: grid.setdefault((int(p[0]*10),int(p[1]*10)),[]).append(p)
def near(la,lo):
    best=None
    for rr in range(1,40):
        gi,gj=int(la*10),int(lo*10)
        for i in range(gi-rr,gi+rr+1):
            for j in range(gj-rr,gj+rr+1):
                for p in grid.get((i,j),()):
                    d=(p[0]-la)**2+((p[1]-lo)*math.cos(math.radians(la)))**2
                    if best is None or d<best[0]: best=(d,p)
        if best: return best[1]
P=json.load(open('data/plants.json'))
n=0
for o in P:
    if o[2] and o[2]!='（名称未登録）': continue
    p=near(o[4],o[5])
    kind=o[1] if o[0]=='バイオマス・廃棄物' else o[0]
    o[2]=f'{p[3]}{p[4]}付近の{kind}発電所'
    o[7]=(o[7]+'／' if o[7] else '')+f'名称不明のため所在地（{p[2]}）から仮に付けた名前'
    n+=1
json.dump(P,open('data/plants.json','w'),ensure_ascii=False,separators=(',',':'))
print(n)
