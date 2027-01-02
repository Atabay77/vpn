package tm.yol.vpn

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

object N {
    init { System.loadLibrary("yolsec") }
    @JvmStatic external fun u(): String
    /** 1.47.16: #tvy sanawyny açýar — açar programmanyň gol şahadatnamasyna bagly (mod açyp bilmeýär). */
    @JvmStatic external fun d(ctx: Context?, salt: String, mask: String, blob: String): ByteArray?
    /** 1.47.16: gorag ýagdaýy ("faýl8.pm8.flags") — bot modlary tanamak üçin. */
    @JvmStatic external fun s(ctx: Context?): String
}

/** Abonelikteki bir sunucu. uri yalnız bellekte ve şifreli önbellekte durur, ekranda gösterilmez. */
data class Server(val flag: String, val country: String, val title: String, val proto: String, val uri: String,
                  val game: Boolean = false, val ru: Boolean = false) {
    /** Seçimi hatırlamak için: abonelik karışsa da aynı sunucu aynı kalır. */
    /** 28.12.2026: bir gezek hasaplanýar — öň her soralanda salgy täzeden çözülýärdi (sanaw ekrana berlende serwer × ms gezek), sanaw gelende ekran doňýardy (/donma «srv»). */
    val key: String by lazy(LazyThreadSafetyMode.PUBLICATION) { flag + "|" + hp.ifEmpty { title } }
    /** 1.43: «host:port» — mugt serwerleriň sanawy (#tvfree) bilen deňeşdirilýär. */
    val hp: String by lazy(LazyThreadSafetyMode.PUBLICATION) { runCatching { Cfg.link(uri).let { "${it.host}:${it.port}" } }.getOrDefault("") }
}

