package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.53: Premium — garaşmazdan ilki ms beren Premium serwere (500 KB barlag ýok); mugt serwerler bu saýlawa girmeýär. */
@RunWith(RobolectricTestRunner::class)
class PremFirstTest {
    @org.junit.Before fun noNet() { State.app = null }   // başga synagdan galan Context «internet ýok» diýýärdi (State.offline)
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
    /** 14.12.2026: elle saýlanan mugt serwer — göni (soňky 2 minutda ms beren); erbet bellenen — ýok; PUBG serweri öňki ýaly 500 KB barlag bilen. */
    @Test fun freeDirectManual() {
        val ctx = org.robolectric.RuntimeEnvironment.getApplication()
        val ok = srv("5.5.5.5"); val dead = srv("6.6.6.6"); val pg = Server("🇷🇺", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@7.7.7.7:443?type=tcp&security=none#x", game = true)
        Sub.free = setOf(ok.hp, dead.hp, pg.hp)
        val now = System.currentTimeMillis()
        State.chk.clear(); State.bigAt.clear()
        State.pings[ok.key] = 120; State.pingTs[ok.key] = now
        State.pings[dead.key] = 120; State.pingTs[dead.key] = now
        State.chk[dead.key] = Pinger.Full(120, true, "DE", 0) to now   // birikip durka ýüklemedi — erbet
        State.chk[pg.key] = Pinger.Full(120, true, "RU", 0) to now; State.bigAt[pg.key] = now
        State.pings[pg.key] = 120; State.pingTs[pg.key] = now
        try {
            assertEquals("ms bar — 500 KB barlagsyz göni", true, State.freeOk(ctx, ok))
            assertEquals("erbet bellenen — ýok", false, State.freeOk(ctx, dead))
            assertEquals("PUBG — öňki ýaly 500 KB barlag (geçmedi)", false, State.freeOk(ctx, pg))
        } finally { State.chk.clear(); State.bigAt.clear(); State.pings.clear(); State.pingTs.clear(); Sub.free = emptySet() }
    }
}
