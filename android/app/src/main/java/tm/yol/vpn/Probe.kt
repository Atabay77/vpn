package tm.yol.vpn

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/**
 * 1.46: Türkmenistanyň interneti bilen kod barlagy. Bot tapan kodlary (n/probe) programma açyk wagty
 * arka fonda birnäçesini synap görýär we netijäni bota iberýär — diňe Türkmenistanda işleýänler sanawa goşulýar.
 * Bu kodlar sanawda görkezilmeýär; her synag diňe bir gysga HTTP soragy (birnäçe KB).
 * 1.46.3: n/probe — gyssagly kodlar (bir gezek işlän / sanawdaky köne) + iň gowy täzeler; galan täzeler bölek-bölek
 * (n/probe1…k) — telefon diňe bir bölegi okaýar (az trafik). VPN açyk wagty fonda hem.
 *
 * 1.48.4 (13.12.2026): usul täzelendi. Öň her kod üçin aýratyn Xray, HTTPS, BIR synanyşyk (6 birden) — Termux synagynda
 * işleýän kodlaryň ~1/4-i bir synanyşykda n/a çykýardy, bot bolsa şeýle BIR n/a-a görä kody hemişelik aýyrýardy.
 * Indi: 1) TCP elek (serwer porty açylmasa — Xray-sız «işlemeýär»; Hysteria UDP — elekden geçmeýär);
 * 2) galanlary bir Xray bilen (Pinger, HTTP, KeepAlive), her koda 2 synanyşyk, birbada 4;
 * 3) barlag kody: telefonda soňky 10 minutda ms beren 2 serwer hem şol wagt ölçülýär — olar hem işlemese telefonyň interneti
 *    erbet: hiç zat iberilmeýär. Bot «pm»-e görä karar berýär: 2 — barlag kody işledi (işlemedik täze kod bir telefonda aýrylýar);
 *    1 — barlag kody ýok (2 dürli telefon gerek).
 * Telefon Türkmen internetinde däl bolsa (Reach.outside) — synag edilmeýär.
 */
object Probe {
    @Volatile private var at = 0L
    @Volatile var busy = false
    const val TRIES = 2
    const val PAR = 4

    private fun codes(raw: String?): List<String> {
        val arr = runCatching { JSONObject(raw ?: return emptyList()).optJSONArray("c") }.getOrNull() ?: JSONArray()
        return (0 until arr.length()).map { arr.optString(it) }.filter { it.contains("://") }
    }

    /** Synaljak kodlar: ýarysy gyssaglylardan, galany täzelerden (tötänleýin bölek). */
    private fun pick(n: Int): List<String> {
        val raw = Fs.get("n/probe", 6000)?.first?.let { Msg.dec(it) ?: it } ?: return emptyList()
        val head = codes(raw)
        val o = runCatching { JSONObject(raw) }.getOrNull()
        val u = (o?.optInt("u", 0) ?: 0).coerceIn(0, head.size)
        val k = o?.optInt("k", 0) ?: 0
        val urg = head.take(u).shuffled()
        var rest = head.drop(u)
        if (k > 0) {
            val i = (1..k).random()
            rest = rest + codes(Fs.get("n/probe$i", 6000)?.first?.let { Msg.dec(it) ?: it })
        }
        val a = urg.take(maxOf(n / 2, n - rest.size))
        return (a + rest.shuffled().take(n - a.size)).distinct()
    }

    /** TCP elek: serwer porty açylýarmy. Wagt geçse bir gezek gaýtadan (Türkmen interneti haýal); ret / RST — derrew «ýok». */
    internal fun tcp(host: String, port: Int, ms: Int = 3000): Boolean {
        for (i in 0 until 2) {
            try { java.net.Socket().use { it.connect(java.net.InetSocketAddress(host, port), ms) }; return true }
            catch (e: java.net.SocketTimeoutException) { continue }
            catch (e: Throwable) { return false }
        }
        return false
    }

