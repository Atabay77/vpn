# Köpri: telefon (VPN-siz) → https://<ad>.onrender.com → baza relaý (23.95.197.251:8090).
# Türkmenistanda bazanyň IP-si ýapyk, onrender.com açyk. Diňe nginx — Python geçiriji däl (ön VPS-de tygşytsyz boldy).
FROM nginx:1.27-alpine
ENV UPSTREAM=http://23.95.197.251:8090 PORT=10000
COPY default.conf.template /etc/nginx/templates/default.conf.template
