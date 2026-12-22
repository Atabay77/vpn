package tm.yol.vpn

import libv2ray.CoreCallbackHandler
import libv2ray.Libv2ray
import org.json.JSONArray
import org.json.JSONObject
import java.io.InputStream
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.Socket
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean

/**
 * 1.47.31: Happ ýaly çalt ping — «via Proxy GET · KeepAlive».
 * Ähli serwerler üçin BIR Xray (öň her serwer üçin aýratyn Xray açylýardy: haýal, gowşak telefonlarda «n/a»).
 * Her serwere öz ýerli girişi (dokodemo-door → www.gstatic.com:80), şol bir birikmede iki HTTP sorag:
 * birinjisi birikmäni gurýar, ikinjisi arassa gidip-gelme wagtyny ölçeýär; iň gowusy alynýar.
 */
object Pinger {
    const val HOST = "www.gstatic.com"; const val PATH = "/generate_204"
    private val busy = AtomicBoolean(false)
    /** 1.47.92: häzir näçe ölçeg barýar — fondaky täzelenme ýüklemesi şol wagt saklanýar (Türkmen haty dykylmasyn, ms ýoýulmasyn). */
    val act = java.util.concurrent.atomic.AtomicInteger(0)
    @Volatile var endAt = 0L   // 1.48.10: soňky ölçegiň gutaran wagty
    fun done() { endAt = System.currentTimeMillis(); act.decrementAndGet() }
    /** 1.47.87: birikme üçin serwer saýlanýar — fondaky doly barlag (runFull, ~1 minut, 23 serwer) ýol berýär. Öň şol wagt birikmezden öňki
     *  barlag «meşgul» bolup geçilýärdi: köp ulanylýan kodlar synanylmaýardy, ping-i çalt serwere BARLAGSYZ birikilýärdi («hiç zat açylmady»). */
    private val urgentN = java.util.concurrent.atomic.AtomicInteger(0); private val mine = ThreadLocal<Boolean>()
    fun urgentOn() { urgentN.incrementAndGet(); mine.set(true) }
    fun urgentOff() { mine.set(false); urgentN.decrementAndGet() }
    private fun yieldNow() = urgentN.get() > 0 && mine.get() != true
    /** 1.47.72: ölçäp bolmadyk serweriň sebäbi (kod açylmady / Xray açylmady) — State.pingAll muny why-a geçirýär (adminlere görünýär). */
    val err = ConcurrentHashMap<String, String>()

    // 1.47.32: doly barlag — her serwer üçin goşmaça girişler: DNS (TCP 1.1.1.1:53 — VPN-iň DNS-i ýaly), çykyş ýurdy (ip-api), ýükleme tizligi (100 KB)
    const val CC_HOST = "ip-api.com"; const val CC_PATH = "/line/?fields=countryCode"
    // 1.47.50: öňki salgy (cachefly 100kb.test) aýrylypdy (404) — ýükleme barlagy işlemän, maglumat geçirmeýän serwerlere hem birikilýärdi
    const val DL_HOST = "ajax.googleapis.com"; const val DL_PATH = "/ajax/libs/jquery/3.7.1/jquery.js"   // Google, wersiýaly faýl (285 KB, üýtgemeýär)
    // 1.47.51: birikmezden öňki barlag — 500 KB (eýesiniň islegi: «hiç zat açylmaýan» serwerleri has gowy tapmak; birikmek birneme uzak bolup biler)
    const val DL_BIG_PATH = "/ajax/libs/angularjs/1.8.2/angular.js"   // Google, wersiýaly faýl (1.38 MB) — ilkinji 500 KB okalýar
    const val DL_BIG = 512_000
    // 1.47.86: birikmezden öňki barlag wagt bilen çäklendi (eýesiniň islegi: «Free bağlanması fazla uzun — 10-15 saniye bekletsin test etsin»):
    // 500 KB-a garaşylmaýar (Türkmen internetinde ~17–20 sn) — jogap gelýänçä iň köp DL_HEAD, soň DL_WIN okalýar we tizlik şondan hasaplanýar;
    // penjiräniň içinde DL_STALL maglumat gelmese — doňdy (0). Tiz serwerde 500 KB penjireden öň gelýär — derrew.
    const val DL_HEAD = 6_000L
    const val DL_WIN = 5_000L
    const val DL_STALL = 3_000
    private val EXTRA = listOf("d" to ("1.1.1.1" to 53), "c" to (CC_HOST to 80), "s" to (DL_HOST to 80))
    // 1.47.41: PUBG serwerlerine UDP barlagy — oýun UDP bilen işleýär (TCP ping bar, ýöne UDP geçmese oýna girip bolmaýar).
    // Telefondan (Türkmen interneti bilen) serwer arkaly DNS soragy UDP bilen: 8.8.8.8 we 1.1.1.1 (biri jogap berse — UDP işleýär).
    private val UDP_EXTRA = listOf("u" to "8.8.8.8", "v" to "1.1.1.1")
    const val STRIDE = 6   // doly barlagda her serwere 6 port: ping, DNS (TCP), ýurt, ýükleme, UDP-1, UDP-2

