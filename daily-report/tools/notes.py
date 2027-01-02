import json, sys, html
import os
S=os.environ.get('S','/tmp/claude-0/-home-user-jas-lola-charlie/84acea6c-1193-59d1-8e21-164804e8a510/scratchpad')
# day -> (x of AM column, image top y)
DAY={'26':(-7400,4757),'27':(-5280,4757),'28':(-3160,4757),'29':(-1040,4757),'31':(3200,4757),'07':(-7400,20777),'08':(-5280,20777),'09':(-3160,20777),'10':(-1040,20777),'11':(1080,20777),'12':(3200,20777),'13':(5320,20777),'14':(-7400,23427),'15':(-5280,23427),'16':(-3160,23427),'17':(-1040,23427),'18':(1080,23427),'19':(3200,23427),'20':(5320,23427),'21':(-7400,26077),'22':(-5280,26077),'23':(-3160,26077),'24':(-5280,15477),'25':(-3160,15477),'26':(3200,26077),'27':(5320,26077),'28':(3200,15477),'29':(5320,15477),'30':(-7400,18127),'01':(-5280,18127),'02':(-3160,18127),'03':(-1040,18127),'04':(1080,18127),'05':(3200,18127),'06':(5320,18127)}
MONTH={'07':'12','08':'12','09':'12','10':'12','11':'12','12':'12','13':'12','14':'12','15':'12','16':'12','17':'12','18':'12','19':'12','20':'12','21':'12','22':'12','23':'12','24':'11','25':'11','26':'12','27':'12','28':'11','29':'11','30':'11','01':'12','02':'12','03':'12','04':'12','05':'12','06':'12'}  # day -> month, default October
DAY.update({'28':(-7400,28727),'29':(-5280,28727),'30':(-3160,28727),'31':(-1040,28727),'01':(1080,28727),'02':(3200,28727),'03':(5320,28727)})  # w/c 28 Dec
MONTH.update({'28':'12','29':'12','30':'12','31':'12','01':'01','02':'01','03':'01'})
YEAR={'01':'27','02':'27','03':'27'}  # 2027 days of w/c 28 Dec
OFF={'AM':0,'PM':640,'Evening':1280}
NOTES=json.load(open(sys.argv[1]))
SC=180/640; SW,SH=250,163; GAP=12
out=[]
import os
for d,(x0,ytop) in DAY.items():
  if not any(n['day']==d for n in NOTES) or not os.path.exists(f'{S}/d{d}/links/links.json'): continue
  links=json.load(open(f'{S}/d{d}/links/links.json'))
  for send in ['AM','PM','Evening']:
    name=f'{send}_Email_{d}_{MONTH.get(d,"10")}_{YEAR.get(d,"26")}'
    if name not in links:  # e.g. 'Evening_Email_Thu_17_12_26'
      alt=[k for k in links if k.startswith(send+'_Email_') and k.endswith((f'{d}_{MONTH.get(d,"10")}_{YEAR.get(d,"26")}',f'{d}_{MONTH.get(d,"10")}_{YEAR.get(d,"26")}_A')) and 'Test' not in k]
      if alt: name=alt[0]
    if name not in links: continue
    ls=links[name]; tot=sum(l['v'] for l in ls)
    boxes={b['aid']:b for b in json.load(open(f'{S}/d{d}/out/{name}.boxes.json'))['boxes']}
    items=[]
    for n in [n for n in NOTES if n['day']==d and n['send']==send]:
      cands=[l for l in ls if n['match'].lower() in (l['alt'] or l['text']).lower() and l['aid'] in boxes]
      if not cands: print('NO MATCH',d,send,n['match'],file=sys.stderr); continue
      l=max(cands,key=lambda l:l['v']); b=boxes[l['aid']]
      by=ytop+(b['top']+b['h']/2)*SC; bx=x0+OFF[send]+(b['left']+b['w'])*SC
      share=round(l['v']/tot*100)
      items.append(dict(by=by,bx=bx,share=share,**n))
    items.sort(key=lambda i:i['by'])
    last=-1e9
    for i in items:
      sy=max(i['by']-SH/2,last+GAP); last=sy+SH
      sx=x0+OFF[send]+230
      col='light_green' if i['kind']=='worked' else 'light_pink'
      lab='Worked' if i['kind']=='worked' else "Didn't work"
      content=f"<b>{lab} – {i['share']}% of clicks</b><br>{html.escape(i['why'],quote=False)}"
      out.append(f'<line data-type="divider" x1="{i["bx"]+4:.0f}" y1="{i["by"]:.0f}" x2="{sx:.0f}" y2="{sy+SH/2:.0f}" stroke="#313131" stroke-width="2" />')
      out.append(f'<rect data-type="sticky" x="{sx:.0f}" y="{sy:.0f}" width="{SW}" height="{SH}" data-color="{col}" data-content="{html.escape(content)}" />')
print('<svg xmlns="http://www.w3.org/2000/svg">\n'+'\n'.join(out)+'\n</svg>')