object Sub {
    @Volatile var list: List<Server> = emptyList()
    /** 1.47.13: bagly serwer täze sanawda ýok bolsa-da (bot aýyrdy) birikme gutarýança sanawda galýar — ekranda başga serwer görünmesin. */
    private fun keepActive(l: List<Server>): List<Server> {
        val a = State.active ?: return l
        return if ((State.now == State.ON || State.now == State.WAIT) && l.none { it.key == a.key }) l + a else l
    }
    @Volatile var keys: Map<String, Long> = emptyMap()                 // key özeti → bitiş (sn, 0 = süresiz)
    @Volatile var upd: Map<String, Pair<String, String>> = emptyMap()  // "64"/"32"/"all" → (sürüm, Drive dosyası)
    @Volatile var ad: Pair<String, String>? = null                     // reklam: (resim Drive dosyası, link)
    @Volatile var okAt = 0L                                            // son başarılı güncelleme
    @Volatile var kdev: Map<String, String> = emptyMap()               // key özeti → baglanan telefon(lar), otur bilen
    @Volatile var newsFs: List<Triple<String, Long, String>>? = null   // Firestore-dan (n/list) — täzeräk, abuna faýlyndakydan öň
    @Volatile var osel = false   // 1.47.30: eýesi hem Premium satyjy (#tvosel)
    @Volatile var gp = false     // 1.47.31: Global chat bot arkaly (#tvgp)
    @Volatile var tg = "https://t.me/TurkmenVPN_Channel"   // 1.47.31: baş sahypadaky Telegram nyşany (#tvtg)
    @Volatile var rt = ""        // 1.47.31: programmanyň bahasy we saýlanan teswirler (#tvrt, JSON)
    @Volatile var pbuy = ""      // 1.47.31: Premium alanlaryň profilleri (1.47.41: #tvpq, JSON)
    @Volatile var autoSw = false   // 1.47.47: birikip durka serwer işlemese başga serwere özi geçmek — bot: /otogecis (#tvasw), adaty öçük
    @Volatile var updSite = false   // 1.47.43: täze wersiýa saýtdan (brauzerde) — bot: /tazelenme site (#tvupm)
    @Volatile var site = "https://da.gd/tmvpn2"   // 1.47.38: turkmenvpn.ru ýapyldy; 1.47.27: täze wersiýa ýüklenýän sahypa (#tvsite — bloklansa bot çalşýar)
    @Volatile var ubans: Set<String> = emptySet()                      // doly gadagan edilenler (diňe VPN, 20 min)
    @Volatile var pp: List<Int> = emptyList()   // 1.47.94: #tvpp — Premium bahalary: täze (hepde aý ýyl) + köne (hepde aý ýyl); /indirim
    @Volatile var gOff = false                   // 02.01.2027: #tvgoff — Global chat wagtlaýynça öçük (bot: 💬 Chat)
    @Volatile var pgs: Set<String> = emptySet()  // 02.01.2027: #tvpgp — iň köp oýnalýan mugt PUBG serwerleri Premium-yň PUBG-sinde hem (diňe Premium zarpynda gelýär)
    @Volatile var pin = ""   // 1.46.4: Global chatda berkidilen habar (JSON: id, n, t)
    @Volatile var roles: Map<String, Pair<String, String>> = emptyMap()   // telefon → (o = owner / a = admin, nik)
    @Volatile var sct: Map<String, String> = emptyMap()   // 1.47.53: satyjy → {"tg","imo","link"} (JSON) — «Satyja ýaz» platformalary
    @Volatile var trOn = false; @Volatile var trMin = 20; @Volatile var trH = 48   // 1.47.57: herkes üçin synag Premium (#tvtr: açyk minut sagat)
    @Volatile var trUsed: Map<String, Long> = emptyMap()   // 1.47.57: telefon (ilkinji 8 harp) → soňky synag (sn) (#tvtu) — programmany täzeden gurnasa-da hak bilinýär
    @Volatile var kn: Map<String, Int> = emptyMap()                    // key özeti → näçe telefon ulanyp biler (1.16)
    @Volatile var news: List<Triple<String, Long, String>> = emptyList() // (kimlik, wagt, JSON {t,x}) — botdan habarlar
    @Volatile var inApp = 0                                             // 1.49.3: programmanyň içinde näçe adam (VPN öçük hem)
    // 1.49.5: iki san hem diňe janly habardan (Msg.onlineNow) — sanaw faýlyndaky #tvon / #tvin sagatlap köne bolup biler (programma täzeden açylanda 300 → 80 görünýärdi)
    @Volatile var online = 0                                            // häzir VPN-de näçe adam (bot hasaplaýar)
    @Volatile var fcmApp = ""                                           // 1.38: FCM programma kimligi (#tvfcm:)
    @Volatile var fast = false                                          // 1.34: çalt rejim (Firestore tölegli): hemme zat Firestore-da, ýygy barlag
    @Volatile var sess = 60                                             // 1.32: mugt birikme wagty, minut (0 = wagtsyz) — eýesi admin panelinden
    @Volatile var ai = false                                            // botda AI kömekçi açyk
    @Volatile var bans: Set<String> = emptySet()                        // Global chat-da gadagan edilen telefonlar
    @Volatile var relay = ""                                            // öz habar serweri (VPS); boş bolsa ntfy.sh
    @Volatile var fsProj = ""; @Volatile var fsKey = ""; @Volatile var fsDb = "(default)"                 // Google Firestore (VPN-siz açylýar)
    @Volatile var fsBase = ""                                           // 1.41: Firestore ýerine öz VPS (#tvdb) — Google ulanylmaýar
    @Volatile var rels: List<String> = emptyList(); @Volatile var relSid = ""   // 13.12.2026: VPN-siz köpriler (#tvrels: SID url…) — biri bloklansa telefon özi barlap indikä geçýär (Bridge.kt)
    @Volatile var relPick = ""                                          // telefonyň özi saýlan (işleýän) köprüsi — sanawda bolsa botuň esasy salgysyndan öň
    @Volatile var gcProj = ""; @Volatile var gcKey = ""; @Volatile var gcApp = ""; @Volatile var gcDb = "(default)"   // 13.12.2026: Global chat Google-da (#tvgc: taslama açar app) — Gc.kt
    @Volatile var free: Set<String> = emptySet()
    @Volatile var top: List<String> = emptyList()                       // 1.47.78: iň köp ulanylýan mugt kodlar (#tvtop, host:port) — «Awtomatik» şolaryň birine birikýär
    @Volatile var shaky: Set<String> = emptySet()                       // 1.50.10: ping-i çalt, ýöne köp telefonda birikenden 1–3 minut soň kesilýän serwerler (#tvred) — başga işleýän bar bolsa «Awtomatik» saýlamaýar
    @Volatile var play: List<String> = emptyList()                      // 1.50.0: adamlaryň uzak PUBG oýnaýan serwerleri (#tvpl, iň gowusy öňde)
    @Volatile var avg: Map<String, Long> = emptyMap()                   // 1.48.12: ortaça ms (#tvms, host:port=ms) — sanaw bilen ýatda galýar (State.avgOf)
    @Volatile var both: Set<String> = emptySet()                        // 1.47.2: kanal kodlary (#tvboth) — mugt hem bolsa Premium-da hem görünýär
    @Volatile var pkeys: Set<String>? = null                            // 1.43.4: Premium açarlar (#tvkp); null — köne bot (hemme açar Premium)                        // 1.43: mugt serwerler (host:port); boş bolsa — hemmesi mugt (köne bot)

    private fun body(text: String) = text.trim().let { t ->
        if (t.contains("://") || t.startsWith("#")) t else runCatching {
            String(android.util.Base64.decode(t, android.util.Base64.DEFAULT), Charsets.UTF_8)
        }.getOrDefault(t)
    }

