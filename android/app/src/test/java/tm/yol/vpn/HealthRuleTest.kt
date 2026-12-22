package tm.yol.vpn

import org.json.JSONObject
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.net.ServerSocket
import kotlin.concurrent.thread

/** 1.48.10: «birikenden 3–4 minut soň düwme gyzyl bolýar, serwer bolsa işleýär» — gyzyl düzgüni (Health). */
@RunWith(RobolectricTestRunner::class)
class HealthRuleTest {
    private val yes = { true }; private val no = { false }

    @Test fun reallyDeadServerIsRed() {
        val h = Health()
        assertFalse("birinji jogapsyzlyk — heniz gyzyl däl", h.ping(false, 0, false, 1000, yes)); assertTrue("indiki barlag çalt", h.shaky); assertFalse(h.dead)
        assertTrue("ikinji — gyzyl, bota habar", h.ping(false, 0, false, 21_000, yes)); assertTrue(h.dead)
        assertFalse("şol ýagdaý — bota gaýtadan däl", h.ping(false, 0, false, 41_000, yes)); assertTrue(h.dead)
        assertFalse(h.ping(true, 0, false, 45_000, yes)); assertFalse("jogap geldi — derrew ýaşyl", h.dead); assertFalse(h.shaky)
    }

    @Test fun dataFlowMeansAlive() {   // ulanyjy wideo görýär: TLS soragy ýetişmeýär, ýöne serwerden maglumat gelip dur
        val h = Health()
        for (i in 1..20) { assertFalse(h.ping(false, 60_000, false, i * 20_000L, yes)); assertFalse(h.dead) }
        assertFalse(h.ping(false, 500, false, 420_000, yes)); assertTrue("birnäçe baýt — subutnama däl", h.shaky)
        assertTrue(h.ping(false, 500, false, 440_000, yes))
    }

    @Test fun ownMeasurementIsNotServersFault() {
        val h = Health()
        var t = 240_000L   // birikenden 4 minut soň programma öňe çykdy — ölçeg başlandy
        while (t < 240_000L + 85_000L) { assertFalse(h.ping(false, 0, true, t, yes)); assertFalse("öz ölçegimiz barýar", h.dead); assertTrue(h.shaky); t += 15_000 }
        assertFalse(h.ping(true, 0, false, t, yes)); assertFalse(h.shaky)
        // ölçeg asla gutarmasa hem hakyky ölen serwer görünýär
        val d = Health(); t = 0L; var red = -1L
        while (t < 300_000L && red < 0) { t += 10_000; if (d.ping(false, 0, true, t, yes)) red = t }
        assertTrue("iň köp ~2 minut: $red", red in 90_000L..130_000L)
    }

    @Test fun phoneOfflineIsNotServersFault() {
        val h = Health()
        h.ping(false, 0, false, 1000, no); assertFalse(h.ping(false, 0, false, 2000, no)); assertFalse(h.dead)
        assertTrue("internet geldi, serwer jogap bermeýär", h.ping(false, 0, false, 3000, yes))
        assertFalse(h.ping(false, 0, false, 4000, no)); assertFalse("telefonyň interneti gitdi", h.dead)
    }

    @Test fun dnsSeparateFromFlow() {
        val h = Health()
        assertFalse(h.dns(false, false, yes)); assertFalse(h.dns(false, false, yes)); assertFalse(h.dead); assertTrue(h.dnsShaky)
        assertFalse(h.ping(true, 1_000_000, false, 1, yes)); assertTrue("maglumat akymy DNS-i subut etmeýär", h.dnsShaky)
        assertTrue(h.dns(false, false, yes)); assertTrue(h.dead)
        h.alive(); assertTrue("ping bar, DNS ýok — şonda-da gyzyl", h.dead)
        assertFalse(h.dns(true, false, yes)); assertFalse(h.dead)
        for (i in 1..9) assertFalse("ölçeg barýarka sanalmaýar", h.dns(false, true, yes)); assertFalse(h.dead)
        assertTrue("Xray 3 DNS serwerini synaýança garaşylýar (3 × 4 sn)", Health.DNS_MS >= 12_500)
    }

    @Test fun resetOnNewConnection() { val h = Health(); repeat(2) { h.ping(false, 0, false, 1, yes) }; repeat(3) { h.dns(false, false, yes) }; h.reset(); assertFalse(h.dead); assertFalse(h.shaky) }

    @Test fun xrayStats() {
        val m = Health.stats("proxy,uplink,1200;proxy,downlink,53000;pudp,uplink,40;direct,downlink,7;bozuk;x,y,z;proxy,downlink,1000;")
        assertArrayEquals(longArrayOf(1200, 54000), m["proxy"]); assertArrayEquals(longArrayOf(40, 0), m["pudp"]); assertTrue(Health.stats("").isEmpty())
    }

    /** Sanaç hemme VPN sazlamasynda (öň diňe PUBG); ýalňyz ms ölçeginde ýok. */
    @Test fun statsInEveryTunnel() {
        val ss = "ss://aes-256-gcm:pw@5.6.7.8:8388#B"
        for (g in listOf(false, true)) {
            val c = JSONObject(Cfg.full(ss, true, 21000, 21001, g)); assertTrue(c.has("stats")); assertTrue(c.getJSONObject("policy").getJSONObject("system").getBoolean("statsOutboundDownlink"))
            assertEquals("proxy", c.getJSONArray("outbounds").getJSONObject(0).getString("tag"))
        }
        assertFalse(JSONObject(Cfg.full(ss, false)).has("stats"))
    }

    @Test fun measureLessWhileConnected() {
        assertEquals(120_000L, Health.measureEvery(false, false)); assertEquals(30_000L, Health.measureEvery(false, true))
        assertTrue("VPN açyk — bota hasabatdan ýygy däl", Health.measureEvery(true, false) >= 600_000L); assertTrue(Health.measureEvery(true, true) >= 120_000L)
    }

    private fun http(code: Int): ServerSocket {
        val ss = ServerSocket(0)
        thread(isDaemon = true) { while (true) { val c = runCatching { ss.accept() }.getOrNull() ?: break
            runCatching { c.use { val r = it.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break }
                it.getOutputStream().apply { write("HTTP/1.1 $code X\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".toByteArray()); flush() } } } } }
        return ss
    }
    @Test fun secondAddress() {
        http(204).use { assertTrue(State.plainOk(it.localPort, "http://example.invalid/generate_204")) }
        http(503).use { assertFalse("Xray serwere ýetip bilmedi", State.plainOk(it.localPort, "http://example.invalid/generate_204")) }
        val dead = ServerSocket(0); val p = dead.localPort; dead.close(); assertFalse(State.plainOk(p, "http://example.invalid/generate_204"))
        assertFalse("iki salgy dürli kompaniýa", "gstatic" in State.PING2 || "google" in State.PING2)
    }
}
