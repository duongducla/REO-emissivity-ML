import sys, subprocess
pdf, pat = sys.argv[1], sys.argv[2]
n = int([l for l in subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout.splitlines() if l.startswith('Pages')][0].split()[-1])
for p in range(1, n+1):
    t = subprocess.run(['pdftotext','-f',str(p),'-l',str(p),'-layout',pdf,'-'],capture_output=True,text=True).stdout
    if pat in t: print(p)
