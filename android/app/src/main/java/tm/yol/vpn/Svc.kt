package tm.yol.vpn

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.VpnService
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import libv2ray.CoreCallbackHandler
import libv2ray.CoreController
import libv2ray.Libv2ray
import java.util.concurrent.ConcurrentHashMap

/** Ekran ile servis arasında durum paylaşımı (aynı süreç). */
object State {
    const val OFF = 0; const val WAIT = 1; const val ON = 2; const val FAIL = 3
    @Volatile var now = OFF
    private val main = Handler(Looper.getMainLooper())
    val subs = mutableListOf<() -> Unit>()
    @Volatile var app: Context? = null
    fun set(s: Int) {
        val was = now; now = s
        if ((was == ON) != (s == ON)) runCatching { Msg.netChanged() }   // 1.47.53: VPN açyldy / ýapyldy — chat / gelen habarlar köne ýolda garaşmasyn
        main.post { subs.toList().forEach { it() } }
        app?.let { Tile.refresh(it) }
    }

    @Volatile var active: Server? = null          // şu an bağlı olunan sunucu (otomatikte seçilen)
    @Volatile var core: CoreController? = null    // bağlıyken: tünel içinden ping ölçmek için
    @Volatile var ms = 0L                         // bağlı sunucunun ms'i (0 = henüz ölçülmedi, -1 = yanıt yok)
    @Volatile var socks = 0                       // bağlıyken: programmanyň öz habarlary üçin yerli SOCKS porty
    @Volatile var onAt = 0L                       // soňky birikme wagty (ms)
    @Volatile var hold = false                    // 1.28: kill switch — VPN kesildi, internet ýapyk saklanýar

    /** Varsayılan otomatik. Elle seçilen sunucu listeden kalkarsa yine otomatiğe döner. */
    fun selected(ctx: Context): Server? {
        val k = ctx.getSharedPreferences("p", 0).getString("sel", AUTO)
        return if (k == null || k.startsWith(AUTO)) null else Sub.list.firstOrNull { it.key == k }?.takeIf { allowed(ctx, it) }   // 1.43: Premium gutarsa — awtomatik (mugt)
    }
    fun select(ctx: Context, s: Server?, prem: Boolean = false, both: Boolean = false) =
        ctx.getSharedPreferences("p", 0).edit().putString("sel", s?.key ?: if (both) AUTO_B else if (prem) AUTO_P else AUTO).apply()
    /** 1.47.9: häzirki awtomatik görnüşi saklap saýlawy arassalamak. */
    fun selectSameAuto(ctx: Context) { val k = selKey(ctx); select(ctx, null, k == AUTO_P, k == AUTO_B) }
    fun selKey(ctx: Context): String = ctx.getSharedPreferences("p", 0).getString("sel", AUTO) ?: AUTO
    /** 1.46.4: awtomatik — Premium bölüminden saýlanan bolsa diňe Premium serwerler, Free-den bolsa diňe mugtlar. */
    private fun autoPrem(ctx: Context) = selKey(ctx) == AUTO_P && Lic.prem(ctx)
    /** 1.47.9: «Auto» — Premium we Free serwerleriň iň çaltysy. */
    private fun autoBoth(ctx: Context) = selKey(ctx) == AUTO_B && Lic.prem(ctx)
    /** 1.47: baş sahypadaky PUBG düwmesi — awtomatik diňe PUBG serwerlerinden saýlaýar. */
    fun pubg(ctx: Context) = ctx.getSharedPreferences("p", 0).getBoolean("pubg", false)
    fun setPubg(ctx: Context, on: Boolean) = ctx.getSharedPreferences("p", 0).edit().putBoolean("pubg", on).apply()
    /** 1.47: awtomatik birikme — PUBG / Premium-da işleýän kod ýok bolsa düwme özi öçýär we adaty (mugt) koda birikýär, programma sebäbini aýdýar. */
    fun bestFb(ctx: Context): Server? {
        best(ctx)?.let { return it }
        if (noNet) return null
        if (pubg(ctx)) { setPubg(ctx, false); Msg.events.add(org.json.JSONObject().put("k", "fb").put("w", "pubg")); best(ctx)?.let { return it } }
        if (autoPrem(ctx) || autoBoth(ctx)) { select(ctx, null, false); Msg.events.add(org.json.JSONObject().put("k", "fb").put("w", "prem")); best(ctx)?.let { return it } }
        return null
    }
    private const val AUTO_P = "auto:p"
    private const val AUTO_B = "auto:b"
    private const val AUTO = "auto"

    // ---- ping önbelleği: açılışta ve «Barla»da ölçülür, bağlanırken bekletmez ----
    val pings = ConcurrentHashMap<String, Long>()   // server.key → ms (-1 = yok)
    @Volatile var pingAt = 0L
    /** 14.12.2026: her kodyň soňky ms alnan wagty (pingAt — islendik ölçegiň wagty, şol kod ölçenmedik bolsa hem). */
    val pingTs = ConcurrentHashMap<String, Long>()
    /** 1.48.10: her kodyň soňky netijesiniň wagty (ms hem, n/a hem) — bota diňe täze netijeler iberilýär (saklanan ölçegden soň köne n/a gaýtadan gitmesin). */
    private val gotTs = ConcurrentHashMap<String, Long>()
    const val FRESH_MS = 120_000L
    /** Soňky 2 minutda öz ölçegi ms berdi (iň soňky netijesi n/a däl). */
    fun fresh(s: Server, now: Long = System.currentTimeMillis()) = (pings[s.key] ?: -1L) > 0 && now - (pingTs[s.key] ?: 0L) < FRESH_MS
    /** 1.47.81: ortaça ms — ähli telefonlaryň (VPN açyk / ýapyk) soňky 20 minutdaky ölçegleri, bot her minut iberýär (hp → ms).
     *  Programma açylan badyna görkezilýär (öz ölçegine garaşylmaýar); 12 minutdan köne bolsa ulanylmaýar. */
    @Volatile var crowd: Map<String, Long> = emptyMap()
    @Volatile var crowdAt = 0L
    /** 1.47.91: sanawda görünýän ms — öz ölçegi ýa-da ähli telefonlaryň ortaçasy; ýok bolsa null. */
    fun shownMs(s: Server): Long? = (pings[s.key] ?: -1L).takeIf { it > 0 } ?: crowdOf(s) ?: avgOf(s)
    /** 1.48.12 (eýesi: «zaýyf internetde serwer gutusy uzak wagt boş galýar — köp adamyň ulanýan serwerleri ortaça ms bilen çyksyn»): ortaça ms
     *  sanawyň özünde (#tvms) hem gelýär we sanaw bilen telefonda saklanýar — canly «crowd» gelmese hem (zaýyf internet, ýaňy açyldy) görünýär.
     *  Öz ölçegi entek ýok ýa-da bu telefonda 3-den az serwer ms berýän bolsa. Diňe görkezmek we saýlamak üçin — pings-e ÝAZYLMAÝAR (bota gitmesin). */
    fun avgOf(s: Server): Long? = Sub.avg[s.hp]?.takeIf { pings[s.key] == null || weak() }
    private fun weak() = pings.values.count { it > 0 } < 3
    fun crowdOf(s: Server, now: Long = System.currentTimeMillis()): Long? = if (now - crowdAt < 12 * 60_000L) crowd[s.hp]?.takeIf { it > 0 } else null
    /** 1.43: Premium bolmasa diňe mugt serwerler (#tvfree); sanaw ýok bolsa (köne bot) — hemmesi. */
    fun allowed(ctx: Context?, s: Server, prem: Boolean? = null): Boolean = ctx == null || (Sub.free.isEmpty() && Sub.pkeys == null) || s.hp in Sub.free || (prem ?: Lic.prem(ctx))   // 1.47: täze bot (#tvkp bar) — mugt sanaw boş bolsa hem Premium serwerler açylmaýar
    private fun cands(): List<Server> {
        val c = app
        if (c != null && pubg(c)) return Sub.list.filter { it.game && allowed(c, it) && !bad(it) && !noUdp(it) }.let { g -> if (Lic.prem(c) && Sub.free.isNotEmpty()) g.filter { it.hp !in Sub.free }.ifEmpty { g } else g }   // 12.12.2026: Premium-ly telefonda PUBG — diňe Premium abunasynyň kodlary (kanal kodlary däl; ýok bolsa öňküsi ýaly)   // 1.47: PUBG düwmesi; 1.47.32: barlagdan geçmedik / Russiýa däl — ýok
        val base = Sub.list.filter { !ruOf(it) && allowed(c, it) && !bad(it) }   // 1.47.42: «Awtomatik» — PUBG serwerleri hem (Russiýa däl bolsa); Russiýa diňe PUBG bölüminde
        if (c == null || Sub.free.isEmpty() || !Lic.prem(c)) return base
        if (autoBoth(c)) return base   // 1.47.9: Auto — ikisinden iň gowy ms
        return if (autoPrem(c)) base.filter { it.hp !in Sub.free || it.hp in Sub.both } else base.filter { it.hp in Sub.free }.ifEmpty { base }   // 1.46.4 (1.47: Premium-da kod ýok — bestFb mugta geçirýär)
    }

    /** 1.47.16: işlemeýän kodlar (n/a) üçin ilki çalt TCP barlagy — Xray-iň 12 s garaşmagyny tygşytlaýar (Hysteria UDP — barlaman). */
    private fun tcpOk(s: Server, ms: Int): Boolean = runCatching {
        val l = Cfg.link(s.uri)
        java.net.Socket().use { it.connect(java.net.InetSocketAddress(l.host, l.port), ms); true }
    }.getOrDefault(false)
    fun ping(s: Server): Long = runCatching {
        if (s.proto != "Hysteria" && !tcpOk(s, 1400)) -1L else Libv2ray.measureOutboundDelay(Cfg.full(s.uri, false), PING)
    }.getOrDefault(-1L).let { if (it > 0) it else -1L }.also { pings[s.key] = it; gotTs[s.key] = System.currentTimeMillis(); if (it > 0) pingTs[s.key] = System.currentTimeMillis() }

    /** 1.47.31: köp serwer birden — Happ ýaly (bir Xray, KeepAlive, Pinger). Pinger işläp bilmese köne usul (her serwer aýratyn).
     *  each — her netije; stop — true bolsa galanlaryna garaşylmaýar. Netijeler pings-e ýazylýar (köne bahalar öçürilmeýär — «n/a» ýalpyldamasyn). */
    fun pingAll(list: List<Server>, each: ((Server, Long) -> Unit)? = null, stop: ((Server, Long) -> Boolean)? = null, maxWaitMs: Long = 9000, parallel: Int = 16,
                excl: Boolean = true, again: Boolean = true, tries: Int = 1, sieve: Boolean = false, cancel: (() -> Boolean)? = null, skip: ((Server) -> Boolean)? = null): Map<String, Long> {
        if (list.isEmpty()) return emptyMap()
        val cb = cbOf(each)
        val run = { Pinger.run(list, each = cb, stop = stop, maxWaitMs = maxWaitMs, parallel = parallel, excl = excl, tries = tries, sieve = sieve, cancel = cancel, skip = skip) }
        var r = run()
        if (r == null) {   // başga ölçeg dowam edýär — gutarmagyna garaş, soň ýene synanyş
            val t0 = System.currentTimeMillis()
            while (System.currentTimeMillis() - t0 < maxWaitMs && r == null) { Thread.sleep(150); r = run() }
        }
        // Xray açylmady — köne usul. 1.48.10: elekli ölçegde (Sweep) boş netije «wagt doldy / saklandy» diýmek — diňe Xray hakykatdan açylmadyk bolsa
        if (r == null || r.isEmpty() && (!sieve || list.any { Pinger.err[it.key]?.startsWith("Xray") == true })) {
            val got = ConcurrentHashMap<String, Long>(); val done = java.util.concurrent.atomic.AtomicBoolean(false)
            val pool = java.util.concurrent.Executors.newFixedThreadPool(minOf(list.size, 8))
            list.forEach { s -> pool.execute { if (!done.get()) { val v = ping(s); got[s.key] = v; runCatching { each?.invoke(s, v) }; if (stop?.invoke(s, v) == true) done.set(true) } } }
            pool.shutdown(); val end = System.currentTimeMillis() + maxWaitMs + 6000
            while (!pool.isTerminated && !done.get() && System.currentTimeMillis() < end) pool.awaitTermination(80, java.util.concurrent.TimeUnit.MILLISECONDS)
            pool.shutdownNow(); r = got
        }
        Pinger.err.forEach { (k, v) -> why[k] = v }; Pinger.err.clear()   // 1.47.72
        if (stop == null && again) r = retry(list, r, cb)   // 1.47.34 (1.47.36: ähli serwerler): birikmek üçin ölçegde däl (garaşdyrmasyn)
        // 1.47.74: ölçenmedik serwere -1 ÝAZYLMAÝAR (1.47.72–73 ýazýardy): pings bota gidýär — bot «işlemeýär» diýip kody aýyrýar
        pingAt = System.currentTimeMillis()
        return r
    }
    private fun cbOf(each: ((Server, Long) -> Unit)?): (Server, Long) -> Unit = { s, v -> val t = System.currentTimeMillis(); pings[s.key] = if (v > 0) v else -1L; gotTs[s.key] = t; if (v > 0) pingTs[s.key] = t; each?.invoke(s, v) }