    /** Botun yazdığı gizli satırlar: «#tvk: özet bitiş» ve «#tvu64: sürüm dosya». */
    fun meta(text: String) {
        val k = HashMap<String, Long>(); val u = HashMap<String, Pair<String, String>>(); var a: Pair<String, String>? = null
        val kd = HashMap<String, String>(); val kn2 = HashMap<String, Int>(); val rl = HashMap<String, Pair<String, String>>(); val sc = HashMap<String, String>(); val ub = HashSet<String>(); val nw = ArrayList<Triple<String, Long, String>>(); var se = 60; var fa = false; var fc = ""; var aiOn = false; val bn = HashSet<String>(); var rel = ""; val rl3 = ArrayList<String>(); var rsid = ""; var fp = ""; var fk = ""; var fd = "(default)"; var fb = ""; var gc3 = Triple("", "", ""); var gcd = "(default)"; val fr = HashSet<String>(); val bo = HashSet<String>(); val tp = ArrayList<String>(); var pk: HashSet<String>? = null; var pn = ""
        var pp2: List<Int> = emptyList(); var go2 = false; val ps2 = HashSet<String>(); val av = HashMap<String, Long>(); val pl2 = LinkedHashSet<String>(); val sk2 = HashSet<String>()
        var os2 = false; var gp2 = false; var rt2 = ""; var pb2 = ""; var um2 = false; var as2 = false; var tr2 = Triple(false, 20, 48); val tu2 = HashMap<String, Long>()
        for (l in body(text).lineSequence()) {
            val p = l.trim().split(Regex("\\s+"))
            if (p.size >= 3 && p[0] == "#tvk:") p[2].toLongOrNull()?.let { k[p[1]] = it; if (p.size >= 4 && p[3] != "-") kd[p[1]] = p[3]; if (p.size >= 5) p[4].toIntOrNull()?.let { n -> kn2[p[1]] = n } }
            if (p.size >= 4 && p[0] == "#tvn:") runCatching {
                nw.add(Triple(p[1], p[2].toLong(), String(android.util.Base64.decode(p[3], android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING), Charsets.UTF_8)))
            }
            if (p.size >= 2 && p[0] == "#tvkp:") pk = HashSet(p[1].split(',').filter { it.length >= 8 })
            if (p.size >= 7 && p[0] == "#tvpp:") p.subList(1, 7).map { it.toIntOrNull() ?: -1 }.takeIf { l -> l.all { it in 1..100000 } }?.let { pp2 = it }
            if (p.size >= 2 && p[0] == "#tvgoff:") go2 = p[1] == "1"
            if (p.size >= 2 && p[0] == "#tvpgp:") ps2.addAll(p[1].split(',').map { it.trim() }.filter { it.contains(':') })
            if (p.size >= 2 && p[0] == "#tvosel:") os2 = p[1] == "1"
            if (p.size >= 2 && p[0] == "#tvgp:") gp2 = p[1] == "1"
            if (p.size >= 2 && p[0] == "#tvtg:" && Regex("^https://(t\\.me|telegram\\.me)/[A-Za-z0-9_+/\\-]{3,64}$").matches(p[1])) tg = p[1]
            if (p.size >= 2 && p[0] == "#tvrt:") rt2 = runCatching { String(android.util.Base64.decode(p[1], android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING), Charsets.UTF_8) }.getOrDefault("")
            if (p.size >= 2 && p[0] == "#tvpq:") pb2 = runCatching { String(android.util.Base64.decode(p[1], android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING), Charsets.UTF_8) }.getOrDefault("")   // 1.47.41: «#tvpb» Premium zarpy bilen çaknyşýardy — Premium alanlar boş görünýärdi
            if (p.size >= 4 && p[0] == "#tvtr:") tr2 = Triple(p[1] == "1", p[2].toIntOrNull()?.coerceIn(5, 240) ?: 20, p[3].toIntOrNull()?.coerceIn(1, 720) ?: 48)
            if (p.size >= 2 && p[0] == "#tvtu:") p[1].split(',').forEach { x -> x.split(':').takeIf { it.size == 2 }?.let { (d, t) -> t.toLongOrNull()?.let { tu2[d] = it } } }
            if (p.size >= 2 && p[0] == "#tvupm:") um2 = p[1] == "site"
            if (p.size >= 2 && p[0] == "#tvasw:") as2 = p[1] == "1"
            if (p.size >= 2 && p[0] == "#tvsite:" && Regex("^https?://[\\w.\\-]+(:\\d+)?(/[\\w./\\-]*)?$").matches(p[1])) site = p[1]   // 1.47.27: ýükleme sahypasy (botdan)
            if (p.size >= 2 && p[0] == "#tvtop:") p[1].split(',').map { it.trim() }.filter { it.contains(':') && it !in tp }.let { tp.addAll(it) }
            if (p.size >= 2 && p[0] == "#tvred:") sk2.addAll(p[1].split(',').map { it.trim() }.filter { it.contains(':') })
            if (p.size >= 2 && p[0] == "#tvpl:") pl2.addAll(p[1].split(',').map { it.trim() }.filter { it.contains(':') })
            if (p.size >= 2 && p[0] == "#tvms:") p[1].split(',').forEach { x -> x.substringAfterLast('=').toLongOrNull()?.takeIf { it > 0 }?.let { av[x.substringBeforeLast('=')] = it } }
            if (p.size >= 2 && p[0] == "#tvboth:") bo.addAll(p[1].split(',').map { it.trim() }.filter { it.contains(':') })
            if (p.size >= 2 && p[0] == "#tvfree:") fr.addAll(p[1].split(',').map { it.trim() }.filter { it.contains(':') })
            if (p.size >= 3 && p[0] == "#tvrole:" && Regex("^[0-9a-f]{12}$").matches(p[1]) && p[2] in setOf("o", "a", "s"))   // 1.43: s — Premium satyjy
                rl[p[1]] = p[2] to runCatching { String(android.util.Base64.decode(p.getOrElse(3) { "" }, android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING), Charsets.UTF_8).take(32) }.getOrDefault("")
            if (p.size >= 3 && p[0] == "#tvsc:" && Regex("^[0-9a-f]{12}$").matches(p[1]))   // 1.47.53
                runCatching { sc[p[1]] = org.json.JSONObject(String(android.util.Base64.decode(p[2], android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING), Charsets.UTF_8)).toString() }
            if (p.size >= 2 && p[0] == "#tvpin:") pn = runCatching { String(android.util.Base64.decode(p[1], android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING), Charsets.UTF_8) }.getOrDefault("")   // 1.46.4: chatda berkidilen habar
            if (p.size >= 2 && p[0] == "#tvuban:") ub.addAll(p[1].split(',').filter { it.isNotBlank() })
            if (p.size >= 2 && p[0] == "#tvai:") aiOn = p[1] == "1"
            if (p.size >= 2 && p[0] == "#tvfast:") fa = p[1] == "1"
            if (p.size >= 2 && p[0] == "#tvfcm:" && Regex("^1:\\d{6,20}:android:[0-9a-f]{8,40}$").matches(p[1])) fc = p[1]
            if (p.size >= 2 && p[0] == "#tvsess:") p[1].toIntOrNull()?.let { if (it == 0 || it in 15..1440) se = it }
            if (p.size >= 2 && p[0] == "#tvban:") bn.addAll(p[1].split(',').filter { it.isNotBlank() })
            if (p.size >= 3 && p[0] == "#tvfs:" && Regex("^[a-z0-9\\-]{4,40}$").matches(p[1]) && Regex("^AIza[\\w\\-]{30,}$").matches(p[2])) { fp = p[1]; fk = p[2]; if (p.size >= 4 && Regex("^[a-z0-9\\-()]{1,63}$").matches(p[3])) fd = p[3] }
            if (p.size >= 2 && p[0] == "#tvrel:" && Regex("^https?://[\\w.:\\-]+/?$").matches(p[1])) rel = p[1].trimEnd('/')
            if (p.size >= 4 && p[0] == "#tvgc:" && Regex("^[a-z0-9\\-]{4,40}$").matches(p[1]) && Regex("^AIza[\\w\\-]{30,}$").matches(p[2]) && Regex("^1:\\d{6,20}:android:[0-9a-f]{8,40}$").matches(p[3])) { gc3 = Triple(p[1], p[2], p[3]); if (p.size >= 5 && Regex("^[a-z0-9\\-()]{1,63}$").matches(p[4])) gcd = p[4] }
            if (p.size >= 3 && p[0] == "#tvrels:" && Regex("^\\w{4,40}$").matches(p[1])) { rsid = p[1]; rl3.clear(); rl3.addAll(p.drop(2).filter { Regex("^https://[\\w.:\\-]+/?$").matches(it) }.map { it.trimEnd('/') }.distinct().take(12)) }
            if (p.size >= 2 && p[0] == "#tvdb:" && Regex("^https?://[\\w.:\\-]+/?$").matches(p[1])) fb = p[1].trimEnd('/')
            if (p.size >= 3 && p[0].startsWith("#tvu") && p[0].endsWith(":")) u[p[0].removePrefix("#tvu").removeSuffix(":")] = p[1] to p[2]
            if (p.size >= 2 && p[0] == "#tvad:") a = p[1] to Cfg.dec(p.getOrElse(2) { "" })
        }
        Bridge.choose(rel, rl3, relPick).takeIf { it != rel }?.let { pk2 -> if (fb == rel) fb = pk2; rel = pk2 }   // 13.12.2026: telefonyň barlap saýlan köprüsi
        rels = rl3; relSid = rsid
        trOn = tr2.first; trMin = tr2.second; trH = tr2.third; trUsed = tu2
        pp = pp2; gOff = go2; pgs = ps2; avg = av; play = pl2.toList(); shaky = sk2
        osel = os2; gp = gp2; rt = rt2; pbuy = pb2; updSite = um2; autoSw = as2
        keys = k; upd = u; ad = a; kdev = kd; kn = kn2; roles = rl; sct = sc; ubans = ub; news = newsFs ?: nw; sess = se; fast = fa; fcmApp = fc; ai = aiOn; bans = bn; relay = rel; fsProj = fp; fsKey = fk; fsDb = fd; fsBase = fb; gcProj = gc3.first; gcKey = gc3.second; gcApp = gc3.third; gcDb = gcd; free = fr; top = tp; both = bo; pkeys = pk; pin = pn
    }

