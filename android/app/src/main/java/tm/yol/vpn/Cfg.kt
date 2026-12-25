package tm.yol.vpn

import org.json.JSONArray
import org.json.JSONObject
import java.net.URLDecoder

/** Abonelik satırından Xray JSON ayarı üretir. */
object Cfg {
    fun dec(s: String): String = runCatching { URLDecoder.decode(s.replace("+", "%2B"), "UTF-8") }.getOrDefault(s)

    class Link(val scheme: String, val user: String, val host: String, val port: Int, val q: Map<String, String>)

    fun link(uri: String): Link {
        val noFrag = uri.substringBefore('#')
        val scheme = noFrag.substringBefore("://").lowercase()
        val rest = noFrag.substringAfter("://")
        val beforeQ = rest.substringBefore('?')   // 1.47.12: parolda «/» bolup biler (hysteria2://z/yI…@host:port) — ilki «@», soň «/»
        val query = if (rest.contains('?')) rest.substringAfter('?') else ""
        val user = if (beforeQ.contains('@')) beforeQ.substringBeforeLast('@') else ""
        val hp = beforeQ.substringAfterLast('@').substringBefore('/')
        val host: String; val port: Int
        if (hp.startsWith("[")) {
            host = hp.substring(1, hp.indexOf(']'))
            port = hp.substringAfter("]:", "443").takeWhile { it.isDigit() }.toInt()
        } else {
            host = hp.substringBeforeLast(':')
            port = hp.substringAfterLast(':', "443").takeWhile { it.isDigit() }.toInt()
        }
        val q = query.split('&').filter { it.contains('=') }
            .associate { dec(it.substringBefore('=')) to dec(it.substringAfter('=')) }
        return Link(scheme, dec(user), host, port, q)
    }

