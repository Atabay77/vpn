package tm.yol.vpn

import android.content.Context
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress

/**
 * 25.12.2026 (eýesi: «haýsy serwerde PUBG-da köp wagt galýan bolsalar şony öňe getir; erbet ms beren serweri özleri öçürýärler»).
 * Oýun trafigi: UDP iki tarapa hem yzygiderli, kiçi. Ýüklemek / wideo (QUIC) — gelýän köp, gidýän az; jaň hem oýna meňzeýär (şol bir hil gerek: durnukly UDP).
 * Bir minuda ýakyn üznüksiz dowam edende sanalyp başlanýar. Xray sanajyndan (Svc.flow, ~15 sn-da bir) — hiç hili goşmaça trafik ýok.
 */
class Play {
    private var at = 0L; private var row = 0L; private var miss = 0; private var sum = 0L
    @Synchronized fun reset(now: Long) { at = now; row = 0L; miss = 0; sum = 0L }
    @Synchronized fun step(up: Long, dn: Long, now: Long) {
        val dt = now - at; at = now
        if (dt < 3_000L || dt > 90_000L) { row = 0L; return }
        if (!like(up * 1000 / dt, dn * 1000 / dt)) { if (++miss > 1) row = 0L; return }   // bir gezek arasy kesilse (öý ekrany, ýüklenme) — dowam edýär
        miss = 0; val was = row; row += dt
        if (row >= MIN) sum += if (was < MIN) row else dt
    }
    /** Soňky alnandan bäri oýnalan wagt (sn). */
    @Synchronized fun take(): Long { val s = sum / 1000; sum = 0L; return s }
    @Synchronized fun sec() = sum / 1000

    companion object {
        const val MIN = 55_000L
        /** Baýt/sn: gidýän ≥ 0,8 KB, gelýän 1–80 KB, gelýän gidýäninden 12 esseden köp däl. */
        fun like(up: Long, dn: Long) = up >= 800 && dn in 1_000..80_000 && dn <= up * 12
        val PKGS = listOf("com.tencent.ig", "com.tencent.iglite", "com.pubg.krmobile", "com.pubg.imobile", "com.vng.pubgmobile", "com.rekoo.pubgm", "com.pubg.newstate")
        /** Telefonda PUBG barmy (AndroidManifest <queries>). */
        fun has(c: Context) = PKGS.any { p -> runCatching { c.packageManager.getPackageInfo(p, 0); true }.getOrDefault(false) }

        /** UDP gidip-gelme (ms): ýerli port → VPN serwer → Cfg-däki salgy. Soraglar yzly-yzyna; birinjisi hasaba alynmaýar (birikmäni açýar).
         *  Dönüş: (ortanja ms, ýiten %); jogap ýok — (-1, 100). */
        fun udp(port: Int, stun: Boolean = false, n: Int = 6, waitMs: Int = 1200, ntp: Boolean = false): Pair<Int, Int> = runCatching {
            DatagramSocket().use { so ->
                val to = InetAddress.getByName("127.0.0.1"); val got = ArrayList<Int>(); var fail = 0; val buf = ByteArray(1500)
                val pre = if (stun) byteArrayOf(0, 1, 0, 0, 0x21, 0x12, 0xA4.toByte(), 0x42) else ByteArray(8).also { rnd.nextBytes(it) }
                for (i in 0..n) {
                    val q = if (ntp) ByteArray(48).also { b -> b[0] = 0x23; rnd.nextInt().let { r -> for (k in 0..3) b[44 + k] = (r shr (8 * k)).toByte() }; b[40] = 1 } else ByteArray(if (stun) 20 else 32).also { rnd.nextBytes(it); pre.copyInto(it) }
                    val t0 = System.nanoTime(); val w = if (i == 0) waitMs * 2 else waitMs; var ms = -1
                    so.send(DatagramPacket(q, q.size, to, port))
                    while (ms < 0) {
                        val left = w - ((System.nanoTime() - t0) / 1_000_000).toInt(); if (left <= 0) break
                        so.soTimeout = left; val p = DatagramPacket(buf, buf.size)
                        try { so.receive(p) } catch (e: java.net.SocketTimeoutException) { break }
                        if (!(if (ntp) p.length < 48 || (0 until 8).any { buf[24 + it] != q[40 + it] } else stale(q, buf, p.length))) ms = maxOf(1, ((System.nanoTime() - t0) / 1_000_000).toInt())
                    }
                    if (ms < 0) fail++ else if (i > 0) got.add(ms)
                    if (got.isEmpty() && fail >= 3) break
                }
                if (got.isEmpty()) -1 to 100 else { got.sort(); got[got.size / 2] to (n - got.size) * 100 / n }
            }
        }.getOrDefault(-1 to 100)
        /** 1.50.4: Cfg.EU_UDP salgylarynyň hemmesi birden (paketler ownuk). ms — Frankfurt jogap berse şonuňky, bolmasa Germaniýadaky beýleki nokat;
         *  Cloudflare iň ýakyn serwerinden jogap berýär — ol diňe «UDP geçýär» diýmek. Dönüş: (ms ýa-da -1, ýiten %, UDP geçdimi, haýsylary jogap berdi «1010»). */
        class Eu(val ms: Int, val loss: Int, val ok: Boolean, val hit: String)
        fun eu(port: Int, waitMs: Int = 1200): Eu {
            val r = arrayOfNulls<Pair<Int, Int>>(4)
            val t = listOf<() -> Pair<Int, Int>>({ udp(port, waitMs = waitMs) }, { udp(port + 1, stun = true, n = 2, waitMs = waitMs) }, { udp(port + 2, stun = true, waitMs = waitMs) }, { udp(port + 3, n = 3, waitMs = waitMs, ntp = true) })
                .mapIndexed { i, f -> Thread { r[i] = f() }.also { it.start() } }
            t.forEach { it.join(waitMs * 12L) }
            val g = r.map { it ?: (-1 to 100) }; val b = listOf(g[0], g[2], g[3]).firstOrNull { it.first > 0 }
            return Eu(b?.first ?: -1, b?.second ?: 0, g.any { it.first > 0 }, g.joinToString("") { if (it.first > 0) "1" else "0" })
        }
        /** Gijä galan öňki jogap (yzyna gaýtarylan paket ýa-da STUN jogaby, ýöne belgisi başga). Görnüşi näbelli jogap — şu soragyňky hasaplanýar. */
        internal fun stale(q: ByteArray, b: ByteArray, len: Int): Boolean {
            if (len < 20 || (8 until 20).all { q[it] == b[it] }) return false
            return (0 until 8).all { q[it] == b[it] } || (b[0] == 1.toByte() && (4 until 8).all { q[it] == b[it] })
        }
        private val rnd = java.security.SecureRandom()
    }
}
