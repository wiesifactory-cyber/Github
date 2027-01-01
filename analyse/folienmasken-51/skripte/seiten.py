import re,subprocess
from concurrent.futures import ThreadPoolExecutor as T
g=lambda u:subprocess.run(['curl','-sL','-m','40',u],capture_output=True).stdout.decode('utf8','ignore')
B='https://wiesi-factory.at/'
S=set()
for k in range(1,5):S|=set(re.findall(r'https://wiesi-factory\.at/produkt/[a-z0-9-]+/',g(B+'product-category/dekore/semi-custom-dekor/'+(f'page/{k}/' if k>1 else ''))))
S|={B+f'produkt/{d}/' for d in 'buddy castles dark-blum festus influ-black loud-pipes rose-blum skandi white-starchaser blaze lava-stripe lucy-black scraper'.split()}
def c(u):
    h=g(u);return u.split('/')[-2],'NEU' if 'layout-5-v5.webp"' in h and 'wf-folienmaske' in h else 'ALT' if 'lade(u ===' in h or 'lade(UP + u)' in h else 'ohne Folie'
with T(4) as t:R=list(t.map(c,sorted(S)))
for z in ('NEU','ALT','ohne Folie'):print(z,[a for a,b in R if b==z])
