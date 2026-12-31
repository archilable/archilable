import re,sys
from html.parser import HTMLParser
V={'img','br','hr','meta','link','path','input','rect'}
class T(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.st=[]; s.err=[]; s.ids=[]; s.cur=[]; s.txt={}; s.sig=[]
    def handle_starttag(s,t,a):
        d=dict(a)
        if d.get('id'): s.ids.append(d['id'])
        s.sig.append((t,d.get('class')))
        if t in V: return
        s.st.append((t,d.get('id'),t in('script','style') or 'vh' in (d.get('class')or'').split()))
    def handle_endtag(s,t):
        if t in V: return
        if not s.st or s.st[-1][0]!=t: s.err.append((t,s.st[-2:],s.getpos()))
        else: s.st.pop()
    def handle_data(s,x):
        if any(q[2] for q in s.st): return
        for q in s.st:
            if q[1]: s.txt[q[1]]=s.txt.get(q[1],'')+x
def h(x):
    x=re.sub(r'\s+','',x); v=0
    for c in x: v=(v*31+ord(c))&0xffffffff
    return len(x),v
P={}
for f in('dist/index.html','dist/en/index.html'):
    p=T();p.feed(open(f,encoding='utf8').read());P[f]=p
    print(f,'errors',p.err[:3],'unclosed',p.st,'dup',{i for i in p.ids if p.ids.count(i)>1})
a,b=P.values()
for i in ('about','stays','projects','founder','contact','alh-ab','alh-os','alh-fp','alh-st-soohwarim','alh-st-zeroplace','alh-st-blindwhale','alh-st-jocheonmasil','alh-st-nomore'): print(i,*h(a.txt[i]))
print('sig same',len(a.sig),len(b.sig))
print('한글 in EN:',set(re.findall(r'[가-힣]+',''.join(b.txt.get(i,'') for i in ('top','alh-ab','alh-fp','about','stays','projects','contact')))))
print('dash KO/EN', re.findall(r'.{20}—.{10}',b.txt['alh-os'])[:3])
