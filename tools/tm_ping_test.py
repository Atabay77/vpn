#!/usr/bin/env python3
"""Türkmen VPN — Termux ping testi (VPN KAPALI çalıştır).

Abonelik dosyasındaki kodları programın yöntemiyle ölçer: TEK Xray, her kod × her test adresi için ayrı yerel port
(dokodemo-door), aynı bağlantıda 2 HTTP isteği (KeepAlive, Happ gibi), en iyisi alınır. Program (Pinger.kt) sadece
http://www.gstatic.com/generate_204 kullanıyor; burada birkaç adres yan yana denenir — hangisi Türkmen internetinde
ve bu sunucularda çalışıyor, görülür.

Kullanım (Termux):
  python tm_ping_test.py prem.txt            # abonelik dosyası (base64 ya da düz)
  python tm_ping_test.py prem.txt --tek      # her kodu AYRI Xray ile de dene (programın 2. yöntemi)
  python tm_ping_test.py prem.txt --par      # ortak Xray, aynı anda 33 / 8 / 4 ölçüm karşılaştırması
  python tm_ping_test.py prem.txt --app      # 1.47.77 program yöntemi: aynı anda 12, her koda 3 deneme
  python tm_ping_test.py k.txt --kod         # 1.48.4 kod avı yöntemi: TCP elek + ortak Xray (aynı anda 4), her koda 3 deneme ayrı ayrı
Çıktı ekranda + tm_ping_sonuc.txt (bu dosyayı gönder).
"""
import base64, json, os, socket, subprocess, sys, time, urllib.parse as U
from concurrent.futures import ThreadPoolExecutor

def find_xray():
    """xray: betigiň ýanynda, häzirki bukjada, ~/xray, ~/*/xray, PATH."""
    import glob, shutil
    h = os.path.expanduser("~")
    for c in [os.path.join(os.path.dirname(os.path.abspath(__file__)), "xray"), os.path.abspath("xray"), os.path.join(h, "xray")] + sorted(glob.glob(os.path.join(h, "*", "xray"))):
        if os.path.isfile(c) and os.access(c, os.X_OK): return c
    return shutil.which("xray") or "xray"


XRAY = find_xray()
URLS = [("www.gstatic.com", "/generate_204"), ("api.browser.yandex.ru", "/generate_204"),
        ("cp.cloudflare.com", "/generate_204"), ("connectivitycheck.gstatic.com", "/generate_204"),
        ("www.google.com", "/generate_204")]
BASE = 21000


def dec(s): return U.unquote(s.replace("+", "%2B"))


def link(uri):
    nf = uri.split("#")[0]; sch = nf.split("://")[0].lower(); rest = nf.split("://", 1)[1]
    bq = rest.split("?")[0]; q = rest.split("?", 1)[1] if "?" in rest else ""
    user = bq.rsplit("@", 1)[0] if "@" in bq else ""
    hp = bq.rsplit("@", 1)[-1].split("/")[0]
    if hp.startswith("["): host = hp[1:hp.index("]")]; port = int(hp.split("]:")[1]) if "]:" in hp else 443
    else: host, port = (hp.rsplit(":", 1)[0], int(hp.rsplit(":", 1)[1])) if ":" in hp else (hp, 443)
    qq = {dec(a.split("=", 1)[0]): dec(a.split("=", 1)[1]) for a in q.split("&") if "=" in a}
    return sch, dec(user), host, port, qq