    /** Abonelik metnini sunucu listesine çevirir (desteklenmeyen satırlar atlanır). */
    @Volatile var needUpd = false   // 1.47: bot diňe has täze wersiýa rugsat berýär (#tvx) — sanaw ýok, täzelemeli
    private fun bsha(s: String) = java.security.MessageDigest.getInstance("SHA-256").digest(s.toByteArray(Charsets.UTF_8))
    private fun bhex(b: ByteArray) = b.joinToString("") { "%02x".format(it) }
    private fun bhmac(k: ByteArray, d: ByteArray) = javax.crypto.Mac.getInstance("HmacSHA256").run { init(javax.crypto.spec.SecretKeySpec(k, "HmacSHA256")); doFinal(d) }
    private fun b64u(s: String) = android.util.Base64.decode(s, android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING or android.util.Base64.NO_WRAP)
    private fun normKey(k: String) = k.uppercase().filter { it.isLetterOrDigit() }.chunked(4).joinToString("-")

    /** 1.47.16: Premium zarpyny (#tvpk/#tvpb) açary / eýe açar sözi bilen açýar — açyp bolmasa kilitli at. */
    private fun openPrem(creds: List<Pair<String, String>>, pk: String, pb: String): String? {
        val sp = pk.trim().split(Regex("\\s+")); if (sp.isEmpty()) return null
        val ks = sp[0]; val wraps = if (sp.size > 1) sp[1] else "-"
        for ((p, c) in creds) {
            val id = bhex(bhmac(bsha(p + "i|" + c), ks.toByteArray())).substring(0, 12)
            for (w in wraps.split(",")) {
                val dot = w.indexOf('.'); if (dot < 0 || w.substring(0, dot) != id) continue
                val wb = runCatching { b64u(w.substring(dot + 1)) }.getOrNull() ?: continue
                if (wb.size < 32) continue
                val unk = bhmac(bsha(p + "w|" + c), ks.toByteArray())
                val ck = ByteArray(32) { (wb[it].toInt() xor unk[it].toInt()).toByte() }
                Msg.decK(bhex(ck), pb)?.let { return it }
            }
        }
        return null
    }

