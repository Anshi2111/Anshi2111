import os, json, urllib.request, datetime, math
from collections import Counter
from html import escape
from pathlib import Path
USER = 'Anshi2111'
def api(path, data=None):
    headers = {'Accept':'application/vnd.github+json','User-Agent':'profile-stats'}
    if os.getenv('GITHUB_TOKEN'): headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    if data: headers['Content-Type']='application/json'
    req=urllib.request.Request('https://api.github.com'+path, headers=headers, data=json.dumps(data).encode() if data else None)
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
profile=api('/users/'+USER)
repos=[]
for page in range(1,1000):
    batch=api(f'/users/{USER}/repos?per_page=100&page={page}&type=owner')
    repos.extend(batch)
    if len(batch)<100: break
owned=[r for r in repos if not r['fork'] and not r['private']]
langs=Counter(r['language'] for r in owned if r['language'])
items=langs.most_common(3)
other=sum(langs.values())-sum(v for _,v in items)
if other: items.append(('Other',other))
months=[]; today=datetime.date.today()
for i in range(11,-1,-1):
    n=today.year*12+today.month-1-i; months.append((n//12,n%12+1))
monthly=Counter(); total=None
try:
    result=api('/graphql',{'query':'query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}','variables':{'login':USER}})
    cal=result['data']['user']['contributionsCollection']['contributionCalendar']; total=cal['totalContributions']
    for week in cal['weeks']:
        for day in week['contributionDays']:
            date=datetime.date.fromisoformat(day['date']); monthly[(date.year,date.month)]+=day['contributionCount']
except Exception as e: print('Contribution calendar unavailable:',type(e).__name__)
for dark in (False,True):
    bg,fg,muted,border=('#211e1d','#e5d2c4','#b7a49a','#473833') if dark else ('#fcf7ef','#594238','#79675c','#e7d9cb')
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="985" height="478" viewBox="0 0 680 330"><rect width="680" height="330" rx="12" fill="{bg}"/><g font-family="Arial, sans-serif">']
    def rect(x,y,w,h,c,r=0,extra=''): s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>')
    def text(x,y,v,size=12,c=fg,bold=False,anchor='start'): s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{600 if bold else 400}" text-anchor="{anchor}">{escape(str(v))}</text>')
    text(22,32,'GitHub Overview',17,bold=True); text(657,31,USER,11,muted,anchor='end')
    colors=['#b66b4d','#a47a2c','#527d6b','#8265a0'] if not dark else ['#e3a184','#e4ba68','#9ac4ae','#bca2d4']
    for i,(label,value) in enumerate([('Repositories',profile['public_repos']),('Stars earned',sum(r['stargazers_count'] for r in owned)),('Followers',profile['followers']),('Contributions',total if total is not None else '—')]):
        x=22+i*160;c=colors[i];rect(x,49,153,79,c,8,'opacity=".12"');rect(x,62,3,49,c,1.5);text(x+15,85,value,28,c,True);text(x+15,109,label,11)
    rect(22,142,310,166,'none',8,f'stroke="{border}"');rect(344,142,314,166,'none',8,f'stroke="{border}"')
    text(38,165,'Languages by repository count',13,bold=True);text(360,165,'Contribution activity',13,bold=True)
    palette=['#d9b54d','#d78063','#739bbd','#91aa8c']; offset=0
    for i,(lang,count) in enumerate(items):
        p=100*count/sum(langs.values()); c=palette[i]; gap=min(1,p/3)
        s.append(f'<circle cx="100" cy="235" r="43" fill="none" stroke="{c}" stroke-width="18" pathLength="100" stroke-dasharray="{p-gap} {100-p+gap}" stroke-dashoffset="{-offset}" transform="rotate(-90 100 235)"/>');offset+=p
        s.append(f'<circle cx="178" cy="{198+i*24}" r="4.5" fill="{c}"/>');text(190,202+i*24,f'{lang} {p:.0f}%',11)
    if not items: text(40,235,'No language data',12,muted)
    if total is None: text(360,230,'Calendar unavailable',12,muted)
    else:
        peak=max(1,*[monthly[m] for m in months]); chartcolors=['#c18a70','#d8ad87','#89a798','#a797bc']
        for y in (190,230,270): s.append(f'<line x1="360" y1="{y}" x2="640" y2="{y}" stroke="{border}" stroke-dasharray="3 4"/>')
        for i,m in enumerate(months):
            v=monthly[m];h=88*v/peak;rect(365+i*23,278-h,13,h,chartcolors[i//3],3)
            if i in (0,3,6,9,11): text(365+i*23,294,datetime.date(*m,1).strftime('%b'),9,muted)
            if v: text(371.5+i*23,274-h,v,8,muted,anchor='middle')
    s.append('</g></svg>');Path('stats_'+('dark' if dark else 'light')+'.svg').write_text('\n'.join(s),encoding='utf-8')