def outbound(uri):
    """Cfg.kt outbound() ile aynı."""
    sch, user, host, port, q = link(uri); o = {}
    if sch in ("hysteria2", "hy2"):
        tls = {"serverName": q.get("sni", host), "alpn": ["h3"]}
        p = q.get("pinSHA256") or q.get("pcs")
        if p: tls["pinnedPeerCertSha256"] = p
        st = {"network": "hysteria", "security": "tls", "tlsSettings": tls, "hysteriaSettings": {"version": 2, "auth": user}}
        if "fm" in q: st["finalmask"] = json.loads(q["fm"])
        elif q.get("obfs") == "salamander":
            st["finalmask"] = {"udp": [{"type": "salamander", "settings": {"password": q.get("obfs-password", "")}}]}
        o.update(protocol="hysteria", settings={"version": 2, "address": host, "port": port}, streamSettings=st)
    elif sch == "ss":
        mp = user if ":" in user else base64.b64decode(user.replace("-", "+").replace("_", "/") + "==").decode()
        o.update(protocol="shadowsocks", settings={"servers": [{"address": host, "port": port, "method": mp.split(":", 1)[0], "password": mp.split(":", 1)[1]}]})
    elif sch == "vless":
        u = {"id": user, "encryption": q.get("encryption", "none")}
        if q.get("flow"): u["flow"] = q["flow"]
        net = q.get("type", "tcp"); sec = q.get("security", "none"); st = {"network": net, "security": sec}
        if sec == "tls":
            t = {"serverName": q.get("sni", host), "fingerprint": q.get("fp", "chrome")}
            if "alpn" in q: t["alpn"] = [x.strip() for x in q["alpn"].split(",") if x.strip()]
            if "pcs" in q: t["pinnedPeerCertSha256"] = q["pcs"]
            st["tlsSettings"] = t
        elif sec == "reality":
            st["realitySettings"] = {"serverName": q.get("sni", ""), "fingerprint": q.get("fp", "chrome"), "publicKey": q.get("pbk", ""),
                                     "shortId": q.get("sid", ""), "spiderX": q.get("spx", "")}
        if net == "ws": st["wsSettings"] = {"path": q.get("path", "/"), "host": q.get("host", "")}
        elif net == "grpc": st["grpcSettings"] = {"serviceName": q.get("serviceName", "")}
        elif net == "xhttp":
            x = {"path": q.get("path", "/"), "host": q.get("host", ""), "mode": q.get("mode", "auto")}
            if "extra" in q:
                try: x["extra"] = json.loads(q["extra"])
                except Exception: pass
            st["xhttpSettings"] = x
        elif net == "httpupgrade": st["httpupgradeSettings"] = {"path": q.get("path", "/"), "host": q.get("host", "")}
        if "fm" in q:
            try: st["finalmask"] = json.loads(q["fm"])
            except Exception: pass
        o.update(protocol="vless", settings={"vnext": [{"address": host, "port": port, "users": [u]}]}, streamSettings=st)
    else:
        raise ValueError("desteklenmeyen: " + sch)
    return o


