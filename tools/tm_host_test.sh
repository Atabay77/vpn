# TM'de VPN'siz açılan sunucu / tünel / bulut testi (13.12.2026). Termux'ta VPN KAPALI: bash ~/t2.sh
# Çıktı: AÇYK id:kod · eN = curl çıkış kodu (7 RST engel, 28 zaman aşımı, 6 DNS yok, 35 TLS kesildi). Ayrıntı: ~/t2.txt
o=~/t2.txt; : > $o
grep -v '^#' <<'L' | grep . | awk '{print NR, $1}' > ~/t2.lst
# 1 tünel (baza özi çykýar, VPS gerek däl)
ngrok.com
tmx7q.ngrok-free.app
tmx7q.ngrok-free.dev
tmx7q.ngrok.io
tmx7q.ngrok.app
tmx7q.trycloudflare.com
loca.lt
tmx7q.loca.lt
serveo.net
tmx7q.serveousercontent.com
localhost.run
tmx7q.lhr.life
pinggy.io
tmx7q.a.free.pinggy.link
tmx7q.a.pinggy.link
zrok.io
tmx7q.share.zrok.io
tailscale.com
controlplane.tailscale.com
tmx7q.euw.devtunnels.ms
tmx7q.use.devtunnels.ms
tunnelmole.com
tmx7q.tunnelmole.net
tmx7q.sharedwithexpose.com
tmx7q.loclx.io
tmx7q.localto.net
playit.gg
tmx7q.ply.gg
http://bore.pub/
tmx7q.pktriot.net
tmx7q.pagekite.me
tmx7q.gradio.live
portmap.io
tmx7q.srv.us
tuns.sh
tmx7q.tunnelto.dev
jprq.io
# 2 PaaS (programma / konteýner)
tmx7q.onrender.com
tmx7q.up.railway.app
tmx7q.fly.dev
tmx7q.herokuapp.com
tmx7q.zeabur.app
tmx7q.choreoapps.dev
tmx7q.e1-us-east-azure.choreoapps.dev
tmx7q.e1-us-east-azure.choreoapis.dev
tmx7q.cleverapps.io
tmx7q.alwaysdata.net
tmx7q.serv00.net
s1.serv00.com
s7.serv00.com
s14.serv00.com
tmx7q.ct8.pl
tmx7q.pythonanywhere.com
tmx7q.replit.app
tmx7q.leapcell.dev
tmx7q.code.run
tmx7q.sevalla.app
tmx7q.osc-fr1.scalingo.io
tmx7q.amvera.io
tmx7q.liara.run
tmx7q.wasmer.app
tmx7q.val.run
tmx7q.web.val.run
tmx7q.fermyon.app
tmx7q.csb.app
tmx7q.app.github.dev
tmx7q.deno.net
tmx7q.nhost.run
tmx7q.pockethost.io
# 3 serverless / backend
tmx7q.convex.site
tmx7q.convex.cloud
cloud.appwrite.io
tmx7q.fra.appwrite.run
tmx7q.appwrite.global
tmx7q.edgeone.app
tmx7q.fcapp.run
functions.yandexcloud.net
tmx7q.apigw.yandexcloud.net
tmx7q.containers.yandexcloud.net
storage.yandexcloud.net
website.yandexcloud.net
tmx7q.lambda-url.us-east-1.on.aws
tmx7q.execute-api.us-east-1.amazonaws.com
tmx7q.us-east-1.awsapprunner.com
tmx7q.amplifyapp.com
tmx7q.cloudfront.net
tmx7q.azurewebsites.net
tmx7q.azurestaticapps.net
tmx7q.azurefd.net
tmx7q.azureedge.net
parseapi.back4app.com
api.backendless.com
api.instantdb.com
chat.stream-io-api.com
# 4 Google
tmx7q.appspot.com
tmx7q-uc.a.run.app
us-central1-tmx7q.cloudfunctions.net
script.google.com
script.googleusercontent.com
tmx7q.web.app
tmx7q.firebaseapp.com
tmx7q-default-rtdb.firebaseio.com
tmx7q.europe-west1.firebasedatabase.app
firebasestorage.googleapis.com
drive.usercontent.google.com
lh3.googleusercontent.com
tmx7q.blogspot.com
colab.research.google.com
www-google-com.translate.goog
ssh.cloud.google.com
www.gstatic.com
# 5 CDN / tor
cloudflare.com
cdnjs.cloudflare.com
discord.com
www.akamai.com
a248.e.akamai.net
gcore.com
tmx7q.gcdn.co
gcore.jsdelivr.net
fastly.jsdelivr.net
unpkg.com
bunny.net
tmx7q.b-cdn.net
cdn77.com
tmx7q.rsc.cdn77.org
tmx7q.kxcdn.com
medianova.com
tmx7q.mncdn.com
cdnvideo.ru
ngenix.net
edgeone.ai
tencentcloud.com
alibabacloud.com
oss-eu-central-1.aliyuncs.com
volcengine.com
byteplus.com
arvancloud.ir
s3.amazonaws.com
objectstorage.us-ashburn-1.oraclecloud.com
cloud.oracle.com
# 6 sebit / MQTT (chat üçin başga ýol)
https://broker.emqx.io:8084/
https://broker.hivemq.com:8884/
http://test.mosquitto.org:8080/
tmx7q.s1.eu.hivemq.cloud
tmx7q.upstash.io
# 7 Russiýa / Aziýa / Türkiýe / Eýran bulut
amvera.ru
cloud.ru
cloud.vk.com
cloud.mts.ru
yandex.cloud
aliyun.com
qcloud.com
ucloud.cn
ksyun.com
liara.ir
turhost.com
natro.com
radore.com
turkticaret.net
ahost.uz
# 8 mugt PHP / statik hosting
infinityfree.com
byet.host
awardspace.com
tmx7q.atwebpages.com
freehostia.com
profreehost.com
googiehost.com
x10hosting.com
tmx7q.gitlab.io
tmx7q.codeberg.page
tmx7q.surge.sh
tmx7q.neocities.org
tmx7q.tilda.ws
tmx7q.wixsite.com
tmx7q.notion.site
tmx7q.wordpress.com
carrd.co
# 9 faýl / paste (APK we netije üçin)
pixeldrain.com
gofile.io
files.catbox.moe
tmpfiles.org
www.mediafire.com
www.4shared.com
www.terabox.com
krakenfiles.com
files.fm
justpaste.it
paste.rs
termbin.com
dpaste.com
pastebin.com
rentry.co
privatebin.net
controlc.com
L
t(){ u=$2; case $u in *://*) ;; *) u="https://$u/";; esac
 r=$(curl -s -o /dev/null --connect-timeout 10 -m 15 -w '%{http_code}' "$u"); e=$?
 echo "$1 ${r:-000} $e $2" >> $o; }
n=0
while read i h; do t $i $h & n=$((n+1)); [ $((n%12)) -eq 0 ] && wait; done < ~/t2.lst
wait
sort -n $o > $o.s
printf "AÇYK: "; awk '$2!="000"{printf "%s:%s ",$1,$2}' $o.s; echo
for k in 7 28 6 35; do printf "e$k: "; awk -v k=$k '$2=="000"&&$3==k{printf "%s ",$1}' $o.s; echo; done
printf "başga: "; awk '$2=="000"&&$3!=7&&$3!=28&&$3!=6&&$3!=35{printf "%s:e%s ",$1,$3}' $o.s; echo
echo "jemi $(wc -l < $o.s) · açyk $(awk '$2!="000"' $o.s | wc -l)"
