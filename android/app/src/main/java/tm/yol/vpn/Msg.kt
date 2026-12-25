package tm.yol.vpn

import android.annotation.SuppressLint
import android.content.Context
import android.provider.Settings
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.InetSocketAddress
import java.net.Proxy
import java.net.URL
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.concurrent.ConcurrentLinkedQueue
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

/**
 * Bot bilen habarlaşma (ntfy.sh arkaly). Habarlar şifrelenýär: açar programmanyň Drive faýlynyň kimliginden alynýar,
 * bot hem şol bir açary hasaplaýar. VPN birikende habarlar tunel içinden gidýär (göni ýol ýapyk bolup biler);
 * birikmedik wagty göni synanyşylýar, bolmasa nobatda garaşýar.
 *
 * Konular: <T>m — bota, <T>d<dev> — şu telefona, <T>g — Global chat.
 */
object Msg {
    /** Habar serweri: VPS (abunadaky #tvrel) ýa-da ntfy.sh. */
    private fun host() = (Sub.relay.ifEmpty { "https://ntfy.sh" }) + "/"
    @Volatile var app: Context? = null
    @Volatile private var started = false
    @Volatile var watchG = false            // Global chat açyk: ýygy-ýygydan barla
    @Volatile var visible = false           // programma ekranda
    @Volatile var dmPage = false            // hususy habarlar sanawy açyk
    val events = ConcurrentLinkedQueue<JSONObject>()   // ekrana berilýän wakalar (JS alýar)
    private val rnd = SecureRandom()

    // ---- açarlar / konular ----
    private fun fid(): String? = runCatching { Regex("/files/([\\w-]+)").find(N.u())!!.groupValues[1] }.getOrNull()
    private fun sha(s: String) = MessageDigest.getInstance("SHA-256").digest(s.toByteArray())
    private fun hex(b: ByteArray) = b.joinToString("") { "%02x".format(it) }
    private val base: String? by lazy { fid()?.let { "tvpn" + hex(sha(it)).take(16) } }
    private val F: String? by lazy { fid() }
    fun topicBot() = base?.let { it + "m" }
    fun topicMe(ctx: Context) = base?.let { it + "d" + dev(ctx) }
    fun topicG() = base?.let { it + "g" }
    fun topicOn() = base?.let { it + "on" }   // 1.47: onlaýn sany (bot her minut)
    fun topicCm() = base?.let { it + "cm" }   // 1.47.81: ortaça ms (bot her minut)
    @Volatile private var cmAt = 0L
    @Volatile private var cmId = ""
    /** 1.47.81: ähli telefonlaryň ortaça ms-i — diňe täze habar (soňky okalandan soňky); sanaw sahypasy derrew täzelenýär. */
    private fun crowdNow() {
        val tp = topicCm() ?: return
        val got = poll(tp, cmId.ifEmpty { "10m" }) ?: return
        val last = got.lastOrNull() ?: return
        cmId = last.optString("id").ifEmpty { cmId }
        val m = dec(last.optString("message"))?.let { runCatching { JSONObject(it).optJSONObject("m") }.getOrNull() } ?: return
        val out = HashMap<String, Long>(); m.keys().forEach { k -> m.optLong(k).takeIf { it > 0 }?.let { out[k] = it } }
        State.crowd = out; State.crowdAt = System.currentTimeMillis()
        events.add(JSONObject().put("k", "srv"))
    }
    @Volatile private var onAt = 0L
    @Volatile private var lastSv = ""
    private const val ON_KEEP = 600_000L
    /** 1.49.5: saklanan san entek görkezip bolýarmy (10 minut — bot hem soňky 10 minudy sanaýar). */
    internal fun onKeep(at: Long, now: Long) = now - at in 0..ON_KEEP
    /** 1.49.5: programma açyldy — soňky janly san (10 minutdan köne bolsa görkezilmeýär) we täzesi derrew soralýar. */
    fun onlineOpen(ctx: Context) {
        val p = prefs(ctx); val ok = onKeep(p.getLong("onT", 0L), System.currentTimeMillis())
        Sub.online = if (ok) p.getInt("onN", 0) else 0; Sub.inApp = if (ok) p.getInt("onI", 0) else 0; onAt = 0L
    }
    private fun onlineNow(c: Context) {
        val tp = topicOn() ?: return
        val last = poll(tp, "6m")?.lastOrNull() ?: return
        val j = dec(last.optString("message"))?.let { runCatching { JSONObject(it) }.getOrNull() } ?: return
        val n = j.optInt("on", -1)
        val ins = j.optInt("in", -1); if (ins >= 0) Sub.inApp = ins   // 1.49.3: programmanyň içindäkiler (VPN öçük hem)
        if (n >= 0) { Sub.online = n; prefs(c).edit().putInt("onN", n).putInt("onI", Sub.inApp).putLong("onT", System.currentTimeMillis()).apply(); events.add(JSONObject().put("k", "online").put("n", n).put("in", Sub.inApp)) }
        val sv = j.optString("sv")   // 1.47: sanaw üýtgedi (meselem mugt PUBG öçürildi) — derrew täzele
        if (sv.isNotEmpty()) { if (lastSv.isNotEmpty() && sv != lastSv) subDue = true; lastSv = sv }
    }

    @Volatile private var hbAt = 0L
    /** 1.49.3: «men programmanyň içinde» — göni habar serwerine (köpri VPN-siz hem açyk; ntfy.sh Türkmenistanda ýapyk). Nobata goýulmaýar: gitmese — ýitsin. */
    private fun here(c: Context) {
        val tp = topicBot() ?: return
        Thread { runCatching {
            val o = JSONObject().put("k", "on").put("dev", dev(c)).put("s", Stats.id(c)).put("ver", ver(c)).put("ts", System.currentTimeMillis() / 1000)
            val e = enc(o.toString()); if (e == null || !post(tp, e)) hbAt = System.currentTimeMillis() - 180_000L   // bolmady — 1 minutdan ýene
        } }.start()
    }

    /** Telefonyň kimligi (programmany pozup gaýtadan gurnanda hem üýtgemeýär). */
    @SuppressLint("HardwareIds")
    fun trAt(ctx: Context) = prefs(ctx).getLong("trAt", 0L)   // 1.47.57
    fun dev(ctx: Context): String {
        val p = ctx.getSharedPreferences("p", 0)
        p.getString("dev", null)?.let { return it }
        val aid = runCatching { Settings.Secure.getString(ctx.contentResolver, Settings.Secure.ANDROID_ID) }.getOrNull()
        val d = hex(sha("tvdev|" + (aid ?: java.util.UUID.randomUUID().toString()))).take(12)
        p.edit().putString("dev", d).apply()
        return d
    }

    // 1.47: göçmek — täze programma (täze paket we gol) köne programmadaky kimligi (Premium, nik, dereje) bot arkaly alýar.
    // Ulanyjy köne programmada «Admine ýaz» bölümine GOC-XXXXXX koduny ýazýar — bot köne telefonyň ähli zadyny şu telefona geçirýär.
    const val OLD_PKG = "tm.yol.vpn"
    fun migCode(ctx: Context): String {
        val a = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
        val h = sha("tvmig|" + dev(ctx))
        return "GOC-" + (0 until 6).map { a[(h[it].toInt() and 0xff) % a.length] }.joinToString("")
    }
    fun oldApp(ctx: Context): Boolean = ctx.packageName != OLD_PKG && runCatching { ctx.packageManager.getPackageInfo(OLD_PKG, 0); true }.getOrDefault(false)
    fun migInfo(ctx: Context): String = JSONObject().put("c", migCode(ctx)).put("old", oldApp(ctx)).put("done", prefs(ctx).getBoolean("migd", false)).toString()
    /** 1.47: köne programma bar we göçürilmedik — birikmekden öň «Işlet» (göçmek) hökmany. */
    fun migNeed(ctx: Context) = oldApp(ctx) && !prefs(ctx).getBoolean("migd", false) && !prefs(ctx).getBoolean("migSkip", false)
    fun migSkip(ctx: Context) = prefs(ctx).edit().putBoolean("migSkip", true).apply()
    fun migSend(ctx: Context) { if (!prefs(ctx).getBoolean("migd", false)) send(ctx, JSONObject().put("k", "migreq").put("c", migCode(ctx))) }

    /** Çagyryş kody: TM-XXXXX (bot hem şol bir usulda hasaplaýar). */
    fun code(ctx: Context): String = codeOf(dev(ctx))
    /** Islendik telefonyň kody (eýesi başga ulanyjynyň ID-sini görýär). */
    fun codeOf(d: String): String {
        val a = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
        val h = sha("tvref|" + d)
        return "TM-" + (0 until 5).map { a[(h[it].toInt() and 0xff) % a.length] }.joinToString("")
    }

    // ---- şifrlemek (HMAC-SHA256 akymy + HMAC belgisi; bot Python-da şol bir usulda açýar) ----
    private fun hmac(k: ByteArray, d: ByteArray): ByteArray = Mac.getInstance("HmacSHA256").run { init(SecretKeySpec(k, "HmacSHA256")); doFinal(d) }

    fun enc(pt: String): String? = F?.let { encK(it, pt) }
    fun dec(s: String): String? = F?.let { decK(it, s) }

    /** Açar Drive faýlynyň kimliginden: sha256("tvmsg|fid") we sha256("tvmac|fid"). */
    fun encK(fid: String, pt: String, n: ByteArray = ByteArray(12).also { rnd.nextBytes(it) }): String {
        val ke = sha("tvmsg|$fid"); val km = sha("tvmac|$fid")
        val p = pt.toByteArray(Charsets.UTF_8)
        val c = xor(ke, n, p)
        val tag = hmac(km, n + c).copyOf(16)
        return "v1." + Base64.encodeToString(n + c + tag, Base64.URL_SAFE or Base64.NO_PADDING or Base64.NO_WRAP)
    }

