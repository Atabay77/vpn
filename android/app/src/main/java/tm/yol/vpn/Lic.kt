package tm.yol.vpn

import android.content.Context
import java.security.MessageDigest

/** Key: botun ürettiği XXXX-XXXX-XXXX. Geçerliyse 1 saatlik oturum sınırı kalkar. Her key diňe 1 telefonda işleýär. */
object Lic {
    const val SESSION_MS = 60 * 60 * 1000L    // bot wagt bermese (köne bot)
    const val BONUS_ADD = 30 * 60 * 1000L     // 1.24: profilde nigini üýtgeden — +30 minut
    const val BANNED_MS = 20 * 60 * 1000L     // gadagan edilen: açar işlemeýär, VPN 20 minut

    /** Admin gadagan etdi: bot habar iberdi ýa-da abuna faýlynda (#tvuban). */
    fun banned(ctx: Context): Boolean = p(ctx).getBoolean("uban", false) || Msg.dev(ctx) in Sub.ubans || clone(ctx)
    /** 1.47.31: klon programma — bot aýtdy (şol telefonda esasy programma bar; 24 sagat, bot her gezek täzeleýär).
     *  Wirtual gurşawy programmanyň özi tapsa-da petiklemeýär (ýalňyş netije howpy) — diňe bota habar berýär. */
    fun clone(ctx: Context): Boolean = Dev.multi() || System.currentTimeMillis() - p(ctx).getLong("cloneAt", 0L) < 24 * 3600_000L   // 1.47.48: telefonyň öz ikili programmasy — derrew
    fun setClone(ctx: Context, on: Boolean) = p(ctx).edit().putLong("cloneAt", if (on) System.currentTimeMillis() else 0L).apply()
    fun bonus(ctx: Context) = p(ctx).getBoolean("nkb", false)
    fun kill(ctx: Context) = p(ctx).getBoolean("ks", true)   // 1.28: kill switch (1.47: adaty ýagdaýda açyk)
    fun setKill(ctx: Context, on: Boolean) = p(ctx).edit().putBoolean("ks", on).apply()
    fun setBonus(ctx: Context) = p(ctx).edit().putBoolean("nkb", true).apply()
    /** 1.32: eýesi admin panelinden wagtsyz goýdy (gadagan edilene degişli däl). */
    fun unlim(ctx: Context) = !banned(ctx) && Sub.sess == 0
    /** Bir birikmäniň wagty (ms) ýa-da null = wagtsyz. */
    fun session(ctx: Context): Long? {
        if (banned(ctx)) return BANNED_MS
        if (Sub.sess == 0) return null
        val base = Sub.sess * 60_000L
        return if (bonus(ctx)) base + BONUS_ADD else base
    }

    fun norm(k: String) = k.uppercase().filter { it.isLetterOrDigit() }.chunked(4).joinToString("-")
    fun hash(k: String): String = MessageDigest.getInstance("SHA-256")
        .digest(("tvk|" + norm(k)).toByteArray()).joinToString("") { "%02x".format(it) }.take(20)

    private fun p(ctx: Context) = ctx.getSharedPreferences("p", 0)
    fun saved(ctx: Context): String? = p(ctx).getString("key", null)
    fun setBanned(ctx: Context, on: Boolean) = p(ctx).edit().putBoolean("uban", on).apply()
    /** 1.48.3: Global chatda sesi öçürilen — möhlet gutarýança VPN hem ýok (eýesiniň islegi). Bot «mute» habaryny iberýär: until (sek), 0 — aýryldy.
     *  Iň köp 8 gün (ýalňyş san gelse telefon hemişelik petiklenmesin). */
    fun muteLeft(ctx: Context): Long = (p(ctx).getLong("muteUntil", 0L) - System.currentTimeMillis()).coerceIn(0L, 8 * 86400_000L)
    fun muted(ctx: Context) = muteLeft(ctx) > 0L
    /** 25.12.2026 (eýesi: «Premium kullanıcıların chat sesi kapatılınca VPN'i çalıştırmaya devam edebilsin»): sesi öçürilen Premium-da diňe chat ýapyk,
     *  VPN işleýär. 20 minutlyk synag Premium hasap däl (ses öçürmekden synag bilen sypmak bolmasyn). Sanaw entek ýüklenmedik bolsa (täze proses) — ilki ýüklenýär. */
    fun vpnMuted(ctx: Context): Boolean {
        if (!muted(ctx)) return false
        if (Sub.keys.isEmpty()) runCatching { Sub.load(ctx) }
        val k = saved(ctx)?.let { norm(it) }
        return !prem(ctx) || (k != null && k == p(ctx).getString("trKey", null))
    }
    fun setMute(ctx: Context, untilSec: Long) = p(ctx).edit().putLong("muteUntil", if (untilSec > 0) untilSec * 1000 else 0L).apply()
    fun save(ctx: Context, k: String?) {
        val e = p(ctx).edit().putString("key", k?.let { norm(it) })
        if (k != null) {   // 1.44: ulanan açarlaryň taryhy (iň köp 20)
            val nk = norm(k); val h = hist(ctx).filter { it.first != nk } + (nk to System.currentTimeMillis() / 1000)
            e.putString("khist", h.takeLast(20).joinToString("\n") { "${it.first} ${it.second}" })
        }
        e.apply()
    }
    fun hist(ctx: Context): List<Pair<String, Long>> = (p(ctx).getString("khist", null) ?: "").split("\n").mapNotNull { l ->
        val q = l.split(" "); if (q.size == 2 && q[0].length == 14) q[0] to (q[1].toLongOrNull() ?: 0L) else null }
    /** 1.44: Premium açary (satyn alnan / berlen) ýa-da sowgat (diňe wagt çägi ýok). */
    fun isPremKey(k: String) = Sub.pkeys?.contains(hash(k)) ?: true

