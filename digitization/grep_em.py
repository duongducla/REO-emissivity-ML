import re, sys
f = sys.argv[1]; lim = int(sys.argv[2]) if len(sys.argv) > 2 else 60
L = open(f, errors='ignore').read().split('\n')
# cut references
for i, l in enumerate(L):
    if re.match(r'\s*(References|REFERENCES)\s*$', l): L = L[:i]; break
hits = []
for i, l in enumerate(L):
    s = ' '.join(L[i].split())
    if re.search(r'emissiv|emittance|ε\s*[=≈]', s, re.I) and re.search(r'\b0?\.\d{2,4}\b|\d{2,3}\s*(?:%|°C|℃|K\b)', s):
        hits.append(i)
seen = set(); out = []
for i in hits:
    for j in range(max(0, i-1), min(len(L), i+2)):
        if j in seen: continue
        seen.add(j); t = ' '.join(L[j].split())
        if t: out.append(f'{j}: {t[:230]}')
print('\n'.join(out[:lim]))
print('--- tables:', [' '.join(l.split())[:120] for l in L if re.match(r'\s*Table\s+\d', l)][:6])