    /** Xray sazlamasy: i<n> giriş → o<n> çykyş. Goldanmaýan kod — geçilýär. Dönüş: (sazlama, [serweriň belgisi → port]).
     *  full — her serwer üçin STRIDE port (ping, DNS, ýurt, tizlik; PUBG serwerinde + 2 UDP): ports[i*STRIDE ..]. */
    fun config(list: List<Server>, ports: IntArray, host: String = HOST, port: Int = 80, full: Boolean = false): Pair<String, Map<Int, Int>> {
        val ins = JSONArray(); val outs = JSONArray(); val rules = JSONArray(); val used = HashMap<Int, Int>()
        list.forEachIndexed { i, s ->
            val ob = runCatching { Cfg.outbound(s.uri) }.onFailure { e -> err[s.key] = "kod: " + (e.message ?: e.javaClass.simpleName).take(120) }.getOrNull() ?: return@forEachIndexed   // 1.47.72: sebäbi görünsin
            ob.put("tag", "o$i"); outs.put(ob)
            val p0 = if (full) ports[i * STRIDE] else ports[i]
            ins.put(JSONObject().put("tag", "i$i").put("protocol", "dokodemo-door").put("listen", "127.0.0.1").put("port", p0)
                .put("settings", JSONObject().put("address", host).put("port", port).put("network", "tcp")))
            val tags = JSONArray().put("i$i")
            if (full) EXTRA.forEachIndexed { k, (t, hp) ->
                ins.put(JSONObject().put("tag", "$t$i").put("protocol", "dokodemo-door").put("listen", "127.0.0.1").put("port", ports[i * STRIDE + 1 + k])
                    .put("settings", JSONObject().put("address", hp.first).put("port", hp.second).put("network", "tcp")))
                tags.put("$t$i")
            }
            if (full && s.game) UDP_EXTRA.forEachIndexed { k, (t, ip) ->
                ins.put(JSONObject().put("tag", "$t$i").put("protocol", "dokodemo-door").put("listen", "127.0.0.1").put("port", ports[i * STRIDE + 4 + k])
                    .put("settings", JSONObject().put("address", ip).put("port", 53).put("network", "udp")))
                tags.put("$t$i")
            }
            rules.put(JSONObject().put("type", "field").put("inboundTag", tags).put("outboundTag", "o$i"))
            used[i] = p0
        }
        outs.put(JSONObject().put("tag", "direct").put("protocol", "freedom"))
        val c = JSONObject().put("log", JSONObject().put("loglevel", "none")).put("inbounds", ins).put("outbounds", outs)
            .put("routing", JSONObject().put("domainStrategy", "AsIs").put("rules", rules))
        return c.toString() to used
    }

    /** Bir HTTP jogabyň başlygy: status kody (body bolsa okalýar). -1 — ýalňyş. */
    fun readResp(inp: InputStream): Int {
        val sb = StringBuilder(); var last4 = 0
        while (true) {
            val b = inp.read(); if (b < 0) return -1
            sb.append(b.toChar()); last4 = (last4 shl 8) or b
            if (last4 == 0x0d0a0d0a) break
            if (sb.length > 8192) return -1
        }
        val head = sb.toString()
        val code = Regex("^HTTP/1\\.[01] (\\d{3})").find(head)?.groupValues?.get(1)?.toIntOrNull() ?: return -1
        val len = Regex("(?im)^content-length:\\s*(\\d+)").find(head)?.groupValues?.get(1)?.toLongOrNull() ?: 0L
        var left = len
        while (left > 0) { val n = inp.skip(left); if (n <= 0) { if (inp.read() < 0) return -1; left-- } else left -= n }
        return code
    }

