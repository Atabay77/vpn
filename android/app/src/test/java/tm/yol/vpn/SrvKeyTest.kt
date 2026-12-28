package tm.yol.vpn

import org.junit.Assert.*
import org.junit.Test

/** 28.12.2026 (günlük 195): Server.key / hp her soralanda salgyny täzeden çözýärdi — sanaw ekrana berlende her ms üçin bütin sanaw gözlenýär (n × n çözme),
 *  telefonda ortaça 1,3 sn doňma (/donma «srv1:1285»). Indi bir gezek hasaplanýar. */
class SrvKeyTest {
    private fun srv(i: Int) = Server("🇩🇪", "Germany $i", "srv$i", "VLESS",
        "vless://00000000-0000-4000-8000-${"%012d".format(i)}@h$i.example.com:443?encryption=none&security=reality&sni=example.com&fp=chrome&pbk=${"A".repeat(43)}&sid=ab&type=tcp&flow=xtls-rprx-vision#s$i")

    @Test fun keyIsComputedOnce() {
        val s = srv(1)
        assertEquals("🇩🇪|h1.example.com:443", s.key); assertEquals("h1.example.com:443", s.hp)
        assertSame(s.key, s.key); assertSame(s.hp, s.hp)
        assertEquals(srv(1), s); assertEquals("h1.example.com:443", s.copy(title = "x").hp)
        assertEquals("", Server("🌐", "?", "t", "", "vless://u@h:zz").hp); assertEquals("🌐|t", Server("🌐", "?", "t", "", "vless://u@h:zz").key)
    }

    @Test fun listForScreenIsFast() {
        val l = List(160) { srv(it) }; val pings = l.map { it.key }
        fun once() { for (k in pings) l.firstOrNull { it.key == k } }
        once(); val t = System.nanoTime(); repeat(5) { once() }; val ms = (System.nanoTime() - t) / 5e6
        println("SRVKEY 160 x 160: %.2f ms".format(ms))
        assertTrue("$ms ms", ms < 8)
    }
}
