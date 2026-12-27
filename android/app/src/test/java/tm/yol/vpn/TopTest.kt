package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.78: iň köp ulanylýan mugt kodlar (#tvtop) — «Awtomatik» şolaryň arasyndan tötänleýin saýlaýar (hemmeler bir koda dykylmasyn). */
@RunWith(RobolectricTestRunner::class)
class TopTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")

    @Test fun parsed() {
        Sub.meta("#tvfree: 1.0.0.1:443,1.0.0.2:443\n#tvtop: 1.0.0.1:443,1.0.0.2:443,bad")
        assertEquals(listOf("1.0.0.1:443", "1.0.0.2:443"), Sub.top)
        Sub.meta("#tvfree: 1.0.0.1:443")
        assertTrue(Sub.top.isEmpty())
    }

    @Test fun onlyFreeAndSpread() {
        val a = srv("1.0.0.1"); val b = srv("1.0.0.2"); val c = srv("1.0.0.3"); val p = srv("3.0.0.1")
        Sub.free = setOf(a.hp, b.hp, c.hp); Sub.top = listOf(a.hp, b.hp, p.hp, "9.9.9.9:1")
        try {
            val firsts = HashSet<Server>()
            repeat(60) {
                val t = State.topPick(listOf(a, b, c, p))
                assertEquals(setOf(a, b), t.toSet())   // Premium / sanawda ýok — däl; ulanylmaýan c — däl
                firsts.add(t[0])
            }
            assertEquals("ilki hemişe şol bir kod bolmasyn", setOf(a, b), firsts)
        } finally { Sub.top = emptyList() }
    }

    /** 1.50.10: ping-i iň çalt, ýöne birikenden soň köp kesilýän serwer (#tvred) — diňe başga işleýän ýok bolsa. */
    @Test fun shakyOnlyWhenNothingElse() {
        val a = srv("1.0.0.1"); val b = srv("1.0.0.2"); val c = srv("1.0.0.3"); val l = listOf(a, b, c); val n = System.currentTimeMillis()
        fun ms(s: Server, v: Long) { State.pings[s.key] = v; if (v > 0) State.pingTs[s.key] = n else State.pingTs.remove(s.key) }
        try {
            State.pings.clear(); State.pingTs.clear(); State.why.clear(); State.app = null
            Sub.meta("#tvfree: ${a.hp},${b.hp},${c.hp}\n#tvred: ${a.hp},ýalňyş"); assertEquals(setOf(a.hp), Sub.shaky)
            ms(a, 60); ms(b, 240); assertEquals("çalt ping ýeterlik däl", b, State.freeFirst(l))
            ms(b, 1500); assertEquals("başgasy diňe gyzyl — kesilýän hem bolsa işleýäni", a, State.freeFirst(l))
            ms(b, -1); assertEquals("başga ýok — sanawda galýar, saýlanýar", a, State.freeFirst(l))
            State.pings.clear(); State.pingTs.clear(); Sub.avg = mapOf(a.hp to 50L, b.hp to 300L, c.hp to 400L)
            repeat(30) { assertTrue("ölçeg ýok, ortaça ms bilen — hem", State.popular(l) in setOf(b, c)) }
            assertEquals(a, State.popular(listOf(a)))
            Sub.meta("#tvfree: ${a.hp}"); assertTrue("bot aýyrsa — arassa", Sub.shaky.isEmpty())
        } finally { State.pings.clear(); State.pingTs.clear(); Sub.avg = emptyMap(); Sub.shaky = emptySet(); Sub.free = emptySet() }
    }
}