    /** #tvy-niň içindäki Premium zarpyny hakyky kodlara (açar bolsa) ýa kilitli atlara öwürýär. */
    private fun expandPrem(dec: String): String {
        val lines = dec.lineSequence().map { it.trim() }.toList()
        val pv = lines.firstOrNull { it.startsWith("#tvpv:") }?.substringAfter(" ")?.trim() ?: return dec
        val pk = lines.firstOrNull { it.startsWith("#tvpk:") }?.substringAfter("#tvpk:")?.trim()
        val pb = lines.firstOrNull { it.startsWith("#tvpb:") }?.substringAfter(" ")?.trim()
        val ctx = State.app
        if (pk != null && pb != null && ctx != null) {
            val creds = ArrayList<Pair<String, String>>()
            Lic.saved(ctx)?.let { creds.add("tvp" to normKey(it)) }
            if (roles[Msg.dev(ctx)]?.first == "o") Msg.admPw(ctx)?.let { creds.add("tva" to it.replace(Regex("\\s+"), "").uppercase()) }
            if (creds.isNotEmpty()) openPrem(creds, pk, pb)?.let { return dec + "\n" + it }
        }
        val sb = StringBuilder(dec)
        runCatching {
            val arr = org.json.JSONArray(String(b64u(pv), Charsets.UTF_8))
            for (i in 0 until arr.length()) {
                val e = arr.getJSONArray(i); val scheme = e.getString(0).ifEmpty { "vless" }
                sb.append("\n").append(scheme).append("://x@10.255.255.255:").append(900 + i).append("#").append(e.getString(1))
            }
        }
        return sb.toString()
    }