    /** 1.47.94: synag Premium — telefonyň sagadyna bagly däl (sene yza alnanda synag uzamaýar). */
    fun setTrial(ctx: Context, k: String, min: Int, expW: Long) = p(ctx).edit().putString("trKey", norm(k))
        .putLong("trGrEr", android.os.SystemClock.elapsedRealtime()).putLong("trEndEr", android.os.SystemClock.elapsedRealtime() + min * 60_000L).putLong("trEndW", expW).apply()
    fun trialOver(ctx: Context): Boolean {
        val k = saved(ctx) ?: return false
        if (norm(k) != p(ctx).getString("trKey", null)) return false
        val gr = p(ctx).getLong("trGrEr", 0L); val nowEr = android.os.SystemClock.elapsedRealtime()
        return if (gr > 0 && nowEr >= gr) nowEr > p(ctx).getLong("trEndEr", 0L) else System.currentTimeMillis() > p(ctx).getLong("trEndW", 0L)
    }

    /** Synag gutardy we VPN kesildi — açar pozulýar (soň mugt serwere adaty birikip bolýar). */
    fun trialDone(ctx: Context) { if (saved(ctx)?.let { norm(it) } == p(ctx).getString("trKey", null)) p(ctx).edit().remove("key").apply(); p(ctx).edit().remove("trKey").apply() }

    /** 14.12.2026 (eýesiň islegi): Premium wagtynda adaty açar ulanyp bolmaýar — öňki adaty açar şu ýerde «durýar»
     *  (bot onuň möhletine Premium wagtyny goşýar) we Premium gutaranda özi yzyna goýulýar (resume). */
    fun paused(ctx: Context): String? = p(ctx).getString("pkey", null)
    fun pause(ctx: Context, k: String?) {
        if (k == null) { p(ctx).edit().remove("pkey").apply(); return }
        val nk = norm(k); val h = hist(ctx).filter { it.first != nk } + (nk to System.currentTimeMillis() / 1000)   // «Ulanan açarlarym»-da hem görünsin
        p(ctx).edit().putString("pkey", nk).putString("khist", h.takeLast(20).joinToString("\n") { "${it.first} ${it.second}" }).apply()
    }
    /** Häzirki açar işleýän Premium açarmy (exp()-siz — aýlaw bolmasyn). */
    private fun premLive(ctx: Context): Boolean {
        val k = saved(ctx) ?: return false; val h = hash(k); val e = Sub.keys[h] ?: return false
        if (trialOver(ctx) || full(ctx, h)) return false
        return (Sub.pkeys?.contains(h) ?: true) && (e == 0L || e * 1000 > System.currentTimeMillis())
    }
    /** Premium gutardy — duran adaty açar yzyna. Abuna sanawy heniz ýüklenmedik bolsa garaşýar; açar sanawda ýok bolsa (täze) — garaşýar. */
    fun resume(ctx: Context) {
        val pk = paused(ctx) ?: return
        if (Sub.keys.isEmpty() || premLive(ctx)) return
        val h = hash(pk)
        when {
            Sub.keys[h] == null -> return
            status(ctx, pk) == "ok" -> p(ctx).edit().putString("key", pk).remove("pkey").apply()
            else -> pause(ctx, null)   // möhleti geçen / başga telefonda
        }
    }