def codes_of(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    lines = t.splitlines()
    try: lines += base64.b64decode("".join(t.split()) + "===").decode("utf-8", "ignore").splitlines()
    except Exception: pass
    out = []
    for l in lines:
        l = l.strip()
        if l.split("://")[0].lower() in ("vless", "ss", "hysteria2", "hy2", "vmess", "trojan") and l not in out: out.append(l)
    return out


def name(c): return U.unquote(c.split("#", 1)[1]).strip()[:28] if "#" in c else "?"


def measure(port, host, path, first=7.0, second=3.0):
    """Pinger.measure ile aynı: aynı bağlantıda 2 GET, en iyisi."""
    req = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: Mozilla/5.0\r\nAccept: */*\r\nConnection: keep-alive\r\n\r\n".encode()
    def resp(f):
        head = b""
        while b"\r\n\r\n" not in head:
            b = f.recv(1)
            if not b: return -1
            head += b
            if len(head) > 8192: return -1
        h = head.decode("latin1")
        try: code = int(h.split(" ")[1])
        except Exception: return -1
        n = 0
        for ln in h.split("\r\n"):
            if ln.lower().startswith("content-length:"): n = int(ln.split(":")[1])
        while n > 0:
            d = f.recv(min(n, 65536))
            if not d: return -1
            n -= len(d)
        return code
    try:
        s = socket.create_connection(("127.0.0.1", port), 1); s.settimeout(first)
        t0 = time.time(); s.sendall(req); c1 = resp(s); r1 = (time.time() - t0) * 1000
        if not (200 <= c1 < 400): s.close(); return f"x{c1}" if c1 > 0 else "x"
        s.settimeout(second); r2 = None
        try:
            t0 = time.time(); s.sendall(req)
            if 200 <= resp(s) < 400: r2 = (time.time() - t0) * 1000
        except Exception: pass
        s.close()
        return int(min(r1, r2) if r2 else r1)
    except socket.timeout: return "zaman"
    except Exception as e: return "x"


def run_cfg(cfg, tag):
    p = f"cfg_{tag}.json"; open(p, "w").write(json.dumps(cfg))
    log = open(f"xray_{tag}.log", "w")
    pr = subprocess.Popen([XRAY, "run", "-c", p], stdout=log, stderr=subprocess.STDOUT)
    time.sleep(2.5)
    return pr


def parlar(codes, say, app=False):
    """Ortak Xray, sadece gstatic, aynı anda N ölçüm (programda Premium hepsi birden = 33)."""
    ins, outs, rules, ok = [], [], [], []
    for i, c in enumerate(codes):
        try: ob = outbound(c)
        except Exception: continue
        ob["tag"] = f"o{i}"; outs.append(ob); ok.append(i)
        ins.append({"tag": f"i{i}", "protocol": "dokodemo-door", "listen": "127.0.0.1", "port": BASE + i,
                    "settings": {"address": "www.gstatic.com", "port": 80, "network": "tcp"}})
        rules.append({"type": "field", "inboundTag": [f"i{i}"], "outboundTag": f"o{i}"})
    outs.append({"tag": "direct", "protocol": "freedom"})
    cfg = {"log": {"loglevel": "warning"}, "inbounds": ins, "outbounds": outs, "routing": {"domainStrategy": "AsIs", "rules": rules}}
    NS = [12] if app else [len(ok), 8, 4]; tries = 3 if app else 1; tab = {}; sure = {}
    def m3(i):   # 1.47.77 programdaki gibi: tries kereye kadar, ilk ms
        v = "x"
        for _ in range(tries):
            v = measure(BASE + i, "www.gstatic.com", "/generate_204")
            if isinstance(v, int): break
        return v
    for n in NS:
        pr = run_cfg(cfg, f"par{n}"); t0 = time.time()
        with ThreadPoolExecutor(n) as ex:
            for i, v in zip(ok, ex.map(m3, ok)): tab[(n, i)] = v
        sure[n] = int(time.time() - t0); pr.terminate(); time.sleep(1)
        say(f"  aynı anda {n}: bitti, {sure[n]} sn, ms alan: {sum(isinstance(tab[(n, i)], int) for i in ok)}/{len(ok)}")
    say("\n== 3) ORTAK Xray, aynı anda N ölçüm (gstatic) ==")
    say("#  proto     " + " | ".join(f"N={n}".ljust(7) for n in NS) + " | ad")
    for i in ok:
        say(f"{i:<2} {codes[i].split('://')[0][:9]:<9} " + " | ".join(str(tab[(n, i)]).ljust(7) for n in NS) + " | " + name(codes[i]))


def tcp_ok(host, port, t=3.0):
    """Probe.tcp (1.48.4) ile aynı: wagt geçse bir gezek gaýtadan; ret / RST — derrew ýok."""
    for _ in range(2):
        try:
            socket.create_connection((host, port), t).close(); return True
        except socket.timeout: continue
        except Exception: return False
    return False


def kod(codes, say):
    """1.48.4 kod avı yöntemi doğrulaması. 1) TCP elek (Hysteria hariç). 2) Ortak Xray, aynı anda 4: TCP açık kodlar + Hysteria +
    kontrol için TCP kapalı 10 kod (TCP kapalıysa gerçekten ms vermiyor mu?). Her koda 3 deneme ayrı ayrı yazılır (program 2 deneme yapıyor)."""
    t0 = time.time(); tc = {}
    def one(i):
        try: _, _, h, p, _ = link(codes[i]); return i, tcp_ok(h, p)
        except Exception: return i, None
    nh = [i for i, c in enumerate(codes) if c.split("://")[0].lower() not in ("hysteria2", "hy2")]
    with ThreadPoolExecutor(12) as ex:
        for i, v in ex.map(one, nh): tc[i] = v
    t_ok = [i for i in nh if tc.get(i)]; t_no = [i for i in nh if tc.get(i) is False]; hy = [i for i, c in enumerate(codes) if i not in tc]
    say(f"1) TCP elek: {len(nh)} kod → açık {len(t_ok)}, kapalı {len(t_no)} ({int(time.time() - t0)} sn) · Hysteria (elek yok): {len(hy)}")
    try: subprocess.run([XRAY, "version"], capture_output=True, timeout=10).check_returncode()
    except Exception:
        say("2) XRAY YOK — 2. aşama atlandı. Botta /kodtest xray yaz (xray'i de GitLab'a koyar)."); return
    test = t_ok + hy + t_no[:10]
    ins, outs, rules, ok = [], [], [], []
    for i in test:
        try: ob = outbound(codes[i])
        except Exception: continue
        ob["tag"] = f"o{i}"; outs.append(ob); ok.append(i)
        ins.append({"tag": f"i{i}", "protocol": "dokodemo-door", "listen": "127.0.0.1", "port": BASE + i,
                    "settings": {"address": "www.gstatic.com", "port": 80, "network": "tcp"}})
        rules.append({"type": "field", "inboundTag": [f"i{i}"], "outboundTag": f"o{i}"})
    outs.append({"tag": "direct", "protocol": "freedom"})
    cfg = {"log": {"loglevel": "warning"}, "inbounds": ins, "outbounds": outs, "routing": {"domainStrategy": "AsIs", "rules": rules}}
    pr = run_cfg(cfg, "kod"); t1 = time.time(); tab = {}
    def m3(i): return i, [measure(BASE + i, "www.gstatic.com", "/generate_204") for _ in range(3)]
    with ThreadPoolExecutor(4) as ex:
        for i, v in ex.map(m3, ok): tab[i] = v
    pr.terminate()
    ms = lambda v: isinstance(v, int)
    def cnt(ix, k): return sum(1 for i in ix if i in tab and any(ms(x) for x in tab[i][:k]))
    a = [i for i in ok if i in t_ok or i in hy]; b = [i for i in ok if i in t_no]
    say(f"2) Xray (aynı anda 4, {int(time.time() - t1)} sn) — TCP açık + Hysteria {len(a)} kod: 1 deneme {cnt(a, 1)} · 2 deneme {cnt(a, 2)} · 3 deneme {cnt(a, 3)} ms verdi")
    say(f"   TCP kapalı kontrol {len(b)} kod: ms veren {cnt(b, 3)} (0 olmalı — eleğin doğruluğu)")
    say("#   tcp  1.     2.     3.     | ad")
    for i in a + b:
        say(f"{i:<3} {'açık' if tc.get(i) else ('kapalı' if i in tc else 'hy2'):<7}" + " ".join(str(x).ljust(6) for x in tab[i]) + " | " + name(codes[i]))
    say(f"ÖZET: TCP açık {len(t_ok)}/{len(nh)} · Xray ms (3 denemede) {cnt(a, 3)}/{len(a)} · 2 deneme yeterli: {cnt(a, 2)}/{cnt(a, 3)} · TCP kapalı ama ms: {cnt(b, 3)}/{len(b)}")


def main():
    if len(sys.argv) < 2: print(__doc__); return
    codes = codes_of(sys.argv[1]); tek = "--tek" in sys.argv
    if "--kod" in sys.argv:   # 1.48.4: kod avı yöntemi (TCP elek + Xray 3 deneme)
        out = open("tm_kod_sonuc.txt", "w")
        def say(*a):
            s = " ".join(str(x) for x in a); print(s); out.write(s + "\n"); out.flush()
        say("1.48.4 kod testi | kod:", len(codes), "| saat:", time.strftime("%Y-%m-%d %H:%M:%S"), "| xray:", XRAY); kod(codes, say); return
    if "--par" in sys.argv:
        out = open("tm_ping_par.txt", "w")
        def say(*a):
            s = " ".join(str(x) for x in a); print(s); out.write(s + "\n"); out.flush()
        say("kod:", len(codes), "| saat:", time.strftime("%Y-%m-%d %H:%M:%S")); parlar(codes, say); return
    if "--app" in sys.argv:   # 1.47.77 program yöntemi: ortak Xray, aynı anda 12, her koda 3 deneme
        out = open("tm_ping_app.txt", "w")
        def say(*a):
            s = " ".join(str(x) for x in a); print(s); out.write(s + "\n"); out.flush()
        say("1.47.77 yöntemi (aynı anda 12, 3 deneme) | kod:", len(codes), "| saat:", time.strftime("%Y-%m-%d %H:%M:%S")); parlar(codes, say, app=True); return
    out = open("tm_ping_sonuc.txt", "w")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s); out.write(s + "\n"); out.flush()
    try: ver = subprocess.run([XRAY, "version"], capture_output=True, text=True, timeout=10).stdout.splitlines()[0]
    except Exception as e: say("XRAY BULUNAMADI:", e); return
    say("Xray:", ver, "| kod:", len(codes), "| saat:", time.strftime("%Y-%m-%d %H:%M:%S"))
    ins, outs, rules, jobs, bad = [], [], [], [], []
    for i, c in enumerate(codes):
        try: ob = outbound(c)
        except Exception as e: bad.append((i, str(e)[:60])); continue
        ob["tag"] = f"o{i}"; outs.append(ob); tags = []
        for k, (h, pa) in enumerate(URLS):
            port = BASE + i * len(URLS) + k
            ins.append({"tag": f"i{i}_{k}", "protocol": "dokodemo-door", "listen": "127.0.0.1", "port": port,
                        "settings": {"address": h, "port": 80, "network": "tcp"}})
            tags.append(f"i{i}_{k}"); jobs.append((i, k, port))
        rules.append({"type": "field", "inboundTag": tags, "outboundTag": f"o{i}"})
    for i, e in bad: say(f"KOD AÇILMADI #{i} {name(codes[i])}: {e}")
    outs.append({"tag": "direct", "protocol": "freedom"})
    cfg = {"log": {"loglevel": "warning"}, "inbounds": ins, "outbounds": outs, "routing": {"domainStrategy": "AsIs", "rules": rules}}
    open("cfg_ortak.json", "w").write(json.dumps(cfg))
    t = subprocess.run([XRAY, "run", "-test", "-c", "cfg_ortak.json"], capture_output=True, text=True)
    say("Ayar testi:", "OK" if t.returncode == 0 else "HATA → " + (t.stdout + t.stderr).strip().splitlines()[-1][:200])
    pr = run_cfg(cfg, "ortak")
    res = {}
    with ThreadPoolExecutor(64) as ex:
        for (i, k, port), v in zip(jobs, ex.map(lambda j: measure(j[2], *URLS[j[1]]), jobs)): res[(i, k)] = v
    pr.terminate()
    say("\n== 1) ORTAK Xray (programın 1. yöntemi) — ms; x = cevap yok, zaman = 7 sn doldu ==")
    say("#  proto     " + " | ".join(h.split(".")[-2][:8].ljust(8) for h, _ in URLS) + " | ad")
    for i, c in enumerate(codes):
        if any(b[0] == i for b in bad): continue
        say(f"{i:<2} {c.split('://')[0][:9]:<9} " + " | ".join(str(res.get((i, k), "-")).ljust(8) for k in range(len(URLS))) + " | " + name(c))
    say("\nXray hataları (son 15):")
    for l in open("xray_ortak.log").read().splitlines()[-15:]: say("  ", l[:220])
    if tek:
        say("\n== 2) HER KOD AYRI Xray (gstatic) ==")
        for i, c in enumerate(codes):
            try: ob = outbound(c)
            except Exception: continue
            ob["tag"] = "o"
            cfg1 = {"log": {"loglevel": "warning"}, "inbounds": [{"tag": "i", "protocol": "dokodemo-door", "listen": "127.0.0.1", "port": 20999,
                    "settings": {"address": "www.gstatic.com", "port": 80, "network": "tcp"}}], "outbounds": [ob],
                    "routing": {"rules": [{"type": "field", "inboundTag": ["i"], "outboundTag": "o"}]}}
            p1 = run_cfg(cfg1, "tek"); v = measure(20999, "www.gstatic.com", "/generate_204"); p1.terminate(); time.sleep(0.3)
            say(f"{i:<2} {c.split('://')[0][:9]:<9} {str(v):<8} | {name(c)}")
    say("\nBitti. tm_ping_sonuc.txt dosyasını gönder.")


if __name__ == "__main__":
    main()