    /** 1.47.74: ölçeg tertibi — 1) Premium, 2) PUBG, 3) Free. Açylan Premium kodlar sanawyň iň soňuna goşulýar (Sub.expandPrem):
     *  1.47.69–73-de Premium nobatyň soňunda galyp, wagt dolanda asla ölçenmeýärdi («…»). Bu ulanyja ýapyk serwerler (Premium-syz
     *  telefonda 10.255.255.255 ýer tutujy) ölçenmeýär — ekranda olsuz hem «—». Dönüş: [Premium + PUBG, Free]. */
    fun groups(all: List<Server>, ok: (Server) -> Boolean): List<List<Server>> {
        val xs = all.filter(ok)
        val pr = { s: Server -> s.hp !in Sub.free || s.hp in Sub.both }   // «both» (kanal kodlary) Premium bölüminde hem görünýär
        return listOf(xs.filter { !it.game && pr(it) } + xs.filter { it.game }, xs.filter { !it.game && !pr(it) })
    }
    /** 1.47.77: Termux synagy (Türkmen interneti, 33 Premium kod): hemmesi birden ölçülse hat dykylýar (165 birikme — hiç biri ms almady;
     *  33 — 12/33), bir synanyşyk ýeterlik däl (şol bir kod bir gezek x/400, beýleki gezek ms). Indi her topar aýratyn, birbada
     *  iň köp PAR ölçeg, her kod TRIES gezege çenli. Premium-yň öňe geçirilmegi aýryldy (eýesiniň islegi: «haýsy öň ölçese şol»). */
    const val PAR = 12
    const val TRIES = 3
    fun par(i: Int, n: Int) = minOf(PAR, maxOf(n, 1))
    fun waitFor(n: Int, par: Int) = 12_000L + 9_000L * ((maxOf(n, 1) - 1) / maxOf(par, 1)) + 9_000L * (TRIES - 1)   // her «tolkun» ~9 sn; gaýtadan synanyşyklar üçin goşmaça
    /** 1.48.10: şu telefonda soňky ölçeglerde işlän kodlar (iň täzesi öňde) — indiki ölçegde we awtomatik birikmede ilki şolar synanylýar. */
    private const val OWN_N = 20
    /** 1.48.11: Wi-Fi we mobil internet üçin aýratyn ýat (birinde işlän serwer beýlekisinde ýapyk bolup bilýär); şu torda ýat ýok bolsa — beýlekisiniňki. */
    fun own(ctx: Context): List<String> {
        val p = ctx.getSharedPreferences("p", 0); val k = ownKey(Reach.net(ctx))
        return ownPick(listOf(k, "own", if (k == "own_m") "own_w" else "own_m").map { p.getString(it, "") ?: "" })
    }
    internal fun ownKey(net: String) = if (net == "mobile") "own_m" else "own_w"
    internal fun ownPick(l: List<String>): List<String> = l.map { it.split(' ').filter { x -> x.isNotEmpty() } }.firstOrNull { it.isNotEmpty() } ?: emptyList()
    private fun ownSave(ctx: Context, since: Long) {
        val got = Sub.list.filter { (pings[it.key] ?: -1L) > 0 && (pingTs[it.key] ?: 0L) >= since }.sortedBy { pings[it.key] ?: Long.MAX_VALUE }.map { it.hp }.filter { ' ' !in it }
        if (got.isNotEmpty()) ctx.getSharedPreferences("p", 0).edit().putString(ownKey(Reach.net(ctx)), (got.take(OWN_N) + own(ctx)).distinct().take(OWN_N).joinToString(" ")).apply()
    }
    /** Ölçeg tertibi: öz işlän kodlary, soň ähli telefonlaryň ortaça ms-i boýunça, soň galanlary (öňki tertipde). */
    internal fun sortFirst(l: List<Server>, own: List<String>, crowd: Map<String, Long>): List<Server> {
        val o = HashMap<String, Int>(); own.forEachIndexed { i, hp -> if (hp !in o) o[hp] = i }
        val s = l.sortedWith(compareBy({ o[it.hp] ?: Int.MAX_VALUE }, { crowd[it.hp] ?: Long.MAX_VALUE }))
        // 1.50.2: birikme Hysteria-ny saýlaýar — şu telefonda işläni belli kodlardan soň iň umytly 8 Hysteria (hemmesi däl: UDP ýapyk hatda beýleki kodlary saklamasyn)
        val mine = s.filter { it.hp in o }.sortedBy { !isHy(it) }; val hy = s.filter { isHy(it) && it.hp !in o }.take(HY_FRONT)
        return if (s.none { isHy(it) }) s else (mine + hy).let { f -> f + (s - f.toSet()) }
    }
    /** 1.47.80: toparlaryň tertibi — Premium-ly telefonda ilki Premium (+PUBG), beýlekilerde ilki Free. */
    fun order(prem: Boolean): List<Int> = if (prem) listOf(0, 1) else listOf(1, 0)
    /** 1.47.80: Free we Premium (+PUBG) AÝRY, ýöne YZLY-YZYNA ölçenýär (öň — 1.47.77–79 — bir wagtda). /olcum (14:21–14:42, 10 ölçeg):
     *  bir wagtda ~24 ölçeg Türkmen hatyny dykýar — eýesiniň telefonynda Premium+PUBG 40 koddan Pinger-de 4 ms (+3 gaýtadan), ilkinji ms 16 sn;
     *  ýalňyşlar «TLS handshake timeout», «EOF», «closed pipe». Termux-da şol Premium kodlar ýeke özi ölçenende her gezek 12–14/33.
     *  Free kodlaryň köpüsi ýeňil Shadowsocks, Premium — TLS-li VLESS / Hysteria: hat bölünende Premium utulýar. Birbada iň köp PAR. */
    fun measureAll(ctx: Context?, each: ((Server, Long) -> Unit)?, step: (() -> Unit)? = null) {
        val t0 = System.currentTimeMillis()
        // 1.48.10: ölçeg wagtynda birikmek başlasa — ölçeg saklanýar (hat birikmä galsyn); netijesiz galan kodlara -1 ýazylmaýar
        val on0 = now == ON; val halt = { now == WAIT || (now == ON) != on0 }
        // ölçeg wagtynda sanaw täzelendi (açylyşda köplenç şeýle — /olcum: 15–95 «soň gelen») — aýrylan kodlar ölçenmeýär
        var l0 = Sub.list; var keys: Set<String> = l0.mapTo(HashSet()) { it.key }
        val gone = { s: Server -> val l = Sub.list; if (l !== l0) { keys = l.mapTo(HashSet()) { it.key }; l0 = l }; s.key !in keys }
        val ownL = ctx?.let { own(it) } ?: emptyList(); val cr = if (t0 - crowdAt < 12 * 60_000L) crowd else emptyMap()
        val gs = groups(Sub.list.toList()) { allowed(ctx, it) }.map { sortFirst(it, ownL, cr) }
        val st = Array(gs.size) { LongArray(8) }   // 1.47.78: ölçeg wagt çyzgysy (bota «mt» — Premium näme üçin gijä galýar, hakyky telefondan görmek üçin)
        val prem = ctx != null && runCatching { Lic.prem(ctx) }.getOrDefault(false)
        order(prem).forEach { i -> val g = gs[i]
            if (g.isNotEmpty() && !halt()) runCatching {
                val p = par(i, g.size); val a = st[i]; a[0] = g.size.toLong()
                val first = java.util.concurrent.atomic.AtomicLong(0)
                val ev: (Server, Long) -> Unit = { s, v -> if (v > 0) first.compareAndSet(0, System.currentTimeMillis() - t0); each?.invoke(s, v) }
                val r = pingAll(g, ev, maxWaitMs = waitFor(g.size, p), parallel = p, excl = false, again = false, tries = TRIES, sieve = true, cancel = halt, skip = gone)
                val g2 = g.filter { !gone(it) || it.key in r }; a[0] = g2.size.toLong()
                a[1] = r.values.count { it > 0 }.toLong(); a[2] = r.values.count { it <= 0 }.toLong(); a[3] = (g2.size - r.size).toLong()
                a[4] = first.get(); a[5] = System.currentTimeMillis() - t0
                step?.invoke()
                val r2 = if (halt()) r else retry(g2, r, cbOf(each)); step?.invoke()
                a[6] = (r2.values.count { it > 0 } - a[1]); a[7] = System.currentTimeMillis() - t0
            }
        }
        pingAt = System.currentTimeMillis()
        // 1.47.78: ölçeg başlanda sanawda ýok bolan (soň gelen, meselem Premium açylan) serwerler — garaşman derrew ölçülýär
        val seen = gs.flatten().mapTo(HashSet()) { it.key }
        val late = Sub.list.filter { it.key !in seen && allowed(ctx, it) && !pings.containsKey(it.key) }
        if (late.isNotEmpty() && !halt()) runCatching {
            val p = par(0, late.size)
            val r = pingAll(late, each, maxWaitMs = waitFor(late.size, p), parallel = p, excl = false, again = false, tries = TRIES, sieve = true, cancel = halt)
            step?.invoke(); if (!halt()) retry(late, r, cbOf(each)); step?.invoke()
        }
        ctx?.let { ownSave(it, t0) }
        if (halt()) return   // ýarym galan ölçeg — bota wagt çyzgysy iberilmeýär
        // 1.47.79: netije gelmedik serwer — sebäbi (diňe adminlere görünýär; pings-e -1 ÝAZYLMAÝAR)
        (gs.flatten() + late).forEach { if (!pings.containsKey(it.key) && !why.containsKey(it.key)) why[it.key] = "ölçeg: netije gelmedi (wagt ýetmedi)" }
        ctx?.let { mtReport(it, st, late.size, System.currentTimeMillis() - t0) }
    }
    @Volatile private var mtAt = 0L
    /** 1.47.78: ölçegiň netijesi bota (10 minutda bir): her topar [sany, Pinger ms, Pinger n/a, Pinger jogapsyz, ilkinji ms (ms), Pinger gutardy (ms),
     *  gaýtadan barlagda goşmaça ms, gutardy (ms)] + soň gelenler + Xray ýalňyşlyklary. Bot: /olcum. */
    private fun mtReport(ctx: Context, st: Array<LongArray>, late: Int, total: Long) {
        val now = System.currentTimeMillis(); if (now - mtAt < 10 * 60_000L) return; mtAt = now
        val g = org.json.JSONArray(); st.forEach { a -> g.put(org.json.JSONArray().apply { a.forEach { put(it) } }) }
        val e = org.json.JSONArray(); why.values.groupingBy { it.take(60) }.eachCount().entries.sortedByDescending { it.value }.take(4).forEach { e.put("${it.value}× ${it.key}") }
        Msg.send(ctx, org.json.JSONObject().put("k", "mt").put("g", g).put("late", late).put("t", total).put("e", e).put("pr", Lic.prem(ctx)))
    }

    /** 1.47.36: umumy Xray-da (Pinger) n/a ýa-da ölçenmedik (wagt ýetmedi) serwerler — köne usul bilen (1.47.30-a çenli: her serwer
     *  aýratyn Xray, birikmedäki sazlama, HTTPS) ýene bir gezek. Öň diňe Hysteria-dy; köp serwer (SS, VLESS hem) nähak n/a görünýärdi.
     *  Sebäbi why-a ýazylýar (diňe adminlere görkezilýär). */
    val why = ConcurrentHashMap<String, String>()
    private fun retry(list: List<Server>, r0: Map<String, Long>, cb: (Server, Long) -> Unit, threads: Int = 4): Map<String, Long> {
        val r = HashMap(r0)
        list.forEach { if ((r[it.key] ?: -1L) > 0) why.remove(it.key) }
        val xs = list.filter { val v = r[it.key]; v == null || v <= 0 && why[it.key] != Pinger.TCP_WHY }   // 1.48.10: porty açylmadyk (iki gezek barlandy) — gaýtadan gerek däl (öň 8–30 sn alýardy, +0…+2 kod)
        if (xs.isEmpty()) return r
        val got = ConcurrentHashMap<String, Long>()
        val pool = java.util.concurrent.Executors.newFixedThreadPool(minOf(xs.size, threads))
        Pinger.act.incrementAndGet()   // 1.48.10: bu hem öz ölçegimiz (hat meşgul)
        try { xs.forEach { s -> pool.execute {
            val v = if (s.proto != "Hysteria" && !tcpOk(s, 2000)) { why[s.key] = Pinger.TCP_WHY; -1L }
                else runCatching { Libv2ray.measureOutboundDelay(Cfg.full(s.uri, false), PING) }
                    .onFailure { e -> why[s.key] = (e.message ?: e.javaClass.simpleName).replace(Regex("\\s+"), " ").take(140) }.getOrDefault(-1L)
            if (v > 0) { why.remove(s.key); got[s.key] = v; runCatching { cb(s, v) } } else if (!why.containsKey(s.key)) why[s.key] = "jogap ýok"
        } }
        pool.shutdown(); pool.awaitTermination(30, java.util.concurrent.TimeUnit.SECONDS); pool.shutdownNow()
        } finally { Pinger.done() }
        r.putAll(got)
        return r
    }

    // ---- 1.47.32: doly barlag (birikmezden öň): DNS, ýükleme, çykyş ýurdy — işlemeýän serwere birikilmeýär ----
    val chk = ConcurrentHashMap<String, Pair<Pinger.Full, Long>>()
    @Volatile var fullAt = 0L
    private const val CHK_TTL = 40 * 60_000L
    private fun chkOf(s: Server) = chk[s.key]?.takeIf { System.currentTimeMillis() - it.second < CHK_TTL }?.first
    /** Barlagdan geçmedi (DNS ýok / ýüklenmeýär) ýa-da PUBG serweri oýna goýbermeýär (UDP geçmeýär). 1.47.42: PUBG ähli ýurtlar (öň diňe Russiýa). */
    fun kbOf(s: Server): Int = chkOf(s)?.kbps ?: -9   // 1.47.87: soňky barlagyň ýükleme tizligi (-9 — barlag ýok)
    fun bad(s: Server): Boolean { val f = chkOf(s) ?: return false; return !f.ok }
    /** 1.47.44: PUBG serwerinde UDP geçmeýär — oýna goýbermeýär, ýöne internet üçin işleýär (öň n/a görünýärdi — ulanyjy birigip işleýändigini gördi). */
    fun noUdp(s: Server): Boolean = s.game && (chkOf(s)?.udp ?: 0L) < 0
    /** 1.47.44: barlagdan geçmedik serwer — sebäbi (adminlere; öň ping gelende sebäp pozulýardy we n/a sebäpsiz galýardy). */
    fun badWhy(s: Server): String? { val f = chkOf(s) ?: return null; return if (f.ok) null else if (f.ms <= 0) "jogap ýok" else if (!f.dns) "DNS işlemeýär" else "ýükleme: ${maxOf(f.kbps, 0)} KB/s" }
    /** 1.47.42: Russiýa — adyndaky baýdak ýa-da telefonyň ölçän hakyky çykyş ýurdy («Awtomatik» Russiýa birikmeýär). */
    fun ruOf(s: Server): Boolean = s.ru || chkOf(s)?.cc == "RU"
    fun badKey(k: String): Boolean = Sub.list.firstOrNull { it.key == k }?.let { bad(it) } ?: false
    /** 1.47.51: birikmezden öň 500 KB barlanan serwerler — wagty (şu wagtdan köne bolsa birikmezden öň täzeden barlanýar). */
    val bigAt = ConcurrentHashMap<String, Long>()
    const val BIG_FRESH = 3 * 60_000L
    const val GOOD_KBPS = 20   // 1.47.51: birikmezden öňki 500 KB barlagda şundan haýal — «zordan açýar», indiki serwer synanylýar
    fun bigFresh(s: Server) = System.currentTimeMillis() - (bigAt[s.key] ?: 0L) < BIG_FRESH && chkOf(s) != null
    fun fullAll(ctx: Context, list: List<Server>, each: ((Server, Pinger.Full) -> Unit)? = null, big: Boolean = false): Map<String, Pinger.Full>? {
        val one = { Pinger.runFull(list, big = big, each = { s, f ->
            // 1.47.36: barlagyň özi serwere ýetip bilmedi (ms ýok) — netije belli däl, «işlemeýär» diýilmeýär (öň n/a bolýardy, ähli serwerlerde)
            if (f.ms > 0) {
                chk[s.key] = f to System.currentTimeMillis(); pings[s.key] = f.ms; pingTs[s.key] = System.currentTimeMillis(); gotTs[s.key] = System.currentTimeMillis()
                if (big) bigAt[s.key] = System.currentTimeMillis() else bigAt.remove(s.key)
                val w = if (!f.dns) "DNS işlemeýär" else if (f.kbps in 0 until Pinger.MIN_KBPS) "ýükleme: ${maxOf(f.kbps, 0)} KB/s" else if (s.game && f.udp < 0) "PUBG: UDP geçmeýär (oýna girip bolmaýar)" else ""
                if (w.isNotEmpty()) why[s.key] = w else why.remove(s.key)
            }
            each?.invoke(s, f) }) }
        var r0 = one()
        // 1.47.87: birikmezden öňki barlag — başga ölçeg (Ýewropa pingi ~15 sn) gutarýança garaşýar (öň derrew null — barlagsyz geçilýärdi); fondaky doly barlag özi ýol berýär
        if (r0 == null && big) { val t0 = System.currentTimeMillis(); while (r0 == null && System.currentTimeMillis() - t0 < 16_000L) { Thread.sleep(150); r0 = one() } }
        val r = r0 ?: return null
        fullAt = System.currentTimeMillis()
        runCatching {   // bota: işlemeýänler (-1) we PUBG serwerleriniň çykyş ýurdy
            val o = org.json.JSONObject(); var bad = 0
            r.forEach { (k, f) -> if (f.ms > 0 && !f.ok) { o.put(k.substringAfter('|'), -1); bad++ } }
            if (bad > 0 && r.values.count { it.ok } > 0) Msg.send(ctx, org.json.JSONObject().put("k", "pr").put("p", o).put("why", "chk"))
            list.filter { it.game }.forEach { s -> r[s.key]?.cc?.takeIf { it.isNotEmpty() }?.let { cc -> Msg.send(ctx, org.json.JSONObject().put("k", "cc").put("hp", s.hp).put("c", cc)) } }
            // 1.47.41: PUBG serwerleriniň UDP netijesi (Türkmen telefonyndan) — bot mugt PUBG sanawyny şoňa görä düzýär
            val pu = org.json.JSONObject(); list.filter { it.game }.forEach { s -> r[s.key]?.takeIf { it.ms > 0 && it.udp != 0L }?.let { pu.put(s.hp, it.udp) } }
            if (pu.length() > 0) Msg.send(ctx, org.json.JSONObject().put("k", "pu").put("p", pu).put("w", "chk"))
        }
        return r
    }

