import re,os
css=open('src/fonts.css').read()+open('src/scr.css').read()+open('src/mask.css').read(); js=open('src/scr.js').read()+open('src/run.js').read()
open('page/_lab.html','w').write(open('src/lab.html').read().replace('/*CSS*/',css).replace('/*JS*/',js))
if os.path.exists('src/page.html'):
    pc=open('src/page.css').read(); page=open('src/page.html').read().replace('/*CSS*/',css+pc).replace('/*JS*/',js); open('page/index.html','w').write(page)
    sk='<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}body{margin:0;font:14px/1.5 system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
    open('page/_t.html','w').write(sk+page+'</body></html>'); print('sayfa',len(page)//1024,'KB')
print('ok',len(js)//1024,'KB js')