    /** Geçerli keyin bitişi (ms, 0 = süresiz) ya da null (key yok / iptal / süresi dolmuş). */
    fun exp(ctx: Context): Long? {
        resume(ctx)
        val k = saved(ctx) ?: return null
        if (banned(ctx)) return null
        if (trialOver(ctx)) return null
        val h = hash(k)
        val e = Sub.keys[h] ?: return null
        if (full(ctx, h)) return null   // başga telefon(lar)a baglanan, ýer ýok
        return if (e == 0L || e * 1000 > System.currentTimeMillis()) e * 1000 else null
    }

    /** 1.43: Premium — geçerli açar (bot Premium beren / satyn alnan / sowgat). Ähli serwerler we wagt çägi ýok. */
    fun prem(ctx: Context): Boolean = (Sub.roles[Msg.dev(ctx)]?.first == "o" && !ownOff(ctx)) ||   // 1.43.5: eýesi hemişe Premium (1.46.4: özüni aýyrsa — ýok)
        (exp(ctx) != null && saved(ctx)?.let { k -> Sub.pkeys?.contains(hash(k)) ?: true } == true)   // 1.43.4: sowgat açarlary Premium däl

    /** 1.46.4: eýesi öz Premium-yny aýyrdy (Premium berlende ýene açylýar). */
    fun ownOff(ctx: Context) = p(ctx).getBoolean("ownOff", false)
    fun setOwnOff(ctx: Context, v: Boolean) = p(ctx).edit().putBoolean("ownOff", v).apply()

    /** 1.43: Premium-ly telefonlar (abuna faýlyndaky açarlardan) — chatda ýalpyldaýan nyşan üçin. */
    fun premDevs(): Set<String> {
        val now = System.currentTimeMillis() / 1000; val out = HashSet<String>()
        val pk = Sub.pkeys
        Sub.keys.forEach { (h, e) -> if ((e == 0L || e > now) && (pk == null || h in pk)) Sub.kdev[h]?.split(',')?.filter { it.length == 12 }?.let { out.addAll(it) } }
        return out
    }

    /** Key ýagdaýy: "ok", "used" (başga telefonda), "bad" (ýok / möhleti geçen). */
    fun status(ctx: Context, k: String): String {
        val h = hash(k); val e = Sub.keys[h] ?: return "bad"
        if (full(ctx, h)) return "used"
        return if (e == 0L || e * 1000 > System.currentTimeMillis()) "ok" else "bad"
    }

    /** Açara baglanan telefonlar. */
    fun devs(h: String): List<String> = Sub.kdev[h]?.split(',')?.filter { it.isNotBlank() } ?: emptyList()
    /** Bu telefon sanawda ýok we ähli ýerler eýýäm alnan. */
    fun full(ctx: Context, h: String): Boolean { val d = devs(h); return d.isNotEmpty() && Msg.dev(ctx) !in d && d.size >= (Sub.kn[h] ?: 1) }

    // ---- oturum ----
    fun start(ctx: Context): Long = p(ctx).getLong("start", 0)
    fun setStart(ctx: Context, t: Long) = p(ctx).edit().putLong("start", t)
        .putLong("startEr", if (t > 0) android.os.SystemClock.elapsedRealtime() else 0L).apply()
    /** 1.47.91: birikmäniň geçen wagty — telefon açylandan bäri işleýän sagat bilen (sene / sagat yza alnanda wagt uzamaýar);
     *  telefon täzeden açylan bolsa — adaty sagat. */
    fun used(ctx: Context): Long {
        val s = start(ctx).takeIf { it > 0 } ?: return 0L
        val er = p(ctx).getLong("startEr", 0L); val nowEr = android.os.SystemClock.elapsedRealtime()
        return if (er > 0 && nowEr >= er) nowEr - er else (System.currentTimeMillis() - s).coerceAtLeast(0)
    }

    /** Kalan süre (ms) ya da null = sınırsız (key). */
    fun left(ctx: Context): Long? {
        if (exp(ctx) != null || prem(ctx)) return null   // 1.44: Premium (eýesi açarsyz hem) — wagt çägi ýok
        val ses = session(ctx) ?: return null
        if (start(ctx) <= 0) return ses
        return (ses - used(ctx)).coerceAtLeast(0)
    }
}