    /** Arka planda bütün adayları ölçer (açılışta). */
    @Volatile var warmAt = 0L   // 1.47.9: açylyşdaky barlag dowam edýär (iň köp 30 s) — şol wagt birikmek garaşdyrylýar
    fun warming() = System.currentTimeMillis() - warmAt < 30_000L
    // 1.47.74: açylyşdaky ölçeg (öňki warm) — Main.measure(warm = true) bilen, Serwerler sahypasyndaky bilen şol bir (State.measureAll)

    @Volatile private var repAt = 0L
    /** 1.16.6: ping netijeleri bota (Telegram kanalynyň işlemeýän kodlary aýrylsyn). Iň köp 20 minutda bir;
     *  hiç bir kod jogap bermese (internet ýok bolup biler) iberilmeýär — ýalňyş «işlemeýär» diýilmesin. */
    private const val REP_TTL = 15 * 60_000L
    fun report(ctx: Context) {
        val now = System.currentTimeMillis()
        if (now - repAt < 10 * 60_000L) return   // 1.47.41: 20 → 10 minut (10 minut n/a düzgüni çalt işlesin)
        val new = pings.filter { (k, _) -> now - (gotTs[k] ?: 0L) < REP_TTL }   // 1.48.10
        if (new.values.none { it > 0 }) return
        repAt = now
        val on = this.now == ON
        val o = org.json.JSONObject(); new.forEach { (k, v) -> o.put(k.substringAfter('|'), v) }
        val m = org.json.JSONObject().put("k", "pr").put("p", o)
        if (Reach.outside() == true) m.put("nt", 1)   // 1.48.4: Türkmen internetinde däl — bot hasaba almaýar
        Msg.send(ctx, m)
        if (!on) pingEu(ctx)   // 1.48.10: VPN açyk — goşmaça ölçeg ýok (hat VPN-e galsyn)
    }

    /** 1.47.18: PUBG (Ýewropa — Frankfurt) pingi: telefon → VPN serwer → Frankfurt. Türkmen internetinden haýsy serweriň PUBG-da gowy
     *  ms berýändigini bilmek üçin (diňe Russiýa däl). Iň çalt 20 serwer (1.47.19: vless hem), netije bota «pe». */
    const val EU = "http://ec2.eu-central-1.amazonaws.com/ping"
    private fun pingEu(ctx: Context) {
        val xs = Sub.list.filter { (pings[it.key] ?: -1L) > 0 }.sortedBy { pings[it.key] ?: Long.MAX_VALUE }.take(20)
        if (xs.isEmpty()) return
        Thread {
            var got: Map<String, Long>? = null
            for (i in 0 until 20) { got = Pinger.run(xs, host = "ec2.eu-central-1.amazonaws.com", path = "/ping", parallel = 8, maxWaitMs = 15000); if (got != null) break; Thread.sleep(500) }   // 1.47.31: bir Xray (Happ ýaly)
            if (got == null) return@Thread
            if (got.values.none { it > 0 }) return@Thread
            val o = org.json.JSONObject(); got.forEach { (k, v) -> o.put(k.substringAfter('|'), v) }
            Msg.send(ctx, org.json.JSONObject().put("k", "pe").put("p", o))
        }.start()
    }

    /** 1.16.7: kanal («tm») we admin («VIP») kodlary 3 minutda bir barlanýar, netije bota (3 gezek ms ýok — bot aýyrýar). */
    @Volatile private var xAt = 0L
    fun isExtra(s: Server): Boolean { val t = s.title.lowercase(); return t == "vip" || t.startsWith("vip ") }   // kanal kody («tm») täze kod gelýänçä durýar — barlanmaýar
    fun pingExtra(ctx: Context) {
        val now = System.currentTimeMillis()
        if (now - xAt < 180_000L) return
        xAt = now
        val xs = Sub.list.filter { isExtra(it) }
        if (xs.isEmpty()) return
        Thread {
            val got = pingAll(xs, maxWaitMs = 12000)   // 1.47.31
            if (got.values.none { it > 0 } && !online(ctx)) return@Thread   // internet ýok — «işlemeýär» diýilmesin
            val o = org.json.JSONObject(); got.forEach { (k, v) -> o.put(k.substringAfter('|'), v) }
            Msg.send(ctx, org.json.JSONObject().put("k", "pr").put("p", o))
            Msg.events.add(org.json.JSONObject().put("k", "srv"))
        }.start()
    }

    @Volatile var dead = false     // 1.36: bagly serwer jogap bermeýär — baş sahypada gyzyl duýduryş (1.48.10: düzgüni — Health)
    val hl = Health()
    /** 1.47.50: bagly serwerden islendik jogap (2000+, 5000 ms hem) — işleýär, diňe haýal (Happ ýaly ms görkezilýär, «işlemeýär» diýilmeýär).
     *  Öň 3000 ms-den uly ping hem «jogap ýok» hasaplanýardy — Türkmen internetinde işleýän serwer gyzyl bolup «işlemeýär» diýýärdi. */
    fun pingAlive(v: Long) = v > 0
    @Volatile var noPing = false   // son otomatik denemede hiçbir kod yanıt vermedi
    @Volatile var noNet = false    // telefonun interneti yok / çalışmıyor
    @Volatile var err = ""         // 1.47: soňky birikme ýalňyşlygy («izin yok» — başga VPN bilen çaknyşyk)

