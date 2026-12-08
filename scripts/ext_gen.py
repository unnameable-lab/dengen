import osmium,json,sys,math
src,dst=sys.argv[1],sys.argv[2]
def area(rings):
    s=0
    for r in rings:
        pts=[(n.lon,n.lat) for n in r]
        if len(pts)<3: continue
        la0=pts[0][1];kx=111.32*math.cos(math.radians(la0))*1000;ky=110.57*1000
        a=0
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]): a+=(x1*kx)*(y2*ky)-(x2*kx)*(y1*ky)
        s+=abs(a)/2
    return s
W=[];S=[]
fp=osmium.FileProcessor(src).with_locations().with_areas().with_filter(osmium.filter.KeyFilter('power'))
for o in fp:
    t=dict(o.tags)
    if t.get('power')=='generator' and t.get('generator:source')=='wind' and o.is_node():
        W.append([round(o.location.lat,5),round(o.location.lon,5),t.get('generator:output:electricity',''),t.get('name',''),t.get('operator','')])
    elif t.get('power')=='plant' and t.get('plant:source','').startswith('solar') and o.is_area():
        rings=list(o.outer_rings());pts=[n for r in rings for n in r]
        a=area(rings)
        if a<50000: continue  # keep >=5ha
        S.append([round(sum(p.lat for p in pts)/len(pts),5),round(sum(p.lon for p in pts)/len(pts),5),round(a/1e4,1),t.get('name',''),t.get('operator',''),t.get('plant:output:electricity',''),t.get('start_date','')])
json.dump({'wind':W,'solar':S},open(dst,'w'),ensure_ascii=False)
print(src,len(W),len(S))
