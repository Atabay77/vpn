package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.81: ähli telefonlaryň ortaça ms-i (bot «…cm») — täze bolsa görkezilýär, Premium-a öz ölçegine garaşman birikilýär. */
@RunWith(RobolectricTestRunner::class)
class CrowdTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")

    @Test fun freshOnly() {
        val a = srv("2.0.0.1"); val now = System.currentTimeMillis()
        State.crowd = mapOf(a.hp to 140L); State.crowdAt = now
        try {
            assertEquals(140L, State.crowdOf(a, now))
            assertNull("12 minutdan köne — ulanylmaýar", State.crowdOf(a, now + 13 * 60_000L))
            assertNull(State.crowdOf(srv("2.0.0.2"), now))
        } finally { State.crowd = emptyMap(); State.crowdAt = 0L }
    }

    @Test fun premiumWithoutOwnPing() {
        val f = srv("1.0.0.1"); val p1 = srv("3.0.0.1"); val p2 = srv("3.0.0.2")
        Sub.free = setOf(f.hp); State.pings.clear(); State.pingAt = 0L
        State.crowd = mapOf(f.hp to 50L, p1.hp to 300L, p2.hp to 120L); State.crowdAt = System.currentTimeMillis()
        try {
            assertEquals("iň gowy ortaça ms-li Premium — derrew (mugt däl)", p2, State.premFirst(listOf(f, p1, p2)))
            assertEquals(120L, State.ms)
        } finally { State.crowd = emptyMap(); State.crowdAt = 0L; Sub.free = emptySet() }
    }
}