    /** İnternet var mı: ağ bağlı mı ve Google'a (Türkmenistan'da açık olan googleapis.com) ulaşılıyor mu. */
    fun hasNet(ctx: Context): Boolean = runCatching {
        val cm = ctx.getSystemService(android.net.ConnectivityManager::class.java)
        cm.getNetworkCapabilities(cm.activeNetwork)?.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) == true
    }.getOrDefault(false)
    fun online(ctx: Context): Boolean {
        if (!hasNet(ctx)) return false
        return runCatching {
            val c = java.net.URL("https://www.googleapis.com/generate_204").openConnection() as java.net.HttpURLConnection
            c.connectTimeout = 5000; c.readTimeout = 5000
            try { c.responseCode > 0 } finally { c.disconnect() }
        }.getOrDefault(false)
    }

    /**
     * Otomatik: her bağlanmada Rusya ve oyun dışındaki bütün kodlara gerçekten ping atılır,
     * yanıt verenlerden biri seçilir (ilk yanıttan sonra kısa süre beklenir, iyi olanlar arasından rastgele).
     * Hiçbiri yanıt vermezse null: ms vermeyen koda asla bağlanılmaz.
     */
    /** 1.47.87: soňky awtomatik saýlawyň ýoly (top / ping / slow / prem …) — bota «cs» (/olcum: köp ulanylýan koda birikýärmi). */
    @Volatile var how = ""
    const val FAST_MS = 200L   // 1.47.31: şundan çalt ilkinji serwere derrew birikilýär (eýesiniň islegi — garaşdyrmasyn)

    /** 1.47.90: VPN-i öçürip-açanda şol serwere gaýtadan birikmesin (eýesiniň islegi) — soňky 3 birikilen serwer awtomatik saýlawda
     *  bolmaýar; başga 3 serwere birikenden soň ýene saýlanyp biler. Elle saýlanan serwere — göni (bu düzgün ýok). */
    const val RECENT_N = 3
    fun recent(ctx: Context): List<String> = (ctx.getSharedPreferences("p", 0).getString("recent", "") ?: "").split(' ').filter { it.isNotEmpty() }
    fun recentAdd(ctx: Context, hp: String) {
        if (hp.isEmpty() || ' ' in hp) return
        val l = (listOf(hp) + recent(ctx).filter { it != hp }).take(RECENT_N)
        ctx.getSharedPreferences("p", 0).edit().putString("recent", l.joinToString(" ")).apply()
    }
    /** Soňky birikilenleri aýyrýar: iň köp 3-si; galan ýok bolsa 2-si, 1-i (az serwerli bölümde hem öňkä derrew gaýdyp gelmesin). Hemmesi aýrylsa — sanaw üýtgemeýär. */
    internal fun avoidRecent(all: List<Server>, rec: List<String>): List<Server> {
        for (k in minOf(RECENT_N, rec.size) downTo 1) {
            val skip = rec.take(k).toSet(); val f = all.filter { it.hp !in skip }
            if (f.isNotEmpty()) return f
        }
        return all
    }

    fun best(ctx: Context): Server? {
        noPing = false; noNet = false
        val all = cands()
        if (all.isEmpty()) return null
        hyMiss = false
        if (!pubg(ctx)) hyFirst(all, recent(ctx))?.let { return it }   // 1.50.2 (eýesi): işleýän Hysteria bar bolsa — ilki şoňa; 1.50.7: ýaşyl ýa-da sary bolsa
        if (premAuto(ctx)) premFirst(all, true, recent(ctx))?.let { how = "prem"; return it }   // 1.48.12: soňky 3 serwer — şol reňkiň içinde yzda (premKnown)
        val c = avoidRecent(all, recent(ctx))
        if (c.size < all.size) {
            bestIn(ctx, c)?.let { return it }
            if (noNet) return null
            noPing = false   // täze serwerleriň hiç biri işlemedi — öňki serwerler hem (birikmesiz galmasyn)
        }
        return bestIn(ctx, all)
    }

    /** 1.50.2 (25.12.2026, eýesi: «işleýän Hysteria kody bar bolsa iň pes ms-lini goýup, Hysteria-a birikdir — Türkmenistanda iň gowy işleýänler şolar»):
     *  Premium / Auto / Free awtomatik birikmesinde ilki Hysteria. PUBG düwmesi we elle saýlanan serwer — öňki ýaly.
     *  1.50.7 (26.12.2026, eýesi: «sary bolsa-da ilki Hysteria-a birikdir, gyzyl bolsa birikmese-de bolýar»): öňkülik diňe ýaşyl we sary (ms < 800) Hysteria-da;
     *  gyzyl Hysteria — adaty serwer: beýlekiler bilen reňki we ms-i boýunça deňeşdirilýär, şondan başga jogap beren ýok bolsa — şoňa.
     *  «Işleýän» — DIŇE şu telefonyň öz ölçegi (soňky 2 minut ýa-da şu wagtky synag). Ortaça ms ýeterlik däl: käbir hatda UDP ýapyk — ulanyjy ölü serwere birigip galardy. */
    internal fun isHy(s: Server) = s.proto == "Hysteria"
    private const val HY_FRONT = 8
    private const val HY_N = 6
    /** Hysteria synagy iň köp şunça; başga serwer jogap berenden soň Hysteria-a ýene iň köp HY_GRACE garaşylýar. */
    internal const val HY_MS = 3_500L
    internal const val HY_GRACE = 1_500L
    private const val HY_OFF_MS = 120_000L
    private val hyOff = ConcurrentHashMap<String, Long>()
    /** Synagda başga serwer jogap berip, hiç bir Hysteria bermedi (UDP ýapyk hat bolmagy ähtimal) — şu torda 5 minut her birikmede ýene garaşylmaýar (ölçegde ms berse — derrew saýlanýar). */
    @Volatile private var hyNo: Pair<String, Long> = "" to 0L
    @Volatile private var hyMiss = false   // synagda hiç kim jogap bermedi — adaty saýlaw gysga garaşýar (Free jemi 5–10 sn)
    /** Ulanyjy birikenden 2 minut geçmänkä öçürdi — «hiç zat açylmady» diýmek bolup biler: şol Hysteria 10 minut saýlanmaýar (ýeke Hysteria bar bolsa hem başga serwere birikýär). */
    fun hyStop(s: Server?, t: Long = System.currentTimeMillis()) { if (s != null && isHy(s) && t - onAt < HY_OFF_MS) hyOff[s.hp] = t }
    /** Synap boljak Hysteria kodlary: ýaňy n/a bolan ýok; soňky 10 minutda ölçenenleriniň (≥5 ýa-da hemmesi) hiç biri işlemedik bolsa — bu hatda UDP ýapyk, wagt ýitirilmeýär. */
    internal fun hyCands(c: List<Server>, t: Long = System.currentTimeMillis()): List<Server> {
        val h = c.filter { isHy(it) && !bad(it) && !ruOf(it) && t - (hyOff[it.hp] ?: 0L) > 600_000L }
        val m = h.filter { t - (gotTs[it.key] ?: 0L) < 600_000L }
        if (h.isEmpty() || m.size >= minOf(5, h.size) && m.none { (pings[it.key] ?: -1L) > 0 }) return emptyList()
        return h.filter { !((pings[it.key] ?: 0L) < 0 && t - (gotTs[it.key] ?: 0L) < FRESH_MS) }
    }
    /** Gyzyl (≥ 800 ms) Hysteria — öňkülik ýok. Reňk diňe şu telefonyň öz ölçeginden alynýar (ortaça ms-den däl). */
    private fun hyRed(s: Server) = isHy(s) && tone(pings[s.key] ?: 0L) == 2
    /** Iň gowy toparyň (reňk, öz abunasy) iň çalt 3-sinden tötänleýin — hemmeler bir serwere dykylmasyn. */
    private fun hyPick(l: List<Pair<Server, Long>>): Server? {
        val r = l.minOfOrNull { premRank(it.first, it.second) } ?: return null
        return l.filter { premRank(it.first, it.second) == r }.sortedBy { it.second }.take(3).random().let { ms = it.second; it.first }
    }
    internal fun hyFirst(all: List<Server>, rec: List<String>, run: (List<Server>, Long, (Server, Long) -> Boolean, () -> Boolean) -> Unit = ::raceMs): Server? {
        val hc = hyCands(all); if (hc.isEmpty()) return null
        val (red, fr) = hc.filter { fresh(it) }.partition { hyRed(it) }
        if (fr.isNotEmpty()) return hyPick(avoidRecent(fr, rec).map { it to (pings[it.key] ?: 0L) })?.also { how = "hy" }
        val net = app?.let { Reach.net(it) } ?: ""; val t = System.currentTimeMillis()
        if (offline() || hyNo.first == net && t - hyNo.second < 300_000L) return null
        val ownL = app?.let { own(it).toSet() } ?: emptySet()
        val by = compareBy<Server>({ it.hp in rec }, { chan(it) }, { it.hp in Sub.shaky }, { it.hp !in ownL }, { shownMs(it)?.let { v -> tone(v) } ?: 3 }, { it.hp !in Sub.top })
        val h = (hc - red.toSet()).shuffled().sortedWith(by).take(HY_N)
        // ýaňy ms beren başga serwer bar bolsa — diňe Hysteria synalýar (RACE_MS); ýogsa adaty dalaşgärler hem bile (wagt iki gezek ýitmesin)
        val rest = all.filter { !isHy(it) && !bad(it) && !ruOf(it) }
        val ready = rest.any { fresh(it) }
        val o = if (ready) emptyList() else rest.filter { shownMs(it) != null }.shuffled().sortedWith(by).take(4)
        if (h.isEmpty() && o.isEmpty()) return null
        val got = ConcurrentHashMap<Server, Long>(); val at = java.util.concurrent.atomic.AtomicLong(0)
        red.forEach { s -> if (s.hp !in rec) got[s] = pings[s.key] ?: 0L }   // ýaňy gyzyl ölçenen — synalmaýar, başga jogap beren bolmasa şoňa
        // gyzyl jogap garaşmagy gysgaltmaýar (at) — ýaşyl / sary biri jogap berip biler
        run(h + o, if (o.isEmpty()) RACE_MS else HY_MS, { s, v -> val g = v > 0 && tone(v) < 2; if (v > 0) got[s] = v; if (g) at.compareAndSet(0, System.currentTimeMillis()); g && isHy(s) && s.hp !in rec },
            { at.get().let { it > 0 && System.currentTimeMillis() - it > HY_GRACE } })
        val hy = got.entries.filter { isHy(it.key) }.map { it.key to it.value }; val good = hy.filter { tone(it.second) < 2 }
        hyPick(good.filter { it.first.hp !in rec }.ifEmpty { good })?.let { how = "hy"; return it }
        if (hy.isEmpty() && (o.isEmpty() || got.isNotEmpty())) hyNo = net to t   // hat işleýär, Hysteria — ýok (gyzyl jogap — UDP açyk, bu ýere degişli däl)
        hyMiss = o.isNotEmpty() && got.isEmpty()
        if (ready) return null   // gyzyl Hysteria ýaňy ölçenen beýleki serwerler bilen adaty saýlawda deňeşdirilýär
        return got.entries.minWithOrNull(compareBy({ premRank(it.key, it.value) }, { it.value }))?.let { ms = it.value; how = if (!chan(it.key)) "prem" else if (it.key.hp in Sub.top) "top" else "free"; it.key }
    }

    /** Uzak oýnalýan serwerlerden jogap berenleri — botuň tertibinde; ýöne iň çaltysyndan 120 ms-den haýaly yza (şu telefonyň hatyndan ol uzak). */
    internal fun playPick(fav: List<Server>, m: Map<Server, Long>): List<Server> {
        val lim = (m.values.minOrNull() ?: return emptyList()) + 120
        return fav.filter { it in m }.sortedBy { if (m.getValue(it) <= lim) 0 else 1 }
    }

    private fun bestIn(ctx: Context, c: List<Server>): Server? {
        // 1.47.53: Premium kodlary hemişe işleýär (eýesi) — garaşmazdan: ilki ms beren Premium serwere derrew (500 KB barlag ýok)
        how = ""
        if (!pubg(ctx) && Lic.prem(ctx) && !premAuto(ctx)) premFirst(c)?.let { how = "prem"; return it }
        // 14.12.2026 (eýesi: «Free kodlarda hem Premium ýaly ilkinji ms berene göni»): 500 KB barlag ýok; köp ulanylýanlar (#tvtop) öňde.
        // Hiç biri jogap bermese — sanawda ms görünýän koda (1.47.91), ýogsa «ping ýok / internet ýok». PUBG — öňki ýaly (aşakda, barlag bilen).
        if (!pubg(ctx)) { freeFirst(c, if (hyMiss) FREE_WAIT / 2 else FREE_WAIT)?.let { how = if (it.hp in Sub.top) "top" else "free"; return it }; return cacheOr(ctx, c, false) }
        // 1.50.0 (eýesi: «adamlar haýsysynda uzak oýnaýan bolsa, şoňa birikdir»): ilki #tvpl — jogap bereni; hiç biri bolmasa aşakdaky ýaly
        //        ilkinji 3-si garyşyk — hemmeler bir serwere dykylsa ol haýallaýar
        val fav = Sub.play.mapNotNull { hp -> c.firstOrNull { it.hp == hp } }.let { it.take(3).shuffled() + it.drop(3) }
        if (fav.isNotEmpty()) {
            val m = ConcurrentHashMap<Server, Long>()
            pingAll(fav, each = { s, v -> if (v > 0) m[s] = v }, stop = { s, v -> v > 0 && s == fav[0] }, maxWaitMs = 4000)
            for (s in playPick(fav, m).take(3)) {
                if (!bigFresh(s)) { val f = fullAll(ctx, listOf(s), big = true)?.get(s.key); if (f == null || f.ms <= 0) continue }
                val k = chkOf(s)?.kbps ?: -1
                if (!bad(s) && !noUdp(s) && (k < 0 || k >= GOOD_KBPS)) { ms = m[s] ?: 0L; how = "play"; return s }
            }
        }
        // 1) soňky 2 minutda ölçenen we 200 ms-den çalt serwer bar bolsa — derrew (täzeden ölçemezden)
        //    1.47.51: diňe soňky 3 minutda 500 KB barlagdan çalt geçen (öň 40 minutlyk köne barlag hem ýeterlikdi — arada doňan serwere birikilýärdi)
        if (System.currentTimeMillis() - pingAt < 120_000L)
            c.filter { (pings[it.key] ?: -1L) in 1..FAST_MS && bigFresh(it) && chkOf(it)?.let { f -> f.ok && (f.kbps < 0 || f.kbps >= GOOD_KBPS) } == true }
                .minByOrNull { pings[it.key] ?: Long.MAX_VALUE }?.let { ms = pings[it.key] ?: 0L; how = "fresh"; return it }
        // 2) ölçeg: 200 ms-den çalt ilkinji serwer tapylan badyna — şoňa
        val got = ConcurrentHashMap<Server, Long>()
        pingAll(c, each = { s, v -> if (v > 0) got[s] = v }, stop = { _, v -> v in 1..FAST_MS }, maxWaitMs = 8000)
        if (got.isEmpty()) return cacheOr(ctx, c, pubg(ctx))
        // 1.47.32: saýlanan serwer täze barlanmadyk bolsa — birikmezden öň doly barlag (DNS, ýükleme, PUBG-da ýurt); geçmese indiki
        val order = got.entries.sortedBy { it.value }.map { it.key }
        val pg = pubg(ctx); val good = { s: Server -> !bad(s) && (if (pg) !noUdp(s) else !ruOf(s)) }   // 1.47.42: «Awtomatik» — barlagda çykyşy Russiýa çykan serwere hem birikmeýär
        // 1.47.51: her dalaşgär birikmezden öň TÄZEDEN (3 minutdan köne bolsa) 500 KB bilen barlanýar; çalt (≥ 20 KB/s) ilkinjisine birikilýär.
        //        Çalt ýok bolsa — barlagdan geçenleriň iň çaltysy; hiç biri geçmese — iň çalt ping (öňki ýaly, birikmesiz galmasyn).
        var slow: Server? = null; var slowK = -2
        for (s in order.take(6)) {   // 1.47.60: 4 → 6 (barlagdan geçmedik serwere indi birikilmeýär)
            if (!bigFresh(s)) { val f = fullAll(ctx, listOf(s), big = true)?.get(s.key); if (f == null || f.ms <= 0) continue }   // şu wagt barlag serwere ýetmedi — köne netijä ynanylmaýar (1.47.87: barlap bolmady — hem)
            if (!good(s)) continue
            val k = chkOf(s)?.kbps ?: -1
            if (k < 0 || k >= GOOD_KBPS) { ms = got[s] ?: 0L; how = "ping"; return s }
            if (k > slowK) { slow = s; slowK = k }
        }
        slow?.let { ms = got[it] ?: 0L; how = "slow"; return it }
        // 1.47.60: mugt (Free) serwer 500 KB barlagdan geçmese birikilmeýär (eýesiniň islegi — öň iň çalt ping-e barlagsyz birikilýärdi); Premium serwer — öňki ýaly
        val pick = order.firstOrNull { good(it) && Lic.prem(ctx) && it.hp !in Sub.free } ?: run { noPing = true; return null }
        ms = got[pick] ?: 0L; how = "premNoTest"
        return pick
    }
    /** 1.47.78: köp ulanylýan mugt kodlar (Sub.top) — garyşyk tertipde (hemmeler bir koda dykylmasyn); freeFirst olary öňde barlaýar. */
    internal fun topPick(c: List<Server>): List<Server> = Sub.top.mapNotNull { hp -> c.firstOrNull { it.hp == hp && it.hp in Sub.free } }.shuffled()
    /** 14.12.2026 (eýesi: «Free kodlarda hem Premium ýaly — ilkinji ms berene göni birikmeli»): mugt kodlara 500 KB barlag ýok.
     *  1) soňky 2 minutda öz ölçegi ms beren kod — derrew: köp ulanylýanlardan (#tvtop) tötänleýin biri (hemmeler bir koda dykylmasyn), ýok bolsa iň çalty;
     *  2) ýogsa ölçeg (birbada PAR, 2 synanyşyk — Termux /kodtest: 2 synanyşyk ýeterlik): ilkinji ms beren; köp ulanylýanlar öňde, garyşyk tertipde.
     *  Iň soňky öz netijesi n/a bolan kod (ähli telefonlaryň ortaça ms-i bolsa hem) bu ýerde saýlanmaýar; erbet bellenen / Russiýa — ýok.
     *  Birikenden ~20 sn soň 100 KB barlag (health): geçmese erbet bellenýär — öçürip täzeden birikende başga kod saýlanýar. */
    const val FREE_WAIT = 6_000L   // 25.12.2026: 12 → 6 sn (Free jemi 5–10 sn) — jogap gelmese popular(): şu telefonda soňky işlän / köp adamda işleýän serwer
    /** Free birikmäniň iň az wagty (basylandan): 5–9 sn + tuneliň açylmagy = jemi 5–10 sn. Gözleg şondan uzak dowam etse — goşmaça garaşma ýok. */
    internal fun freeHold(r: Int): Long = 5_000L + r.coerceIn(0, 4_000)
    internal fun freeFirst(c: List<Server>, wait: Long = FREE_WAIT): Server? {
        val fc = c.filter { !bad(it) && !ruOf(it) }
        if (fc.isEmpty()) return null
        val tp = topPick(fc)
        val now = System.currentTimeMillis()
        (tp.firstOrNull { fresh(it, now) && !hyRed(it) } ?: fc.filter { fresh(it, now) }.minWithOrNull(compareBy({ tone(pings[it.key] ?: 9999L) == 2 }, { it.hp in Sub.shaky }, { pings[it.key] ?: Long.MAX_VALUE })))?.let { ms = pings[it.key] ?: 0L; return it }   // 1.50.7: #tvtop-daky gyzyl Hysteria — öňde däl
        // 1.48.10: şu telefonda soňky işlän kodlar hem öňde (gowşak internetde az kod işleýär — tötänleýin tertipde 8 sn-da tapylmaýardy); TCP elegi; tapylýança iň köp 22 sn (öň 8 sn + köne usul 14 sn)
        val ownL = app?.let { own(it).toSet() } ?: emptySet(); val mine = fc.filter { it.hp in ownL && it !in tp }.shuffled().sortedBy { it.hp in Sub.shaky }.take(PAR / 2)   // 1.50.10: birikenden soň kesilýänler (Sub.shaky) yzda, ýöne galýar
        // 1.48.12: ortaça ms-i belli serwer bar — diňe şolar (iň köp 2 × PAR) synanylýar, iň köp FREE_WAIT; hiç biri jogap bermese popular() (cacheOr). Ýok bolsa — öňki ýaly hemmesi, 22 sn
        val known = fc.filter { shownMs(it) != null }.shuffled().sortedBy { it.hp in Sub.shaky }
        val order = (mine + tp + known).distinct().take(2 * PAR).let { l -> if (known.size >= 3) l else (l + fc.shuffled()).distinct() }
        val first = java.util.concurrent.atomic.AtomicReference<Server?>(null)
        pingAll(order, each = { s, v -> if (v > 0) first.compareAndSet(null, s) }, stop = { _, v -> v > 0 }, maxWaitMs = if (known.size >= 3) wait else 22_000, parallel = PAR, tries = 2, sieve = true)
        return first.get()?.also { ms = pings[it.key] ?: 0L }
    }
    /** 1.47.91: şu gezekki ölçeg jogap bermedi, ýöne sanawda ms görünýän serwer bar — «Internetiňiz ýok» diýmän şoňa birikilýär (eýesiniň islegi). */
    private fun cacheOr(ctx: Context, c: List<Server>, pg: Boolean): Server? {
        if (!hasNet(ctx)) { noNet = true; return null }   // 1.48.12: ortaça ms hemişe bar — telefonda internet öçük bolsa boş birikme bolmasyn
        if (!pg) popular(c)?.let { ms = shownMs(it) ?: 0L; how = "cache"; return it }
        c.filter { !bad(it) && (if (pg) !noUdp(it) else !ruOf(it)) }.mapNotNull { s -> shownMs(s)?.let { s to it } }
            .minByOrNull { it.second }?.let { (s, v) -> ms = v; how = "cache"; return s }
        if (online(ctx)) noPing = true else noNet = true
        return null
    }
    /** 1.48.12: ölçeg jogap bermedi (zaýyf internet) — köp adamyň ulanýan (#tvtop), ortaça ms-i belli serwerlerden biri: iň çalt 5-siniň içinden tötänleýin
     *  (hemmeler bir serwere dykylmasyn, täzeden basanda başgasy). Şu telefonda porty ýapyk çykan — diňe başga galmasa. */
    internal fun popular(c: List<Server>): Server? {
        val k = c.filter { !bad(it) && !ruOf(it) && shownMs(it) != null }
        val open = k.filter { why[it.key] != Pinger.TCP_WHY }.ifEmpty { k }
        val mine = app?.let { own(it) }.orEmpty().take(6).let { o -> open.filter { it.hp in o } }   // 25.12.2026: şu telefonda (şu torda) soňky ölçeglerde ms berenler öňde
        if (mine.isNotEmpty()) return mine.filter { it.hp !in Sub.shaky }.ifEmpty { mine }.randomOrNull()
        return open.filter { it.hp in Sub.top }.ifEmpty { open }.let { l -> l.filter { it.hp !in Sub.shaky }.ifEmpty { l } }.sortedBy { shownMs(it) }.take(5).randomOrNull()
    }
    /** Elle saýlanan serwer birikip bilermi. Premium serwer — göni. 14.12.2026: mugt (Free) serwer hem göni — 500 KB barlag ýok (1.47.60–1.48.4-de bardy);
     *  diňe PUBG serweri öňki ýaly 500 KB (3 minutda barlanan bolsa — täzeden däl) bilen barlanýar. */
    fun freeOk(ctx: Context, s: Server): Boolean {
        if (Lic.prem(ctx) && s.hp !in Sub.free) return true
        if (!s.game) {   // 14.12.2026: Free hem göni — soňky 2 minutda ms beren ýa-da şu wagt ping berse (500 KB barlag ýok); erbet bellenen — ýok. PUBG — öňki ýaly
            if (bad(s)) return false
            if (fresh(s)) return true
            if ((pingAll(listOf(s), maxWaitMs = 6000, again = false, tries = 2, sieve = true)[s.key] ?: -1L) > 0) return true
            return weak() && shownMs(s) != null && why[s.key] != Pinger.TCP_WHY   // 1.48.12: zaýyf internet — 6 sn-da jogap gelmedi, ýöne köp telefonda işleýär we porty açyk: ulanyjynyň saýlanyna birikilýär
        }
        val f = if (bigFresh(s)) chkOf(s) else fullAll(ctx, listOf(s), big = true)?.get(s.key)   // 1.47.87: barlap bolmasa köne (fondaky 100 KB) netijä ynanylmaýar
        return f != null && f.ok
    }
    /** 14.12.2026: açylyşdaky ölçeg dowam edýärkä hem Free birikip biler — öz ölçeginde ms beren kod bar bolsa (saýlanan ýa-da awtomatik). */
    fun freeReady(ctx: Context): Boolean = selected(ctx)?.let { fresh(it) && !bad(it) } ?: (!pubg(ctx) && cands().any { fresh(it) })
    /** 1.48.12: açylyşdaky ölçeg barýarka «Birneme garaşyň» diýilmesin — ortaça ms-i belli serwer bar bolsa hem birikip bolýar. */
    fun freeKnown(ctx: Context): Boolean = selected(ctx)?.let { shownMs(it) != null && !bad(it) } ?: (!pubg(ctx) && cands().any { shownMs(it) != null })
    /** «Premium» / «Auto» saýlanan, PUBG düwmesi öçük. */
    private fun premAuto(ctx: Context) = !pubg(ctx) && (autoPrem(ctx) || autoBoth(ctx))
    /** Sanawdaky reňkler (main.dc.html mcls): 0 — ýaşyl, 1 — sary, 2 — gyzyl. */
    internal fun tone(v: Long) = if (v < 300) 0 else if (v < 800) 1 else 2
    /** Kanal kody (#tvboth) — Premium bölüminde hem görünýän mugt kod. */
    private fun chan(s: Server) = s.hp in Sub.free
    private fun premRank(s: Server, v: Long) = tone(v) * 2 + if (chan(s)) 1 else 0
    /** 1.48.12 (eýesi: «Premium-da ilki meniň elle goşan abunamyň kodlary; ýok bolsa ýa-da gyzyl / sary ms bolsa — kanaldan alnan kodlar»):
     *  ms-i belli kodlar: ýaşyl öz abunasy → ýaşyl kanal → sary öz → sary kanal → gyzyl öz → gyzyl kanal; şol bir toparda soňky 3 birikilen yzda, soň ms.
     *  ms — öz ölçegi (soňky 10 minut), ýogsa ortaça; ýaňy öz ölçegi n/a bolan — ýok. */
    internal fun premKnown(pc: List<Server>, rec: List<String>, now: Long = System.currentTimeMillis()): List<Pair<Server, Long>> =
        pc.mapNotNull { s ->
            val p = pings[s.key]
            (if (p != null && now - (pingTs[s.key] ?: pingAt) < 600_000L && p > 0) p else if (p != null && p <= 0 && now - (gotTs[s.key] ?: 0L) < FRESH_MS) null else crowdOf(s, now) ?: Sub.avg[s.hp] ?: p?.takeIf { it > 0 })?.let { s to it }
        }.sortedWith(compareBy({ premRank(it.first, it.second) }, { it.first.hp in rec }, { it.second }))
    /** 1.48.12: iň gowy 3-si birden synanylýar, iň köp RACE_MS: birinjisinden pes bolmadyk (reňki, çeşmesi) jogap — derrew; ýogsa wagt dolanda jogap berenleriň
     *  iň gowusy; hiç biri bermese — null. Diňe ms ýazylýar: 2 sn-da jogap bermezlik «işlemeýär» diýmek däl (-1 bota gitmesin). */
    internal const val RACE_MS = 2_000L
    internal fun race(top: List<Pair<Server, Long>>, run: (List<Server>, (Server, Long) -> Boolean) -> Unit = ::raceRun): Server? {
        val got = ConcurrentHashMap<Server, Long>(); val r0 = premRank(top[0].first, top[0].second)
        run(top.map { it.first }) { s, v -> if (v > 0) got[s] = v; v > 0 && premRank(s, v) <= r0 }
        return got.entries.minWithOrNull(compareBy({ premRank(it.key, it.value) }, { it.value }))?.let { ms = it.value; it.key }
    }
    /** Synanyljak 3 kod: iň gowusy kanal kody bolsa — öz abunasynyň entek ölçenmedik (ms-i näbelli) kodlaryndan 2-si öňe goýulýar: jogap berse we reňki pes bolmasa şol. */
    internal fun raceTop(pc: List<Server>, k: List<Pair<Server, Long>>): List<Pair<Server, Long>> =
        ((if (chan(k[0].first)) pc.filter { !chan(it) && pings[it.key] == null && k.none { x -> x.first == it } }.shuffled().take(2).map { it to 1L } else emptyList()) + k).take(3)
    private fun offline() = app?.let { !hasNet(it) } == true
    private fun raceRun(l: List<Server>, on: (Server, Long) -> Boolean) = raceMs(l, RACE_MS, on) { false }
    private fun raceMs(l: List<Server>, wait: Long, on: (Server, Long) -> Boolean, end: () -> Boolean) {
        val t0 = System.currentTimeMillis(); val cb = cbOf(null)
        runCatching { Pinger.run(l, parallel = l.size, maxWaitMs = wait, excl = false, stop = { s, v -> if (v > 0) cb(s, v); on(s, v) }, cancel = { System.currentTimeMillis() - t0 > wait || end() }) }
    }
    /** 1.47.53: Premium sanawy (mugt däl) — soňky 10 minutda (1.47.56) ms beren bolsa derrew iň çaltysy, ýogsa ilkinji jogap beren. Premium ýok / hiç biri jogap bermese — null (adaty saýlaw). */
    internal fun premFirst(c: List<Server>, chans: Boolean = false, rec: List<String> = emptyList()): Server? {
        val pc = c.filter { (!chan(it) || chans && it.hp in Sub.both) && !bad(it) && !ruOf(it) }
        if (pc.isEmpty()) return null
        val k = premKnown(pc, rec)
        if (k.isNotEmpty()) {
            val top = raceTop(pc, k)
            (if (top.size > 1) race(top) else null)?.let { return it }
            return if (offline()) null else k[0].first.also { ms = k[0].second }
        }
        // hiç bir kodyň ms-i belli däl — ölçeg (iň köp 8 sn): öz abunasynyň kody jogap berse derrew, diňe kanal kody jogap berse — ýene RACE_MS garaşylýar
        val got = ConcurrentHashMap<Server, Long>(); val at = java.util.concurrent.atomic.AtomicLong(0)
        pingAll(pc.sortedBy { chan(it) }, each = { s, v -> if (v > 0) { got[s] = v; at.compareAndSet(0, System.currentTimeMillis()) } }, stop = { s, v -> v > 0 && !chan(s) },
            maxWaitMs = 8000, parallel = PAR, excl = false, tries = 2, sieve = true, cancel = { at.get().let { it > 0 && System.currentTimeMillis() - it > RACE_MS } })
        got.entries.minWithOrNull(compareBy({ premRank(it.key, it.value) }, { it.value }))?.let { ms = it.value; return it.key }
        if (offline()) return null
        // zaýyf internet: hiç biri jogap bermedi — ortaça ms-i belli Premium serwere (porty ýapyk çykany diňe başga galmasa)
        val s = pc.filter { shownMs(it) != null }.let { l -> l.filter { why[it.key] != Pinger.TCP_WHY }.ifEmpty { l } }.minWithOrNull(compareBy({ premRank(it, shownMs(it) ?: 0L) }, { shownMs(it) }))
        return s?.also { ms = shownMs(it) ?: 0L }
    }
    /** 1.47.49: öňki salgylar öldi — cachefly 100kb.test aýryldy (404), speedtest.tele2.net jogap bermeýär. Şonuň üçin barlag HER serwerde
     *  «ýüklenmedi» diýip başga serwere geçirýärdi / serweri n/a edýärdi. Indi uly CDN-lerdäki wersiýaly (üýtgemeýän) faýllar — biri ýetýär. */
    val DL_URLS = listOf("http://ajax.googleapis.com/ajax/libs/jquery/3.7.1/jquery.js", "http://code.jquery.com/jquery-3.7.1.js", "http://cachefly.cachefly.net/1mb.test")
    /** 1.47.39: VPN arkaly (ýerli HTTP proksi) 100 KB ýüklenýärmi. true — hawa; false — hiç birinden gelmedi (wagt geçdi, kesildi, 5xx — Xray özi 503 berýär);
     *  null — 1.47.49: belli däl — saýt özi jogap berdi (3xx/4xx, meselem faýl aýrylypdyr): maglumat VPN-den geçýär, günä barlag faýlynda, serwer erbet däl. */
    fun dlOk(port: Int, urls: List<String> = DL_URLS, maxMs: Long = 12_000L): Boolean? {
        val proxy = java.net.Proxy(java.net.Proxy.Type.HTTP, java.net.InetSocketAddress("127.0.0.1", port))
        var answered = false
        for (u in urls) {
            val n = runCatching {
                val c = java.net.URL(u).openConnection(proxy) as java.net.HttpURLConnection
                c.connectTimeout = 8000; c.readTimeout = 8000; c.useCaches = false
                c.setRequestProperty("Accept-Encoding", "identity")   // gysylan (gzip) däl — hakyky 100 KB
                try {
                    val code = c.responseCode
                    if (code in 300..499) answered = true
                    if (code != 200) 0 else c.inputStream.use { inp ->
                        val buf = ByteArray(16384); var got = 0; val end = System.currentTimeMillis() + maxMs
                        while (got < 100_000) {
                            if (System.currentTimeMillis() >= end) { if (got >= DL_SLOW) got = 100_000; break }   // 1.48.10: wagt doldy, ýöne maglumat akyp dur — haýal hat, serwer erbet däl
                            val k = inp.read(buf); if (k < 0) break; got += k
                        }
                        got
                    }
                } finally { c.disconnect() }
            }.getOrDefault(0)
            if (n >= 100_000) return true
        }
        return if (answered) null else false
    }
    const val DL_SLOW = 32_000   // doňýan (ilkinji ~16–20 KB-dan soň durýan) birikmeden köp
    const val PING = "https://www.gstatic.com/generate_204"
    const val PING2 = "http://cp.cloudflare.com/generate_204"   // 1.48.10: ikinji salgy — başga kompaniýa, TLS-siz (haýal hatda çalt)
    /** Bagly serwer arkaly (ýerli HTTP proksi) ikinji salgy jogap berýärmi. Xray serwere ýetip bilmese 503 berýär. */
    fun plainOk(port: Int, url: String = PING2): Boolean = runCatching {
        val c = java.net.URL(url).openConnection(java.net.Proxy(java.net.Proxy.Type.HTTP, java.net.InetSocketAddress("127.0.0.1", port))) as java.net.HttpURLConnection
        c.connectTimeout = 3000; c.readTimeout = 9000; c.useCaches = false; c.instanceFollowRedirects = false
        try { c.responseCode in 200..399 } finally { c.disconnect() }
    }.getOrDefault(false)
}

