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
 * ýerli HTTP portundan (State.socks) geçýär. Diňe görkezmek üçin: State.pings-e hem bota hem hiç zat ýazylmaýar.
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
            pool.shutdown(); pool.awaitTermination(24, TimeUnit.SECONDS); pool.shutdownNow()
        } finally { ev(id, JSONObject().put("ph", "done")) }
    }
}