    /** Ýerli porta iki sorag (KeepAlive). Dönüş: ms ýa-da -1. */
    fun measure(port: Int, host: String = HOST, path: String = PATH, firstMs: Int = 7000, secondMs: Int = 3000): Long = runCatching {
        Socket().use { so ->
            so.tcpNoDelay = true
            so.connect(InetSocketAddress("127.0.0.1", port), 1000)
            val req = "GET $path HTTP/1.1\r\nHost: $host\r\nUser-Agent: Mozilla/5.0\r\nAccept: */*\r\nConnection: keep-alive\r\n\r\n".toByteArray()
            val out = so.getOutputStream(); val inp = so.getInputStream().buffered()
            so.soTimeout = firstMs
            var t0 = System.nanoTime(); out.write(req); out.flush()
            val c1 = readResp(inp); val r1 = (System.nanoTime() - t0) / 1_000_000
            if (c1 !in 200..399) return@use -1L
            so.soTimeout = secondMs
            t0 = System.nanoTime()
            val r2 = runCatching { out.write(req); out.flush(); if (readResp(inp) in 200..399) (System.nanoTime() - t0) / 1_000_000 else -1L }.getOrDefault(-1L)
            maxOf(1L, if (r2 >= 0) minOf(r1, r2) else r1)
        }
    }.getOrDefault(-1L)

    /** Doly barlagyň netijesi. ok — saýtlar açylar (ms bar, DNS işleýär, ýükleme bolýar).
     *  udp — 1.47.41: PUBG serwerinde UDP gidip-gelme (ms); -1 — UDP geçmeýär (oýna girip bolmaýar); 0 — barlanmady (adaty serwer). */
    data class Full(val ms: Long, val dns: Boolean, val cc: String, val kbps: Int, val udp: Long = 0) {
        /** 1.47.46: ýükleme diňe tizlik — jogap gelmese (-1) n/a edilmeýär (8 serwer birden 100 KB, Türkmen internetinde wagt ýetmeýärdi → «ýükleme: 0 KB/s», işleýän serwerler n/a); diňe ölçenip gaty haýal bolsa. */
        val ok get() = ms > 0 && dns && (kbps < 0 || kbps >= MIN_KBPS)
    }

    /** 1.47.41: UDP DNS soragy (ýerli dokodemo-door UDP porty → serwer → DNS). Dönüş: gidip-gelme ms ýa-da -1. */
    fun udpDns(port: Int, timeoutMs: Int = 2500): Long = runCatching {
        java.net.DatagramSocket().use { so ->
            so.soTimeout = timeoutMs
            val id = (System.nanoTime() and 0xffff).toInt(); val q = Dns.query("www.google.com", id)
            val t0 = System.nanoTime(); val end = System.currentTimeMillis() + timeoutMs
            so.send(java.net.DatagramPacket(q, q.size, java.net.InetAddress.getByName("127.0.0.1"), port))
            val buf = ByteArray(1500); val p = java.net.DatagramPacket(buf, buf.size)
            while (System.currentTimeMillis() < end) {
                so.receive(p)
                if (Dns.answered(buf, p.length, id)) return@use maxOf(1L, (System.nanoTime() - t0) / 1_000_000)
            }
            -1L
        }
    }.getOrDefault(-1L)

    /** PUBG serwerinde UDP: 8.8.8.8 (2 gezek), bolmasa 1.1.1.1 (2 gezek) — biri jogap berse işleýär. */
    fun udpCheck(ports: IntArray, base: Int): Long {
        for (k in 0 until 4) { val v = udpDns(ports[base + 4 + k / 2]); if (v > 0) return v }
        return -1L
    }
    const val MIN_KBPS = 3   // 1.47.46: 9 sekuntda 8 KB-dan az gelýän (diýen ýaly durýan) serwer; öň 15 — parallel barlagda işleýänler hem n/a bolýardy

    /** DNS-over-TCP (2 baýt uzynlyk + sorag) — jogapda A ýazgysy barmy. */
    fun tcpDns(port: Int, timeoutMs: Int = 5000): Boolean = runCatching {
        Socket().use { so ->
            so.connect(InetSocketAddress("127.0.0.1", port), 1000); so.soTimeout = timeoutMs
            val id = (System.nanoTime() and 0xffff).toInt(); val q = Dns.query("www.google.com", id)
            val out = so.getOutputStream(); out.write(byteArrayOf((q.size shr 8).toByte(), q.size.toByte())); out.write(q); out.flush()
            val inp = java.io.DataInputStream(so.getInputStream())
            val n = inp.readUnsignedShort(); if (n < 12 || n > 4096) return@use false
            val b = ByteArray(n); inp.readFully(b); Dns.answered(b, n, id)
        }
    }.getOrDefault(false)