class Svc : VpnService() {
    private var tun: ParcelFileDescriptor? = null
    private var core: CoreController? = null
    private val lock = Any()
    @Volatile private var want = false
    @Volatile private var gen = 0                 // her bağlan/kapat isteğinde artar: eski deneme sonucu yok sayılır
    private val h = Handler(Looper.getMainLooper())
    private var beatAt = 0L
    private var useHp = ""; private var useRx = -1L   // 1.47.78: bagly mugt kodda geçen maglumat (5 minutda bir bota «use»)
    /** 1.47.78: bagly mugt kodda soňky 5 minutda ≥ USE_MB geçen bolsa bota habar — bot iň köp ulanylýan mugt kodlary (#tvtop) saýlaýar. */
    private fun useReport() {
        val act = State.active; val rx = android.net.TrafficStats.getUidRxBytes(android.os.Process.myUid())
        val hp = if (act != null && act.hp in Sub.free) act.hp else ""
        val d = if (hp.isNotEmpty() && hp == useHp && useRx >= 0 && rx >= useRx) rx - useRx else -1L
        useHp = hp; useRx = rx
        val mb = d / 1_048_576.0
        if (mb >= USE_MB) Msg.send(this, org.json.JSONObject().put("k", "use").put("hp", hp).put("mb", Math.round(mb * 10) / 10.0).put("pk", pkMax))
        pkMax = 0L
    }
    private var pkAt = 0L; private var pkRx = 0L; private var pkMax = 0L   // 1.48.11: soňky 5 minutda iň ýokary tizlik (KB/s, ~10 sn-lik aralykda) — «use» bilen bota
    private fun peak(now: Long) {
        val rx = android.net.TrafficStats.getUidRxBytes(android.os.Process.myUid())
        if (pkAt > 0 && now - pkAt in 3_000..30_000 && rx >= pkRx && Pinger.act.get() == 0) pkMax = maxOf(pkMax, (rx - pkRx) * 1000 / 1024 / (now - pkAt))
        pkAt = now; pkRx = rx
    }
    // 1.35: awtomatik serwer çalşmak aýryldy (eýesiniň islegi) — birikdirilen serweriň pingi diňe ölçenýär
    @Volatile private var hcBusy = false
    private var movedAt = 0L
    private var deadHp = ""; private var deadAt = 0L
    private var hcAt = 0L
    private val tick = object : Runnable {
        override fun run() {
            val now0 = System.currentTimeMillis()
            if (want && State.now == State.ON) peak(now0) else { pkAt = 0L; pkMax = 0L }
            if (want && State.now == State.ON && !hcBusy && now0 - hcAt > (if (State.hl.shaky) 3_500 else 15_000) && now0 - State.onAt > 20_000) {
                hcAt = now0; hcBusy = true; val me = this
                Thread { try { health() } finally { hcBusy = false; if (want && State.hl.shaky) { h.removeCallbacks(me); h.postDelayed(me, 4_000) } } }.start()   // 1.48.10: şübhe bar — indiki barlag çalt
            }
            if (want && Lic.vpnMuted(this@Svc)) {   // 1.48.3: sesi öçürilen hem; 25.12.2026: Premium-da VPN işleýär — ses öçükkä Premium gutarsa ýapylýar (sebäbi bilen)
                stop(); val m = (Lic.muteLeft(this@Svc) + 59_999L) / 60_000L
                alert(t("Chatda sesiňiz öçürilen — VPN $m minutdan soň açylar", "Вы в муте в чате — VPN откроется через $m мин", "Sohbette susturuldunuz — VPN $m dakika sonra açılır")); return
            }
            if (want && Lic.banned(this@Svc)) { stop(); return }   // 1.47.21: birikip durka gadagan edildi — derrew kesilýär
            // 1 sagat dolunca (key yoksa) VPN durur; kullanıcı elle yeniden başlatır
            if (want && State.now == State.ON && Lic.left(this@Svc) == 0L) { stop(); expired(); return }
            // 1.47.94: synag Premium gutardy — birikme derrew kesilýär (öň mugt serwere geçip / Premium serwerde açyk galýardy)
            if (want && (State.now == State.ON || State.now == State.WAIT) && Lic.trialOver(this@Svc) && !Lic.prem(this@Svc)) { Lic.trialDone(this@Svc); stop(); expired(true); return }
            // 1.46.8: awtomatik saýlawda bagly serwer jogap bermeýär — 25 sn soň sanaw derrew täzelenýär we işleýän serwere geçilýär
            if (AUTO_SWITCH && want && State.now == State.ON && State.dead && State.selected(this@Svc) == null && deadAt > 0 && now0 - deadAt > 25_000 && now0 - movedAt > 90_000) {   // 1.47.9: öçürildi (eýesiniň islegi)
                movedAt = now0
                Thread { runCatching { Sub.refresh(this@Svc, 8000) }; runCatching { startService(Intent(this@Svc, Svc::class.java)) } }.start()
            }
            // 1.46.8: bagly serwer sanawdan aýryldy ýa-da indi Premium (mugt wagtlaýyn berlen serwer yzyna alyndy) — başga mugt serwere geçilýär
            val act = State.active
            if (want && State.now == State.ON && act != null && Sub.list.isNotEmpty() && now0 - movedAt > 60_000 && now0 - State.onAt > 20_000
                && ((AUTO_SWITCH && (Sub.list.none { it.hp == act.hp } || !State.allowed(this@Svc, act))) || (premAtOn && !Lic.prem(this@Svc) && !State.allowed(this@Svc, act)))) {   // 1.47.13: mugt sanaw üýtgände birikme kesilmeýär — diňe Premium gutaranda
                movedAt = now0
                if (!AUTO_SWITCH) { stop(); return }   // 1.47.9: awtomatik geçiş ýok — rugsat ýok serwer (Premium gutardy) diňe öçürilýär
                if (State.selected(this@Svc)?.hp == act.hp) State.select(this@Svc, null)
                runCatching { startService(Intent(this@Svc, Svc::class.java)) }
            }
            if (want && State.now == State.ON && System.currentTimeMillis() - beatAt > 5 * 60_000) {
                beatAt = System.currentTimeMillis(); Thread { Stats.beat(this@Svc, true) }.start()
                runCatching { useReport() }
            }
            if (want) { h.removeCallbacks(this); h.postDelayed(this, if (State.hl.shaky) 4_000 else 10_000) }
        }
    }