    /** 1.47.16: #tvy (gol şahadatnamasyna bagly) ýa köne #tvx şifrini açyp düz sanawa öwürýär. */
    fun decode(text: String): String {
        val raw = body(text); val lines = raw.lines()
        fun outer() = lines.filterNot { val t = it.trim(); t.startsWith("#tvy:") || t.startsWith("#tvx:") }.joinToString("\n")
        fun outerMeta() = lines.filter { val t = it.trim(); t.startsWith("#") && !t.startsWith("#tvy:") && !t.startsWith("#tvx:") }.joinToString("\n")   // 1.47.17: köne programmalar üçin «Täze wersiýany gurnaň» setiri görünmesin
        val own = State.app?.let { Msg.ver(it) } ?: "0"
        val yl = lines.firstOrNull { it.trim().startsWith("#tvy:") }?.trim()
        val xl = lines.firstOrNull { it.trim().startsWith("#tvx:") }?.trim()
        if (yl != null) {
            val p = yl.split(Regex("\\s+"))
            if (p.size >= 5 && (own == "0" || !Upd.newer(p[1], own))) {
                val dec = runCatching { N.d(State.app, p[2], p[3], p[4]) }.getOrNull()?.let { String(it, Charsets.UTF_8) }
                if (dec != null) { needUpd = false; return outerMeta() + "\n" + expandPrem(dec) }
            }
        }
        if (xl != null) {
            val p = xl.split(Regex("\\s+"))
            if (p.size >= 3 && (own == "0" || !Upd.newer(p[1], own))) {
                val dec = Msg.dec(p[2])
                if (dec != null) { needUpd = false; return outerMeta() + "\n" + dec }
            }
        }
        if (yl != null || xl != null) { needUpd = true; return outer() }
        return raw
    }

    fun parse(text: String): List<Server> {
        val body = body(text)
        return body.lineSequence().map { it.trim() }
            .filter { it.isNotEmpty() && !it.startsWith("#") }
            .mapNotNull { line ->
                val scheme = line.substringBefore("://").lowercase()
                val proto = when (scheme) {
                    "hysteria2", "hy2" -> "Hysteria"
                    "ss" -> "Shadowsocks"
                    "vless" -> "VLESS"
                    else -> return@mapNotNull null
                }
                val name = Cfg.dec(line.substringAfter('#', ""))
                val (flag, country, title) = splitName(name)
                // 1.47: Özbegistan / Gazagystan serwerleri hem PUBG (öz baýdagy bilen)
                val game = name.contains("🎮") || flag == "🇺🇿" || flag == "🇰🇿" || Regex("pubg|gaming|oýun|game|uzbek|kazak|kazakh", RegexOption.IGNORE_CASE).containsMatchIn(name)
                val ru = flag == "🇷🇺" || country.equals("Russia", true) || country.equals("Rossiýa", true)   // 1.47.42: PUBG ähli ýurtlar — «ru» diňe hakyky Russiýa
                if (game) Server(flag.ifEmpty { "🇷🇺" }, country.ifEmpty { "Russia" }, title, proto, line, true, ru || flag.isEmpty())
                else Server(flag, country, title, proto, line, false, ru)
            }.toList().numbered()
    }

    /** Aynı adlı sunucular ayırt edilsin: ikincisine «2», üçüncüsüne «3»… */
    private fun List<Server>.numbered(): List<Server> {
        val seen = HashMap<String, Int>()
        return map { s ->
            val k = s.flag + s.country + s.title
            val n = (seen[k] ?: 0) + 1
            seen[k] = n
            if (n == 1) s else s.copy(title = (s.title.ifEmpty { s.country }) + " $n")
        }
    }

    /** "🇳🇱 Netherlands · 🧡 Orange Express" → (🇳🇱, Netherlands, Orange Express) */
    fun splitName(name: String): Triple<String, String, String> {
        val a = name.substringBefore(" · ").trim()
        val b = if (name.contains(" · ")) name.substringAfter(" · ").trim() else ""
        var i = 0
        val sb = StringBuilder()
        while (i < a.length) {
            val cp = a.codePointAt(i)
            if (cp !in 0x1F1E6..0x1F1FF) break
            sb.appendCodePoint(cp); i += Character.charCount(cp)
        }
        val flag = if (sb.isEmpty()) "🌐" else sb.toString()
        val country = a.substring(i).trim().ifEmpty { a }
        return Triple(flag, country, stripLead(b))
    }

    private fun stripLead(s: String): String {
        var i = 0
        while (i < s.length) {
            val cp = s.codePointAt(i)
            if (Character.isLetterOrDigit(cp)) break
            i += Character.charCount(cp)
        }
        return s.substring(i).trim()
    }