    /** Ýönekeý HTTP GET (bir birikme) — jogabyň bedeni (iň köp max baýt) we wagty. */
    private fun httpGet(port: Int, host: String, path: String, max: Int, timeoutMs: Int): Pair<ByteArray, Long>? = runCatching {
        Socket().use { so ->
            so.connect(InetSocketAddress("127.0.0.1", port), 1000); so.soTimeout = timeoutMs
            val t0 = System.nanoTime()
            so.getOutputStream().apply { write("GET $path HTTP/1.1\r\nHost: $host\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n".toByteArray()); flush() }
            val all = java.io.ByteArrayOutputStream(); val buf = ByteArray(16384); val inp = so.getInputStream()
            val end = System.currentTimeMillis() + timeoutMs
            while (all.size() < max + 2048 && System.currentTimeMillis() < end) { val n = inp.read(buf); if (n < 0) break; all.write(buf, 0, n) }
            val raw = all.toByteArray(); var h = -1
            for (i in 0 until raw.size - 3) if (raw[i] == 13.toByte() && raw[i + 1] == 10.toByte() && raw[i + 2] == 13.toByte() && raw[i + 3] == 10.toByte()) { h = i + 4; break }
            if (h < 0 || !String(raw, 0, minOf(h, 16)).startsWith("HTTP/1.1 2") && !String(raw, 0, minOf(h, 16)).startsWith("HTTP/1.0 2")) return@use null
            raw.copyOfRange(h, raw.size) to (System.nanoTime() - t0) / 1_000_000
        }
    }.getOrNull()

    fun fullCheck(ports: IntArray, base: Int, game: Boolean = false, big: Boolean = false): Full {
        val ms = measure(ports[base])
        if (ms <= 0) return Full(-1, false, "", -1)
        var udp = 0L; var dns = false; var cc = ""
        val rest = Thread {
            udp = if (game) udpCheck(ports, base) else 0L   // 1.47.41: PUBG — UDP geçýärmi
            dns = tcpDns(ports[base + 1]) || tcpDns(ports[base + 1])
            cc = httpGet(ports[base + 2], CC_HOST, CC_PATH, 64, 6000)?.first?.toString(Charsets.UTF_8)?.trim()?.uppercase()?.takeIf { Regex("^[A-Z]{2}$").matches(it) } ?: ""
        }
        // 1.47.86: birikmezden öňki barlagda (big) UDP / DNS / ýurt ýükleme bilen BIR WAGTDA (öň yzly-yzyna — 2–3 sn goşýardy); fondaky barlag — öňki ýaly yzly-yzyna
        if (big) rest.start() else rest.run()
        val kbps = if (big) dlKbps(ports[base + 3], path = DL_BIG_PATH, max = DL_BIG, stallMs = DL_STALL, deadlineMs = DL_HEAD, winMs = DL_WIN)   // 1.47.51: birikmezden öň (1.47.86: 500 KB ýa-da 5 sn)
                   else dlKbps(ports[base + 3])   // 1.47.50: başlap duran (doňan) ýükleme — 0 (öň «belli däl» bolup geçýärdi)
        if (big) runCatching { rest.join() }
        return Full(ms, dns, cc, kbps, udp)
    }

