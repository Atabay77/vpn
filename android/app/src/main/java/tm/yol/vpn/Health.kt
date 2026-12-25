package tm.yol.vpn

/**
 * 1.48.10: bagly serwer «işlemeýär» (gyzyl düwme) diýip haçan aýdylýar — arassa hasap (HealthRuleTest).
 * Öň: bir salga iki gezek jogap gelmese — gyzyl. Ulanyjylar «birikenden 3–4 minut soň gyzyl bolýar» diýýärdi, serwer bolsa işläp durdy:
 * programma öňe çykanda ~130 serweri täzeden ölçeýärdi (77–190 sn) — Türkmen hatyny özümiz dykýardyk, TLS soragy 6 sn-da ýetişmeýärdi.
 *  1) iki dürli salgy hem jogapsyz WE şol arada serwerden maglumat gelmedi — diňe şonda jogapsyz sanalýar;
 *  2) öz ölçegimiz barýarka sanalmaýar (iň köp EXCUSE — hakyky ölen serwer hem görünsin);
 *  3) yzly-yzyna MISS gezek we telefonyň öz interneti bar — gyzyl; islendik jogap — derrew ýaşyl;
 *  4) DNS aýratyn, DNS_MISS gezek: maglumat akymy DNS-i subut etmeýär (programmanyň öz habarlary hem şol ýoldan gidýär) — «ms bar, ýöne hiç zat
 *     açylmaýar» ýagdaýyny diňe şu barlag görýär.
 */
/**
 * 1.50.3 (eýesi: «serwerler has kesintisiz işlesin»): birikme asylyp galanda ŞOL serwere täzeden el uzatmak — haçan bolýar (KeepRuleTest).
 *  Öň: telefon Wi-Fi ↔ mobil geçende köne birikme (Hysteria, xhttp, gRPC — bir uzak birikmede köp sorag) asylyp galýardy, ulanyjy özi öçürip-ýakmalydy.
 *  Başga serwere GEÇILMEÝÄR (eýesiniň 1.35 / 1.47.9 karary).
 */
class Keep {
    private var net = 0L; @Volatile private var netAt = 0L; @Volatile private var at = 0L
    @Volatile var why = ""; private set   // soňky täzelemäniň sebäbi — netijesi bota aýdylýança

    /** Birikilen pursat: täze serwer, öňki hasap ýok. */
    @Synchronized fun reset() { netAt = 0L; at = 0L; why = "" }
    /** Telefonyň esasy tory. true — tor çalşyldy (ilkinji habar — diňe ýatda saklanýar). */
    @Synchronized fun net(id: Long, now: Long): Boolean { val o = net; net = id; if (o == 0L || o == id) return false; netAt = now; return true }
    @Synchronized fun forget() { net = 0L }
    /** Tor ýaňy çalşyldy — jogapsyzlyk serweriň günäsi däl (gyzyl ýok, bota n/a ýok). */
    fun moving(now: Long) = netAt > 0 && now - netAt < MOVE
    @Synchronized fun may(w: String, down: Long, now: Long) = down < QUIET && !(at > 0 && now - at < (if (w == "net") NET_GAP else GAP))
    /** Serwer jogap bermedi: şol serwere täzeden birikmelimi. down — soňky barlagdan bäri gelen baýt. */
    @Synchronized fun again(w: String, down: Long, now: Long): Boolean {
        if (!may(w, down, now)) return false
        at = now; why = w; return true
    }
    /** Tor çalşylandan näçe ms soň barlamaly: tor durnuklaşsyn; öňki täzeleme ýaňy bolan bolsa — şonuň arasy geçsin (iki gezek yzly-yzyna çalyşma ýitmesin). */
    @Synchronized fun after(now: Long) = maxOf(SETTLE, if (at > 0) at + NET_GAP - now else 0L)
    /** Täzelemäniň netijesi: null — entek belli däl / täzeleme ýok; true — serwer gaýdyp geldi. */
    @Synchronized fun result(ok: Boolean, dead: Boolean): Boolean? { if (why.isEmpty() || !ok && !dead) return null; why = ""; return ok }

    companion object { const val SETTLE = 1_500L; const val MOVE = 30_000L; const val QUIET = 2_000L; const val GAP = 120_000L; const val NET_GAP = 10_000L }
}

class Health {
    @Volatile private var miss = 0
    @Volatile private var dnsMiss = 0
    @Volatile private var pingDead = false
    @Volatile private var dnsDead = false
    @Volatile private var excuse = 0L   // öz ölçegimiz sebäpli sanalmadyk ilkinji jogapsyzlygyň wagty

    val dead get() = pingDead || dnsDead
    val dnsShaky get() = dnsMiss > 0
    /** Şübhe bar: indiki barlag çalt, öz ölçegimiz we ýüklememiz garaşýar. */
    val shaky get() = miss > 0 || dnsMiss > 0 || excuse > 0 || dead

    fun reset() { miss = 0; dnsMiss = 0; pingDead = false; dnsDead = false; excuse = 0L }
    /** Serwerden jogap geldi (islendik barlag). */
    fun alive() { miss = 0; pingDead = false; excuse = 0L }

    /** ok — iki salgynyň biri jogap berdi; down — öňki barlagdan bäri serwerden gelen baýt; busy — öz ölçegimiz barýar.
     *  Dönüş: true — şu barlagda TÄZE gyzyl boldy (bota habar). */
    fun ping(ok: Boolean, down: Long, busy: Boolean, now: Long, online: () -> Boolean): Boolean {
        if (ok || down >= FLOW) { alive(); return false }
        if (busy) { if (excuse == 0L) excuse = now; if (now - excuse < EXCUSE) return false }
        if (++miss < MISS) return false
        val was = pingDead
        pingDead = online()   // telefonyň öz interneti ýok bolsa serwer günäkär däl
        return pingDead && !was
    }

    fun dns(ok: Boolean, busy: Boolean, online: () -> Boolean): Boolean {
        if (ok) { dnsMiss = 0; dnsDead = false; return false }
        if (busy) return false
        if (++dnsMiss < DNS_MISS) return false
        val was = dnsDead
        dnsDead = online()
        return dnsDead && !was
    }

    companion object {
        const val MISS = 2
        const val DNS_MISS = 3
        const val DNS_MS = 13_000        // Xray 3 DNS serwerini yzly-yzyna synaýar (hersi 4 sn) — öň 7 sn-da kesilýärdi, ikinjisine hem ýetmeýärdi
        const val FLOW = 10_000L         // iki barlagyň arasynda (~15 sn) şunça gelse — serwer işleýär; az gelse subutnama däl (hiç zat açylmaýan ýaly haýal)
        const val EXCUSE = 90_000L

        /** Xray sanajy «çykyş,uplink|downlink,baýt;…» → çykyş → [iberilen, gelen]. */
        fun stats(q: String): Map<String, LongArray> {
            val m = HashMap<String, LongArray>()
            for (e in q.split(';')) { val p = e.split(','); if (p.size != 3) continue
                val i = when (p[1]) { "uplink" -> 0; "downlink" -> 1; else -> continue }
                m.getOrPut(p[0]) { LongArray(2) }[i] += p[2].trim().toLongOrNull() ?: 0L }
            return m
        }

        /** Awtomatik ölçegiň arasy. VPN açyk — seýrek: ölçeg VPN bilen bir hatdan (~30 KB/s) gidýär. Bota netije 10 minutda bir (State.report) — şonça ýeterlik. */
        fun measureEvery(on: Boolean, page: Boolean): Long = if (page) (if (on) 120_000L else 30_000L) else if (on) 600_000L else 120_000L
    }
}