    fun decK(fid: String, s: String): String? {
        val ke = sha("tvmsg|$fid"); val km = sha("tvmac|$fid")
        if (!s.startsWith("v1.")) return null
        val b = runCatching { Base64.decode(s.substring(3), Base64.URL_SAFE or Base64.NO_PADDING) }.getOrNull() ?: return null
        if (b.size < 28) return null
        val n = b.copyOfRange(0, 12); val c = b.copyOfRange(12, b.size - 16); val tag = b.copyOfRange(b.size - 16, b.size)
        if (!MessageDigest.isEqual(hmac(km, n + c).copyOf(16), tag)) return null
        return String(xor(ke, n, c), Charsets.UTF_8)
    }

    private fun xor(k: ByteArray, n: ByteArray, d: ByteArray): ByteArray {
        val out = ByteArray(d.size); var i = 0; var ctr = 0
        while (i < d.size) {
            val ks = hmac(k, n + byteArrayOf((ctr ushr 24).toByte(), (ctr ushr 16).toByte(), (ctr ushr 8).toByte(), ctr.toByte()))
            for (j in ks.indices) { if (i >= d.size) break; out[i] = (d[i].toInt() xor ks[j].toInt()).toByte(); i++ }
            ctr++
        }
        return out
    }

    // ---- 1.40: öz VPS (relay) — VPN-siz açylýan bolsa esasy ýol (okalyş çägi ýok); jogap bermese 2 minut Firestore ----
    @Volatile private var relBadUntil = 0L
    fun relOn() = Sub.relay.isNotEmpty() && System.currentTimeMillis() > relBadUntil
    // 1.47.31: bir gezek jogap bermedi diýip 2 minut VPS-den el çekilmeýär (Türkmen internetinde ýeke-tük ýalňyşlyk köp — «5 minut garaşmak» şondan) —
    // 3 gezek yzly-yzyna bolsa 20 sekunt
    @Volatile private var relFails = 0
    private fun relFail() { if (++relFails >= 3) { relBadUntil = System.currentTimeMillis() + 20_000L; relFails = 0; bridgeProbe() }; subDue = true }
    @Volatile var relOkAt = 0L   // 13.12.2026: soňky şowly relay jogaby (admin paneli köpri arkaly diňe şu täze bolsa)
    private fun relOk() { relFails = 0; relOkAt = System.currentTimeMillis() }

    // ---- 13.12.2026: VPN-siz köpriler — biri Türkmenistanda bloklansa (3 gezek jogap bermese) sanawdakylary yzly-yzyna barlap işleýänine geç ----
    private val probing = java.util.concurrent.atomic.AtomicBoolean(false)
    @Volatile private var probeAt = 0L
    /** 25.12.2026 (eýesi: «ilk köprünün limiti dolunca diğerinden devam etsin»): jogap bazanyňky däl — köpriniň öz sahypasy (çägi doldy / ýapyldy):
     *  3 şowsuzlyga garaşman derrew indiki köprä (VPN açyk bolsa hem). Habar nobatda galýar. */
    private fun bridgeLimit() { subDue = true; bridgeProbe(true) }
    /** Jogabyň başy (köp okalmaýar — relaý habary yzyna gaýtaryp berýär). */
    private fun head(c: HttpURLConnection): String = runCatching { (if (c.responseCode in 200..299) c.inputStream else c.errorStream)?.let { s -> val b = ByteArray(24); val n = s.read(b); if (n > 0) String(b, 0, n, Charsets.UTF_8) else "" } }.getOrNull() ?: ""
    private fun bridgeProbe(limit: Boolean = false) {
        if ((State.now == State.ON && !limit) || Sub.rels.none { it != Sub.relay }) return   // VPN açyk — köpri tunel arkaly açylýar; sanaw ýok — çalyşar ýer ýok
        val now = System.currentTimeMillis()
        if (now - probeAt < 60_000L || !probing.compareAndSet(false, true)) return
        probeAt = now
        Thread {
            try {
                val cur = Sub.relay; val sid = Sub.relSid
                val nx = Bridge.next(Sub.rels, cur) { u -> bridgeOk(u, sid) }
                if (nx != null && Sub.relay == cur) {
                    if (Sub.fsBase == cur) Sub.fsBase = nx
                    Sub.relay = nx; Sub.relPick = nx
                    app?.let { prefs(it).edit().putString("relPick", nx).apply() }
                    relBadUntil = 0L; relFails = 0
                    live.forEach { runCatching { it.disconnect() } }   // köne köprüdäki garaşýan soraglar
                    events.add(JSONObject().put("k", "srv")); kick()
                }
            } finally { probing.set(false) }
        }.apply { isDaemon = true }.start()
    }
    private fun bridgeOk(u: String, sid: String): Boolean = tries().any { bridgeOk(u, sid, it) }
    private fun bridgeOk(u: String, sid: String, via: Boolean): Boolean = runCatching {
        val c = open("$u/health", via)
        c.connectTimeout = 8000; c.readTimeout = 8000
        try { c.responseCode == 200 && Bridge.healthOk(c.inputStream.use { it.readBytes() }.toString(Charsets.UTF_8), sid) } finally { c.disconnect() }
    }.getOrDefault(false)
    // 1.41: abuna faýly (VPS salgysy, baza) — bot üýtgedende programma köne salgyda galmasyn: ekranda 5 minutda bir, VPS jogap bermese 1 minutda
    @Volatile private var subDue = false
    @Volatile private var subTry = 0L
    private fun subCheck(c: Context, now: Long) {
        val bg = !visible && State.now == State.ON && now - Sub.okAt > 600_000L   // 1.46.8: VPN açyk — fonda hem 10 minutda bir (mugt serwer çalşylsa bilsin)
        if ((!visible && !bg) || now - subTry < 60_000L || !(subDue || now - Sub.okAt > 300_000L)) return
        subTry = now; subDue = false
        Thread { runCatching { if (Sub.refresh(c, 8000)) events.add(JSONObject().put("k", "srv")) } }.apply { isDaemon = true }.start()
    }
    /** VPS üýtgese köne kursory (r123 — başga serweriň belgisi) taşla. */
    private fun relCur(c: Context) {
        val p = prefs(c)
        // 13.12.2026: kimlik — bazanyň SID-i (köpriler arasynda geçende kursor taşlanmaýar: baza şol bir); köne ýazgy (URL) şol bazanyňky bolsa hem
        val key = Sub.relSid.ifEmpty { Sub.relay }; val old = p.getString("relHost", "") ?: ""
        if (old == key) return
        val same = old == Sub.relay || old in Sub.rels
        p.edit().putString("relHost", key).apply { if (!same) remove("inId") }.apply()
        if (!same) gRelId = null
    }

    // ---- HTTP: birikende tunel içinden, ýogsa göni ----
    private fun open(url: String, viaTunnel: Boolean): HttpURLConnection {
        val port = State.socks
        val c = if (viaTunnel && port > 0) URL(url).openConnection(Proxy(Proxy.Type.HTTP, InetSocketAddress("127.0.0.1", port))) as HttpURLConnection
        else URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 8000; c.readTimeout = 12000
        return c
    }

    // 1.47.31: ilki göni (öňdäki VPS Türkmenistandan VPN-siz açylýar — VPN serweri arkaly aýlanmak haýal), soňky işlän ýol ýatda saklanýar
    @Volatile private var lastVia = false
    private fun tries(): List<Boolean> = if (State.now == State.ON && State.socks > 0) (if (lastVia) listOf(true, false) else listOf(false, true)) else listOf(false)