    /** 1.47.50: ýükleme barlagy (birikmezden öň) — «ms bar, hiç zat açylmaýar» serwerleri tapmak üçin.
     *  Türkmen internetinde käbir serwerlerde ping we kiçi soraglar geçýär, ýöne uly maglumat ilkinji KB-lardan soň DURÝAR (doňýar) —
     *  sahypa / YouTube açylmaýar. Öň bu ýagdaý (okamakda wagt geçmesi) «belli däl» diýilip geçýärdi.
     *  Dönüş: KB/s; 0 — maglumat başlap durdy ýa-da kesildi (erbet); -1 — belli däl (saýt 2xx bermedi / jogap başlamady — serwer günäkär diýilmeýär). */
    fun dlKbps(port: Int, host: String = DL_HOST, path: String = DL_PATH, max: Int = 102400, stallMs: Int = 6000, deadlineMs: Long = 12_000L, winMs: Long = 0L): Int = runCatching {
        Socket().use { so ->
            so.connect(InetSocketAddress("127.0.0.1", port), 1000)
            var t0 = System.nanoTime(); var end = System.currentTimeMillis() + deadlineMs
            val kb = { n: Int -> (n * 1000L / 1024 / maxOf(1L, (System.nanoTime() - t0) / 1_000_000)).toInt() }
            so.soTimeout = deadlineMs.toInt()   // jogabyň başy gelýänçä — haýal internetde birnäçe sekunt bolup biler
            so.getOutputStream().apply { write("GET $path HTTP/1.1\r\nHost: $host\r\nUser-Agent: Mozilla/5.0\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n".toByteArray()); flush() }
            val inp = so.getInputStream(); val buf = ByteArray(16384); val head = java.io.ByteArrayOutputStream()
            var inBody = false; var got = 0
            while (System.currentTimeMillis() < end) {
                val n = try { inp.read(buf) } catch (e: java.net.SocketTimeoutException) {   // jogap başlap durdy — doňdy
                    // 1.47.86: penjire doldy (maglumat gelýärdi) — tizligi; penjiräniň içinde durdy — doňdy
                    // 1.47.87: birikmezden öňki barlagda jogap asla gelmese — 0 (öň -1 «belli däl» bolup GEÇÝÄRDI: hiç zat açylmaýan serwere birikilýärdi)
                    return@use if (!inBody) (if (winMs > 0) 0 else -1) else if (winMs > 0 && System.currentTimeMillis() >= end - 100) (if (got < 8_000) 0 else kb(got)) else 0 }
                if (n < 0) return@use if (!inBody) (if (winMs > 0) 0 else -1) else if (got >= max) kb(got) else 0   // jogap ýarym ýolda kesildi
                if (!inBody) {
                    head.write(buf, 0, n); val raw = head.toByteArray(); var h = -1
                    for (i in 0 until raw.size - 3) if (raw[i] == 13.toByte() && raw[i + 1] == 10.toByte() && raw[i + 2] == 13.toByte() && raw[i + 3] == 10.toByte()) { h = i + 4; break }
                    if (h < 0) { if (raw.size > 16384) return@use -1; continue }
                    val st = String(raw, 0, minOf(h, 16))
                    if (!st.startsWith("HTTP/1.1 2") && !st.startsWith("HTTP/1.0 2")) return@use -1
                    inBody = true; got = raw.size - h; so.soTimeout = stallMs   // indi maglumat durup galsa — doňdy
                    if (winMs > 0) { t0 = System.nanoTime(); end = System.currentTimeMillis() + winMs }   // 1.47.86: ölçeg penjiresi jogap gelenden soň
                } else got += n
                if (got >= max) return@use kb(got)
                if (winMs > 0) so.soTimeout = maxOf(1L, minOf(stallMs.toLong(), end - System.currentTimeMillis())).toInt()   // penjireden aşa garaşylmaýar
            }
            if (!inBody) (if (winMs > 0) 0 else -1) else if (got < 8_000) 0 else kb(got)   // wagt doldy: haýal, ýöne gelýär — tizligi
        }
    }.getOrDefault(-1)


