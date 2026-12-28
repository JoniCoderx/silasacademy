import sys; sys.argv=['x']
import build
C=build.load(); build.check(C); print('\n'.join(build.errors))
n=0
for u in C['units']:
    for h in ('חגית','מהנדי'):
        t='\n\n'.join(l['x'] for l in C['talk'][u['id']]['lines'] if l['s']==h); n+=len(t)
        open(f"/tmp/claude-0/s/206443312453/scratchpad/ins/say_{u['id']}_{'f' if h=='חגית' else 'm'}.txt",'w').write(t)
print(n,'chars', 24*5+n*20/1000,'credits')