    @Volatile private var premAtOn = false   // birikende Premium-dy
    private val AUTO_SWITCH = false   // 1.47.9: birikme wagtynda başga serwere awtomatik geçmek öçürildi
    @Volatile private var wasOn = false   // 1.28: şu gezek birikme bolupdy (kill switch diňe şonda petikleýär)

    /** 1.47.31: birikenden soň VPN arkaly çykyş ýurdy (ip-api) — PUBG serweri Russiýa däl bolsa bota («cc»), bot ony mugt PUBG-dan aýyrýar. */
    private fun exitCheck(s: Server, port: Int) {
        Thread.sleep(4000)
        if (State.now != State.ON || State.active?.key != s.key) return
        val proxy = java.net.Proxy(java.net.Proxy.Type.HTTP, java.net.InetSocketAddress("127.0.0.1", port))
        for (u in listOf("http://ip-api.com/line/?fields=countryCode", "http://ipinfo.io/country")) {
            val cc = runCatching {
                val c = java.net.URL(u).openConnection(proxy) as java.net.HttpURLConnection
                c.connectTimeout = 8000; c.readTimeout = 8000
                try { if (c.responseCode == 200) c.inputStream.use { it.readBytes() }.toString(Charsets.UTF_8).trim().uppercase() else "" } finally { c.disconnect() }
            }.getOrDefault("")
            if (Regex("^[A-Z]{2}$").matches(cc)) { Msg.send(this, org.json.JSONObject().put("k", "cc").put("hp", s.hp).put("c", cc)); return }
        }
    }

    @Volatile private var dnsPort = 0; @Volatile private var dnsAt = 0L
    @Volatile private var dlAt = 0L
    /** Bagly serwer ýüklemeden geçmedi: erbet diýip bellenýär (40 minut saýlanmaýar), bota habar, başga serwere geçilýär. */
    private fun dlFail() {
        val a = State.active ?: return
        val now = System.currentTimeMillis()
        State.chk[a.key] = Pinger.Full(maxOf(State.ms, 1L), true, "", 0) to now   // 1.47.47: 0 — ölçendi, gelmedi (-1 indi «belli däl»)
        State.why[a.key] = "birikip durka 100 KB ýüklenmedi"
        runCatching { Msg.send(this, redMsg(a, "dl")) }
        if (!Sub.autoSw) return   // 1.47.47: başga serwere özi geçmek öçük (eýesiniň islegi; bot /otogecis ac bilen açýar) — diňe bota habar
        if (now - movedAt < 60_000L) return
        movedAt = now
        if (State.selected(this)?.key == a.key) State.selectSameAuto(this)   // elle saýlanan serwer hem işlemeýär — awtomatik (şol bölüm)
        Msg.events.add(org.json.JSONObject().put("k", "dlsw").put("c", a.country))
        runCatching { startService(Intent(this, Svc::class.java)) }
    }
    // ---- 1.47.41: PUBG — oýun wagtynda UDP gözegçiligi ----
    // PUBG serwerine birikende UDP aýratyn çykyşdan («pudp») gidýär we Xray sanaýar. Telefon UDP iberýär (oýun), ýöne jogap gelmeýär —
    // bu serwer oýny geçirmeýär (oýna girip bolmaýar / «Network error»): erbet bellenýär, bota habar, başga PUBG serwere özi geçilýär.
    private val uw = ArrayDeque<LongArray>()   // soňky 3 ölçeg (15 sn-dan): [iberilen, gelen] baýt
    @Volatile private var uDown = 0L; @Volatile private var uOkSent = false
    private fun udpWatch(a: Server) {
        val up = fUp; val dn = fUd; fUp = 0L; fUd = 0L
        synchronized(uw) { uw.addLast(longArrayOf(up, dn)); while (uw.size > 3) uw.removeFirst() }
        uDown += dn
        if (!uOkSent && uDown >= 100_000L) {   // oýun hakykatdan işledi — bota (bu serwer PUBG-a ýaraýar)
            uOkSent = true
            runCatching { Msg.send(this, org.json.JSONObject().put("k", "pu").put("p", org.json.JSONObject().put(a.hp, maxOf(State.ms, 1L))).put("w", "play")) }
        }
        val (su, sd, n) = synchronized(uw) { Triple(uw.sumOf { it[0] }, uw.sumOf { it[1] }, uw.size) }
        if (n >= 2 && su >= 30_000L && sd <= 1_000L && State.online(this)) pubgFail(a)
    }
    private fun pubgFail(a: Server) {
        val now = System.currentTimeMillis()
        synchronized(uw) { uw.clear() }
        State.chk[a.key] = Pinger.Full(maxOf(State.ms, 1L), true, "", 999, -1) to now
        State.why[a.key] = "PUBG: oýnuň UDP-sine jogap gelmedi"
        runCatching { Msg.send(this, org.json.JSONObject().put("k", "pu").put("p", org.json.JSONObject().put(a.hp, -1)).put("w", "play")) }
        if (!Sub.autoSw) return   // 1.47.47: başga PUBG serwere özi geçmek öçük (bot /otogecis ac)
        if (now - movedAt < 60_000L) return
        movedAt = now
        if (State.selected(this)?.key == a.key) State.selectSameAuto(this)
        Msg.events.add(org.json.JSONObject().put("k", "pgsw").put("c", a.country))
        runCatching { startService(Intent(this, Svc::class.java)) }
    }

    // ---- 25.12.2026: oýun wagty (Play.kt) — bot adamlaryň uzak oýnaýan serwerlerini PUBG sanawynda öňe goýýar ----
    private val play = Play(); private var playHp = ""; private var playG = false; private var playAt = 0L; private var playN = 0L
    private val hasPubg by lazy { Play.has(this) }
    private fun playSend(end: Boolean) = runCatching {
        val hp = playHp; val c = (System.currentTimeMillis() - playAt) / 1000; if (hp.isEmpty()) return@runCatching
        if (end) playHp = ""
        val s = if (playG || hasPubg) play.take() else 0L; playN += s
        if (s <= 0 && !(end && playG && c >= 20)) return@runCatching   // oýun ýok; PUBG serwerinde bolsa — çalt taşlap gitdi (ms erbet)
        val m = org.json.JSONObject().put("k", "pt").put("hp", hp).put("s", s).put("c", c).put("i", playAt / 1000).put("g", if (playG) 1 else 0).put("ms", State.ms)   // i — birikmäniň belgisi (habar giç barsa hem bot bir setire goşýar)
        if (end) m.put("e", 1).put("a", playN).put("rd", if (State.dead) 1 else 0)
        if (Reach.outside() == true) m.put("nt", 1)
        Msg.send(this, m)
    }

    // ---- 1.48.10: bagly serwer barlagy (haçan gyzyl — Health.kt) ----
    @Volatile private var fDn = 0L; @Volatile private var fSum = 0L   // serwerden gelen baýt: soňky barlagdan bäri / birikenden bäri
    @Volatile private var fUp = 0L; @Volatile private var fUd = 0L    // PUBG UDP: iberilen / gelen (udpWatch)
    /** Xray sanajy okalanda nollanýar — şonuň üçin diňe şu ýerde okalýar. */
    private fun flow() {
        val m = Health.stats(runCatching { core?.queryAllOutboundTrafficStats() }.getOrNull() ?: return)
        m["pudp"]?.let { fUp += it[0]; fUd += it[1] }
        val d = (m["proxy"]?.get(1) ?: 0L) + (m["pudp"]?.get(1) ?: 0L)
        fDn += d; fSum += d
    }
    /** Bagly serwer jogap berýärmi: ms; 0 — diňe ikinji salgy jogap berdi; -1 — hiç biri. Birinjisi 3 sn-da jogap bermese ikinjisi hem başlaýar. */
    private fun reach(c: CoreController, port: Int): Long {
        val v = java.util.concurrent.atomic.AtomicLong(-1L)
        val t = Thread { v.set(runCatching { c.measureDelay(State.PING) }.getOrDefault(-1L)) }.apply { isDaemon = true; start() }
        t.join(3_000); if (State.pingAlive(v.get())) return v.get()
        if (port > 0 && State.plainOk(port)) return maxOf(v.get(), 0L)
        t.join(13_000); return if (State.pingAlive(v.get())) v.get() else -1L
    }
    /** Öz ölçegimiz barýar ýa-da şu barlagyň içinde gutardy — hat meşguldy; 1.50.3: ýa-da telefon ýaňy tor çalyşdy. */
    private fun busySince(t: Long) = Pinger.act.get() > 0 || Pinger.endAt >= t || keep.moving(System.currentTimeMillis())

