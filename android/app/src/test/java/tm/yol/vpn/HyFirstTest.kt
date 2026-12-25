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

/** 1.50.2 (25.12.2026, eýesi): işleýän Hysteria kody bar bolsa — iň pes ms-li däl-de, şoňa birikilýär (Premium / Auto / Free). */
@RunWith(RobolectricTestRunner::class)
class HyFirstTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")
    private fun hy(ip: String, flag: String = "🇩🇪") = Server(flag, "X", "t", "Hysteria", "hysteria2://pw@$ip:443?sni=a.com#x", ru = flag == "🇷🇺")
    private val h = (1..5).map { hy("5.0.0.$it") }; private val v = (1..3).map { srv("7.0.0.$it") }
    private fun ms(vararg p: Pair<Server, Long>, ago: Long = 0) { val n = System.currentTimeMillis() - ago; p.forEach { (s, x) -> State.pings[s.key] = x; got()[s.key] = n; if (x > 0) State.pingTs[s.key] = n } }
    @Suppress("UNCHECKED_CAST") private fun got() = State::class.java.getDeclaredField("gotTs").apply { isAccessible = true }.get(State) as java.util.concurrent.ConcurrentHashMap<String, Long>
    @Suppress("UNCHECKED_CAST") private fun off() = State::class.java.getDeclaredField("hyOff").apply { isAccessible = true }.get(State) as java.util.concurrent.ConcurrentHashMap<String, Long>
    @Before @After fun clean() {
        State.app = null; State.pings.clear(); State.pingTs.clear(); got().clear(); off().clear(); State.chk.clear(); State.bigAt.clear(); State.why.clear(); State::class.java.getDeclaredField("hyNo").apply { isAccessible = true }.set(State, "" to 0L); State.crowd = emptyMap(); State.crowdAt = 0L; State.onAt = 0L
        Sub.avg = emptyMap(); Sub.top = emptyList(); Sub.both = emptySet(); Sub.free = (h + v).map { it.hp }.toSet(); Sub.list = emptyList()
    }
    private class Run(vararg val r: Pair<Server, Long>, val late: Long = 0) {
        var l: List<Server> = emptyList(); var wait = 0L; var n = 0; var cut = false
        fun go(l0: List<Server>, w: Long, on: (Server, Long) -> Boolean, end: () -> Boolean) { l = l0; wait = w
            for ((s, x) in r) { if (s !in l0) continue; n++; if (on(s, x)) return; if (late > 0) { Thread.sleep(late); if (end()) { cut = true; return } } } }
    }
    private fun first(all: List<Server>, r: Run = Run(), rec: List<String> = emptyList()) = State.hyFirst(all, rec, r::go)

    @Test fun workingHysteriaBeatsLowestMs() {
        ms(v[0] to 40, v[1] to 60, h[0] to 380)
        assertEquals("ýaňy ölçenen Hysteria — garaşmazdan, ms-e seretmän", h[0], first(v + h.take(1)))
        assertEquals(380L, State.ms); assertEquals("hy", State.how)
    }
    @Test fun crowdMsIsNotEnough() {
        Sub.avg = mapOf(h[0].hp to 90L); ms(v[0] to 40)
        val r = Run()
        assertNull("başga telefonlaryň ms-i «işleýär» diýmek däl — jogap bermedi, adaty saýlaw", first(v + h[0], r))
        assertEquals("ýaňy ms beren başga serwer bar — diňe Hysteria synalýar, 2 sn", listOf(h[0]) to State.RACE_MS, r.l to r.wait)
        assertTrue("jogap bermedik Hysteria-a -1 ýazylmaýar (bota gitmesin)", !State.pings.containsKey(h[0].key))
    }
    @Test fun raceStopsOnHysteriaAndWaitsForItShortly() {
        Sub.avg = (v + h).associate { it.hp to 120L }
        var r = Run(v[0] to 50L, h[1] to 400L, v[1] to 45L)
        assertEquals("başga kod öň jogap berse-de Hysteria", h[1], first(v + h.take(2), r)); assertEquals("Hysteria jogap berdi — galanyna garaşylmaýar", 2, r.n)
        clean(); Sub.avg = (v + h).associate { it.hp to 120L }
        r = Run(v[0] to 50L, v[1] to 45L, h[1] to 400L, late = 800)
        assertEquals("1,5 sn-da Hysteria jogap bermedi — jogap berenlerden birine", v[1], first(v + h.take(2), r)); assertTrue(r.cut); assertEquals("free", State.how)
    }
    @Test fun nothingAnswersFallsBack() {
        Sub.avg = (v + h).associate { it.hp to 120L }
        assertNull(first(v + h)); assertNull("Hysteria ýok — hiç zat üýtgemeýär", first(v))
    }
    @Test fun recentAvoidedInsideHysteria() {
        ms(h[0] to 50, h[1] to 300, v[0] to 20)
        repeat(20) { assertEquals("soňky birikilen däl, ýöne ýene Hysteria", h[1], first(v + h.take(2), rec = listOf(h[0].hp))) }
        assertEquals("ýeke Hysteria — şoňa", h[0], first(v + h[0], rec = listOf(h[0].hp)))
        clean(); Sub.avg = h.associate { it.hp to 100L }
        assertEquals("synagda hem: öňki öň jogap berse-de täzesi", h[1], first(h.take(2), Run(h[0] to 50L, h[1] to 200L), listOf(h[0].hp)))
    }
    @Test fun loadSpreadOverBestThree() {
        ms(h[0] to 100, h[1] to 120, h[2] to 140, h[3] to 160, h[4] to 700)
        val s = HashSet<Server?>(); repeat(80) { s.add(first(h)) }
        assertEquals("iň çalt 3 ýaşyldan tötänleýin", setOf<Server?>(h[0], h[1], h[2]), s)
    }
    @Test fun ownPremiumHysteriaBeforeChannel() {
        Sub.free = setOf(h[0].hp); Sub.both = setOf(h[0].hp); ms(h[0] to 60, h[1] to 250)
        assertEquals("Premium: öz abunasynyň Hysteria-sy kanalyňkydan öň", h[1], first(h.take(2)))
    }
    @Test fun turnedOffSoonIsSkipped() {
        ms(h[0] to 90, v[0] to 100); State.onAt = System.currentTimeMillis() - 40_000
        State.hyStop(h[0]); assertNull("40 sn-da öçürdi — 10 minut başga serwer", first(v + h[0]))
        off().clear(); State.onAt = System.currentTimeMillis() - 300_000
        State.hyStop(h[0]); assertEquals("5 minut ulandy — işleýär", h[0], first(v + h[0]))
        State.hyStop(v[0]); assertTrue("başga görnüşlere degişli däl", off().isEmpty())
    }
    @Test fun udpBlockedNetworkLosesNoTime() {
        ms(*h.map { it to -1L }.toTypedArray(), ago = 5 * 60_000L)
        assertTrue("5 kodyň hiç biri işlemedi — bu hatda UDP ýapyk", State.hyCands(h).isEmpty())
        ms(h[2] to 200, ago = 5 * 60_000L); assertEquals("biri işledi — synalýar", 5, State.hyCands(h).size)
        ms(h[0] to -1); assertEquals("ýaňy n/a bolan — ýok", h.drop(1), State.hyCands(h))
    }
    @Test fun badAndRussiaSkipped() {
        val ru = hy("5.0.0.9", "🇷🇺"); ms(h[0] to 80, ru to 30); State.chk[h[0].key] = Pinger.Full(80, true, "DE", 0) to System.currentTimeMillis()
        assertNull(first(listOf(h[0], ru)))
    }
    @Test fun measuredFirst() {
        val many = (1..12).map { hy("6.0.0.$it") }
        val l = State.sortFirst(v + many, listOf(many[4].hp, v[1].hp), mapOf(many[9].hp to 80L, v[2].hp to 60L))
        assertEquals("şu telefonda işlänler ilki (Hysteria öňde), soň umytly Hysteria", listOf(many[4], v[1], many[9]), l.take(3))
        assertEquals("iň köp 8 Hysteria, soň öňki tertip (ortaça ms)", 8, l.drop(2).takeWhile { it.proto == "Hysteria" }.size); assertEquals(v[2], l[10]); assertEquals(15, l.toSet().size)
    }
    @Test fun missRememberedShortly() {
        ms(v[0] to 40); assertNull(first(v + h))
        val r = Run(h[1] to 100L); assertNull("5 minut ýene garaşylmaýar", first(v + h, r)); assertTrue(r.l.isEmpty())
        ms(h[2] to 300); assertEquals("ölçegde ms berdi — derrew saýlanýar", h[2], first(v + h))
        clean(); Sub.avg = (v + h).associate { it.hp to 120L }
        assertNull("hiç kim jogap bermedi — hat ýaramaz, Hysteria günäkär däl", first(v + h)); assertEquals(h[1], first(v + h.take(2), Run(h[1] to 100L)))
    }
    /** Tutuş ýol: Free-de best() Hysteria-ny saýlaýar; PUBG düwmesi açykka — ýok. */
    @Test fun bestUsesItButNotForPubg() {
        val ctx = RuntimeEnvironment.getApplication(); State.app = ctx; Sub.list = v + h
        ms(v[0] to 30, h[3] to 420)
        assertEquals(h[3], State.best(ctx))
        State.setPubg(ctx, true)
        try { assertNull("PUBG kody ýok", State.best(ctx)) } finally { State.setPubg(ctx, false) }
        assertNotNull(State.bestFb(ctx))
    }
    @Test fun portHopLink() {
        assertEquals(443, Cfg.link("hysteria2://pw@1.2.3.4:443,20000-30000?sni=a#x").port); assertEquals(50000, Cfg.link("hysteria2://pw@[2a01::5]:50000-53000#x").port)
    }
}
