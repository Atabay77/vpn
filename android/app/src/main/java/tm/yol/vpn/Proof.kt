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

    /** Serwer → Frankfurt HTTP gidip-gelmesi (UDP jogap bermese): şol bir birikmede ikinji sorag. */
    private fun euHttp(px: Proxy): Int { var r = -1; for (i in 0 until 3) { val v = askGet(State.EU, px); if (v < 0) break; if (v > 0 && i > 0 && (r < 0 || v < r)) r = v }; return r }
    private fun askGet(url: String, px: Proxy): Int = runCatching {
        val c = URL(url).openConnection(px) as HttpURLConnection; c.connectTimeout = 4000; c.readTimeout = 4000; c.useCaches = false
        val t0 = System.nanoTime(); c.inputStream.use { it.readBytes() }; ((System.nanoTime() - t0) / 1_000_000).toInt().coerceAtLeast(1)   // baglanyş ýapylmaýar — indiki sorag şonuň üstünden
    }.getOrDefault(-1)

    /** PUBG (Ýewropa): ms, ýitgi %, UDP ýagdaýy (1 — geçýär, -1 — geçmeýär, 0 — belli däl). Oýun UDP bilen işleýär — hut şol ýol ölçelýär. */
    class Game(val ms: Int, val loss: Int, val udp: Int)
    fun measureGame(port: Int): Game {
        val (m, l) = Play.udp(port + 2)
        if (m > 0) return Game(m, l, 1)
        val st = Play.udp(port + 3, stun = true, n = 2, waitMs = 800)
        val h = euHttp(Proxy(Proxy.Type.HTTP, InetSocketAddress("127.0.0.1", port)))
        return Game(h, 0, if (st.first > 0) 1 else if (h > 0) -1 else 0)
    }
    /** Ölçemek + netije bota: «pe» — Frankfurt ms-i, «pu» — UDP geçýärmi (bot PUBG sanawyny şoňa görä düzýär). */
    fun game(ctx: android.content.Context, port: Int, s: Server): Game {
        val r = measureGame(port)
        if (State.socks != port || State.now != State.ON || Reach.outside() == true) return r   // arada öçdi / çalşyldy
        fun one(v: Int) = JSONObject().put(s.hp, v)
        if (r.ms > 0 && r.udp > 0) Msg.send(ctx, JSONObject().put("k", "pe").put("p", one(r.ms)))
        if (r.udp != 0) Msg.send(ctx, JSONObject().put("k", "pu").put("p", one(if (r.udp > 0) maxOf(r.ms, 1) else -1)).put("w", "chk"))
        return r
    }

    fun run(id: String) {
        cur = id
        try {
            val port = State.socks
            val px = if (State.now == State.ON && port > 0) Proxy(Proxy.Type.HTTP, InetSocketAddress("127.0.0.1", port)) else null
            val pool = Executors.newFixedThreadPool(4)
            for ((s, u) in SITES) {
                if (px != null) pool.execute { var r = ask(u, px, 6000); if (r < 0 && id == cur) r = ask(u, px, 6000); ev(id, JSONObject().put("w", "v").put("s", s).put("r", r)) }   // bir ýitgi «açylmaýar» diýmek däl
                pool.execute { ev(id, JSONObject().put("w", "d").put("s", s).put("r", ask(u, Proxy.NO_PROXY, 6000))) }
            }
            if (px != null) pool.execute { where(id, px) }
            val a = State.active; val c = State.app   // soňky: saýtlar gutarandan soň (hat boş bolsa ms dogry)
            if (px != null && a != null && c != null) { pool.shutdown(); pool.awaitTermination(14, TimeUnit.SECONDS)
                if (id == cur) game(c, port, a).let { ev(id, JSONObject().put("pg", JSONObject().put("ms", it.ms).put("l", it.loss).put("u", it.udp))) } }
            pool.shutdown(); pool.awaitTermination(24, TimeUnit.SECONDS); pool.shutdownNow()
        } finally { ev(id, JSONObject().put("ph", "done")) }
    }
}