    // ---- 1.50.3: birikme asylyp galanda şol serwere täzeden (düzgüni Health.kt → Keep) ----
    private val keep = Keep(); private var netCb: android.net.ConnectivityManager.NetworkCallback? = null
    private val netRun = Runnable { Thread {
        val c = core; val g = gen
        if (c != null && State.now == State.ON && !quick(c, State.socks) && g == gen && c === core && State.now == State.ON && State.hasNet(this)
            && keep.again("net", 0L, System.currentTimeMillis())) again(g, c)
    }.start() }
    /** Çalt barlag: täze tordan serwer jogap berýärmi (täze TCP birikmeli kodlar derrew berýär — olara degilmeýär). */
    private fun quick(c: CoreController, port: Int): Boolean {
        val ok = java.util.concurrent.atomic.AtomicBoolean(false); val d = java.util.concurrent.CountDownLatch(1); val n = java.util.concurrent.atomic.AtomicInteger(2)
        val run = { f: () -> Boolean -> Thread { if (runCatching(f).getOrDefault(false)) { ok.set(true); d.countDown() } else if (n.decrementAndGet() == 0) d.countDown() }.apply { isDaemon = true }.start() }
        run { State.pingAlive(c.measureDelay(State.PING)) }; run { port > 0 && State.plainOk(port) }
        d.await(5, java.util.concurrent.TimeUnit.SECONDS); return ok.get()
    }
    private fun netWatch(on: Boolean) = runCatching {
        val cm = getSystemService(android.net.ConnectivityManager::class.java)
        if (!on) { h.removeCallbacks(netRun); netCb?.let { netCb = null; cm.unregisterNetworkCallback(it) }; keep.forget(); return@runCatching }
        if (netCb != null) return@runCatching
        // programma VPN-den daşda (addDisallowedApplication) — «esasy tor» telefonyň hakyky tory: Wi-Fi ýa-da mobil
        val cb = object : android.net.ConnectivityManager.NetworkCallback() {
            override fun onAvailable(n: android.net.Network) {
                if (keep.net(n.networkHandle, System.currentTimeMillis()) && State.now == State.ON) { h.removeCallbacks(netRun); h.postDelayed(netRun, keep.after(System.currentTimeMillis())) }
            }
        }
        cm.registerDefaultNetworkCallback(cb); netCb = cb
    }
    /** Şol serwere täze birikme: wagt, saýlaw, ekran üýtgemeýär. Başartmasa — adaty täzeden birikmek. */
    private fun again(g: Int, c0: CoreController) = synchronized(lock) {
        val s = State.active
        if (!want || g != gen || c0 !== core || State.now != State.ON || s == null) return@synchronized
        State.core = null; State.socks = 0; runCatching { core?.stopLoop() }; core = null
        try { open(s); if (!want || g != gen) stopCore() else { hcAt = System.currentTimeMillis() - 11_000L; Msg.kick() } }
        catch (e: Throwable) { if (want && g == gen) runCatching { startService(Intent(this, Svc::class.java)) } }
    }
    /** Bota: bagly serwer işlemedi — sebäbi, birikenden näçe sekunt soň, näçe KB geçipdi, öz ölçegimiz barmydy (/kirmizi). */
    private fun redMsg(a: Server, why: String): org.json.JSONObject {
        val now = System.currentTimeMillis()
        val m = org.json.JSONObject().put("k", "pr").put("p", org.json.JSONObject().put(a.hp, -1))
            .put("sec", (now - State.onAt) / 1000).put("kb", fSum / 1024).put("m", if (busySince(now - 30_000L)) 1 else 0)
        return if (why.isEmpty()) m else m.put("why", why)
    }
    private fun red(why: String) {
        val a = State.active ?: return; val now = System.currentTimeMillis()
        if (a.hp == deadHp && now - deadAt < 300_000L) return
        deadHp = a.hp; deadAt = now
        runCatching { Msg.send(this, redMsg(a, why)) }   // 1.46.8: bota derrew (mugt serwerler bloklananda Premium-dan biri berilsin)
    }

    private fun health() {
        val c = core ?: return
        val g = gen; val hl = State.hl; val t0 = System.currentTimeMillis()
        val gone = { g != gen || State.now != State.ON }   // barlag wagtynda öçürildi / serwer çalşyldy — netije köne serweriňki
        flow()
        play.step(fUp, fUd, t0); if (play.sec() >= 600) playSend(false)
        State.active?.takeIf { it.game }?.let { runCatching { udpWatch(it) } } ?: run { fUp = 0L; fUd = 0L }   // 1.47.41
        val v = if (fDn >= Health.FLOW && !hl.shaky) 0L else reach(c, State.socks)   // serwerden maglumat gelip dur — goşmaça sorag gerek däl (az trafik)
        if (gone()) return
        if (v > 0) State.ms = v else if (v < 0) flow()   // jogapsyz — barlag wagtynda gelen maglumat hem hasaba alynýar
        val dn = fDn; fDn = 0L
        if (hl.ping(v >= 0, dn, busySince(t0), System.currentTimeMillis()) { State.online(this) }) red("")
        State.dead = hl.dead
        keep.why.let { w -> keep.result(v >= 0, hl.dead)?.let { ok -> State.active?.let { a -> runCatching { Msg.send(this, org.json.JSONObject().put("k", "rv").put("hp", a.hp).put("w", w).put("ok", if (ok) 1 else 0)) } } } }
        // 1.50.3: iki salgy hem jogapsyz we serwerden hiç zat gelmeýär — gyzyl bolmanka şol serwere täze birikme (2 minutda iň köp bir gezek).
        // Telefonyň öz interneti (VPN-siz) işlemese — degilmeýär: kömegi ýok, açyk birikmeleri bolsa kesýär
        if (v < 0 && !busySince(t0) && keep.may("miss", dn, System.currentTimeMillis()) && State.online(this) && !gone() && keep.again("miss", dn, System.currentTimeMillis())) { again(g, c); return }
        if (v < 0) return
        // 1.47.31: ms bar, ýöne DNS işlemeýär — telefonda hiç zat açylmaýar (mugt serwerlerde bolýar)
        val now = System.currentTimeMillis()
        if (dnsPort > 0 && now - dnsAt > (if (hl.dnsShaky) 8_000L else 45_000L)) {
            dnsAt = now
            val ok = Dns.ok(dnsPort, Health.DNS_MS)
            if (gone()) return
            if (hl.dns(ok, busySince(now)) { State.online(this) }) red("dns")
            State.dead = hl.dead
        }
        if (hl.shaky) return
        // 1.47.39: hakyky ýükleme (birikenden ~20 sn soň ilkinji) 100 KB. Ping bar, ýöne maglumat gelmeýär (YouTube açylmaýar) — serwer erbet diýip bellenýär.
        val port = State.socks
        // 1.47.49: başga serwere geçmek öçük bolsa (adaty) — 10 minutda bir (her 2,5 minutda 100 KB mobil interneti iýmesin); belli däl (null) — erbet däl.
        // 1.48.10: öz ölçegimiz barýarka däl (hat meşgul — ýalňyş «ýüklenmedi»)
        if (port > 0 && Pinger.act.get() == 0 && now - dlAt > (if (Sub.autoSw) 150_000L else 600_000L) && State.online(this)) {
            dlAt = now
            if (State.dlOk(port) == false && State.dlOk(port) == false && !gone() && !busySince(now) && State.online(this)) dlFail()
        }
    }

