package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment

/** 1.47.90: VPN-i öçürip-açanda şol serwere gaýtadan birikmesin — soňky 3 birikilen serwer awtomatik saýlawda bolmaýar. */
@RunWith(RobolectricTestRunner::class)
class RecentTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")

    @Test fun lastThreeRemembered() {
        val ctx = RuntimeEnvironment.getApplication()
        ctx.getSharedPreferences("p", 0).edit().remove("recent").apply()
        listOf("1.0.0.1:443", "1.0.0.2:443", "1.0.0.3:443", "1.0.0.4:443").forEach { State.recentAdd(ctx, it) }
        assertEquals(listOf("1.0.0.4:443", "1.0.0.3:443", "1.0.0.2:443"), State.recent(ctx))   // 4-nji birikmeden soň 1-nji ýene saýlanyp biler
        State.recentAdd(ctx, "1.0.0.3:443")
        assertEquals(listOf("1.0.0.3:443", "1.0.0.4:443", "1.0.0.2:443"), State.recent(ctx))   // gaýtalanmaýar, iň täzesi öňde
    }

    @Test fun avoidsRecentKeepsSomething() {
        val s = (1..6).map { srv("1.0.0.$it") }
        val rec = listOf(s[0].hp, s[1].hp, s[2].hp)
        assertEquals(s.drop(3), State.avoidRecent(s, rec))                       // köp serwer — soňky 3-si ýok
        assertEquals(listOf(s[2]), State.avoidRecent(s.take(3), rec))            // 3 serwer — iň köne (3-nji) galýar, öňki 2-si ýok
        assertEquals(listOf(s[1]), State.avoidRecent(s.take(2), rec))            // 2 serwer — soňky birikilen ýok
        assertEquals(listOf(s[0]), State.avoidRecent(listOf(s[0]), rec))         // ýeke serwer — başga ýol ýok, şoňa
        assertEquals(s, State.avoidRecent(s, emptyList()))
    }

    /** 02.01.2027: öçürilenden soň 1 minudyň içinde — başga serwer; giç — ýene maslahat berilýän serwer. VPN açykka çalşylanda — hemişe başgasy. */
    @Test fun avoidOnlyWithinOneMinute() {
        val ctx = RuntimeEnvironment.getApplication(); val t = 1_800_000_000_000L
        ctx.getSharedPreferences("p", 0).edit().remove("offAt").apply()
        assertEquals(false, State.avoidNow(ctx, false, t))             // hiç öçürilmedik
        State.offMark(ctx, t)
        assertEquals(true, State.avoidNow(ctx, false, t + 1_000))
        assertEquals(true, State.avoidNow(ctx, false, t + 59_999))
        assertEquals(false, State.avoidNow(ctx, false, t + 60_000))
        assertEquals(false, State.avoidNow(ctx, false, t - 5_000))     // telefonyň sagady yza süýşürilen
        assertEquals(true, State.avoidNow(ctx, true, t + 600_000))
    }
}
