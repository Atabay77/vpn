package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.53: Premium — garaşmazdan ilki ms beren Premium serwere (500 KB barlag ýok); mugt serwerler bu saýlawa girmeýär. */
@RunWith(RobolectricTestRunner::class)
class PremFirstTest {
    private fun srv(ip: String, flag: String = "🇩🇪") = Server(flag, "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x", ru = flag == "🇷🇺")
    @Test fun fastestPremiumNotFree() {
        val free = srv("1.1.1.1"); val p1 = srv("2.2.2.2"); val p2 = srv("3.3.3.3"); val ru = srv("4.4.4.4", "🇷🇺")
        Sub.free = setOf(free.hp)
        State.pings.clear(); State.pings[free.key] = 40; State.pings[p1.key] = 300; State.pings[p2.key] = 150; State.pings[ru.key] = 20
        State.pingAt = System.currentTimeMillis()
        assertEquals("iň çalt Premium (mugt we Russiýa däl)", p2, State.premFirst(listOf(free, p1, p2, ru)))
        assertEquals(150L, State.ms)
    }
    @Test fun noPremiumFallsBack() {
        val free = srv("1.1.1.1"); Sub.free = setOf(free.hp)
        State.pings.clear(); State.pings[free.key] = 40; State.pingAt = System.currentTimeMillis()
        assertNull("Premium ýok — adaty saýlaw", State.premFirst(listOf(free)))
    }
    @Test fun netChangedSafe() { Msg.netChanged() }
    /** 1.47.60: elle saýlanan mugt serwer — 500 KB barlagdan geçen bolsa birikilýär, geçmedik bolsa ýok. */
    @Test fun freeNeedsBigCheck() {
        val ctx = org.robolectric.RuntimeEnvironment.getApplication()
        val ok = srv("5.5.5.5"); val dead = srv("6.6.6.6"); Sub.free = setOf(ok.hp, dead.hp)
        val now = System.currentTimeMillis()
        State.chk[ok.key] = Pinger.Full(120, true, "DE", 300) to now; State.bigAt[ok.key] = now
        State.chk[dead.key] = Pinger.Full(120, true, "DE", 0) to now; State.bigAt[dead.key] = now
        assertEquals(true, State.freeOk(ctx, ok))
        assertEquals("ms bar, ýöne 500 KB ýüklenmedi — birikilmeýär", false, State.freeOk(ctx, dead))
    }
}
