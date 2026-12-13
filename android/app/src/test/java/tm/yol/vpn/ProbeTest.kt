package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.48.4: kod synagy — barlag kody, bota iberilýän usul (pm), TCP elek. */
@RunWith(RobolectricTestRunner::class)
class ProbeTest {
    private fun srv(ip: String) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x")

    @Test fun controlsAreFastestOwnMsWithin10Min() {
        val a = srv("1.0.0.1"); val b = srv("1.0.0.2"); val c = srv("1.0.0.3"); val d = srv("1.0.0.4")
        val now = 1_000_000_000L
        val p = mapOf(a.key to 300L, b.key to -1L, c.key to 120L, d.key to 200L)
        assertEquals(listOf(c, d), Probe.controls(listOf(a, b, c, d), p, now - 60_000L, now))
        assertTrue(Probe.controls(listOf(a, b, c, d), p, now - 11 * 60_000L, now).isEmpty())   // köne ölçeg — barlag kody ýok
        assertTrue(Probe.controls(listOf(b), p, now, now).isEmpty())
    }

    @Test fun pmRules() {
        assertEquals(2, Probe.pmOf(2, ctlOk = true, anyOk = false))     // barlag kody işledi — bir telefon ýeterlik
        assertNull(Probe.pmOf(2, ctlOk = false, anyOk = false))          // barlag kody hem işlemedi — internet erbet, iberilmeýär
        assertEquals(1, Probe.pmOf(2, ctlOk = false, anyOk = true))      // barlag işlemedi, ýöne käbir kod işledi — köne düzgün (2 telefon)
        assertEquals(1, Probe.pmOf(0, ctlOk = false, anyOk = false))     // barlag kody ýok — 2 telefon
    }

    @Test fun tcpRefusedIsFastFalse() {
        val ss = java.net.ServerSocket(0); val port = ss.localPort; ss.close()   // ýapyk port — derrew ret
        val t0 = System.currentTimeMillis()
        assertFalse(Probe.tcp("127.0.0.1", port, 2000))
        assertTrue(System.currentTimeMillis() - t0 < 1500)
        java.net.ServerSocket(0).use { s2 -> assertTrue(Probe.tcp("127.0.0.1", s2.localPort, 2000)) }
    }
}
