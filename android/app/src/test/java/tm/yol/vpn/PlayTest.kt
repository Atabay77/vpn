package tm.yol.vpn

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.net.DatagramPacket
import java.net.DatagramSocket
import kotlin.concurrent.thread

/** 1.50.0: «VPN barlagy»-daky PUBG ölçegi (UDP → Frankfurt) we oýun wagty (bot adamlaryň uzak oýnaýan serwerlerini öňe goýýar). */
@RunWith(RobolectricTestRunner::class)
class PlayTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x", game = true)
    private fun Play.go(from: Long, n: Int, up: Long, dn: Long): Long { var t = from; repeat(n) { t += 15_000; step(up, dn, t) }; return t }

    /** Oýun: ~3 KB/s ýokary, ~10 KB/s aşak. Wideo (QUIC): aşak köp, ýokary az. */
    @Test fun countsOnlyGameLikeUdp() {
        val p = Play(); p.reset(0); var t = p.go(0, 3, 45_000, 150_000); assertEquals("45 sn — entek oýun däl (gysga jaň, barlag)", 0L, p.sec())
        t = p.go(t, 1, 45_000, 150_000); assertEquals("1 minut geçdi — başyndan sanalýar", 60L, p.sec())
        t = p.go(t, 1, 100, 200); t = p.go(t, 2, 45_000, 150_000); assertEquals("bir gezek kesilse dowam edýär", 90L, p.sec())
        t = p.go(t, 2, 0, 0); t = p.go(t, 3, 45_000, 150_000); assertEquals("30 sn ýok — täze oýun, ýene bir minut garaşýar", 90L, p.sec())
        assertEquals(90L, p.take()); assertEquals(0L, p.take())
        val v = Play(); v.reset(0); v.go(0, 20, 60_000, 6_000_000); assertEquals("wideo — oýun däl", 0L, v.sec())
        val d = Play(); d.reset(0); d.go(0, 20, 600, 900); assertEquals("fondaky owunjak UDP — oýun däl", 0L, d.sec())
        val s = Play(); s.reset(0); s.step(45_000, 150_000, 600_000); assertEquals("telefon uklap galdy (10 minut) — sanalmaýar", 0L, s.sec())
    }

    /** Ýerli «ping nokady»: paketi yzyna iberýär. */
    private fun echo(delayMs: Long = 0, dropEach: Int = 0, reply: (ByteArray) -> ByteArray? = { it }): DatagramSocket {
        val so = DatagramSocket(0)
        thread(isDaemon = true) {
            val buf = ByteArray(1500); var k = 0
            while (true) {
                val p = DatagramPacket(buf, buf.size); runCatching { so.receive(p) }.getOrNull() ?: break
                k++; if (dropEach > 0 && k % dropEach == 0) continue
                if (delayMs > 0) Thread.sleep(delayMs)
                reply(buf.copyOf(p.length))?.let { r -> runCatching { so.send(DatagramPacket(r, r.size, p.address, p.port)) } }
            }
        }
        return so
    }

    @Test fun udpPing() {
        val a = echo(30); val (ms, l) = Play.udp(a.localPort); assertTrue("$ms ms", ms in 30..80); assertEquals(0, l); a.close()
        val b = echo(0, 3); val (m2, l2) = Play.udp(b.localPort, waitMs = 200); assertTrue(m2 in 1..60); assertTrue("ýitgi $l2%", l2 in 20..50); b.close()
        val c = echo { null }; assertEquals(-1 to 100, Play.udp(c.localPort, waitMs = 60)); c.close()
        val s = echo { q -> q.copyOf(32).also { it[0] = 1; it[1] = 1 } }; assertTrue("STUN jogaby", Play.udp(s.localPort, stun = true, n = 2).first > 0); s.close()
    }

    /** Gijä galan jogap indiki soragyňky hasaplanmasyn (ms ýalňyş az çykardy). */
    @Test fun lateReplyIsNotCounted() {
        val a = echo(130); val (ms, _) = Play.udp(a.localPort, waitMs = 100); assertTrue("$ms", ms == -1 || ms >= 25); a.close()
        val q = ByteArray(32) { it.toByte() }; val old = q.copyOf().also { it[12] = 99 }
        assertTrue(Play.stale(q, old, 32)); assertFalse(Play.stale(q, q, 32)); assertFalse("görnüşi näbelli jogap", Play.stale(q, ByteArray(32), 32))
    }

    /** 1.50.4: yzly-yzyna 4 port (Cfg.EU_UDP ýaly): Frankfurt, Cloudflare STUN, Nextcloud STUN, NTP. null — jogapsyz. */
    private fun four(vararg f: ((ByteArray) -> ByteArray?)?): Pair<Int, List<DatagramSocket>> {
        for (b in 41000..60000 step 7) { val s = runCatching { (0 until 4).map { DatagramSocket(b + it) } }.getOrNull() ?: continue
            s.forEachIndexed { i, so -> thread(isDaemon = true) { val u = ByteArray(1500); while (true) { val p = DatagramPacket(u, u.size); runCatching { so.receive(p) }.getOrNull() ?: break
                Thread.sleep(if (i == 1) 1 else 25); f[i]?.invoke(u.copyOf(p.length))?.let { r -> runCatching { so.send(DatagramPacket(r, r.size, p.address, p.port)) } } } } }
            return b to s }
        error("port ýok")
    }
    private val echo: (ByteArray) -> ByteArray? = { it }
    private val stun: (ByteArray) -> ByteArray? = { q -> q.copyOf(32).also { it[0] = 1; it[1] = 1 } }
    private val ntp: (ByteArray) -> ByteArray? = { q -> if (q.size != 48 || q[0] != 0x23.toByte()) null else ByteArray(48).also { b -> b[0] = 0x24; for (i in 0 until 8) b[24 + i] = q[40 + i] } }
    private fun eu(vararg f: ((ByteArray) -> ByteArray?)?): Play.Companion.Eu { val (p, s) = four(*f); return try { Play.eu(p, 250) } finally { s.forEach { it.close() } } }

    /** Russiýa çykyşy ýaly: Amazon we Cloudflare ýapyk — ms beýleki nokatdan çykýar. */
    @Test fun otherPointsWhenAmazonIsSilent() {
        eu(echo, stun, stun, ntp).let { assertEquals("1111", it.hit); assertTrue(it.ok && it.ms in 20..200) }
        eu(null, null, stun, null).let { assertEquals("0010", it.hit); assertTrue("${it.ms}", it.ok && it.ms in 20..200) }
        eu(null, null, null, ntp).let { assertEquals("0001", it.hit); assertTrue("${it.ms}", it.ok && it.ms in 20..200) }
        eu(null, stun, null, null).let { assertEquals("0100", it.hit); assertTrue(it.ok); assertEquals("Cloudflare iň ýakyn serwerinden jogap berýär — ms däl", -1, it.ms) }
        eu(null, null, null, { ByteArray(48) }).let { assertEquals("başga soragyň jogaby sanalmaýar", "0000", it.hit); assertFalse(it.ok) }
    }

    /** Nokatlar jogap bermese PUBG serwerine «oýun geçirmeýär» diýilmeýär. */
    @Test fun silenceIsNotNo() {
        fun e(ms: Int, ok: Boolean) = Play.Companion.Eu(ms, 0, ok, "0000")
        assertEquals(0, Proof.game(e(-1, false), 90, pubg = true).udp); assertEquals(-1, Proof.game(e(-1, false), 90, pubg = false).udp)
        assertEquals(0, Proof.game(e(-1, false), -1, pubg = false).udp); Proof.game(e(95, true), -1, true).let { assertEquals(95, it.ms); assertEquals(1, it.udp) }
        Proof.game(e(-1, true), 120, false).let { assertEquals(120, it.ms); assertEquals(1, it.udp) }
    }

    @Test fun configHasPings() {
        val j = JSONObject(Cfg.full(srv("5.6.7.8").uri, true, 30000, 30001)); val ins = j.getJSONArray("inbounds")
        val m = (0 until ins.length()).map { ins.getJSONObject(it) }.filter { it.optString("tag").startsWith("pgck") }
        assertEquals(listOf(30002, 30003, 30004, 30005), m.map { it.getInt("port") }); assertTrue(m.all { it.getJSONObject("settings").getString("network") == "udp" && it.getString("listen") == "127.0.0.1" })
        assertEquals(Cfg.EU_UDP.map { it.first }, m.map { it.getJSONObject("settings").getString("address") })
    }

    @Test fun longPlayedServerFirst() {
        Sub.meta("#tvfree: 1.0.0.1:443\n#tvpl: 1.0.0.1:443,1.0.0.2:443\n#tvpl: 1.0.0.3:443,bad"); assertEquals(listOf("1.0.0.1:443", "1.0.0.2:443", "1.0.0.3:443"), Sub.play)
        Sub.meta("#tvfree: 1.0.0.1:443"); assertTrue(Sub.play.isEmpty())
        val a = srv("1.0.0.1"); val b = srv("1.0.0.2"); val c = srv("1.0.0.3")
        assertEquals(listOf(a, b), State.playPick(listOf(a, b, c), mapOf(a to 180L, b to 100L)))
        assertEquals("şu telefonda has haýal — yza", listOf(b, a), State.playPick(listOf(a, b, c), mapOf(a to 400L, b to 100L)))
        assertTrue(State.playPick(listOf(a), emptyMap()).isEmpty())
    }
}
