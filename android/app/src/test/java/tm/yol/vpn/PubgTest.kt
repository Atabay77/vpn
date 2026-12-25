package tm.yol.vpn

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.net.DatagramPacket
import java.net.DatagramSocket
import kotlin.concurrent.thread

/** 1.47.41: PUBG — UDP barlagy (birikmezden öň) we oýun wagtynda UDP gözegçiligi üçin sazlama. */
@RunWith(RobolectricTestRunner::class)
class PubgTest {
    private val ss = "ss://aes-256-gcm:pw@5.6.7.8:8388#B"

    @Test fun fullConfigAddsUdpOnlyForGame() {
        val g = Server("🇷🇺", "R", "PUBG 1", "SS", ss, game = true)
        val n = Server("🇩🇪", "G", "A", "SS", ss.replace("5.6.7.8", "5.6.7.9"))
        val ports = IntArray(2 * Pinger.STRIDE) { 42000 + it }
        val (cfg, used) = Pinger.config(listOf(g, n), ports, full = true)
        val ins = JSONObject(cfg).getJSONArray("inbounds")
        assertEquals(6 + 4, ins.length())   // PUBG: 4 + 2 UDP; adaty: 4
        val udp = (0 until ins.length()).map { ins.getJSONObject(it) }.filter { it.getJSONObject("settings").optString("network") == "udp" }
        assertEquals(listOf("8.8.8.8", "1.1.1.1"), udp.map { it.getJSONObject("settings").getString("address") })
        assertEquals(listOf(42004, 42005), udp.map { it.getInt("port") })
        assertEquals(42006, used[1])   // ikinji serwer — STRIDE-den soň
        val rules = JSONObject(cfg).getJSONObject("routing").getJSONArray("rules")
        assertEquals(6, rules.getJSONObject(0).getJSONArray("inboundTag").length())
        assertEquals(4, rules.getJSONObject(1).getJSONArray("inboundTag").length())
    }

    /** Ýerli UDP «DNS»: jogap berýär (A ýazgysy bilen) ýa-da dymýar. */
    private fun udpDns(answer: Boolean): DatagramSocket {
        val so = DatagramSocket(0)
        thread(isDaemon = true) {
            val buf = ByteArray(1500)
            while (true) {
                val p = DatagramPacket(buf, buf.size); runCatching { so.receive(p) }.getOrNull() ?: break
                if (!answer) continue
                val q = buf.copyOf(p.length); q[2] = 0x81.toByte(); q[3] = 0x80.toByte(); q[7] = 1
                runCatching { so.send(DatagramPacket(q, q.size, p.address, p.port)) }
            }
        }
        return so
    }

    @Test fun udpDnsRtt() {
        val a = udpDns(true); assertTrue(Pinger.udpDns(a.localPort) > 0); a.close()
        val b = udpDns(false); assertEquals(-1L, Pinger.udpDns(b.localPort, 600)); b.close()
    }

    @Test fun udpCheckFallsBackToSecondResolver() {
        val dead = udpDns(false); val live = udpDns(true)
        val ports = IntArray(Pinger.STRIDE); ports[4] = dead.localPort; ports[5] = live.localPort
        assertTrue(Pinger.udpCheck(ports, 0) > 0)
        live.close(); dead.close()
    }