    /** Sunucu için giden (proxy) bağlantı tanımı. */
    fun outbound(uri: String): JSONObject {
        val l = link(uri)
        val o = JSONObject().put("tag", "proxy")
        when (l.scheme) {
            "hysteria2", "hy2" -> {
                o.put("protocol", "hysteria")
                o.put("settings", JSONObject().put("version", 2).put("address", l.host).put("port", l.port))
                val tls = JSONObject().put("serverName", l.q["sni"] ?: l.host).put("alpn", JSONArray().put("h3"))
                (l.q["pinSHA256"] ?: l.q["pcs"])?.let { tls.put("pinnedPeerCertSha256", it) }
                val st = JSONObject().put("network", "hysteria").put("security", "tls")
                    .put("tlsSettings", tls)
                    .put("hysteriaSettings", JSONObject().put("version", 2).put("auth", l.user))
                l.q["fm"]?.let { st.put("finalmask", JSONObject(it)) }
                if (l.q["fm"] == null && l.q["obfs"] == "salamander") {
                    st.put("finalmask", JSONObject().put("udp", JSONArray().put(
                        JSONObject().put("type", "salamander")
                            .put("settings", JSONObject().put("password", l.q["obfs-password"] ?: "")))))
                }
                // 1.50.3: Xray-da Hysteria «diri sakla» soragy öçük, 30 sekunt maglumat ýok bolsa birikme ýapylýardy (arakesmeden soň ilkinji sahypa garaşýardy) — 10 sekuntda bir kiçijik paket
                val fm = st.optJSONObject("finalmask") ?: JSONObject().also { st.put("finalmask", it) }
                val qp = fm.optJSONObject("quicParams") ?: JSONObject().also { fm.put("quicParams", it) }
                if (!qp.has("keepAlivePeriod")) qp.put("keepAlivePeriod", 10)
                o.put("streamSettings", st)
            }
            "ss" -> {
                val raw = l.user
                val mp = if (raw.contains(':')) raw else String(
                    android.util.Base64.decode(raw.replace('-', '+').replace('_', '/'), android.util.Base64.DEFAULT),
                    Charsets.UTF_8)
                val srv = JSONObject().put("address", l.host).put("port", l.port)
                    .put("method", mp.substringBefore(':')).put("password", mp.substringAfter(':'))
                o.put("protocol", "shadowsocks")
                o.put("settings", JSONObject().put("servers", JSONArray().put(srv)))
            }
            "vless" -> {
                val user = JSONObject().put("id", l.user).put("encryption", l.q["encryption"] ?: "none")
                l.q["flow"]?.takeIf { it.isNotEmpty() }?.let { user.put("flow", it) }
                o.put("protocol", "vless")
                o.put("settings", JSONObject().put("vnext", JSONArray().put(
                    JSONObject().put("address", l.host).put("port", l.port).put("users", JSONArray().put(user)))))
                val net = l.q["type"] ?: "tcp"
                val sec = l.q["security"] ?: "none"
                val st = JSONObject().put("network", net).put("security", sec)
                when (sec) {
                    "tls" -> st.put("tlsSettings", JSONObject().put("serverName", l.q["sni"] ?: l.host)
                        .put("fingerprint", l.q["fp"] ?: "chrome").also { t ->
                            l.q["alpn"]?.let { a -> t.put("alpn", JSONArray(a.split(',').map { it.trim() }.filter { it.isNotEmpty() })) }   // 1.44.2: «h3, http/1.1» — boşluk aýrylýar
                            l.q["pcs"]?.let { t.put("pinnedPeerCertSha256", it) }
                        })
                    "reality" -> st.put("realitySettings", JSONObject().put("serverName", l.q["sni"] ?: "")
                        .put("fingerprint", l.q["fp"] ?: "chrome").put("publicKey", l.q["pbk"] ?: "")
                        .put("shortId", l.q["sid"] ?: "").put("spiderX", l.q["spx"] ?: ""))
                }
                when (net) {
                    "ws" -> st.put("wsSettings", JSONObject().put("path", l.q["path"] ?: "/").put("host", l.q["host"] ?: ""))
                    "grpc" -> st.put("grpcSettings", JSONObject().put("serviceName", l.q["serviceName"] ?: ""))
                    "xhttp" -> st.put("xhttpSettings", JSONObject().put("path", l.q["path"] ?: "/")
                        .put("host", l.q["host"] ?: "").put("mode", l.q["mode"] ?: "auto")
                        .also { x -> l.q["extra"]?.let { e -> runCatching { x.put("extra", JSONObject(e)) } } })   // 1.47.9: xhttp «extra» (packet-up, xmux) — JSON abunalaryndan
                    "httpupgrade" -> st.put("httpupgradeSettings", JSONObject().put("path", l.q["path"] ?: "/").put("host", l.q["host"] ?: ""))
                }
                // 1.44.2: TLS ClientHello bölekleýin (DPI-den geçmek üçin) — «fm» (finalmask) ýa-da köne «fragment=uzynlyk,wagt,paketler»
                l.q["fm"]?.let { f -> runCatching { st.put("finalmask", JSONObject(f)) } }
                if (l.q["fm"] == null) l.q["fragment"]?.split(',')?.map { it.trim() }?.takeIf { it.size >= 3 && it[0].isNotEmpty() }?.let { fr ->
                    st.put("finalmask", JSONObject().put("tcp", JSONArray().put(JSONObject().put("type", "fragment")
                        .put("settings", JSONObject().put("length", fr[0]).put("delay", fr[1]).put("packets", fr[2])))))
                }
                o.put("streamSettings", st)
            }
            else -> throw IllegalArgumentException("desteklenmeyen")
        }
        return o
    }

