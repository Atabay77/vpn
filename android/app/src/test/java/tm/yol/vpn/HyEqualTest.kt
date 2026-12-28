package tm.yol.vpn

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment

/** 1.50.14 (28.12.2026, eýesi: «köne düzgüne gaýt, Hysteria öňküligini goý»): awtomatik birikme görnüşe seretmeýär —
 *  1.50.2–1.50.13-däki «ilki Hysteria» aýryldy. Hysteria beýleki serwerler bilen deň: reňk, çeşme, ms. */
@RunWith(RobolectricTestRunner::class)
class HyEqualTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")
    private fun hy(ip: String) = Server("🇩🇪", "X", "t", "Hysteria", "hysteria2://pw@$ip:443?sni=a.com#x")
    private val h = (1..5).map { hy("5.0.0.$it") }; private val v = (1..3).map { srv("7.0.0.$it") }
    private fun ms(vararg p: Pair<Server, Long>) { val n = System.currentTimeMillis(); p.forEach { (s, x) -> State.pings[s.key] = x; got()[s.key] = n; if (x > 0) State.pingTs[s.key] = n } }
    @Suppress("UNCHECKED_CAST") private fun got() = State::class.java.getDeclaredField("gotTs").apply { isAccessible = true }.get(State) as java.util.concurrent.ConcurrentHashMap<String, Long>
    @Before @After fun clean() {
        State.app = null; State.pings.clear(); State.pingTs.clear(); got().clear(); State.chk.clear(); State.bigAt.clear(); State.why.clear(); State.crowd = emptyMap(); State.crowdAt = 0L; State.how = ""; State.ms = 0L
        Sub.avg = emptyMap(); Sub.top = emptyList(); Sub.both = emptySet(); Sub.shaky = emptySet(); Sub.free = (h + v).map { it.hp }.toSet(); Sub.list = emptyList()
    }
    private fun ctx() = RuntimeEnvironment.getApplication().also { State.app = it; Sub.list = h + v }

    @Test fun freeTakesTheFastest() {
        val c = ctx(); ms(v[0] to 40, v[1] to 60, h[0] to 120, h[1] to 380)
        repeat(10) { assertEquals("ýaşyl Hysteria bar — ýöne iň çalty VLESS", v[0], State.best(c)) }
        assertEquals(40L, State.ms); ms(h[1] to 25); repeat(10) { assertEquals("iň çalty Hysteria bolsa — şoňa (gadagan hem däl)", h[1], State.best(c)) }
    }
    @Test fun topListIsKindBlind() {
        val c = ctx(); Sub.top = listOf(v[1].hp, h[2].hp); ms(v[0] to 40, v[1] to 90, h[2] to 95, h[0] to 30)
        val s = HashSet<Server?>(); repeat(80) { s.add(State.best(c)) }
        assertEquals("köp ulanylýanlardan tötänleýin — görnüşine garamazdan", setOf<Server?>(v[1], h[2]), s)
    }
    /** Premium: öz abunasy → reňk → ms. Hysteria sary bolsa ýaşyl VLESS-den öňe geçmeýär. */
    @Test fun premiumOrderIsKindBlind() {
        Sub.free = (v + h).map { it.hp }.toSet() - v[0].hp - h[0].hp; ms(v[0] to 200, h[0] to 500)
        assertEquals("sary Hysteria — ýaşyl VLESS-den soň", v[0], State.premFirst(listOf(h[0], v[0]), true))
        ms(h[0] to 150); assertEquals("ikisi hem ýaşyl — çalty", h[0], State.premFirst(listOf(h[0], v[0]), true))
    }
    @Test fun measuringOrderIsKindBlind() {
        val many = (1..12).map { hy("6.0.0.$it") }
        val l = State.sortFirst(v + many, listOf(many[4].hp, v[1].hp), mapOf(many[9].hp to 80L, v[2].hp to 60L))
        assertEquals("öz işlänleri (öz tertibinde), soň ortaça ms, soň galanlary", listOf(many[4], v[1], v[2], many[9], v[0]), l.take(5)); assertEquals(15, l.toSet().size)
    }
    @Test fun pubgUnchanged() {
        val c = ctx(); ms(v[0] to 30, h[3] to 20); State.setPubg(c, true)
        try { assertNull("PUBG kody ýok", State.best(c)) } finally { State.setPubg(c, false) }
        assertNotNull(State.bestFb(c)); assertTrue(State.best(c) == h[3])
    }
    @Test fun portHopLink() {
        assertEquals(443, Cfg.link("hysteria2://pw@1.2.3.4:443,20000-30000?sni=a#x").port); assertEquals(50000, Cfg.link("hysteria2://pw@[2a01::5]:50000-53000#x").port)
    }
}