    private fun post(topic: String, body: String): Boolean {
        for (t in tries()) {
            val ok = runCatching {
                val c = open(host() + topic, t)
                c.requestMethod = "POST"; c.doOutput = true
                c.setRequestProperty("Content-Type", "text/plain; charset=utf-8")
                c.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }
                val code = c.responseCode; val hd = head(c); c.disconnect()
                if (Bridge.foreign(code, hd)) { bridgeLimit(); false } else code in 200..299
            }.getOrDefault(false)
            if (ok) { lastVia = t; relOk(); return true }
        }
        return false
    }

    /** Konudaky habarlar (since: habar kimligi ýa-da «12h»). */
    private fun poll(topic: String, since: String, wait: Int = 0): List<JSONObject>? {
        for (t in tries()) {
            val r = runCatching {
                val c = open(host() + topic + "/json?poll=1&since=" + since + (if (wait > 0) "&wait=$wait" else ""), t)
                if (wait > 0) { c.readTimeout = (wait + 15) * 1000; live.add(c) }   // 1.40.1: VPS täze habar gelýänçä garaşýar (1.47.53: tor üýtgände kesilýär)
                val txt = try {
                    if (c.responseCode !in 200..299) { if (Bridge.foreign(c.responseCode, head(c))) bridgeLimit(); return@runCatching null }
                    c.inputStream.use { it.readBytes() }.toString(Charsets.UTF_8)
                } finally { live.remove(c); c.disconnect() }
                if (Bridge.foreign(200, txt.take(24))) { bridgeLimit(); return@runCatching null }
                txt.lineSequence().filter { it.isNotBlank() }.mapNotNull { runCatching { JSONObject(it) }.getOrNull() }
                    .filter { it.optString("event") == "message" }.toList()
            }.getOrNull()
            if (r != null) { lastVia = t; relOk(); return r }
        }
        return null
    }

    // ---- nobat ----
    private fun prefs(ctx: Context) = ctx.getSharedPreferences("msg", 0)

    /** Bota habar goýýar (programmadan çykylsa-da ýitmeýär). */
    fun send(ctx: Context, o: JSONObject) {
        val c = ctx.applicationContext
        env(c, o)
        if (o.optString("k") in setOf("tk", "ref", "gift", "human", "ka", "adm", "buy", "payq", "vote", "lvlq", "kgift", "lvof")) waitAt = System.currentTimeMillis()
        synchronized(this) {
            val q = JSONArray(prefs(c).getString("q", "[]"))
            q.put(o.toString())
            val keep = JSONArray(); val from = maxOf(0, q.length() - 60)
            for (i in from until q.length()) keep.put(q.get(i))
            prefs(c).edit().putString("q", keep.toString()).apply()
        }
        kick()
    }

    /** Bota gidýän habaryň zarfy (telefon, wersiýa, wagt…) — 13.12.2026: Google ýoly (Gc) hem şol bir zarfy ulanýar. */
    private fun env(c: Context, o: JSONObject) {
        o.put("dev", dev(c)).put("ver", ver(c)).put("lang", Lang.cur).put("ts", System.currentTimeMillis() / 1000)
            .put("model", android.os.Build.MANUFACTURER + " " + android.os.Build.MODEL).put("code", code(c)).put("vpn", State.now == State.ON)
            .put("ack", prefs(c).getInt("seq", 0)).put("sg", sg(c))   // 1.47.16: gorag ýagdaýy — bot modlary tanamak üçin
            .put("hw", Dev.hw(c)).put("bt", Dev.boot())   // 1.47.31: şol bir telefondaky klon programmany tanamak
            .put("os", android.os.Build.VERSION.SDK_INT.toString() + (if (android.os.Build.SUPPORTED_64_BIT_ABIS.isEmpty()) "/32" else ""))   // 25.12.2026: Android derejesi — «0 serwer» haýsy telefonlarda (/sifir)
        if (Dev.virt(c)) o.put("cl", 1)
        if (Dev.multi()) o.put("mu", Dev.userId())   // 1.47.48: telefonyň öz ikili programmasy (başga Android ulanyjysy)
        if (o.optString("k") == "ref" && oldApp(c)) o.put("old", true)   // 1.47: köne programma bar — täze ulanyjy däl (çagyryş bonusy berilmeýär)
        if (o.optString("k") == "gp" && Gc.on()) o.put("gcs", if (gcLive()) 1 else if (gcBroken) 2 else if (!Push.ready) 3 else 0)   // 13.12.2026: Google chat ýagdaýy (/gfire): 1 FCM bilen okaýar, 2 FCM gelmedi, 3 FCM belgisi ýok, 0 topic-e ýazylmadyk
    }

    /** Global chat-a ýazmak (göni konuna). */
    fun gsend(ctx: Context, nick: String, text: String) {
        val o = JSONObject().put("i", dev(ctx)).put("n", nick.take(32)).put("t", text.take(600))
        Thread { val ok = gPut(o)
            if (!ok) events.add(JSONObject().put("k", "gfail")) else if (!gcLive()) { gAt = 0L; kick() } }.start()   // 13.12.2026: Google ýolunda setir FCM bilen gelýär (gs/last okalmaýar)
    }

    /** 1.40: Global chat setiri — VPS-e (kimligi bilen) we Firestore-a (köne wersiýalar görsün; «rl» — bot VPS-e gaýtadan goýmasyn).
     *  Kimlik ikisinde-de birmeňzeş, şonuň üçin jogap / tepki / pozmak hemme ýerde işleýär. Iş akymynda (Thread) çagyrylýar. */
    fun gPut(o: JSONObject): Boolean {
        val c0 = app
        if (Sub.gp && c0 != null && Gc.on()) {   // 13.12.2026: Google (gq/) — öňdäki VPS-siz; bolmasa aşakdaky öňki ýol (habar serweri)
            val id = o.optString("id").ifEmpty { Fs.newId() }
            val e = JSONObject().put("k", "gp").put("r", JSONObject(o.toString()).put("id", id)); env(c0, e); e.put("via", "google")
            if (enc(e.toString())?.let { Gc.put(id, it) } == true) return true
            o.put("id", id)   // şol kimlik bilen habar serweri arkaly (bot iki gezek goýmaýar)
        }
        if (Sub.gp && c0 != null) {   // 1.47.31: täze bot — chat habary bota gidýär, bot barlap goýýar (modlanan programma başganyň adyndan ýazyp / pozup bilmez)
            send(c0, JSONObject().put("k", "gp").put("r", JSONObject(o.toString()).put("id", o.optString("id").ifEmpty { Fs.newId() })))
            return true
        }
        val id = Fs.newId(); val tp = topicG()
        var rel = false
        if (relOn() && tp != null) { rel = enc(JSONObject(o.toString()).put("id", id).toString())?.let { post(tp, it) } ?: false; if (!rel) relFail() }
        val fs = Fs.on() && (enc((if (rel) JSONObject(o.toString()).put("rl", 1) else o).toString())?.let { Fs.write("g/$id", it) } ?: false)
        if (!rel && !fs && !Fs.on() && tp != null) return enc(o.toString())?.let { post(tp, it) } ?: false   // köne ýol (Firestore ýok)
        return rel || fs
    }

    fun ver(ctx: Context): String = runCatching { ctx.packageManager.getPackageInfo(ctx.packageName, 0).versionName }.getOrNull() ?: "0"
    @Volatile private var sgV = ""; @Volatile private var sgAt = 0L
    /** 1.47.16: gorag ýagdaýy (native) — 5 minutda bir täzeden hasaplanýar (her habarda däl). */
    fun sg(ctx: Context): String {
        val now = System.currentTimeMillis()
        if (sgV.isEmpty() || now - sgAt > 300_000L) { sgV = runCatching { N.s(ctx.applicationContext) }.getOrDefault("?"); sgAt = now }
        return sgV
    }

    // ---- işçi ----
    private val lock = Object()
    /** 1.38.2: hemme zat VPN-li hem VPN-siz Firestore arkaly (eýesiniň islegi). Öz relay (VPS) diňe ätiýaçlyk:
     *  Firestore jogap bermese (meselem gündelik çäk dolsa) — VPN bagly bolsa relay arkaly işlemegini dowam edýär. */

    fun kick() { synchronized(lock) { lock.notifyAll() }; synchronized(sendLock) { sendLock.notifyAll() }; synchronized(chatLock) { chatLock.notifyAll() } }
    /** 1.47.53: giden habarlar aýratyn akymda — esasy aýlaw (sanaw, chat okamak, onlaýn…) 20 sn haýal sorag bilen meşgul bolsa-da habar derrew gidýär. */
    private val sendLock = Object()
    private fun sendLoop() {
        while (true) {
            val c = app ?: break
            runCatching { flush(c) }
            synchronized(sendLock) { runCatching { sendLock.wait(3000L) } }
        }
    }
    /** 1.47.53: garaşýan (uzyn) soraglar — VPN açylanda / ýapylanda köne ýoldaky birikme ölýär, öň 40 sn garaşylýardy. Indi derrew kesilip täzeden soralýar. */
    private val live = java.util.Collections.newSetFromMap(java.util.concurrent.ConcurrentHashMap<HttpURLConnection, Boolean>())
    fun netChanged() {
        live.toList().forEach { runCatching { it.disconnect() } }; live.clear()
        gAt = 0L; inAt = 0L; kick()
    }
    /** Global chat-a ýazylandan soň derrew täzeden oka (habar gijä galmasyn). */
    fun gNow() { gAt = 0L; gcFullDue = true; kick() }
    @Volatile private var gAt = 0L
    @Volatile private var newsAt = 0L

    /** Habarlar Firestore-dan (bot n/list ýazýar): admin iberen badyna gelýär. */
    private fun newsFs() {
        val o = Fs.get("n/list")?.first?.let { dec(it) }?.let { runCatching { JSONObject(it) }.getOrNull() } ?: return
        val a = o.optJSONArray("news") ?: return
        val l = ArrayList<Triple<String, Long, String>>()
        for (i in 0 until a.length()) {
            val n = a.optJSONObject(i) ?: continue
            val j = JSONObject().put("t", n.optString("t")).put("x", n.optString("x"))
            n.optString("img").takeIf { it.isNotEmpty() }?.let { j.put("img", it) }
            n.optJSONArray("btn")?.let { j.put("btn", it) }
            l.add(Triple(n.optString("id"), n.optLong("ts"), j.toString()))
        }
        val changed = l.map { it.first } != Sub.news.map { it.first }
        Sub.newsFs = l; Sub.news = l
        if (changed) events.add(JSONObject().put("k", "srv"))
    }
    @Volatile private var inAt = 0L
    @Volatile private var inPend = false
    /** 1.38: FCM bildirişi — botdan täze habar: gelen gutyny şol bada barla (programma fonda bolsa-da bir gezek). */
    fun pushIn() { inAt = 0L; inPend = true; kick() }
    @Volatile private var waitAt = 0L        // soňky soragyň wagty: jogap garaşylýan wagty ýygy barlanýar

    fun start(ctx: Context) {
        app = ctx.applicationContext
        if (started) return
        started = true
        Thread({ loop() }, "msg").apply { isDaemon = true }.start()
        Thread({ sendLoop() }, "msgout").apply { isDaemon = true }.start()   // 1.47.53
        Thread({ chatLoop() }, "msgchat").apply { isDaemon = true }.start()   // 1.47.56: chat habarlary aýratyn
        Thread({ relInLoop() }, "relin").apply { isDaemon = true }.start()
        Thread({ relGLoop() }, "relg").apply { isDaemon = true }.start()
    }

    private fun loop() {
        while (true) {
            val c = app ?: break
            val now = System.currentTimeMillis()   // 1.47.53: flush — aýratyn akymda (sendLoop)
            subCheck(c, now)
            val on = State.now == State.ON
            // ntfy.sh bir IP-den az soraga rugsat berýär (köp adam bir VPN serweriniň IP-sinden çykýar), şonuň üçin seýrek:
            // jogap garaşylýan bolsa (soňky 40 min) ekranda 20 sn / fonda 3 min, ýogsa ekranda 2 min / fonda 10 min
            val waiting = now - waitAt < 40 * 60_000L
            // Firestore: jogap garaşylanda ekranda ilkinji 3 minut 4 sn-da bir, soň 20 sn (her boş sorag hem 1 okalyş)
            val hot = now - waitAt < 3 * 60_000L
            val fast = Sub.fast && Fs.on()   // 1.34: çalt rejim — eýesi Firestore tölegini açdy
            val push = Push.ok() && Fs.on() && !fast   // 1.38: bildiriş (FCM) işleýär — bot özi habar berýär, barlag diňe ätiýaçlyk
            val rel = relOn()   // 1.40: VPS-de okalyş tölegsiz — ýygy barlap bolýar
            val inEvery = if (fast) (if (visible) (if (hot) 1_500L else 5_000L) else 30_000L)
                else if (rel) (if (visible) (if (hot) 3_000L else if (waiting) 10_000L else 20_000L) else (if (waiting) 60_000L else 300_000L))
                else if (push) (if (visible) (if (hot) 20_000L else 300_000L) else 1_800_000L)
                else if (Fs.on() || Sub.relay.isNotEmpty()) (if (visible) (if (hot) 4_000L else if (waiting) 20_000L else 60_000L) else (if (waiting) 60_000L else 300_000L))
                else if (visible) (if (waiting) 20_000L else 120_000L) else (if (waiting) 180_000L else 600_000L)
            val adm = admPw(c) != null && Fs.on()   // admin: fonda hem bilet bildirişleri (2 minutda bir)
            val ip = inPend; inPend = false
            if (!rel && (ip || ((visible || on || adm || fast) && now - inAt > (if (adm && !visible && !push) minOf(inEvery, 120_000L) else inEvery)))) { inAt = now; runCatching { inbox(c) } }   // 1.40.1: VPS — relInLoop
            // 1.39.1: chat açyk, ýöne soňky 2 minutda täze habar ýok bolsa 12 sn-da bir (her boş sorag hem 1 okalyş)
            if ((visible || on) && relOn() && now - onAt > 60_000L) { onAt = now; Thread { runCatching { onlineNow(c) } }.start() }   // 1.47: onlaýn sany / sanaw üýtgedimi — her minut (1.49.5: aýratyn akymda — açylanda chat okalýança garaşmaýar)
            val gEvery = if (watchG) (if (fast) 1_500L else if (rel) 3_000L else if (Fs.on()) (if (now - gNewAt < 120_000L) 5_000L else 12_000L) else 8_000L) else if (fast) 20_000L else if (rel) 20_000L else if (push) 300_000L else 120_000L
            val gcl = gcLive()   // 13.12.2026: Google ýoly — FCM setirleri getirýär; gs/last chat açylanda doly, 2 minutda bir diňe sq (az trafik), boşlukda doly
            if (gcl) { if (visible && (now - gAt > (if (watchG) 120_000L else 3_600_000L) || gcFullDue || (gGap() && now - gGapAt > gGapWait()))) { gAt = now; runCatching { global() } } }
            else if (visible && !(rel && watchG) && now - gAt > gEvery) { gAt = now; runCatching { global() } }   // 1.40.1: chat açyk + VPS — relGLoop
            runCatching { gcTopic(now) }
            runCatching { Chat.poll(c, visible, dmPage) }
            if (visible && relOn() && now - hbAt > 240_000L) { hbAt = now; here(c) }   // 1.49.3
            if ((visible || on) && relOn() && now - cmAt > 60_000L) { cmAt = now; runCatching { crowdNow() } }   // 1.47.81: ortaça ms — her minut (açylan badyna hem)
            if (visible || on) runCatching { State.pingExtra(c) }
            if (visible && !on) runCatching { Probe.run(c, 24, every = 5 * 60_000L) }   // 1.46: bot tapan kodlary Türkmenistanyň interneti bilen synamak (1.47.41: 5 minutda bir — täze kodlar çalt sanawa)
            else if (on) runCatching { Probe.run(c, 12, every = 10 * 60_000L) }   // 1.46.3: VPN açyk — fonda hem (1.48.4: 30 minutda 10 → 10 minutda 12; programmanyň öz trafigi VPN-siz — Türkmen interneti bilen)
            if (visible && Fs.on() && now - newsAt > (if (fast) 60_000L else 120_000L)) { newsAt = now; runCatching { newsFs() } }
            synchronized(lock) { runCatching { lock.wait(if (fast && visible) 700L else if (watchG || Chat.watch != null || (hot && visible)) 2000L else 5000L) } }
        }
    }

    /** 1.47.52: nobatdan indiki iberilýän: ulanyjynyň öz habarlary (chat, bilet, admin) — ping hasabatlarynyň yzynda garaşmaýar.
     *  Öň hemme zat gezek boýunça gidýärdi: haýal internetde chat habary ondan öňki ping hasabatlary gidýänçä minutlap «⏳» galýardy. */
    private val PRIO = setOf("gp", "tk", "gmen", "adm", "trialme")   // 1.47.57: synag haýyşy hem çalt ýol bilen

    /** 1.47.56: nobatda indiki ulanyjy habary (chat, admin…) ýa-da -1. */
    internal fun pickPrio(q: JSONArray): Int {
        for (i in 0 until q.length()) if (runCatching { JSONObject(q.getString(i)).optString("k") }.getOrDefault("") in PRIO) return i
        return -1
    }
    /** 1.47.56: nobatda indiki hasabat (ping, pr…) ýa-da -1 — ulanyjy habarlary aýratyn akymda gidýär. */
    internal fun pickRest(q: JSONArray): Int {
        for (i in 0 until q.length()) if (runCatching { JSONObject(q.getString(i)).optString("k") }.getOrDefault("") !in PRIO) return i
        return -1
    }
    private fun qRemove(c: Context, first: String) = synchronized(this) {   // 1.47.52: iberileni aýyrýarys (birinjini däl — nobat şol aralykda üýtgän bolup biler)
        val q = JSONArray(prefs(c).getString("q", "[]")); val rest = JSONArray(); var gone = false
        for (i in 0 until q.length()) { val x = q.getString(i); if (!gone && x == first) gone = true else rest.put(x) }
        prefs(c).edit().putString("q", rest.toString()).apply()
    }

    private fun flush(c: Context) {
        val tp = topicBot() ?: return
        while (true) {
            val first = synchronized(this) { JSONArray(prefs(c).getString("q", "[]")).let { val i = pickRest(it); if (i < 0) null else it.getString(i) } } ?: return
            val e = enc(first) ?: return
            // 1.40: VPS açylsa ilki VPS (bot ony 3 sn-da bir okaýar, Firestore çägine degmeýär), bolmasa Firestore
            val sent = if (relOn()) (post(tp, e).also { if (!it) relFail() } || (Fs.on() && Fs.write("m/" + Fs.newId(), e)))
                else (Fs.on() && Fs.write("m/" + Fs.newId(), e)) || ((!Fs.on() || Sub.relay.isNotEmpty()) && post(tp, e))   // Firestore ýalňyş — relay ätiýaçlyk
            if (!sent) return
            qRemove(c, first)
        }
    }

    /** 1.47.56: chat / admin habarlary — öz akymynda (ping hasabaty 40 sn asylsa-da garaşmaýar). VPN açyk bolsa göni we VPN arkaly
     *  BILE iberilýär (haýsysy öň ýetse), gysga garaşma bilen; şowsuz bolsa 1.5 sn-dan gaýtadan. Bot şol kimlikli habary bir gezek goýýar. */
    private val chatLock = Object()
    @Volatile private var prioTries = 0
    private fun chatLoop() {
        while (true) {
            val c = app ?: break
            val more = runCatching { flushPrio(c) }.getOrDefault(false)
            synchronized(chatLock) { runCatching { chatLock.wait(if (more) 1500L else 4000L) } }
        }
    }
    /** 1.47.60: köne (garaşyp galan) ulanyjy habary — iberilmeýär: 10 minutdan köne chat setiri (24 sagat soň çykmasyn),
     *  90 sn-dan köne admin «get» (panel özi täzeden soraýar — haýal wagtda nobat «get»-lerden dolýardy), 10 minutdan köne admin işi. */
    internal fun prioStale(o: JSONObject, nowS: Long): Boolean {
        val ts = o.optLong("ts", nowS); val age = nowS - ts
        return when (o.optString("k")) {
            "gp" -> age > 600
            "adm" -> age > (if (o.optString("aq") == "get") 90 else 600)
            else -> age > 1800
        }
    }
    /** 1.47.60: serwer «bu habar hiç haçan kabul edilmez» diýdi (4xx: uly / ýalňyş) — gaýtadan synanyşmak manysyz, nobaty bökdemesin. */
    internal fun permFail(code: Int) = code in 400..499 && code != 408 && code != 429
    private val prioN = java.util.concurrent.ConcurrentHashMap<String, Int>()
    @Volatile private var prioErr = ""      // soňky şowsuzlygyň sebäbi (/chathiz-de görünýär)
    @Volatile private var prioCode = 0
    @Volatile private var prioQn = 0
    /** true — nobatda iberilmedik ulanyjy habary galdy (gaýtadan synanyşmaly).
     *  1.47.60: bir habar iberilmese yzyndakylar hem synanyşylýar (öň birinji habar bökdese ähli chat / admin nobaty minutlap garaşýardy). */
    private fun flushPrio(c: Context): Boolean {
        val tp = topicBot() ?: return false
        val nowS = System.currentTimeMillis() / 1000
        val skip = HashSet<String>(); var left = false
        while (true) {
            val (first, qn) = synchronized(this) {
                val q = JSONArray(prefs(c).getString("q", "[]")); var r: String? = null; var n = 0
                for (i in 0 until q.length()) { val x = q.getString(i); if (runCatching { JSONObject(x).optString("k") }.getOrDefault("") in PRIO) { n++; if (r == null && x !in skip) r = x } }
                Pair(r, n)
            }
            if (first == null) return left
            prioQn = qn
            val o = runCatching { JSONObject(first) }.getOrNull()
            val gp = o?.optString("k") == "gp"
            if (o == null || prioStale(o, nowS)) { drop(c, first, gp); continue }
            prioTries = (prioN[first] ?: 0) + 1; prioN[first] = prioTries
            prioCode = 0
            val sent = (Sub.relay.isNotEmpty() && (if (gp) postRace(tp, first, tries()) else tries().any { postRace(tp, first, listOf(it)) })) || (Fs.on() && enc(first)?.let { Fs.write("m/" + Fs.newId(), it) } == true)
            if (sent) { relOk(); prioN.remove(first); qRemove(c, first); continue }
            relFail()
            if (permFail(prioCode)) { drop(c, first, gp); continue }
            skip.add(first); left = true
        }
    }
    private fun drop(c: Context, first: String, gp: Boolean) {
        prioN.remove(first); qRemove(c, first)
        if (gp) events.add(JSONObject().put("k", "gfail").put("why", "srv"))
    }
    private fun postRace(topic: String, first: String, ways: List<Boolean>): Boolean {
        val done = java.util.concurrent.CountDownLatch(1); val ok = java.util.concurrent.atomic.AtomicBoolean(false)
        val left = java.util.concurrent.atomic.AtomicInteger(ways.size)
        for (t in ways) Thread {
            val r = runCatching {
                val body = enc(JSONObject(first).put("sa", System.currentTimeMillis() / 1000.0).put("na", prioTries).put("via", if (t) "vpn" else "göni")
                    .put("er", prioErr.take(40)).put("qn", prioQn).toString()) ?: return@runCatching false.also { prioErr = "enc" }
                val cn = open(host() + topic, t)
                cn.connectTimeout = 6000; cn.readTimeout = 8000
                cn.requestMethod = "POST"; cn.doOutput = true
                cn.setRequestProperty("Content-Type", "text/plain; charset=utf-8")
                cn.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }
                val code = cn.responseCode; val hd = head(cn); cn.disconnect()
                if (Bridge.foreign(code, hd)) { prioErr = "köpri $code"; bridgeLimit(); return@runCatching false }   // çägi dolan köpri — habar pozulmaýar, indiki köprüden gidýär
                if (code !in 200..299) { prioCode = code; prioErr = "http $code" }
                code in 200..299
            }.getOrElse { prioErr = (it.javaClass.simpleName + " " + (if (t) "vpn" else "göni")).take(40); false }
            if (r && ok.compareAndSet(false, true)) lastVia = t
            if (r || left.decrementAndGet() == 0) done.countDown()
        }.apply { isDaemon = true }.start()
        runCatching { done.await(16, java.util.concurrent.TimeUnit.SECONDS) }
        return ok.get()
    }

    private val inLock = Object()
    private fun inbox(c: Context, wait: Int = 0) = synchronized(inLock) { inbox0(c, wait) }
    private fun inbox0(c: Context, wait: Int) {
        val p = prefs(c); relCur(c)
        val tp = topicMe(c)
        var useFs = false
        // 1.40: VPS açylsa ilki VPS (okalyş çägi ýok); bolmasa Firestore (VPN-siz): d/<telefon>/i — diňe täzeleri (t > soňky)
        val triedRel = relOn() && tp != null
        var list: List<Pair<String, String>>? = if (triedRel) poll(tp!!, p.getString("inId", null) ?: "12h", if (p.getString("inId", null) != null) wait else 0)?.map { it.optString("id") to it.optString("message") } else null
        if (triedRel && list == null) relFail()
        if (list == null) {
            val fsGot = if (Fs.on()) Fs.query("d/" + dev(c), "i", p.getString("fsIn", null), 50) else null
            if (fsGot != null) { useFs = true; list = fsGot.map { (_, b, t) -> t to b } }
            else {   // Firestore ýok / jogap bermedi — relay (VPN bagly bolsa açylýar)
                if ((Fs.on() && Sub.relay.isEmpty()) || tp == null || triedRel) return
                list = (poll(tp, p.getString("inId", null) ?: "12h") ?: return).map { it.optString("id") to it.optString("message") }
            }
        }
        var seq = p.getInt("seq", 0)
        for ((id, body) in list) {
            p.edit().putString(if (useFs) "fsIn" else "inId", id).apply()
            val o = dec(body)?.let { runCatching { JSONObject(it) }.getOrNull() } ?: continue
            if (o.optString("k") == "adm") { admIn(c, o); continue }
            if (o.optString("k") == "admgrant") { o.optString("pw").takeIf { it.length >= 6 }?.let { adm(c, JSONObject().put("a", "login").put("pw", it)) }; continue }   // 1.44: eýesi satyjy etdi — awtomatik giriş
            if (o.optString("k") == "admrevoke") { prefs(c).edit().remove("apw").remove("admMe").apply(); events.add(JSONObject().put("k", "adm").put("err", "bad")); continue }
            val s = o.optInt("seq", 0)
            if (s in 1..seq) continue      // öň gelen habar (bot gaýtadan iberdi)
            if (s > 0) seq = s
            p.edit().putInt("seq", seq).apply()
            o.optString("key").takeIf { it.isNotEmpty() }?.let { k ->   // sowgat / çagyryş / satyn alnan açar / 1.43: Premium
                val kd = o.optString("k"); val pk = kd == "prem" || kd == "buy" || kd == "lvl"   // Premium açarlary (bot: app_prem_give / app_grant_days «buy»)
                when {
                    pk -> { Lic.saved(c)?.let { old -> if (Lic.norm(old) != Lic.norm(k) && Lic.exp(c) != null && !Lic.prem(c)) Lic.pause(c, old) }; Lic.save(c, k) }   // 14.12.2026: adaty açar Premium wagtynda durýar
                    Lic.exp(c) != null && Lic.prem(c) -> if (Lic.paused(c) == null) Lic.pause(c, k)   // Premium wagtynda gelen adaty açar — Premium gutarandan soň
                    Lic.exp(c) == null -> Lic.save(c, k)
                }
            }
            if (o.optString("k") == "prem" && o.optLong("tr") > 0) {   // 1.47.57: synag Premium alyndy
                p.edit().putLong("trAt", o.optLong("tr") * 1000).apply()
                o.optString("key").takeIf { it.isNotEmpty() }?.let { Lic.setTrial(c, it, o.optInt("m", 20).coerceIn(1, 240), o.optLong("exp") * 1000) }   // 1.47.94
            }
            if (o.optString("k") == "trialno" && o.optString("why") == "wait" && o.optLong("left") > 0) p.edit().putLong("trAt", System.currentTimeMillis() - (Sub.trH * 3600L - o.optLong("left")) * 1000).apply()
            if (o.optString("k") == "punprem") Lic.setOwnOff(c, true) else if (o.optString("k") == "prem") Lic.setOwnOff(c, false)   // 1.46.4: eýesi hem
            if (o.optString("k") == "prem" || o.optString("k") == "punprem" || o.optString("key").isNotEmpty()) subDue = true   // 1.43: täze açar abuna faýlynda — derrew täzele (1.45: Premium aýryldy hem; 1.48.10: islendik açar — sowgat, çagyryş, satyn alnan)
            if (o.optString("k") == "uban") {   // 1.47.21: möhletsiz gadaganlyk — VPN derrew kesilýär; açylanda abuna sanawyna garaşylmaýar
                val on = o.optBoolean("on"); Lic.setBanned(c, on)
                if (!on) Sub.ubans = Sub.ubans - dev(c)
                else if (State.now == State.ON || State.now == State.WAIT) runCatching { c.startService(android.content.Intent(c, Svc::class.java).setAction(Svc.STOP)) }
            }
            if (o.optString("k") == "mute") {   // 1.48.3: sesi öçürildi — möhlet gutarýança VPN ýok (until=0 — eýesi aýyrdy)
                Lic.setMute(c, o.optLong("until"))
                if (Lic.vpnMuted(c) && (State.now == State.ON || State.now == State.WAIT)) runCatching { c.startService(android.content.Intent(c, Svc::class.java).setAction(Svc.STOP)) }
            }
            if (o.optString("k") == "dmn") Chat.pushDm()   // 1.47.38: täze hususy habar (bot habar serweri arkaly — Google bildirişi Türkmenistanda ygtybarly däl): söhbetler derrew barlanýar
            if (o.optString("k") == "clone") {   // 1.47.31: şol telefonda esasy programma bar — bu klon işlemeýär (VPN derrew kesilýär)
                Lic.setClone(c, o.optBoolean("on", true))
                if (Lic.clone(c) && (State.now == State.ON || State.now == State.WAIT)) runCatching { c.startService(android.content.Intent(c, Svc::class.java).setAction(Svc.STOP)) }
            }
            if (o.optString("k") == "gack" && !o.optBoolean("ok")) events.add(JSONObject().put("k", "gfail").put("why", o.optString("why")).put("id", o.optString("id")))   // 1.47.31: bot chat habaryny kabul etmedi
            if (o.optString("k") == "migok") prefs(c).edit().putBoolean("migd", true).apply()   // 1.47: köne programmadan göçürildi
            pend(c, JSONObject().put("k", "in").put("m", o))
            if (!visible && o.optString("k") == "tk" && o.optString("who") == "a") Svc.notifyReply(c, o.optString("t"))
            if (!visible && o.optString("k") == "mute" && o.optString("by").isNotEmpty()) Svc.notifyUnmute(c, o.optString("by") == "o")   // 25.12.2026
            if (!visible && o.optString("k") == "gmen") Svc.notifyMention(c, o.optString("n"), o.optString("t"), o.optBoolean("rp"))   // 1.47
            if (!visible && o.optString("k") == "preq") Svc.notifyPreq(c, o.optString("n"), o.optString("plan"))   // 1.44: Premium aljak geldi
            if (!visible && o.optString("k") == "own" && admPw(c) != null) Svc.notifyOwn(c)   // 1.49.3: eýesine möhüm bildiriş (mazmuny diňe panel açary bilen gelýär)
            if (!visible && o.optString("k") == "atk" && admPw(c) != null) Svc.notifyAdmin(c, o.optInt("tid"), o.optString("n"), o.optString("t"))
        }
    }

    // ---- admin paneli: haýyş açar söz bilen şifrlenýär (bot hem şeýle açýar), jogap hem şol açar bilen ----
    fun admNorm(pw: String) = pw.replace(Regex("\\s+"), "").uppercase()
    fun admId(pw: String) = hex(sha("tvaid|" + admNorm(pw))).take(16)
    fun admPw(c: Context): String? = prefs(c).getString("apw", null)
    fun admMe(c: Context): JSONObject? = prefs(c).getString("admMe", null)?.let { runCatching { JSONObject(it) }.getOrNull() }

    /** a: {"a": "login", "pw": …} ýa-da {"a": "get" / "reply" / …}. */
    fun adm(ctx: Context, a: JSONObject) {
        val c = ctx.applicationContext; val p = prefs(c)
        val act = a.optString("a")
        if (act == "login") {
            val pw = admNorm(a.optString("pw")); a.remove("pw")
            if (pw.length < 6) return
            p.edit().putString("apw", pw).remove("admMe").putBoolean("admLogin", true).apply()
            runCatching { Sub.recheck(c) }   // 1.47.16: eýe admin girse Premium kodlary derrew açylsyn
        }
        val pw = admPw(c) ?: return
        val ts = maxOf(System.currentTimeMillis(), p.getLong("admTs", 0) + 1)
        p.edit().putLong("admTs", ts).apply()
        a.put("ts", ts)
        val m = JSONObject().put("k", "adm").put("aid", admId(pw)).put("x", encK("adm|$pw", a.toString())).put("aq", if (a.optString("a") == "get") "get" else "")   // 1.47.60: «aq» — köne «get» nobatda galmasyn
        if (admGoogle()) { val want = act != "imgc" && act != "logout"; gaEx.execute { admGput(c, m, want) } } else send(c, m)   // 13.12.2026: VPN-siz — Google
        if (act == "logout") p.edit().remove("apw").remove("admMe").apply()
    }

    /** 13.12.2026: admin paneli Google arkaly — VPN ýapyk ýa-da habar serweri (baza) jogap bermeýär (Global chat ýaly). */
    // 13.12.2026: köpri (VPN-siz relay) soňky 90 sn-da jogap beren bolsa admin paneli şonuň arkaly (Google çägi harçlanmaýar); ýogsa Google
    internal fun admGoogle() = Gc.on() && !Gc.quota() && !(relOn() && System.currentTimeMillis() - relOkAt < 90_000L)
    @Volatile private var gaSeen: String? = null
    @Volatile private var gaUntil = 0L
    private val gaWait = java.util.concurrent.atomic.AtomicInteger(0)
    private val gaRun = java.util.concurrent.atomic.AtomicBoolean(false)
    /** Google admin haýyşlary BIR akymda, yzly-yzyna: bot `ts <= soňky` haýyşy taşlaýar (surat bölekleri 80 sany bolup biler). */
    private val gaEx = java.util.concurrent.Executors.newSingleThreadExecutor { r -> Thread(r, "adm-g").apply { isDaemon = true } }
    /** gq/-a ýazmak (şowsuz / uly bolsa öňki ýol). Ilkinji gezek — gs/a<telefon>-yň häzirki ýagdaýy (köne jogap görkezilmesin) haýyşdan ÖŇ okalýar. */
    private fun admGput(c: Context, m: JSONObject, want: Boolean) {
        val e = JSONObject(m.toString()); env(c, e); e.put("via", "google")
        val b = enc(e.toString())
        if (b == null || b.length > 8800) { send(c, m); return }   // düzgün: < 9000
        if (want && gaSeen == null) { val d = Gc.doc("gs/a" + dev(c)); if (d != null) gaSeen = d.second else if (Gc.lastCode == 404) gaSeen = "" }
        if (Gc.put(Fs.newId(), b)) admWatch(c, want) else send(c, m)
    }
    /** Jogaby garaşmak: gs/a<telefon> 2 sn-dan bir okalýar — garaşylýan jogaplar gelýänçä (iň köp 45 sn), täze updateTime → admIn.
     *  Bir wagtda bir akym. want=false — jogapsyz iş (surat bölegi, çykmak): okalmaýar. */
    private fun admWatch(c: Context, want: Boolean) {
        if (!want) return
        gaWait.incrementAndGet(); gaUntil = System.currentTimeMillis() + 45_000L
        if (!gaRun.get()) Thread({ admLoop(c) }, "adm-w").apply { isDaemon = true }.start()
    }
    private fun admLoop(c: Context) {
        while (gaWait.get() > 0 && gaRun.compareAndSet(false, true)) try {   // daşky aýlaw: akym gutarýarka täze haýyş gelse — ýitmesin
            val path = "gs/a" + dev(c)
            while (gaWait.get() > 0) {
                if (System.currentTimeMillis() > gaUntil) { gaWait.set(0); break }
                runCatching { Thread.sleep(2000L) }
                val d = Gc.doc(path)
                if (d != null) {
                    if (gaSeen == null) gaSeen = d.second   // öňünden okalyp bilinmedi — bu okalyş esas bolýar
                    else if (d.second != gaSeen) {
                        gaSeen = d.second; gaWait.updateAndGet { maxOf(0, it - 1) }
                        dec(d.first)?.let { runCatching { JSONObject(it) }.getOrNull() }?.takeIf { it.optString("k") == "adm" }?.let { admIn(c, it) }
                    }
                } else if (gaSeen == null && Gc.lastCode == 404) gaSeen = ""   // resminama entek ýok (okalmadyk däl)
            }
        } finally { gaRun.set(false) }
    }

    /** Şifrsiz ýalňyşlyk («açar söz nädogry», «gulp») diňe giriş garaşylýan wagty kabul edilýär — başga biri admini çykaryp bilmesin. */
    internal fun admIn(c: Context, o: JSONObject) {
        val p = prefs(c)
        val j: JSONObject
        if (o.has("x")) {
            val pw = admPw(c) ?: return
            j = decK("adm|$pw", o.optString("x"))?.let { runCatching { JSONObject(it) }.getOrNull() } ?: return
        } else {
            if (!p.getBoolean("admLogin", false)) return
            j = o
        }
        p.edit().putBoolean("admLogin", false).apply()
        val err = j.optString("err")
        if (err.isNotEmpty() && !j.optBoolean("ok")) {   // 1.47.94: diňe giriş ýalňyşlygy çykarýar (bad/lock/busy); iş ýalňyşlygy («ulanyjy tapylmady») — panel açyk galýar
            p.edit().remove("apw").remove("admMe").apply()
            events.add(JSONObject().put("k", "adm").put("err", err).put("s", j.optInt("s")))
            return
        }
        j.optJSONObject("me")?.let { p.edit().putString("admMe", it.toString()).apply() }
        events.add(JSONObject().put("k", "adm").put("d", j))
    }

    /** Profil suraty: hemmeler görer (diňe öz serweri bolanda, ntfy.sh uly faýly kabul etmeýär). */
    fun photo(ctx: Context, data: String) {
        val tp = base?.let { it + "p" + dev(ctx) } ?: return
        if (Sub.relay.isEmpty() && !Fs.on()) return
        val o = JSONObject().put("ph", data.take(90_000)).put("v", System.currentTimeMillis() / 1000)
        val d = dev(ctx)
        Thread { val e = enc(o.toString()); if (e == null || !(if (Fs.on()) Fs.write("p/$d", e, create = false) else post(tp, e))) events.add(JSONObject().put("k", "phfail")) }.start()
    }

    /** Başga adamyň suraty. */
    fun getPhoto(dev: String) {
        if (!Regex("^[0-9a-f]{12}$").matches(dev) || (Sub.relay.isEmpty() && !Fs.on())) return
        val tp = base?.let { it + "p" + dev }
        if (!Fs.on() && tp == null) return   // 1.47.45: Firestore bar bolsa VPS salgysy gerek däl (öň şu ýerde gaýdyp, chatda suratlar diňe profil açylanda görünýärdi)
        Thread {
            val body = if (Fs.on()) Fs.get("p/$dev")?.first else tp?.let { poll(it, "all") }?.lastOrNull()?.optString("message")
            val o = body?.let { dec(it) }?.let { runCatching { JSONObject(it) }.getOrNull() }
            events.add(JSONObject().put("k", "ph").put("dev", dev).put("d", o?.optString("ph").orEmpty()).put("v", o?.optLong("v") ?: 0L))   // surat ýok bolsa hem — programma soň täzeden soraýar
        }.start()
    }

    /** Barlag: habar serweri tunelden we göni açylýarmy. */
    fun diag(): JSONObject {
        val u = host() + "health"
        fun t(via: Boolean) = runCatching { val c = open(u, via); val code = c.responseCode; c.disconnect(); code }.getOrElse { -1 }
        val tm = System.currentTimeMillis() / 1000   // 1.47.94: telefonyň wagty + sanaw ýagdaýy (S9+ «0 serwer» derňewi)
        if (Fs.on() && Sub.relay.isEmpty()) return JSONObject().put("fs", Fs.ping()).put("tm", tm).put("fsb", Sub.fsBase).put("n", Sub.list.size).put("src", Sub.src)
        return JSONObject().put("tm", tm).put("fsb", Sub.fsBase).put("n", Sub.list.size).put("src", Sub.src).put("relay", Sub.relay.isNotEmpty()).put("tun", if (State.now == State.ON && State.socks > 0) t(true) else 0).put("direct", t(false))
    }

    /** Gelen habar ekran alýança telefonda saklanýar (programma ýapylsa-da ýitmez). */
    private fun pend(c: Context, o: JSONObject) = synchronized(this) {
        val q = JSONArray(prefs(c).getString("pend", "[]")); q.put(o)
        val keep = JSONArray(); for (i in maxOf(0, q.length() - 100) until q.length()) keep.put(q.get(i))
        prefs(c).edit().putString("pend", keep.toString()).apply()
    }

    /** Ekran üçin ähli täze wakalar. */
    fun take(c: Context): JSONArray = synchronized(this) {
        val p = prefs(c).getString("pend", "[]"); val out = JSONArray(p)
        if (p != "[]") prefs(c).edit().putString("pend", "[]").apply()
        val l = ArrayList<JSONObject>(); while (true) l.add(events.poll() ?: break)
        squeeze(l).forEach { out.put(it) }
        out
    }

    /** 1.49.6: programma fonda durka (VPN açyk) her minut «online» we «srv» ýygnanyp, gaýdyp gelende hemmesi birden işlenýärdi (/donma: 23 + 25 waka). Şol bir görnüşden diňe soňkusy
     *  berilýär; «g» — doly chat sanawy, soňkusy ýeterlik, ýöne pozulanlar («del») birleşdirilýär. El bilen täzelenen «srv» (manual) galýar. */
    internal fun squeeze(l: List<JSONObject>): List<JSONObject> {
        val last = HashMap<String, JSONObject>(); val out = ArrayList<JSONObject>(l.size)
        for (e in l.asReversed()) {
            val k = e.optString("k")
            if (k == "online" || k == "g" || (k == "srv" && !e.optBoolean("manual"))) {
                val n = last[k]
                if (n != null) {
                    val d = if (k == "g") e.optJSONArray("del") else null
                    if (d != null && d.length() > 0) { n.optJSONArray("del")?.let { x -> for (i in 0 until x.length()) d.put(x.get(i)) }; n.put("del", d) }
                    continue
                }
                last[k] = e
            }
            out.add(e)
        }
        return out.asReversed()
    }

    // Firestore Global chat: ilki soňky 150, soň diňe täzeler (okalyş az bolsun). 1.32.1: doly täzelemek diňe chat açyk wagty 15 minutda bir
    // (öň her 3 minutda 150 okalyş — programma açyk durka hemme sahypada; Firestore-yň mugt gündelik çägi doldy)
    // 1.39.1: soňky setirler telefonda saklanýar — programma her açylanda 150 okalyş däl, diňe täzeler (mugt gündelik çäk dolýardy);
    // doly täzelemek (bot pozan habarlar üçin) chat açyk wagty 60 minutda bir
    private val gfs = ArrayList<JSONObject>(); @Volatile private var gfsT: String? = null; @Volatile private var gfsFull = 0L
    @Volatile private var gfsLoaded = false; @Volatile var gNewAt = 0L

    private fun gfsFile(): java.io.File? = app?.filesDir?.let { java.io.File(it, "gfs.json") }

    private fun gfsLoad() {
        if (gfsLoaded) return; gfsLoaded = true
        runCatching {
            val o = JSONObject(gfsFile()?.takeIf { it.exists() }?.readText() ?: return)
            val a = o.getJSONArray("l"); for (i in 0 until a.length()) gfs.add(a.getJSONObject(i))
            gfsT = o.optString("t").ifEmpty { null }; gfsFull = o.optLong("full")
            if (o.optString("rh") == Sub.relay) gRelId = o.optString("r").ifEmpty { null }
        }.onFailure { gfs.clear(); gfsT = null; gfsFull = 0L }
    }

    private fun gfsSave() = runCatching {
        val a = JSONArray(); gfs.takeLast(GMAX).forEach { a.put(it) }
        gfsFile()?.writeText(JSONObject().put("t", gfsT ?: "").put("full", gfsFull).put("r", gRelId ?: "").put("rh", Sub.relay).put("at", System.currentTimeMillis()).put("l", a).toString())
    }

    private fun globalFs() {
        gfsLoad()
        val now = System.currentTimeMillis()
        val full = gfsT == null || (!Fs.vps() && watchG && now - gfsFull > (if (Sub.fast) 180_000 else 3_600_000))   // 1.43.5: VPS-de çäk ýok — doly täzelemek gerek däl
        val got = (if (full) Fs.query("", "g", null, 150, desc = true)?.reversed() else Fs.query("", "g", gfsT, 80)) ?: return   // tepkiler hem setir bolup gelýär
        if (full) { if (!Fs.vps()) gfs.clear(); gfsFull = now }   // 1.43.5: VPS-de arassalanmaýar — öňki habarlar ýitmesin
        val ids = gfs.mapTo(HashSet()) { it.optString("id") }
        for ((id, b, t) in got) {
            gfsT = t
            val o = dec(b)?.let { runCatching { JSONObject(it) }.getOrNull() } ?: continue
            if (!ids.add(id)) continue   // eýýäm bar (VPS-den geldi)
            gfs.add(gRow(id, Fs.sec(t), o))
        }
        gfs.sortBy { it.optLong("time") }
        while (gfs.size > GMAX) gfs.removeAt(0)
        if (got.isNotEmpty()) { if (!full) gNewAt = now; gfsSave() }
        if (!full && got.size >= 80) gAt = 0L   // köp täze setir galdy (programma uzak ýapyk durdy) — derrew dowamy
        events.add(JSONObject().put("k", "g").put("list", JSONArray(gfs.toList())).put("del", JSONArray()))
    }

    private fun gRow(id: String, time: Long, o: JSONObject): JSONObject = JSONObject().put("id", id).put("time", time).put("i", o.optString("i")).put("n", o.optString("n")).put("t", o.optString("t"))
        .put("st", o.optString("st").take(16)).put("pi", o.optString("pi").take(40)).put("vc", o.optString("vc").take(700)).put("vs", o.optInt("vs")).put("rp", o.optJSONObject("rp")?.let { Chat.rp(it) } ?: JSONObject.NULL)
        .put("re", o.optString("re").take(40)).put("e", o.optString("e").take(8)).put("off", o.optBoolean("off")).put("lv", o.optInt("lv").coerceIn(0, 10)).put("ow", if (o.has("ow")) o.optInt("ow") else -1)
        .put("dl", o.optString("dl").take(40)).put("ed", o.optString("ed").take(40)).put("sty", o.optInt("sty"))

    /** 1.40: Global chat VPS-den (soňky kursordan täzeler; köne wersiýalaryň Firestore habarlaryny bot VPS-e geçirýär).
     *  «del» — bot pozan habar. Dönüş: false — VPS jogap bermedi (Firestore-a geç). */
    @Volatile private var gRelId: String? = null
    private const val GMAX = 800   // 1.43.5: Global chat-da telefonda saklanýan setirler (öň 400 / 200)
    private val gLock = Object()
    private fun globalRel(wait: Int = 0): Boolean {
        synchronized(gLock) { gfsLoad(); app?.let { relCur(it) } }
        val tp = topicG() ?: return false
        val cur = gRelId
        val got = poll(tp, cur ?: "7d", if (cur != null) wait else 0) ?: run { relFail(); return false }   // 1.43.5: ilkinji gezek soňky 7 gün
        synchronized(gLock) { return globalRel2(got) }
    }
    private fun globalRel2(got: List<JSONObject>, cur: Boolean = true): Boolean {
        val now = System.currentTimeMillis()
        val ids = gfs.mapTo(HashSet()) { it.optString("id") }
        val del = JSONArray(); var added = false
        for (m in got) {
            if (cur) gRelId = m.optString("id")   // 13.12.2026: Google-dan gelen setirler habar serweriniň kursoryny üýtgetmeýär
            val o = dec(m.optString("message"))?.let { runCatching { JSONObject(it) }.getOrNull() } ?: continue
            if (o.has("del")) { val d = o.optString("del"); del.put(d); gfs.removeAll { it.optString("id") == d }; continue }
            val id = o.optString("id").ifEmpty { m.optString("id") }
            if (!ids.add(id)) continue
            gfs.add(gRow(id, o.optLong("ts").takeIf { it > 0 } ?: m.optLong("time"), o)); added = true
        }
        if (added) { gfs.sortBy { it.optLong("time") }; while (gfs.size > GMAX) gfs.removeAt(0); gNewAt = now }
        if (got.isNotEmpty()) gfsSave()
        events.add(JSONObject().put("k", "g").put("list", JSONArray(gfs.toList())).put("del", del))
        return true
    }

    /** 1.47.56: telefonda saklanan chat setirleri derrew görkezilsin — VPN açylyp / ýapylanda ýa-da programma açylanda
     *  serwer jogap berýänçä «Entek habar ýok» görünmesin (öň diňe täze sorag şowly bolsa görkezilýärdi). */
    fun gCached() = Thread {
        runCatching {   // gfsLoad çagyrylmaýar: programma açylanda VPS salgysy entek ýüklenmedik — kursor ýitmesin
            val arr = synchronized(gLock) { if (gfsLoaded) JSONArray(gfs.toList()) else JSONObject(gfsFile()?.takeIf { it.exists() }?.readText() ?: return@runCatching).getJSONArray("l") }
            if (arr.length() > 0) events.add(JSONObject().put("k", "g").put("list", arr).put("del", JSONArray()))
        }
    }.apply { isDaemon = true }.start()

    /** 1.40.1: VPS — garaşýan soraglar: täze habar gelen badyna (gijikme ýok). Ýalňyşlykda relFail → köne ýol (Firestore). */
    private fun relInLoop() {
        while (true) {
            val c = app
            val on = State.now == State.ON
            if (c == null || !relOn() || !(visible || on || admPw(c) != null)) { runCatching { Thread.sleep(2000) }; continue }
            val t0 = System.currentTimeMillis()
            runCatching { inbox(c, 25) }
            if (System.currentTimeMillis() - t0 < 500) runCatching { Thread.sleep(1000) }   // ýalňyşlyk / köne serwer — aýlaw gyzmasyn
        }
    }

    private fun relGLoop() {
        while (true) {
            if (!(relOn() && visible && watchG) || gcLive()) { runCatching { Thread.sleep(700) }; continue }   // 13.12.2026: Google ýoly işleýär — öňdäki VPS-e chat soragy ýok
            val t0 = System.currentTimeMillis()
            if (runCatching { globalRel(25) }.getOrDefault(false) != true) runCatching { gcFallback() }   // 13.12.2026: baza ýetip bolmasa chat Google-dan
            if (System.currentTimeMillis() - t0 < 300) runCatching { Thread.sleep(500) }
        }
    }

    // ---- 13.12.2026: Global chat Google-da (Gc.kt) ----
    @Volatile private var gFbAt = 0L
    /** 13.12.2026: baza (habar serweri) jogap bermedi — chat gs/last-dan (köplenç diňe sq — 1 okalyş).
     *  Aralyk: soňky 2 minutda täze habar bar — 8 sn, ýogsa 20 sn (chat açyk bir telefon sagatda ~180–450 okalyş; gündelik mugt çäk 50 000). */
    private fun gcFallback(): Boolean {
        if (!Gc.on() || Gc.quota()) return false
        val now = System.currentTimeMillis()
        if (now - gFbAt < (if (now - gNewAt < 120_000L) 8_000L else 20_000L)) return true
        gFbAt = now; gcRead(); return true
    }
    @Volatile private var gcPushAt = 0L        // soňky FCM chat setiri (0 — bu açylyşda entek gelmedi: öňki ýol hem işleýär)
    @Volatile private var gcMiss = 0           // gs/last-da FCM getirmedik setirler tapyldy (yzly-yzyna)
    @Volatile var gcBroken = false             // FCM chat setirlerini ýitirýär — öňki ýol (habar serweri); täze FCM setiri gelse yzyna
    @Volatile private var gcSnapFail = 0       // gs/last yzly-yzyna okalmady
    @Volatile var gcFullDue = true             // chat açyldy — gs/last doly okalsyn
    @Volatile private var gGapAt = 0L
    @Volatile private var gGapN = 0
    @Volatile private var gHideAt = 0L
    private val gSeq = Gc.Seq()
    /** Google ýoly bilen okalýarmy: sazlama bar, FCM belgisi alyndy, topic-e ýazyldy, bu açylyşda FCM-den iň az bir chat setiri geldi,
     *  setir ýitirmeýär, gs/last okalýar, çäk dolmady. Ýogsa öňki ýol (habar serweri) — FCM Türkmenistanda gelmese hem chat işleýär. */
    fun gcLive() = Gc.on() && Push.ready && Push.topicOn.isNotEmpty() && Push.topicOn == topicG() && gcPushAt > 0L && !gcBroken && gcSnapFail < 3 && !Gc.quota()
    private fun gGap() = synchronized(gLock) { gSeq.gap() }
    /** Boşluk gs/last-dan soň hem galsa (bot gs/last-y 10 sn-da bir ýazýar) — 3, 6, 12… 60 sn garaşyp gaýtadan. */
    private fun gGapWait() = minOf(60_000L, 3_000L shl minOf(gGapN, 5))

    /** FCM topic — programma ekranda bolsa ýazyl, 60 sn ekranda bolmasa çyk. */
    @Volatile private var gTopicTry = 0L
    private fun gcTopic(now: Long) {
        val tp = topicG() ?: return
        if (!Gc.on() || !Push.ready) return
        if (visible) gHideAt = 0L else if (gHideAt == 0L) gHideAt = now
        val want = visible || now - gHideAt < 60_000L
        if (want && Push.topicOn != tp) { if (now - gTopicTry > 30_000L) { gTopicTry = now; Push.topic(tp, true) } }   // jogap garaşylýar — her aýlawda gaýtalanmasyn
        else if (!want && Push.topicOn == tp) {
            Push.topic(tp, false); gTopicTry = 0L; gcPushAt = 0L   // ýazylmadyk wagtky setirler «ýitdi» hasaplanmasyn; yzyna gelende ilki öňki ýol
            synchronized(gLock) { gSeq.top = -1L; gSeq.pend.clear() }
        }
    }

    /** FCM-den: r — setir {id,time,message,sq}; diňe sq — uly setir (gs/last-dan okalýar). */
    fun gcPush(r: String?, sq: String?) {
        val now = System.currentTimeMillis()
        if (app == null || (!visible && gHideAt > 0 && now - gHideAt > 120_000L)) { runCatching { topicG()?.let { Push.topic(it, false) } }; return }   // fonda gelmesin (programma ýapyk — telefony oýarmasyn)
        val first = gcPushAt == 0L
        gcPushAt = now; gcMiss = 0; gcBroken = false
        val o = r?.let { runCatching { JSONObject(it) }.getOrNull() }
        val n = o?.optLong("sq", -1) ?: sq?.toLongOrNull() ?: -1L
        synchronized(gLock) {
            if (o != null) { gfsLoad(); globalRel2(listOf(o), cur = false) }
            if (n >= 0 && gSeq.got(n) && gGapAt == 0L) gGapAt = now
            if (!gSeq.gap()) { gGapAt = 0L; gGapN = 0 }
        }
        if (first) gcFullDue = true   // Google ýoluna geçildi — gs/last bilen sq hasaby başlasyn
        if (o == null || first || gGap()) kick()
    }

    /** gs/last. Doly (chat açylanda / boşlukda / sq öňe gitdi) ýa-da diňe sq (2 minutlyk barlag, az trafik).
     *  FCM ýitiren setirler 2 gezek yzly-yzyna tapylsa — öňki ýola geç. */
    private fun gcRead() {
        val full = gcFullDue || gGap()
        if (!full) {
            val q = Gc.snapSq()
            if (q != null) { gcSnapFail = 0; if (q <= synchronized(gLock) { gSeq.top }) return }   // täze zat ýok
        }
        val s = Gc.snap()
        if (s == null) { gcSnapFail++; return }
        gcSnapFail = 0; gcFullDue = false
        val l = s.optJSONArray("l") ?: JSONArray()
        synchronized(gLock) {
            gfsLoad()
            val top0 = gSeq.top; val known = top0 >= 0
            val miss = Gc.missed(l, top0, gSeq.pend, System.currentTimeMillis() / 1000)
            val rows = ArrayList<JSONObject>()
            for (i in 0 until l.length()) l.optJSONObject(i)?.let { rows.add(it) }
            gSeq.snap(s.optLong("sq"))
            if (gSeq.gap()) { gGapN++; gGapAt = System.currentTimeMillis() } else { gGapAt = 0L; gGapN = 0 }
            globalRel2(rows, cur = false)
            val d = s.optJSONArray("d")   // pozulanlar (uzak ýok bolan telefon üçin)
            if (d != null && d.length() > 0) {
                val gone = (0 until d.length()).mapTo(HashSet()) { d.optString(it) }
                if (gfs.removeAll { it.optString("id") in gone }) { gfsSave(); events.add(JSONObject().put("k", "g").put("list", JSONArray(gfs.toList())).put("del", d)) }
            }
            if (known && miss > 0 && System.currentTimeMillis() - gcPushAt > 60_000L) { if (++gcMiss >= 2) gcBroken = true } else if (miss == 0) gcMiss = 0
        }
    }

    private fun global() {
        if (gcLive()) { gcRead(); return }   // 13.12.2026
        if (relOn() && globalRel()) return
        // 13.12.2026: baza ýetip bolmaýar (TM-de VPN-siz «ConnectException») we FCM entek setir getirmedi — chat Google gs/last-dan
        // (öň bu ýagdaýda hiç ýerden okalmaýardy: habar Google bilen gidýärdi, ýöne ⏳ galýardy, chat täzelenmeýärdi). 8 sn-da 1 okalyş (diňe sq).
        if (gcFallback()) return
        synchronized(gLock) { if (Fs.on()) { globalFs(); return } }
        // 1.47.56: VPS bar, diňe birnäçe sekunt jogap bermedi — köne «12 sagat» ýoly saklanan chaty boş / ýarym sanaw bilen çalyşýardy
        // (VPN açyp-ýapanda «Entek habar ýok», gutular reňkini ýitirýärdi). VPS bar bolsa garaşylýar.
        if (Sub.relay.isNotEmpty()) return
        val tp = topicG() ?: return
        val list = poll(tp, "12h") ?: return
        val arr = JSONArray(); val del = JSONArray()
        for (m in list) {
            val o = dec(m.optString("message"))?.let { runCatching { JSONObject(it) }.getOrNull() } ?: continue
            if (o.has("del")) { del.put(o.optString("del")); continue }
            arr.put(JSONObject().put("id", m.optString("id")).put("time", m.optLong("time")).put("i", o.optString("i"))
                .put("n", o.optString("n")).put("t", o.optString("t")))
        }
        events.add(JSONObject().put("k", "g").put("list", arr).put("del", del))
    }
}