    /** Aboneliği indirir; başarılıysa şifreli önbelleğe yazar. Hata olursa önbellek kullanılır. */
    @Volatile private var vpsBadUntil = 0L
    /** 1.45.3: sanaw ilki öz VPS-den (bot n/sub ýazýar — Türkmenistanda VPN-siz çalt); işlemese Google Drive-dan; ikisi hem bolmasa — ýatdaky sanaw. */
    private fun fromVps(ctx: Context, timeoutMs: Int, anyAge: Boolean = false): Boolean {
        if (!Fs.vps() || (!anyAge && System.currentTimeMillis() < vpsBadUntil)) return false
        val g = runCatching { Fs.get("n/sub", minOf(timeoutMs, 4000)) }.getOrNull()
        val at = g?.second?.takeIf { it.length >= 19 }?.let { ts -> runCatching { java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", java.util.Locale.US)
            .apply { timeZone = java.util.TimeZone.getTimeZone("UTC") }.parse(ts.take(19))?.time }.getOrNull() } ?: 0L
        // bot her 30 minutda täzeden ýazýar — 3 sagatdan köne bolsa (bot VPS-e ýazyp bilmeýär) Drive-dan alynýar
        val t = if (!anyAge && System.currentTimeMillis() - at > 3 * 3600_000L) null else g?.first?.let { Msg.dec(it) ?: it }   // diňe bot ýazyp bilýär (n/); şifrsiz hem kabul
        val exp = t?.let { decode(it) }
        val l = exp?.let { parse(it) }.orEmpty()
        if (exp == null || l.isEmpty()) { vpsBadUntil = System.currentTimeMillis() + 120_000L; return false }
        meta(exp); list = keepActive(l); okAt = System.currentTimeMillis(); src = "vps"
        runCatching { Box.write(ctx, t) }
        return true
    }
    @Volatile var src = ""   // soňky sanaw nireden: "vps" / "drive"
    /** 25.12.2026 («0 serwer» — köne telefonlar): sanaw näme üçin gelmedi — ekranda görünýär, sanaw gelenden soň bota gidýär (/sifir). Boş — ýalňyş ýok. */
    @Volatile var why = ""
    /** NET — internet / birikme, WAGT — telefonyň senesi, TLS — şahadatnama, LIB — ýerli kitaphana ýüklenmedi, galany — ady. */
    fun whyOf(e: Throwable): String {
        val l = generateSequence(e) { it.cause }.take(8).toList()
        return when {
            l.any { it is LinkageError } -> "LIB"
            l.any { it is java.security.cert.CertificateNotYetValidException || it is java.security.cert.CertificateExpiredException } -> "WAGT"
            l.any { it is javax.net.ssl.SSLException || it is java.security.cert.CertificateException } -> if (l.any { it is java.net.SocketException || it is java.net.SocketTimeoutException || it is java.io.EOFException }) "NET" else "TLS"
            l.any { it is java.io.IOException } -> "NET"
            else -> e.javaClass.simpleName.take(24)
        }
    }
    /** Fon hyzmatlary (FCM, WorkManager) ekransyz başlaýar — State.app boş bolsa #tvy açylmaýar we native bölek nädogry ýagdaýda galýardy. */
    private fun ctxSet(ctx: Context) { if (State.app == null) State.app = ctx.applicationContext }

    fun refresh(ctx: Context, timeoutMs: Int = 8000): Boolean {
        ctxSet(ctx); pickLoad(ctx)
        if (fromVps(ctx, timeoutMs)) { why = ""; return true }
        val ok = runCatching {
            val c = URL(N.u()).openConnection() as HttpURLConnection
            c.connectTimeout = timeoutMs; c.readTimeout = timeoutMs
            c.instanceFollowRedirects = true
            try {
                if (c.responseCode != 200) { why = "HTTP " + c.responseCode; return@runCatching false }
                val t = c.inputStream.use { it.readBytes() }.toString(Charsets.UTF_8)
                val exp = decode(t)
                val l = parse(exp)
                meta(exp)   // key / sürüm / reklam satırları sunucu olmasa da okunur
                if (l.isEmpty()) { why = if (needUpd) "SYR " + runCatching { N.s(ctx.applicationContext) }.getOrDefault("?") else "BOS"; return@runCatching false }
                list = keepActive(l); okAt = System.currentTimeMillis(); src = "drive"; why = ""
                Box.write(ctx, t)
                true
            } finally { c.disconnect() }
        }.getOrElse { why = whyOf(it); false }
        if (!ok && list.isEmpty()) load(ctx)
        // 1.47.94: S9+ «0 serwer» — öň seed diňe fsBase boş bolsa synanyşylýardy; köne/ölen fsBase galan telefonda sanaw hiç haçan gelmeýärdi
        if (!ok && list.isEmpty()) { val prev = fsBase; if (fromSeed(ctx, timeoutMs)) { why = ""; return true }; if (fsBase.isEmpty()) fsBase = prev }
        return ok
    }

