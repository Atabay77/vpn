package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 14.12.2026 (eýesi: «Free kodlarda hem Premium ýaly ilkinji ms berene göni»): mugt kodlara 500 KB barlag ýok. */
@RunWith(RobolectricTestRunner::class)
class FreeFirstTest {
    private fun srv(ip: String, flag: String = "🇩🇪") = Server(flag, "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x", ru = flag == "🇷🇺")
    private fun clean() { State.pings.clear(); State.pingTs.clear(); State.chk.clear(); State.bigAt.clear(); Sub.free = emptySet(); Sub.top = emptyList() }

    @Test fun freshFastestWithoutBigCheck() {
        val a = srv("1.0.0.1"); val b = srv("1.0.0.2"); val c = srv("1.0.0.3"); val now = System.currentTimeMillis()
        Sub.free = setOf(a.hp, b.hp, c.hp)
        State.pings[a.key] = 300; State.pingTs[a.key] = now
        State.pings[b.key] = 90; State.pingTs[b.key] = now
        State.pings[c.key] = 40; State.pingTs[c.key] = now - 3 * 60_000L   // 3 minut öň — täze däl
        try {
            assertEquals("soňky 2 minutda ms berenleriň iň çalty (500 KB barlagsyz)", b, State.freeFirst(listOf(a, b, c)))
            assertEquals(90L, State.ms)
        } finally { clean() }
    }

    @Test fun popularFirstAndSpread() {
        val a = srv("1.0.0.1"); val b = srv("1.0.0.2"); val c = srv("1.0.0.3"); val now = System.currentTimeMillis()
        Sub.free = setOf(a.hp, b.hp, c.hp); Sub.top = listOf(a.hp, b.hp)
        listOf(a to 400L, b to 380L, c to 30L).forEach { (s, v) -> State.pings[s.key] = v; State.pingTs[s.key] = now }
        try {
            val got = HashSet<Server>()
            repeat(60) { got.add(State.freeFirst(listOf(a, b, c))!!) }
            assertEquals("köp ulanylýanlardan tötänleýin (hemmeler bir koda dykylmasyn)", setOf(a, b), got)
        } finally { clean() }
    }

    @Test fun badRuAndNaSkipped() {
        val ok = srv("1.0.0.1"); val bad = srv("1.0.0.2"); val ru = srv("1.0.0.3", "🇷🇺"); val na = srv("1.0.0.4"); val now = System.currentTimeMillis()
        Sub.free = setOf(ok.hp, bad.hp, ru.hp, na.hp)
        State.pings[ok.key] = 500; State.pingTs[ok.key] = now
        State.pings[bad.key] = 20; State.pingTs[bad.key] = now; State.chk[bad.key] = Pinger.Full(20, true, "DE", 0) to now
        State.pings[ru.key] = 10; State.pingTs[ru.key] = now
        State.pings[na.key] = -1; State.pingTs[na.key] = now   // iň soňky öz netijesi n/a
        State.crowd = mapOf(na.hp to 15L); State.crowdAt = now   // ortaça ms bar — ýöne öz netijesi n/a
        try {
            assertEquals("erbet / Russiýa / öz netijesi n/a (ortaça ms bolsa hem) — saýlanmaýar", ok, State.freeFirst(listOf(ok, bad, ru, na)))
            assertFalse(State.fresh(na)); assertTrue(State.fresh(ok))
            assertNull("hemmesi erbet / Russiýa — null", State.freeFirst(listOf(bad, ru)))
        } finally { clean(); State.crowd = emptyMap(); State.crowdAt = 0L }
    }

    @Test fun measureOrderOwnThenCrowdThenRest() {   // 1.48.10: gowşak internetde şu telefonda işläni belli kodlar ilki ölçülýär
        val s = (1..5).map { srv("1.0.1.$it") }
        val l = State.sortFirst(s, listOf(s[3].hp, s[1].hp), mapOf(s[4].hp to 200L, s[0].hp to 90L))
        assertEquals(listOf(s[3], s[1], s[0], s[4], s[2]), l)
    }

    @Test fun freeHoldFiveToTen() {   // eýesi (25 we 26.12.2026): Free 5–10 sekuntda birikmeli, 2 sekuntda däl
        assertEquals(5_000L, State.freeHold(0)); assertEquals(9_000L, State.freeHold(4_000)); assertEquals(9_000L, State.freeHold(99_999)); assertEquals(5_000L, State.freeHold(-5))
    }

    @Test fun pingTimestamp() {
        val a = srv("1.0.0.9"); val t0 = System.currentTimeMillis()
        State.pings[a.key] = 120; State.pingTs[a.key] = t0
        try {
            assertTrue(State.fresh(a, t0 + 60_000L))
            assertFalse("2 minutdan köne", State.fresh(a, t0 + State.FRESH_MS + 1))
        } finally { clean() }
    }

    /** 1.48.11: Wi-Fi we mobil internetiň ýady aýry; şu torda ýat ýok bolsa — köne umumy / beýleki tor. */
    @Test fun ownPerNetwork() {
        assertEquals("own_m", State.ownKey("mobile")); assertEquals("own_w", State.ownKey("wifi")); assertEquals("own_w", State.ownKey("?"))
        assertEquals(listOf("a:1", "b:2"), State.ownPick(listOf("a:1 b:2", "c:3", "d:4")))
        assertEquals(listOf("c:3"), State.ownPick(listOf("", "c:3", "d:4")))
        assertEquals(listOf("d:4"), State.ownPick(listOf(" ", "", "d:4")))
        assertEquals(emptyList<String>(), State.ownPick(listOf("", "", "")))
    }
}