    /** Barlag kody: telefonyň öz ölçeginde soňky 10 minutda ms beren 2 serwer (iň çaltlary). */
    internal fun controls(list: List<Server>, pings: Map<String, Long>, pingAt: Long, now: Long = System.currentTimeMillis()): List<Server> {
        if (now - pingAt > 10 * 60_000L) return emptyList()
        return list.filter { (pings[it.key] ?: -1L) > 0 }.sortedBy { pings[it.key] ?: Long.MAX_VALUE }.take(2)
    }

    /** Bota iberilýän synag usuly: barlag kody işledi — 2, ýogsa 1. Barlag kody bardy, ýöne hiç zat işlemedi — null (iberilmeýär). */
    internal fun pmOf(ctlN: Int, ctlOk: Boolean, anyOk: Boolean): Int? = when {
        ctlOk -> 2
        ctlN > 0 && !anyOk -> null
        else -> 1
    }

    /** n: näçe kod; force: wagta seretmezden (eýesiniň düwmesi); every: iki synagyň arasy. Dönüş: başlandymy. */
    fun run(ctx: Context, n: Int = 20, force: Boolean = false, every: Long = 10 * 60_000L, done: ((Int, Int) -> Unit)? = null): Boolean {
        val now = System.currentTimeMillis()
        if (busy || !Fs.vps() || (!force && now - at < every)) return false
        if (!force && Pinger.act.get() > 0) return false   // ulanyjynyň serwerleri ölçülýär — Türkmen haty dykylmasyn (soňrak synanyşylýar)
        if (!force && Reach.outside() == true) return false   // Türkmen internetinde däl (daşary ýurt / başga VPN) — synag peýdasyz
        at = now; busy = true
        Thread {
            var tested = 0; var ok = 0
            try {
                val codes = pick(n)
                if (codes.isEmpty() || !State.online(ctx)) return@Thread
                val srv = codes.flatMap { runCatching { Sub.parse(it) }.getOrDefault(emptyList()) }.filter { it.hp.isNotEmpty() }.distinctBy { it.hp }
                val got = ConcurrentHashMap<String, Long>()   // host:port → ms (-1: işlemedi)
                // 1) TCP elek
                val tp = Executors.newFixedThreadPool(8)
                srv.filter { it.proto != "Hysteria" }.forEach { s -> tp.execute {
                    val l = runCatching { Cfg.link(s.uri) }.getOrNull() ?: return@execute
                    if (!tcp(l.host, l.port)) got[s.hp] = -1L
                } }
                tp.shutdown(); tp.awaitTermination(40, TimeUnit.SECONDS); tp.shutdownNow()
                // 2) bir Xray: barlag kody + TCP-den geçenler
                val ctl = controls(Sub.list, State.pings, State.pingAt)
                val live = srv.filter { !got.containsKey(it.hp) }
                val r = Pinger.run(ctl + live, parallel = PAR, maxWaitMs = maxOf(30_000L, live.size * 6_000L / PAR + 15_000L), excl = false, tries = TRIES) ?: emptyMap()
                live.forEach { s -> r[s.key]?.let { got[s.hp] = it } }   // wagt dolup ölçelmedik — ýazylmaýar (bot «işlemeýär» diýmesin)
                val pm = pmOf(ctl.size, ctl.any { (r[it.key] ?: -1L) > 0 }, got.values.any { it > 0 }) ?: return@Thread   // barlag kody hem işlemedi — internet erbet
                if (got.values.none { it > 0 } && !State.online(ctx)) return@Thread   // internet ýok — «işlemeýär» diýilmesin
                if (Reach.outside() == true) return@Thread
                tested = got.size; ok = got.values.count { it > 0 }
                got.entries.chunked(70).forEach { part ->
                    val o = JSONObject(); part.forEach { (k, v) -> o.put(k, v) }
                    Msg.send(ctx, JSONObject().put("k", "pr").put("p", o).put("pm", pm))
                }
            } finally { busy = false; done?.invoke(tested, ok) }
        }.apply { isDaemon = true }.start()
        return true
    }
}
