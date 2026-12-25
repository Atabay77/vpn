package tm.yol.vpn

import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.InetSocketAddress
import java.net.Proxy
import java.net.URL
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/**
 * 1.49.0: «VPN barlagy» sahypasy — ulanyjy öz telefonynda görýär: haýsy saýt VPN-siz, haýsysy VPN bilen açylýar.
 * Programmanyň öz trafigi tunelden geçmeýär (addDisallowedApplication) → göni sorag = «VPN-siz»; «VPN bilen» sorag programmanyň
 * ýerli HTTP portundan (State.socks) geçýär. Saýt netijeleri diňe görkezmek üçin; 1.50.0: PUBG (Ýewropa) ölçegi bota hem gidýär (game).
 */
object Proof {
    /** Her saýt: gysga soraglar (HEAD — sahypanyň özi ýüklenmeýär, gowşak internet üçin). */
    val SITES = listOf(
        "yt" to "https://www.youtube.com/generate_204", "ig" to "https://www.instagram.com/",
        "tt" to "https://www.tiktok.com/", "tg" to "https://web.telegram.org/",
    )
    private const val TRACE = "https://www.cloudflare.com/cdn-cgi/trace"
    @Volatile private var cur = ""   // soňky barlagyň belgisi: VPN birikdirilende täze barlag başlaýar, köne netijeler taşlanýar

    private fun ev(id: String, o: JSONObject) { if (id == cur) Msg.events.add(o.put("k", "prf").put("g", id)) }

    /** Saýt jogap berdimi (kod 5xx däl) — geçen ms, ýogsa -1. */
    fun ask(url: String, px: Proxy, timeoutMs: Int): Int {
        val t0 = System.currentTimeMillis()
        return runCatching {
            val c = URL(url).openConnection(px) as HttpURLConnection
            c.connectTimeout = timeoutMs; c.readTimeout = timeoutMs; c.instanceFollowRedirects = false; c.useCaches = false
            c.requestMethod = "HEAD"; c.setRequestProperty("User-Agent", "Mozilla/5.0")
            try { if (c.responseCode in 100..499) (System.currentTimeMillis() - t0).toInt().coerceAtLeast(1) else -1 } finally { c.disconnect() }
        }.getOrDefault(-1)
    }

    /** «loc=DE\nip=1.2.3.4» → (DE, 1.2.3.4). Tanalmadyk ýurt (XX / T1) — boş. */
    fun trace(t: String): Pair<String, String> {
        fun f(k: String) = t.lineSequence().firstOrNull { it.startsWith("$k=") }?.substring(k.length + 1)?.trim().orEmpty()
        val l = f("loc"); return (if (Regex("[A-Z]{2}").matches(l) && l != "XX") l else "") to f("ip")
    }

    private fun where(id: String, px: Proxy) {
        runCatching {
            val c = URL(TRACE).openConnection(px) as HttpURLConnection; c.connectTimeout = 6000; c.readTimeout = 6000; c.useCaches = false
            val (l, ip) = try { trace(c.inputStream.bufferedReader().use { it.readText().take(2000) }) } finally { c.disconnect() }
            if (l.isNotEmpty()) ev(id, JSONObject().put("loc", l).put("ip", ip))
        }
    }

    /** Serwer → Germaniýa HTTP gidip-gelmesi (UDP jogap bermese): şol bir birikmede ikinji we üçünji sorag. Amazon ýapyk bolsa — DENIC (Frankfurt). */
    private fun euHttp(px: Proxy): Int {
        for (u in listOf(State.EU, "http://www.denic.de/")) { var r = -1; for (i in 0 until 3) { val v = askGet(u, px); if (v < 0) break; if (i > 0 && (r < 0 || v < r)) r = v }; if (r > 0) return r }
        return -1
    }
    private fun askGet(url: String, px: Proxy): Int = runCatching {
        val c = URL(url).openConnection(px) as HttpURLConnection; c.connectTimeout = 3000; c.readTimeout = 3000; c.useCaches = false; c.instanceFollowRedirects = false
        val t0 = System.nanoTime(); c.inputStream.use { it.readBytes() }; ((System.nanoTime() - t0) / 1_000_000).toInt().coerceAtLeast(1)   // baglanyş ýapylmaýar — indiki sorag şonuň üstünden
    }.getOrDefault(-1)

