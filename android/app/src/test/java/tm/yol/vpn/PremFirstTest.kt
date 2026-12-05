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
}