    /** 1.47.32: doly barlag (birikmezden öň): ping + DNS + ýurt + 100 KB ýükleme. each — her netije. Dönüş null — Xray açylmady / başga barlag bar. */
    fun runFull(list: List<Server>, parallel: Int = 8, maxWaitMs: Long = 60_000, each: ((Server, Full) -> Unit)? = null, big: Boolean = false): Map<String, Full>? {
        if (list.isEmpty()) return emptyMap()
        if (yieldNow() || !busy.compareAndSet(false, true)) return null
        val res = ConcurrentHashMap<String, Full>(); var core: libv2ray.CoreController? = null; val over = AtomicBoolean(false)
        act.incrementAndGet()
        try {
            val ports = freePorts(list.size * STRIDE)
            val (cfg, used) = config(list, ports, full = true)
            if (used.isEmpty()) return res
            core = Libv2ray.newCoreController(object : CoreCallbackHandler {
                override fun startup(): Long = 0
                override fun shutdown(): Long = 0
                override fun onEmitStatus(p0: Long, p1: String?): Long = 0
            })
            core.startLoop(cfg, 0)
            val p0 = used.values.first(); val t0 = System.currentTimeMillis()
            while (System.currentTimeMillis() - t0 < 2500) {
                if (runCatching { Socket().use { it.connect(InetSocketAddress("127.0.0.1", p0), 200) }; true }.getOrDefault(false)) break
                Thread.sleep(40)
            }
            val pool = Executors.newFixedThreadPool(minOf(parallel, used.size))
            used.keys.forEach { i -> val s = list[i]; pool.execute { val f = fullCheck(ports, i * STRIDE, s.game, big)
                if (over.get()) return@execute   // 1.47.87: kesilen barlagyň netijesi (Xray ýapylyp ýükleme 0) ýazylmaýar — serwer nähak n/a bolmasyn
                res[s.key] = f; runCatching { each?.invoke(s, f) } } }
            pool.shutdown()
            val end = System.currentTimeMillis() + maxWaitMs
            while (!pool.isTerminated && System.currentTimeMillis() < end && !yieldNow()) pool.awaitTermination(100, TimeUnit.MILLISECONDS)
            over.set(true); pool.shutdownNow()
            return res
        } catch (e: Throwable) { return if (res.isEmpty()) null else res
        } finally { runCatching { core?.stopLoop() }; busy.set(false); done() }
    }

    private fun freePorts(n: Int): IntArray {
        val socks = (0 until n).map { ServerSocket(0) }
        return try { socks.map { it.localPort }.toIntArray() } finally { socks.forEach { runCatching { it.close() } } }
    }

    const val TCP_WHY = "TCP: serwere birikip bolmady"
    /** 1.48.10: serwer porty açylýarmy (Sweep elegi). true — açyldy ýa-da TCP bilen bilip bolmaýar (Hysteria / h3 / kcp — UDP; telefon ady çözüp bilmedi): Xray özi görýär. */
    fun tcpOpen(s: Server, ms: Int = 4_000): Boolean {
        val l = runCatching { Cfg.link(s.uri) }.getOrNull() ?: return true
        if (s.proto == "Hysteria" || l.q["type"] == "kcp" || l.q["type"] == "quic" || l.q["alpn"] == "h3") return true
        val ips = runCatching { java.net.InetAddress.getAllByName(l.host) }.getOrNull() ?: return true
        ips.take(3).forEachIndexed { i, ip ->
            if (runCatching { Socket().use { it.connect(InetSocketAddress(ip, l.port), if (i == 0) ms else ms / 2) }; true }.getOrDefault(false)) return true
        }
        return false
    }
    /** 1.48.10: şu telefonyň haty birbada näçe ölçegi çekýär (Sweep öwrenýär) — indiki ölçeg şundan başlaýar. */
    @Volatile var line = 8

    /** used: [serweriň belgisi → ýerli port]. 1.47.77: Türkmen internetinde ilkinji synanyşyk köplenç boşa gidýär (Termux synagy: şol bir kod bir gezek
     *  x/400, beýleki gezek ms) — «tries» gezege çenli täze birikme bilen gaýtadan. 1.47.74: wagt dolup kesilen ölçege -1 ýazylmaýar. 1.48.10: tertibi — Sweep. */
    internal fun sweep(list: List<Server>, used: Map<Int, Int>, res: MutableMap<String, Long>, host: String, path: String, parallel: Int, maxWaitMs: Long,
                       each: ((Server, Long) -> Unit)?, stop: ((Server, Long) -> Boolean)?, tries: Int, sieve: Boolean, cancel: (() -> Boolean)?, skip: ((Server) -> Boolean)?) {
        val halt = AtomicBoolean(false); val ix = used.keys.sorted()
        val sw = Sweep(ix.size, parallel, maxOf(1, tries), if (sieve) line + 2 else parallel,
            tcp = if (sieve) { k -> tcpOpen(list[ix[k]]) } else null,
            ping = { k, r -> measure(used.getValue(ix[k]), host, path, firstMs = if (r > 1) 10_000 else 7_000) },
            done = { k, ms, open ->
                val s = list[ix[k]]
                if (ms <= 0 && sieve) err[s.key] = if (open) "jogap ýok" else TCP_WHY
                res[s.key] = ms
                runCatching { each?.invoke(s, ms) }
                if (stop != null && runCatching { stop(s, ms) }.getOrDefault(false)) halt.set(true)
            },
            skip = { k -> skip?.invoke(list[ix[k]]) == true })
        sw.run(maxWaitMs) { halt.get() || cancel?.invoke() == true }
        if (sieve) sw.learned?.let { line = it }
    }

