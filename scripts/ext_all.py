import osmium,json,sys
src,dst=sys.argv[1],sys.argv[2]
out=[]
fp=osmium.FileProcessor(src).with_locations().with_areas().with_filter(osmium.filter.KeyFilter('power'))
for o in fp:
    t=dict(o.tags)
    if t.get('power')!='plant': continue
    if o.is_node(): lat,lon=o.location.lat,o.location.lon; typ='n'
    elif o.is_way():
        if o.is_closed(): continue
        pts=[n.location for n in o.nodes if n.location.valid()]
        if not pts: continue
        lat=sum(p.lat for p in pts)/len(pts); lon=sum(p.lon for p in pts)/len(pts); typ='w'
    elif o.is_area():
        pts=[n for r in o.outer_rings() for n in r]
        if not pts: continue
        lat=sum(p.lat for p in pts)/len(pts); lon=sum(p.lon for p in pts)/len(pts); typ='a'+('w' if o.from_way() else 'r')
    else: continue
    keep={k:v for k,v in t.items() if k in('name','name:ja','operator','plant:source','plant:output:electricity','plant:method','plant:storage','start_date','wikidata','name:en')}
    out.append([typ,o.id if not o.is_area() else o.orig_id(),round(lat,5),round(lon,5),keep])
json.dump(out,open(dst,'w'),ensure_ascii=False)
print(src,len(out))