    /** 1.47.31: täze gurnalan programma (ýatda sanaw ýok) Google-dan alyp bilmese — programmada ýazylan öňdäki VPS-den (n/sub).
     *  Öň diňe Google Drive bardy: käbir telefonlarda (ýa-da Google ýapylsa) täze ulanyjyda «0 serwer» galýardy. */
    private val SEEDS = listOf("http://23.95.197.251:8090")   // 1.47.32: baza (13.12.2026-dan Türkmenistanda ýapyk — diňe iň soňky synanyşyk)
    /** 25.12.2026: Google ýapyk bolsa täze gurnalan programma hiç ýerden sanaw alyp bilmeýärdi (http salgylar Türkmenistanda ýapyk). Bot işleýän köprüleriň
     *  salgysyny GitLab-a (Türkmenistanda VPN-siz açyk) şifrli ýazýar — programma şondan köprini tapyp, sanawy köpriden alýar. */
    private const val SEED_GL = "https://gitlab.com/tmvpn-p3fsf/app/-/raw/main/seed.txt"
    fun seedUrls(t: String?): List<String> = t?.lineSequence()?.map { it.trim() }?.firstOrNull { it.startsWith("#tvrels:") }?.split(Regex("\\s+"))?.drop(2)
        ?.filter { Regex("^https://[\\w.:\\-]+/?$").matches(it) }?.map { it.trimEnd('/') }?.distinct()?.take(6).orEmpty()
    private fun seedGl(timeoutMs: Int): List<String> = runCatching {
        val c = URL(SEED_GL).openConnection() as HttpURLConnection
        c.connectTimeout = timeoutMs; c.readTimeout = timeoutMs
        try { if (c.responseCode == 200) seedUrls(Msg.dec(c.inputStream.use { it.readBytes() }.toString(Charsets.UTF_8).trim())) else emptyList() } finally { c.disconnect() }
    }.getOrDefault(emptyList())
    private fun fromSeed(ctx: Context, timeoutMs: Int): Boolean {
        for (seed in seedGl(maxOf(timeoutMs, 8000)) + SEEDS) {
            fsBase = seed
            val ok = runCatching { fromVps(ctx, maxOf(timeoutMs, 8000), anyAge = true) }.getOrDefault(false)
            if (ok) { if (fsBase.isEmpty()) fsBase = seed; return true }
            fsBase = ""
        }
        return false
    }

    /** Aynı Drive anahtarıyla başka bir dosyanın linki (güncelleme APK'sı için). */
    fun fileUrl(fid: String) = N.u().replace(Regex("/files/[\\w-]+"), "/files/$fid")

    fun pickLoad(ctx: Context) { if (relPick.isEmpty()) relPick = ctx.getSharedPreferences("msg", 0).getString("relPick", "") ?: "" }
    fun load(ctx: Context) {
        if (list.isNotEmpty()) return
        ctxSet(ctx); pickLoad(ctx)
        Box.read(ctx)?.let { val exp = decode(it); list = parse(exp); meta(exp) }
    }

    /** 1.47.16: açar / admin girişinden soň Premium-y ýatdaky sanawdan derrew açmak (tor garaşmazdan). */
    fun recheck(ctx: Context) {
        ctxSet(ctx)
        Box.read(ctx)?.let { val exp = decode(it); val l = parse(exp); if (l.isNotEmpty()) { meta(exp); list = keepActive(l) } }
    }
}

/** Önbellek Android Keystore anahtarıyla AES-GCM şifreli tutulur; anahtar cihazdan çıkarılamaz. */
private object Box {
    private const val ALIAS = "yol_c"
    private fun key(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(ALIAS, null) as SecretKey?)?.let { return it }
        val g = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        g.init(KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        return g.generateKey()
    }
    private fun f(ctx: Context) = File(ctx.noBackupFilesDir, "c")
    /** 25.12.2026: käbir köne telefonlarda Android Keystore işlemeýär (açar döredilmeýär / soň okalmaýar) — sanaw hiç ýatda galmaýardy: internet gowşak
     *  wagty programma her açylanda «0 serwer». Şonda sanaw programmanyň öz bukjasynda saklanýar (kodlar içinde özi şifrli: #tvy / #tvpb). */
    private fun f2(ctx: Context) = File(ctx.noBackupFilesDir, "c2")
    @Volatile private var ksOk = false

    fun write(ctx: Context, s: String) {
        val ok = runCatching {
            val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, key()) }
            val enc = c.doFinal(s.toByteArray(Charsets.UTF_8))
            f(ctx).writeBytes(byteArrayOf(c.iv.size.toByte()) + c.iv + enc)
            (ksOk || ks(ctx) == s).also { ksOk = it }   // ýazylan gaýtadan okalýarmy (prosesde bir gezek barlanýar)
        }.getOrDefault(false)
        runCatching { if (ok) f2(ctx).delete() else { f(ctx).delete(); f2(ctx).writeText(s) } }
    }

    fun read(ctx: Context): String? = ks(ctx) ?: runCatching { f2(ctx).readText().ifEmpty { null } }.getOrNull()
    private fun ks(ctx: Context): String? = runCatching {
        val b = f(ctx).readBytes()
        val n = b[0].toInt()
        val c = Cipher.getInstance("AES/GCM/NoPadding")
        c.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, b, 1, n))
        String(c.doFinal(b, 1 + n, b.size - 1 - n), Charsets.UTF_8)
    }.getOrNull()
}