    /** PUBG (Ýewropa): ms, ýitgi %, UDP ýagdaýy (1 — geçýär, -1 — geçmeýär, 0 — belli däl). Oýun UDP bilen işleýär — hut şol ýol ölçelýär.
     *  1.50.4: nokatlar jogap bermese PUBG serwerine «geçmeýär» diýilmeýär (bot we oýun wagtyndaky gözegçilik barlan) — diňe «ölçelmedi» (0). */
    class Game(val ms: Int, val loss: Int, val udp: Int)
    fun game(e: Play.Companion.Eu, http: Int, pubg: Boolean) = if (e.ms > 0) Game(e.ms, e.loss, 1) else Game(http, 0, if (e.ok) 1 else if (http > 0 && !pubg) -1 else 0)

    /** Netije bota: «pe» — Frankfurt ms-i, «pu» — UDP geçýär (1.50.4: diňe gowy habar; «geçmeýär» diýen habar oýnalýan Russiýa serwerlerini sanawdan aýyryp bilýärdi),
     *  «pgt» — haýsy nokat jogap berdi (/pubgms). */
    private fun tell(ctx: android.content.Context, port: Int, s: Server, e: Play.Companion.Eu, r: Game, sites: Int) {
        if (State.socks != port || State.now != State.ON || Reach.outside() == true) return   // arada öçdi / çalşyldy
        fun one(v: Int) = JSONObject().put(s.hp, v)
        if (e.ms > 0) Msg.send(ctx, JSONObject().put("k", "pe").put("p", one(e.ms)))
        if (e.ok) Msg.send(ctx, JSONObject().put("k", "pu").put("p", one(maxOf(r.ms, 1))).put("w", "chk"))
        Msg.send(ctx, JSONObject().put("k", "pgt").put("hp", s.hp).put("f", s.flag).put("g", if (s.game) 1 else 0).put("q", e.hit).put("ms", r.ms).put("s", sites))
    }

    /** PUBG serwerine birikenden soň (Svc) — sahypa açylmasa hem ölçenýär, netije diňe bota. */
    fun auto(ctx: android.content.Context, port: Int, s: Server) { val e = Play.eu(port + 2); tell(ctx, port, s, e, game(e, -1, true), -1) }

    /** 1.50.4: ilki oýun ýoly (birnäçe ownuk paket, hat boşka — ms dogry we derrew), soň saýtlar. Öň saýtlardan soň ölçelýärdi: ýapyk saýtlar
     *  15 sekunda çenli saklaýardy we ms ekrana ýetişmeýärdi. Hiç saýt açylmasa — serwer dirimi (ya.ru, Russiýadan hem açylýar). */
    fun run(id: String) {
        cur = id
        try {
            val port = State.socks
            val px = if (State.now == State.ON && port > 0) Proxy(Proxy.Type.HTTP, InetSocketAddress("127.0.0.1", port)) else null
            val pd = Executors.newFixedThreadPool(4); val pv = Executors.newFixedThreadPool(6)
            for ((s, u) in SITES) pd.execute { ev(id, JSONObject().put("w", "d").put("s", s).put("r", ask(u, Proxy.NO_PROXY, 6000))) }
            pd.shutdown()
            val a = State.active; val c = State.app
            if (px != null) {
                val ok = java.util.concurrent.atomic.AtomicInteger(); val http = java.util.concurrent.atomic.AtomicInteger(-1)
                val e = if (a != null) Play.eu(port + 2) else null
                fun show(r: Game) = ev(id, JSONObject().put("pg", JSONObject().put("ms", r.ms).put("l", r.loss).put("u", r.udp).put("g", if (a?.game == true) 1 else 0)))
                if (e != null && e.ms > 0) show(game(e, -1, a!!.game))
                for ((s, u) in SITES) pv.execute { var r = ask(u, px, 6000); if (r < 0 && id == cur) r = ask(u, px, 6000); if (r > 0) ok.incrementAndGet(); ev(id, JSONObject().put("w", "v").put("s", s).put("r", r)) }   // bir ýitgi «açylmaýar» diýmek däl
                pv.execute { where(id, px) }
                if (e != null && e.ms < 0) pv.execute { http.set(euHttp(px)); show(game(e, http.get(), a!!.game)) }
                pv.shutdown(); pv.awaitTermination(24, TimeUnit.SECONDS)
                if (id == cur && ok.get() == 0 && ask("http://ya.ru/", px, 5000) > 0) ev(id, JSONObject().put("al", 1))
                if (id == cur && a != null && c != null && e != null) tell(c, port, a, e, game(e, http.get(), a.game), ok.get())
            }
            pd.awaitTermination(14, TimeUnit.SECONDS); pd.shutdownNow(); pv.shutdownNow()
        } finally { ev(id, JSONObject().put("ph", "done")) }
    }
}