    @Test fun badWhenUdpFails() {
        val g = Server("🇷🇺", "R", "PUBG 1", "SS", ss, game = true)
        Sub.list = listOf(g)
        State.chk[g.key] = Pinger.Full(120, true, "RU", 200, 80) to System.currentTimeMillis()
        assertFalse(State.bad(g))
        State.chk[g.key] = Pinger.Full(120, true, "RU", 200, -1) to System.currentTimeMillis()
        assertTrue(State.noUdp(g)); assertFalse(State.bad(g))   // 1.47.44: UDP geçmeýär — PUBG-a ýaramaýar, ýöne n/a däl (internet işleýär)
        val n = Server("🇩🇪", "G", "A", "SS", ss.replace("5.6.7.8", "5.6.7.9"))
        State.chk[n.key] = Pinger.Full(120, true, "DE", 200, 0) to System.currentTimeMillis()
        assertFalse(State.bad(n)); assertFalse(State.noUdp(n))   // adaty serwer — UDP barlanmaýar
        State.chk[n.key] = Pinger.Full(120, false, "DE", 200, 0) to System.currentTimeMillis()
        assertTrue(State.bad(n)); assertEquals("DNS işlemeýär", State.badWhy(n))   // 1.47.44: n/a sebäbi pozulmaýar
        State.chk.clear(); Sub.list = emptyList()
    }

    /** 1.47.42: PUBG ähli ýurtlar (oýna goýberse — UDP); «Awtomatik» Russiýa birikmeýär (baýdak ýa-da ölçenen çykyş). */
    @Test fun allCountriesAutoNotRussia() {
        val b = ss.substringBefore('#')
        val l = Sub.parse("$b#🇩🇪 Germaniýa · 🎮 tm\n${b.replace("5.6.7.8", "5.6.7.7")}#🇷🇺 Russia · 🎮 tm")
        val de = l[0]; val ru = l[1]
        assertTrue(de.game && !de.ru); assertTrue(ru.game && ru.ru)
        Sub.list = l
        State.chk[de.key] = Pinger.Full(120, true, "DE", 200, 80) to System.currentTimeMillis()
        assertFalse(State.bad(de)); assertFalse(State.ruOf(de))   // Germaniýa PUBG — indi bolýar (öň n/a)
        State.chk[de.key] = Pinger.Full(120, true, "DE", 200, -1) to System.currentTimeMillis()
        assertTrue(State.noUdp(de)); assertFalse(State.bad(de))   // UDP geçmese — oýna goýbermeýär (PUBG-da saýlanmaýar), internet üçin n/a däl
        State.chk[de.key] = Pinger.Full(120, true, "RU", 200, 80) to System.currentTimeMillis()
        assertTrue(State.ruOf(de)); assertFalse(State.bad(de))   // çykyşy Russiýa — PUBG-da bolýar, «Awtomatik» däl
        assertTrue(State.ruOf(ru))
        State.chk.clear(); Sub.list = emptyList()
    }

    @Test fun gameTunConfigSplitsUdpWithStats() {
        val j = JSONObject(Cfg.full(ss, true, 30000, 30001, game = true))
        val outs = j.getJSONArray("outbounds"); val tags = (0 until outs.length()).map { outs.getJSONObject(it).getString("tag") }
        assertTrue("pudp" in tags)
        assertTrue(j.getJSONObject("policy").getJSONObject("system").getBoolean("statsOutboundDownlink"))
        assertTrue(j.has("stats"))
        assertEquals("UseIPv4", j.getJSONObject("dns").getString("queryStrategy"))
        val rules = j.getJSONObject("routing").getJSONArray("rules"); val last = rules.getJSONObject(rules.length() - 1)
        assertEquals("udp", last.getString("network")); assertEquals("pudp", last.getString("outboundTag"))
        assertEquals("dns-out", rules.getJSONObject(0).getString("outboundTag"))   // DNS (53) öňki ýaly — oýnuň UDP düzgüninden öň
        // 1.50.0: UDP aýratyn çykyşy adaty serwerde hem (oýun wagty — Play.kt), ýöne DNS öňki ýaly (IPv4-e çäklenmeýär)
        val k = JSONObject(Cfg.full(ss, true, 30000, 30001))
        val ko = k.getJSONArray("outbounds"); assertTrue((0 until ko.length()).any { ko.getJSONObject(it).getString("tag") == "pudp" }); assertFalse(k.getJSONObject("dns").has("queryStrategy"))
        assertEquals("tcp://1.1.1.1:53", k.getJSONObject("dns").getJSONArray("servers").getString(0))
    }
}
