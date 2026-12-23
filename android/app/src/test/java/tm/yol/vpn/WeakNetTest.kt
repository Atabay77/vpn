package tm.yol.vpn

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.48.12: Premium — ilki eýesiniň öz abunasy, soň kanal kodlary, 3 serwer birden; zaýyf internet — sanaw bilen gelen ortaça ms (#tvms). */
@RunWith(RobolectricTestRunner::class)
class WeakNetTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")
    private val own1 = srv("9.0.0.1"); private val own2 = srv("9.0.0.2"); private val ch1 = srv("8.0.0.1"); private val ch2 = srv("8.0.0.2"); private val fr = srv("7.0.0.1")
    private val all = listOf(own1, own2, ch1, ch2, fr)
    @Before @After fun clean() {
        State.pings.clear(); State.pingTs.clear(); State.chk.clear(); State.why.clear(); State.crowd = emptyMap(); State.crowdAt = 0L; State.pingAt = 0L
        Sub.avg = emptyMap(); Sub.top = emptyList(); Sub.free = setOf(ch1.hp, ch2.hp, fr.hp); Sub.both = setOf(ch1.hp, ch2.hp)
    }
    private fun ms(vararg p: Pair<Server, Long>) { val n = System.currentTimeMillis(); p.forEach { (s, v) -> State.pings[s.key] = v; State.pingTs[s.key] = n } }
    private fun order(rec: List<String> = emptyList()) = State.premKnown(listOf(own1, own2, ch1, ch2), rec).map { it.first }

    @Test fun ownSubscriptionFirstThenChannel() {
        ms(own1 to 290, own2 to 250, ch1 to 60, ch2 to 70)
        assertEquals("öz abunasy ýaşyl — kanal çalt bolsa-da öz kody", listOf(own2, own1, ch1, ch2), order())
        ms(own1 to 500, own2 to 900)
        assertEquals("öz kody sary / gyzyl — ýaşyl kanal kody", listOf(ch1, ch2, own1, own2), order())
        ms(ch1 to 400, ch2 to 1200)
        assertEquals("ikisi hem sary — öz kody", listOf(own1, ch1, own2, ch2), order())
    }
    @Test fun recentLastInsideSameColour() {
        ms(own1 to 100, own2 to 200, ch1 to 50, ch2 to 60)
        assertEquals("soňky birikilen öz kody yzda, ýöne kanaldan öň", listOf(own2, own1, ch1, ch2), order(listOf(own1.hp)))
    }
    @Test fun raceRules() {
        val top = listOf(own1 to 200L, own2 to 250L, ch1 to 80L)
        fun run(vararg r: Pair<Server, Long>): Pair<Server?, Int> { var n = 0; val s = State.race(top) { _, on -> for ((x, v) in r) { n++; if (on(x, v)) break } }; return s to n }
        assertEquals("ýaşyl öz kody jogap berdi — galanyna garaşylmaýar", own2 to 1, run(own2 to 210L, own1 to 100L))
        assertEquals("kanal kody öň jogap berse-de öz koduna garaşylýar", own1 to 2, run(ch1 to 70L, own1 to 220L))
        assertEquals("öz kody indi sary — ýaşyl kanal", ch1 to 2, run(own1 to 600L, ch1 to 90L))
        assertEquals("diňe kanal jogap berdi", ch1 to 3, run(own1 to -1L, own2 to -1L, ch1 to 90L))
        assertNull("hiç biri", run().first)
        assertTrue("jogap bermedige -1 ýazylmaýar", State.pings.isEmpty())
    }
    @Test fun unmeasuredOwnTriedBeforeChannel() {
        val pc = listOf(own1, own2, ch1, ch2)
        ms(ch1 to 90, ch2 to 95)
        assertEquals("öz kodlary entek ölçenmedik — ilki şolar hem synanylýar", setOf(own1, own2, ch1), State.raceTop(pc, State.premKnown(pc, emptyList())).map { it.first }.toSet())
        ms(own1 to 200)
        assertEquals("öz ýaşyl kody bar — adaty tertip", listOf(own1, ch1, ch2), State.raceTop(pc, State.premKnown(pc, emptyList())).map { it.first })
    }
    @Test fun averageShownUntilOwnResult() {
        Sub.avg = mapOf(fr.hp to 140L, ch1.hp to 90L)
        assertEquals(140L, State.shownMs(fr))
        ms(fr to -1); assertEquals("zaýyf internet (3-den az ms) — öz n/a bolsa hem ortaça", 140L, State.shownMs(fr))
        ms(own1 to 100, own2 to 100, ch2 to 100); assertNull("telefonda serwerler işleýär — öz n/a dogry", State.shownMs(fr))
        assertEquals("entek ölçenmedik — ortaça", 90L, State.shownMs(ch1))
        assertFalse("ortaça ms öz ölçegi däl (bota gitmeýär)", State.pings.containsKey(ch1.key) || State.fresh(ch1))
    }
    @Test fun popularSpreadAndClosedSkipped() {
        val s = (1..8).map { srv("6.0.0.$it") }
        Sub.avg = s.withIndex().associate { (i, x) -> x.hp to 100L + i }; Sub.top = s.take(4).map { it.hp }
        State.why[s[0].key] = Pinger.TCP_WHY
        val got = HashSet<Server?>(); repeat(80) { got.add(State.popular(s)) }
        assertEquals("köp ulanylýanlardan tötänleýin, porty ýapyk — ýok", setOf<Server?>(s[1], s[2], s[3]), got)
        assertEquals("başga galmasa — ýapyk çykany hem", s[0], State.popular(listOf(s[0]))); assertNull(State.popular(listOf(fr)))
    }
    @Test fun premiumFallsToAverage() {
        Sub.avg = mapOf(own1.hp to 350L, ch1.hp to 120L)
        assertEquals("öz sary, kanal ýaşyl", listOf(ch1, own1), order())
        assertEquals("mugt (kanal däl) kod Premium-a girmeýär", false, State.premKnown(all.filter { it.hp !in Sub.free || it.hp in Sub.both }, emptyList()).any { it.first == fr })
    }
    @Test fun parsesAverageLine() {
        Sub.meta("#tvms: 1.2.3.4:443=140,ex.am-ple.com:8443=90,bad,x:1=0\n#tvms: 5.5.5.5:80=300\n")
        assertEquals(mapOf("1.2.3.4:443" to 140L, "ex.am-ple.com:8443" to 90L, "5.5.5.5:80" to 300L), Sub.avg)
        Sub.meta("#tvai: 1\n"); assertTrue("köne bot — boş", Sub.avg.isEmpty())
    }
    /** Botuň app_prem_env-i bilen ýasalan hakyky zarp (synag açary): #tvy-niň içi → Premium zarpy → sanaw. Diskden açylanda hem şu ýol (Sub.load → decode). */
    @Test fun averageArrivesThroughPremiumEnvelope() {
        val app = org.robolectric.RuntimeEnvironment.getApplication(); val old = State.app; State.app = app
        val f = Lic::class.java.getDeclaredMethod("p", android.content.Context::class.java).apply { isAccessible = true }
        val pr = f.invoke(Lic, app) as android.content.SharedPreferences
        val open = { val m = Sub::class.java.getDeclaredMethod("expandPrem", String::class.java).apply { isAccessible = true }; Sub.meta("#tvai: 1\n" + m.invoke(Sub, FX) as String) }
        try {
            pr.edit().remove("key").commit(); open()
            assertEquals("açar ýok — diňe mugt serweriň ortaçasy", mapOf("7.0.0.1:443" to 140L), Sub.avg)
            pr.edit().putString("key", "TEST-AAAA-BBBB-CCCC").commit(); open()
            assertEquals("Premium açary bar — ikisi hem", mapOf("7.0.0.1:443" to 140L, "9.0.0.1:443" to 230L), Sub.avg)
            assertTrue("8.0.0.1:443" in Sub.both)
        } finally { State.app = old; pr.edit().remove("key").commit() }
    }
    /** Ölçeg ýarym galanda (wagt doldy / öz kody tapyldy) jogap bermedik koda «işlemeýär» ýazylmaýar. */
    @Test fun cancelledSweepWritesNothing() {
        val done = java.util.concurrent.ConcurrentHashMap<Int, Long>(); val t0 = System.currentTimeMillis()
        Sweep(4, 4, 2, 4, null, { i, _ -> if (i == 0) 90L else { Thread.sleep(900); -1L } }, { i, v, _ -> done[i] = v }).run(5_000) { System.currentTimeMillis() - t0 > 300 }
        Thread.sleep(1_200)
        assertEquals(mapOf(0 to 90L), done.toMap())
    }
    /** Premium-syz telefon: Premium saýlawy (Auto / Premium) işlemeýär — premFirst-e girmeýär, Free derrew başlaýar. */
    @Test fun noPremiumNeverEntersPremiumPath() {
        val app = org.robolectric.RuntimeEnvironment.getApplication()
        val f = State::class.java.getDeclaredMethod("premAuto", android.content.Context::class.java).apply { isAccessible = true }
        assertFalse(Lic.prem(app))
        State.select(app, null, prem = true); assertEquals("Premium", false, f.invoke(State, app))
        State.select(app, null, both = true); assertEquals("Auto", false, f.invoke(State, app))
        State.select(app, null)
    }
    private val FX = "#tvfree: 8.0.0.1:443,7.0.0.1:443\n#tvms: 7.0.0.1:443=140\n#tvpv: W1sidmxlc3MiLCJUZXN0Il1d\n#tvpk: C3eA0CM-yxsF a483734b6323.jWJ9i6dxNLCxmRLoyu75lr_6nwb67Z0aiehn3gDNeqk\n#tvpb: v1.hu5sj5xyQhIaUlRnqC1YO0iAVpu9IVPfs8WteN5R-N8FbTJ66XNf3wIe23g0mTMt7kbiIzXJjt3cgvlLerBP6HQFdxUgp0dDRJ6H3aG3rFdm7uyHiGqudYvp1KPi33E4sppGhe-aH1c0BYJdiHEjP_-_c1xsCRhgLLCKh9u5pQK2zjKu6MIkV9tX2sVHemKyLzXxBSNvtxfCoGou"
}
