import os, json, urllib.request
from collections import Counter
from html import escape
from pathlib import Path

USER = 'Anshi2111'
def api(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-stats'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path, headers=headers), timeout=30) as response:
        return json.load(response)

profile = api('/users/'+USER)
repos = []
page = 1
while True:
    batch = api(f'/users/{USER}/repos?per_page=100&page={page}&type=owner')
    repos.extend(batch)
    if len(batch)<100: break
    page += 1
owned = [r for r in repos if not r['fork']]
languages = Counter(r['language'] for r in owned if r['language'])
rows = [('Public repositories', profile['public_repos']), ('Stars on public non-fork repos', sum(r['stargazers_count'] for r in owned)), ('Followers', profile['followers']), ('Following', profile['following']), ('Top languages by repository count', ', '.join(k for k,v in languages.most_common(4)) or 'None')]
for theme, bg, fg, accent in [('light','#fff9f2','#55443f','#a9513f'),('dark','#161b22','#e6d5ca','#ffab91')]:
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="985" height="220" viewBox="0 0 985 220"><rect width="985" height="220" rx="15" fill="{bg}"/><g font-family="monospace" font-size="17" fill="{fg}"><text x="28" y="35" font-size="20" fill="{accent}">GitHub activity</text>']
    for i,(key,value) in enumerate(rows):
        y=70+i*30
        lines.append(f'<text x="28" y="{y}" fill="{accent}">{escape(key)}</text><text x="440" y="{y}">{escape(str(value))}</text>')
    lines.append('</g></svg>')
    Path(f'stats_{theme}.svg').write_text('\n'.join(lines), encoding='utf-8')