    /**
     * Ähli serwerleri ölçeýär. each — her netije gelende (UI täzelenmesi). stop — true dolansa galanlary garaşylmaýar
     * (meselem 200 ms-den az ilkinji serwer tapyldy). Dönüş: {server.key → ms}; Xray açylmasa null (köne usul ulanylsyn).
     * 1.48.10: tertibi — Sweep; sieve — ilki TCP elegi; cancel — true bolsa ölçeg saklanýar (netijesizlere -1 ýazylmaýar).
     */
    fun run(list: List<Server>, host: String = HOST, path: String = PATH, parallel: Int = 16, maxWaitMs: Long = 9000,
            each: ((Server, Long) -> Unit)? = null, stop: ((Server, Long) -> Boolean)? = null, excl: Boolean = true, tries: Int = 1,
            sieve: Boolean = false, cancel: (() -> Boolean)? = null, skip: ((Server) -> Boolean)? = null): Map<String, Long>? {
        if (list.isEmpty()) return emptyMap()
        // 1.47.74: excl=false — Serwerler sahypasynyň ölçegi fondaky ölçeglere (Ýewropa pingi, kanal kodlary, doly barlag) garaşmaýar: öz Xray-y
        if (excl && !busy.compareAndSet(false, true)) return null
        val res = ConcurrentHashMap<String, Long>()
        var core: libv2ray.CoreController? = null
        var started = false
        act.incrementAndGet()
        try {
            val ports = freePorts(list.size)
            val (cfg, used) = config(list, ports, host)
            if (used.isEmpty()) return res
            core = Libv2ray.newCoreController(object : CoreCallbackHandler {
                override fun startup(): Long = 0
                override fun shutdown(): Long = 0
                override fun onEmitStatus(p0: Long, p1: String?): Long = 0
            })
            core.startLoop(cfg, 0)
            started = true
            val p0 = used.values.first(); val t0 = System.currentTimeMillis()
            while (System.currentTimeMillis() - t0 < 2500) {   // Xray açylan badyna
                if (runCatching { Socket().use { it.connect(InetSocketAddress("127.0.0.1", p0), 200) }; true }.getOrDefault(false)) break
                Thread.sleep(40)
            }
            sweep(list, used, res, host, path, parallel, maxWaitMs, each, stop, tries, sieve, cancel, skip)
            return res
        } catch (e: Throwable) {
            // 1.47.76: Xray açylmady — bir ýaramaz kod ähli topary (Premium) haýal köne usula iberýärdi («…», ms gijä galýardy).
            // Sanaw ikä bölünip gaýtadan (parallel): diňe ýaramaz kod(lar) açylmaýar, galanlary Pinger bilen derrew ölçülýär.
            if (!started && list.size > 1 && res.isEmpty() && e !is LinkageError) {
                runCatching { core?.stopLoop() }; core = null
                val h = list.size / 2; val p2 = maxOf(1, parallel / 2)   // 1.47.79: ýarymlaryň her biri parallel/2 — öň ikisi hem doly parallel bilen
                // işleýärdi, her bölünişikde birbada ölçeg iki esse köpelýärdi (Türkmen internetinde hat dykylýar — Premium «…» galýardy)
                listOf(list.subList(0, h), list.subList(h, list.size)).map { part ->
                    Thread { run(part, host, path, p2, maxWaitMs, each, stop, excl = false, tries = tries, sieve = sieve, cancel = cancel, skip = skip)?.let { res.putAll(it) } }.apply { start() }
                }.forEach { it.join() }
                return res
            }
            // 1.47.72: Xray açylmady (bir kod ýaramaz bolsa hemmesi) — öň null («meşgul») dolanýardy: pingAll 15 sn garaşyp, hiç setire
            // netije ýazylmaýardy («…»). Indi boş netije — derrew köne usul (her serwer aýratyn); sebäbi adminlere görünýär.
            val m = "Xray: " + (e.message ?: e.javaClass.simpleName).replace(Regex("\\s+"), " ").take(120)
            list.forEach { if (!res.containsKey(it.key)) err[it.key] = m }
            return res
        } finally {
            runCatching { core?.stopLoop() }
            if (excl) busy.set(false)
            done()
        }
    }
}