    /** Amazon GameLift Frankfurt ping nokady (docs.aws.amazon.com/gameliftservers — reference-udp-ping-beacons) we STUN.
     *  1.50.4: käbir çykyş (meselem Russiýa) Amazon / Cloudflare-i ýapyp bilýär — Germaniýada iki garaşsyz nokat hem: STUN (Nextcloud) we takyk wagt (NTP, PTB). Tertip — Play.eu. */
    val EU_UDP = listOf("gamelift-ping.eu-central-1.api.aws" to 7770, "stun.cloudflare.com" to 3478, "stun.nextcloud.com" to 3478, "ptbtime1.ptb.de" to 123)
    /** Tam ayar. tun=true ise VPN arayüzü (TUN) girişi eklenir; false ise yalnız ms ölçümü için.
     *  game — 1.47.41: PUBG serweri: UDP aýratyn çykyşdan («pudp», statistika bilen — oýun wagtynda UDP jogap gelýärmi barlanýar)
     *  we DNS diňe IPv4 (serwerde IPv6 ýok bolsa oýun IPv6 salgysyna birigip durmasyn).
     *  25.12.2026: UDP aýratyn çykyşy hemme serwerde (adamlar PUBG-ny adaty serwerde hem oýnaýar — oýun wagty sanalýar, Play.kt);
     *  dnsck+1 … dnsck+4 portlary — «VPN barlagy»: EU_UDP salgylary (hemmesi UDP). */
    fun full(uri: String, tun: Boolean, socks: Int = 0, dnsck: Int = 0, game: Boolean = false): String {
        val c = JSONObject()
        c.put("log", JSONObject().put("loglevel", "warning"))
        // 1.47.20: DNS — her sorag täze TCP birikmesi (tcp://). Öň DoH bir uzak birikmäni ulanýardy: 1–2 minutdan ol sessiz kesilýär
        // (Türkmen interneti / mugt serwer), Xray ölen birikmäni ulanyp dur — saýtlar açylmaýar, ýöne ms (serwer özi çözýär) görünýärdi.
        c.put("dns", JSONObject().put("servers", JSONArray().put("tcp://1.1.1.1:53").put("tcp://8.8.8.8:53")
            .put("https://1.1.1.1/dns-query")).also { if (game) it.put("queryStrategy", "UseIPv4") })
        if (tun) {
            val ins = JSONArray().put(JSONObject().put("tag", "tun").put("protocol", "tun")
                .put("settings", JSONObject().put("name", "tun0").put("mtu", 1500)))
            // programmanyň öz habarlary (bot, Global chat) üçin HTTP proksi: diňe şu telefonyň içinden ýetip bolýar.
            // (SOCKS däl: Android-yň köne SOCKS müşderisi salgyny telefonda çözýär, Türkmenistanda bu ýapyk bolup biler)
            if (socks > 0) ins.put(JSONObject().put("tag", "loc").put("protocol", "http").put("listen", "127.0.0.1").put("port", socks)
                .put("settings", JSONObject().put("allowTransparent", false)))
            // 1.47.31: DNS barlagy — telefonyň DNS soraglary ýaly (dns-out → ýokardaky DNS serwerleri). ms bar, ýöne DNS işlemese saýtlar açylmaýar.
            if (dnsck > 0) ins.put(JSONObject().put("tag", "dnsck").put("protocol", "dokodemo-door").put("listen", "127.0.0.1").put("port", dnsck)
                .put("settings", JSONObject().put("address", "1.1.1.1").put("port", 53).put("network", "udp")))
            if (dnsck > 0) EU_UDP.forEachIndexed { i, (h, p) -> ins.put(JSONObject().put("tag", "pgck$i").put("protocol", "dokodemo-door").put("listen", "127.0.0.1").put("port", dnsck + 1 + i)
                .put("settings", JSONObject().put("address", h).put("port", p).put("network", "udp"))) }
            c.put("inbounds", ins)
        }
        c.put("outbounds", JSONArray()
            .put(outbound(uri))
            .put(JSONObject().put("tag", "direct").put("protocol", "freedom"))
            .put(JSONObject().put("tag", "dns-out").put("protocol", "dns"))
            .also { if (tun) it.put(outbound(uri).put("tag", "pudp")) })   // 1.47.41: UDP üçin şol serwer, aýratyn sanaç
        if (tun) {   // 1.48.10: hemme serwerde (öň diňe PUBG) — «gyzyl» düzgüni serwerden maglumat gelýändigini şundan bilýär (Health)
            c.put("stats", JSONObject())
            c.put("policy", JSONObject().put("system", JSONObject().put("statsOutboundUplink", true).put("statsOutboundDownlink", true)))
        }
        c.put("routing", JSONObject().put("domainStrategy", "AsIs").put("rules", JSONArray()
            .put(JSONObject().put("type", "field").put("inboundTag", JSONArray().put("tun"))
                .put("port", "53").put("outboundTag", "dns-out"))

            .put(JSONObject().put("type", "field").put("ip", JSONArray()
                .put("10.0.0.0/8").put("172.16.0.0/12").put("192.168.0.0/16").put("127.0.0.0/8")
                .put("169.254.0.0/16").put("fc00::/7").put("fe80::/10"))
                .put("outboundTag", "direct"))))
        if (tun && dnsck > 0) c.getJSONObject("routing").getJSONArray("rules")
            .put(JSONObject().put("type", "field").put("inboundTag", JSONArray().put("dnsck")).put("outboundTag", "dns-out"))   // 1.47.31: DNS barlagy
        if (tun) c.getJSONObject("routing").getJSONArray("rules")
            .put(JSONObject().put("type", "field").put("inboundTag", JSONArray().put("tun")).put("network", "udp").put("outboundTag", "pudp"))   // 1.47.41: oýnuň UDP-si (DNS-den soň)
        return c.toString()
    }
}