    override fun onCreate() { super.onCreate(); State.app = applicationContext; Lang.init(this) }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent == null) {   // 1.48.11: Android programmany ýapdy (ýat ýetmezçiligi) we hyzmaty özi täzeden açdy — özi birikmeýär, diňe habar berýär
            if (want) return START_STICKY
            val was = onFlag(this); onFlag(this, false)
            if (was && !Lic.banned(this) && !Lic.vpnMuted(this)) alert(t("Telefon VPN-i ýapdy. Täzeden birikiň.", "Телефон закрыл VPN. Подключитесь снова.", "Telefon VPN'i kapattı. Yeniden bağlanın."))
            stopSelf(); return START_NOT_STICKY
        }
        if (intent.action == STOP) { stop(); return START_NOT_STICKY }
        if (Lic.banned(this) || Lic.vpnMuted(this)) { stop(); return START_NOT_STICKY }   // 1.48.3: sesi öçürilen — möhlet gutarýança   // 1.47.21: gadagan — VPN asla açylmaýar (Tile / awtomatik hem)
        if (State.now != State.ON && Lic.trialOver(this)) Lic.trialDone(this)   // 1.47.94: gutaran synag açary — täze birikme mugt
        foreground()
        val reconnect = State.now == State.ON && Lic.start(this) > 0   // sunucu değiştirmek süreyi sıfırlamaz
        if (!reconnect) Lic.setStart(this, 0)
        want = true
        State.set(State.WAIT)
        h.removeCallbacks(tick); h.post(tick)
        val g = ++gen
        Thread { start(g) }.start()
        return START_STICKY   // 1.48.11: ulgam programmany ýapsa hyzmat boş (null) açylýar → ýokardaky habar
    }

    private fun start(g: Int) = synchronized(lock) {
        if (!want || g != gen) return
        val tStart = System.currentTimeMillis()
        try {
            // 1.47: birikme bar (serwer çalşylýar) — täze serwer tapylýança köne birikme kesilmeýär; tapylmasa şol galýar
            val keep = State.now == State.ON && core != null && State.active?.let { a -> State.allowed(this, a) && Sub.list.any { it.hp == a.hp } } == true
            if (!keep) stopLoop()   // 1.28: köne tunel täzesi açylýança ýapylmaýar — arada gorag ýok ýagdaý bolmasyn
            // 1.16: her birikmede ilki abuna täzelenýär (iň köp 5 sn). Gijä galsa — häzirki sanawdan iň çalt jogap bereni saýlanýar
            val app = applicationContext
            val th = Thread { runCatching { if (Sub.refresh(app, 5000)) Msg.events.add(org.json.JSONObject().put("k", "srv")) } }.apply { isDaemon = true; start() }
            // 1.47.56: Premium (awtomatik) — abuna täzelenmesine garaşylmaýar (fonda täzelenýär), derrew Premium serwere
            // 1.47.81: elle saýlanan Premium serwer hem — derrew (öň abuna täzelenmesine 5 sn garaşýardy)
            // 1.47.86: Free hem — sanaw soňky 10 minutda täzelenen bolsa garaşylmaýar (açylyşda täzelenýär; bot 30 minutda bir ýazýar)
            val age = System.currentTimeMillis() - Sub.okAt
            val quick = Sub.list.isNotEmpty() && (age < 10 * 60_000L || age < 30 * 60_000L && (!Lic.prem(this) ||   // sanaw täze bolsa; 1.47.94: Free hem 30 minut (3–5 sn)
                ((!State.pubg(this) && State.selKey(this).let { it == "auto:p" || it == "auto:b" }) || State.selected(this)?.let { it.hp !in Sub.free } == true))
                || !Lic.prem(this) && State.freeReady(this))   // 1.48.11: Free — şu telefonda ýaňy ölçenip ms beren serwer bar — köne sanawyň täzelenmegine 5 sn garaşylmaýar
            // 25.12.2026 (eýesi: «Free 5–10 saniyede bağlansın»): Free-de ms-i belli serwerler bar bolsa täzelenmä iň köp 2 sn garaşylýar (fonda dowam edýär)
            if (!quick) th.join(if (!Lic.prem(this) && Sub.list.isNotEmpty() && State.freeKnown(this)) 2000 else 5000)
            val slow = th.isAlive
            if (Sub.list.isEmpty()) Sub.load(this)
            if (!want || g != gen) return
            // 1.47.87: saýlaw wagty fondaky doly barlag ýol berýär (Pinger.urgentOn) — birikmezden öňki barlag «meşgul» bolup geçilmesin
            val t0s = System.currentTimeMillis(); Pinger.urgentOn()
            var sel: Server? = null
            val s = try {
                sel = State.selected(this)   // 1.35: saýlanan serwer — abuna gijä galsa-da başga serwere geçilmeýär
                // 1.47.91: ms görünýän serwere internet barlagy (Google) bolmazdan birikilýär — Google TM-de ýapyk / haýal bolsa ýalňyş «Internetiňiz ýok» çykýardy
                if (sel != null && !(if (State.shownMs(sel) == null) State.online(this) else State.hasNet(this))) { State.noNet = true; throw IllegalStateException("internet yok") }
                if (sel != null && !State.freeOk(this, sel)) {   // 1.47.60: mugt serwer barlagdan geçmedi — awtomatik (şol bölüm)
                    if (!want || g != gen) return
                    State.selectSameAuto(this); sel = null
                    Msg.events.add(org.json.JSONObject().put("k", "dlsw").put("c", ""))
                }
                if (!want || g != gen) return
                sel ?: State.bestFb(this) ?: if (keep) return else throw IllegalStateException("ping yok")
            } finally { Pinger.urgentOff() }
            val tSel = System.currentTimeMillis() - t0s
            // Free birikme garaşýar (Premium derrew) — eýesiniň islegi: 25–26.12.2026 jemi 5–10 sn (1.48.12–1.50.8: 1–2 sn). Serwer çalşylanda / üzülen birikme dikeldilende — garaşma ýok
            if (!keep && !wasOn && !Lic.prem(this)) { val until = tStart + State.freeHold(java.security.SecureRandom().nextInt(4001))
                while (System.currentTimeMillis() < until) { if (!want || g != gen) return; Thread.sleep(100) } }
            if (keep) stopLoop()
            State.noPing = false; State.noNet = false; State.ms = 0; State.dead = false; State.hl.reset()
            if (sel != null) State.ms = State.pings[sel.key]?.takeIf { it > 0 && System.currentTimeMillis() - State.pingAt < 5 * 60_000 } ?: State.shownMs(sel) ?: 0L   // 1.47.81: ýok bolsa ortaça ms
            State.active = s
            this.keep.reset()
            play.reset(System.currentTimeMillis()); playHp = s.hp; playG = s.game; playAt = System.currentTimeMillis(); playN = 0L
            synchronized(uw) { uw.clear() }; uDown = 0L; uOkSent = false; fDn = 0L; fSum = 0L; fUp = 0L; fUd = 0L
            dnsAt = System.currentTimeMillis() - 40_000L   // ilkinji DNS barlagy birikenden ~20 sn soň
            dlAt = System.currentTimeMillis() - 600_000L   // 1.47.39: ilkinji ýükleme barlagy hem ~20 sn soň (1.47.49: 10 minutlyk aralykda hem)
            val port = open(s)
            if (!want || g != gen) { stopCore(); return }
            if (Lic.start(this) == 0L) Lic.setStart(this, System.currentTimeMillis())   // 1 sagat bağlanınca başlar
            State.onAt = System.currentTimeMillis(); premAtOn = Lic.prem(this)
            State.set(State.ON); wasOn = true; onFlag(this, true); netWatch(true)
            runCatching { getSystemService(NotificationManager::class.java).cancel(3) }   // köne «VPN öçdi / ýapyldy» habary
            State.recentAdd(this, s.hp)   // 1.47.90: indiki awtomatik birikmede soňky 3 serwer saýlanmaýar
            Msg.start(applicationContext); Msg.kick()
            // 1.47.87: nähili saýlandy (top — köp ulanylýan kod, ping, slow…), näçe wagt, barlagdaky tizlik — bota «cs» (/olcum)
            runCatching { Msg.send(this, org.json.JSONObject().put("k", "cs").put("hp", s.hp).put("w", if (sel != null) "sel" else State.how).put("t", tSel)
                .put("kb", State.kbOf(s)).put("top", s.hp in Sub.top).put("nt", Sub.top.size).put("fr", s.hp in Sub.free)) }
            if (s.game) { val ps = port; Thread { exitCheck(s, ps); Thread.sleep(25_000); if (g == gen && State.now == State.ON) Proof.auto(this, ps, s) }.start() }   // 1.47.31: PUBG serweri hakykatdan Russiýamy (telefondan çykyş IP)
            runCatching { getSystemService(NotificationManager::class.java).notify(1, note(s)) }   // bildirim: «Birikdirildi · ülke»
            if (slow) Thread { if (System.currentTimeMillis() - Sub.okAt > 60_000) Sub.refresh(app) }.start()
        } catch (e: Throwable) {
            if (!want || g != gen) { stopLoop(); return }   // kullanıcı iptal etti ya da yeni bağlantı istendi
            if (wasOn && Lic.kill(this)) { holdBlock(); return }   // 1.28: kill switch — internet ýapyk galýar
            State.err = e.message ?: ""
            onFlag(this, false); stopCore()
            State.set(State.FAIL)
            stopForeground(STOP_FOREGROUND_REMOVE)
            stopSelf()
        }
    }

    /** Tunel we Xray: s serwerine birikme (start — täze birikme, again — şol serwere täzeden). Dönüş: içki HTTP proksi porty. */
    private fun open(s: Server): Int {
        val port = 20000 + java.security.SecureRandom().nextInt(12000)   // 6 port yzly-yzyna (proksi, DNS, Cfg.EU_UDP); 32768-den aşak — ulgamyň wagtlaýyn portlary bilen gabat gelmesin
        val cfg = Cfg.full(s.uri, true, port, port + 1, s.game)   // 1.47.41: PUBG serweri — UDP gözegçiligi we diňe IPv4
        dnsPort = port + 1
        Libv2ray.initCoreEnv(filesDir.absolutePath, "")
        val b = Builder().setSession(getString(R.string.app_name)).setMtu(1500)
            .addAddress("172.19.0.1", 30).addRoute("0.0.0.0", 0)
            .addAddress("fdfe:dcba:9876::1", 126).addRoute("::", 0)
            .addDnsServer("1.1.1.1")
        b.addDisallowedApplication(packageName)   // Xray'in kendi bağlantıları tünele girmesin
        if (Build.VERSION.SDK_INT >= 29) b.setMetered(false)
        val fd = b.establish() ?: throw IllegalStateException("izin yok")
        val old = tun; tun = fd; if (old != null && old !== fd) runCatching { old.close() }
        State.hold = false
        val c = Libv2ray.newCoreController(object : CoreCallbackHandler {
            override fun startup(): Long = 0
            override fun shutdown(): Long = 0
            override fun onEmitStatus(p0: Long, p1: String?): Long = 0
        })
        core = c
        c.startLoop(cfg, fd.fd)
        State.core = c
        State.socks = port
        return port
    }

    private fun stopLoop() {
        if (core != null) playSend(true)
        State.core = null; State.socks = 0
        runCatching { core?.stopLoop() }
        core = null
    }

    private fun stopCore() {
        stopLoop()
        runCatching { tun?.close() }
        tun = null; State.hold = false
    }

    /** 1.28: kill switch — VPN kesildi: tunel açyk galýar, ýöne hiç zat geçirmeýär (internet ýapyk), ulanyjy täzeden birikýänçä ýa-da öçürýänçä. */
    private fun holdBlock() {
        stopLoop()
        if (tun == null) runCatching {
            val b = Builder().setSession(getString(R.string.app_name)).setMtu(1500)
                .addAddress("172.19.0.1", 30).addRoute("0.0.0.0", 0).addAddress("fdfe:dcba:9876::1", 126).addRoute("::", 0)
            b.addDisallowedApplication(packageName)
            tun = b.establish()
        }
        State.hold = true
        State.set(State.FAIL)
        runCatching { getSystemService(NotificationManager::class.java).notify(1, holdNote()) }
    }

    private fun holdNote(): Notification {
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val off = PendingIntent.getService(this, 1, Intent(this, Svc::class.java).setAction(STOP), PendingIntent.FLAG_IMMUTABLE)
        val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, "v") else Notification.Builder(this)
        val txt = t("VPN kesildi — internet ýapyk (Kill switch). Täzeden birigiň ýa-da öçüriň.", "VPN оборвался — интернет закрыт (Kill switch). Подключитесь снова или отключите.",
            "VPN koptu — internet kapalı (Kill switch). Yeniden bağlanın ya da kapatın.")
        return nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(getString(R.string.app_name)).setContentText(txt)
            .setStyle(Notification.BigTextStyle().bigText(txt)).setContentIntent(open).setOngoing(true)
            .addAction(Notification.Action.Builder(null, t("Interneti aç", "Открыть интернет", "İnterneti aç"), off).build()).build()
    }

    private fun stop() {
        if (State.now == State.ON) State.hyStop(State.active)   // 1.50.2
        want = false; gen++; wasOn = false; onFlag(this, false); State.dead = false; State.hl.reset()
        h.removeCallbacks(tick); netWatch(false)
        Lic.setStart(this, 0)
        State.set(State.OFF)
        val app = applicationContext
        Thread {
            synchronized(lock) { stopCore() }
            Sub.refresh(app)                     // her çıkışta sessiz güncelleme
        }.start()
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    override fun onRevoke() { stop() }
    override fun onDestroy() { want = false; h.removeCallbacks(tick); netWatch(false); Thread { synchronized(lock) { stopCore() } }.start(); if (State.now != State.FAIL) State.set(State.OFF); super.onDestroy() }

    private fun foreground() {
        val nm = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= 26)
            nm.createNotificationChannel(NotificationChannel("v", "VPN", NotificationManager.IMPORTANCE_LOW))
        val n = note(null)
        if (Build.VERSION.SDK_INT >= 34) startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        else startForeground(1, n)
    }

    /** s == null: bağlanıyor; değilse «Birikdirildi · ülke». */
    private fun note(s: Server?): Notification {
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val off = PendingIntent.getService(this, 1, Intent(this, Svc::class.java).setAction(STOP), PendingIntent.FLAG_IMMUTABLE)
        val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, "v") else Notification.Builder(this)
        val txt = if (s == null) t("Birikdirilýär…", "Подключение…", "Bağlanıyor…")
            else t("Birikdirildi", "Подключено", "Bağlandı") + " · " + s.flag + " " + s.country
        return nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(getString(R.string.app_name))
            .setContentText(txt).setContentIntent(open).setOngoing(true)
            .addAction(Notification.Action.Builder(null, t("Öçür", "Отключить", "Kapat"), off).build()).build()
    }

    /** 1 sagat dolunca: VPN neden kapandı, kullanıcı bilsin. */
    private fun expired(trial: Boolean = false) = alert( if (trial) t("Synag Premium gutardy, VPN öçdi. Mugt serwere täzeden birikiň ýa-da Premium alyň.", "Пробный Premium закончился, VPN отключён. Подключитесь к бесплатному серверу или купите Premium.",
            "Deneme Premium bitti, VPN kapandı. Ücretsiz sunucuya yeniden bağlanın ya da Premium alın.")
            else t("Mugt wagt doldy, VPN öçdi. Dowam etmek üçin täzeden birikiň ýa-da açar alyň.", "Бесплатное время истекло, VPN отключён. Подключитесь снова или купите ключ.",
            "Ücretsiz süre doldu, VPN kapandı. Yeniden bağlanın ya da anahtar alın."))
    /** VPN öçüp galdy — ulanyjy bilsin (basanda programma açylýar). */
    private fun alert(txt: String) = runCatching {
        val nm = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("e", "VPN", NotificationManager.IMPORTANCE_DEFAULT))
        val open = PendingIntent.getActivity(this, 4, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, "e") else Notification.Builder(this)
        nm.notify(3, nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(getString(R.string.app_name)).setContentText(txt)
            .setStyle(Notification.BigTextStyle().bigText(txt)).setContentIntent(open).setAutoCancel(true).build())
    }

    companion object {
        const val STOP = "stop"
        /** 1.48.11: VPN açykdy — programma ýapylsa-da ýatda galýar (ulanyjy özi öçürse / birikme bolmasa arassalanýar). */
        fun onFlag(c: Context) = c.getSharedPreferences("p", 0).getBoolean("vpn_on", false)
        fun onFlag(c: Context, v: Boolean) { c.getSharedPreferences("p", 0).edit().putBoolean("vpn_on", v).apply() }
        const val USE_MB = 2.0   // 1.47.78: 5 minutda şundan köp maglumat — kod hakykatdan ulanylýar

        /** Programma ýapykka admin jogap berse: bildiriş. */
        /** Admin telefonyna: täze bilet / habar (1.16.4 — Telegram bot deregine). */
        fun notifyAdmin(ctx: Context, tid: Int, who: String, text: String) = runCatching {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("a", t("Biletler (admin)", "Тикеты (админ)", "Biletler (yönetici)"), NotificationManager.IMPORTANCE_HIGH))
            val open = PendingIntent.getActivity(ctx, 7, Intent(ctx, MainActivity::class.java).setAction(Main.ADMT).putExtra("tid", tid), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, "a") else Notification.Builder(ctx)
            nm.notify(100 + (tid % 1000), nb.setSmallIcon(R.drawable.ic_notif).setContentTitle("🎫 #$tid · $who").setContentText(text.take(200))
                .setStyle(Notification.BigTextStyle().bigText(text.take(500))).setContentIntent(open).setAutoCancel(true).build())
        }

        fun notifyPreq(ctx: Context, who: String, plan: String) = runCatching {   // 1.44
            val nm = ctx.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("p", t("Premium aljaklar", "Покупатели Premium", "Premium alıcıları"), NotificationManager.IMPORTANCE_HIGH))
            val open = PendingIntent.getActivity(ctx, 9, Intent(ctx, MainActivity::class.java).setAction(Main.PREQ), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, "p") else Notification.Builder(ctx)
            val pl = if (plan == "y") t("1 ýyl", "1 год", "1 yıl") else t("1 aý", "1 месяц", "1 ay")
            nm.notify(300 + (who.hashCode() and 0xff), nb.setSmallIcon(R.drawable.ic_notif).setContentTitle("👑 " + t("Premium aljak", "Хочет Premium", "Premium alıcı") + " · $who")
                .setContentText(pl).setContentIntent(open).setAutoCancel(true).build())
        }

        /** 1.49.3: eýesine — täze möhüm bildiriş bar (mazmuny programmanyň içinde). */
        fun notifyOwn(ctx: Context) = runCatching {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("o", t("Eýesiniň bildirişleri", "Уведомления владельца", "Sahip bildirimleri"), NotificationManager.IMPORTANCE_HIGH))
            val open = PendingIntent.getActivity(ctx, 10, Intent(ctx, MainActivity::class.java).setAction(Main.OWN), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, "o") else Notification.Builder(ctx)
            nm.notify(8, nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(t("Möhüm bildiriş", "Важное уведомление", "Önemli bildirim"))
                .setContentText(t("Görmek üçin basyň", "Нажмите, чтобы посмотреть", "Görmek için dokunun")).setContentIntent(open).setAutoCancel(true).build())
        }

        /** 25.12.2026 (eýesi: «sesini açanda oňa bildiriş gitsin»): Global chatda sesi açyldy. */
        fun notifyUnmute(ctx: Context, owner: Boolean) = runCatching {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("g", t("Global chat", "Общий чат", "Genel sohbet"), NotificationManager.IMPORTANCE_DEFAULT))
            val open = PendingIntent.getActivity(ctx, 8, Intent(ctx, MainActivity::class.java).setAction(Main.GLOB), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, "g") else Notification.Builder(ctx)
            nm.notify(9, nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(if (owner) t("Sesiňiz Owner tarapyndan açyldy", "Owner включил вам голос", "Sesiniz Owner tarafından açıldı") else t("Sesiňiz admin tarapyndan açyldy", "Админ включил вам голос", "Sesiniz admin tarafından açıldı"))
                .setContentText(t("Indi Global chata ýazyp bilersiňiz", "Теперь вы можете писать в общий чат", "Artık Genel sohbete yazabilirsiniz")).setContentIntent(open).setAutoCancel(true).build())
        }

        /** 1.47: Global chatda biri jogap berdi / @agzady. */
        fun notifyMention(ctx: Context, who: String, text: String, reply: Boolean) = runCatching {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("g", t("Global chat", "Общий чат", "Genel sohbet"), NotificationManager.IMPORTANCE_DEFAULT))
            val open = PendingIntent.getActivity(ctx, 8, Intent(ctx, MainActivity::class.java).setAction(Main.GLOB), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, "g") else Notification.Builder(ctx)
            val title = "💬 " + who.take(32) + " · " + (if (reply) t("size jogap berdi", "ответил(а) вам", "size yanıt verdi") else t("sizi agzady", "упомянул(а) вас", "sizden bahsetti"))
            nm.notify(7, nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(title).setContentText(text.take(200))
                .setStyle(Notification.BigTextStyle().bigText(text.take(500))).setContentIntent(open).setAutoCancel(true).build())
        }
        fun notifyReply(ctx: Context, text: String) = runCatching {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel("m", t("Admin jogaby", "Ответ админа", "Yönetici yanıtı"), NotificationManager.IMPORTANCE_DEFAULT))
            val open = PendingIntent.getActivity(ctx, 5, Intent(ctx, MainActivity::class.java).setAction(Main.CHAT), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val nb = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, "m") else Notification.Builder(ctx)
            val title = "💬 " + t("Admin jogap berdi", "Ответ админа", "Yönetici yanıtladı")
            nm.notify(6, nb.setSmallIcon(R.drawable.ic_notif).setContentTitle(title).setContentText(text.take(200))
                .setStyle(Notification.BigTextStyle().bigText(text.take(500))).setContentIntent(open).setAutoCancel(true).build())
        }
    }
}
