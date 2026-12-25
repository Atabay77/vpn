package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.net.InetSocketAddress
import java.net.Proxy
import java.net.ServerSocket
import kotlin.concurrent.thread

/** «VPN barlagy»: saýt barlagy — haýsy jogap «açylýar», haýsysy «açylmaýar»; tunel porty HTTP proksi hökmünde ulanylýar. */
@RunWith(RobolectricTestRunner::class)
class ProofTest {
    private fun server(reply: String?): Pair<Int, MutableList<String>> {
        val s = ServerSocket(0); val seen = java.util.Collections.synchronizedList(mutableListOf<String>())
        thread(isDaemon = true) { while (true) { val c = runCatching { s.accept() }.getOrNull() ?: break
            thread(isDaemon = true) { runCatching { val r = c.getInputStream().bufferedReader(); seen += r.readLine(); while (r.readLine().orEmpty().isNotEmpty()) Unit
                if (reply == null) Thread.sleep(3000) else c.getOutputStream().run { write("HTTP/1.1 $reply\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".toByteArray()); flush() }; c.close() } } } }
        return s.localPort to seen
    }

    @Test fun answers() {
        fun r(reply: String?) = Proof.ask("http://127.0.0.1:${server(reply).first}/", Proxy.NO_PROXY, 700)
        assertTrue(r("204 No Content") > 0); assertTrue(r("302 Found") > 0); assertTrue(r("403 Forbidden") > 0)
        assertEquals(-1, r("503 Service Unavailable")); assertEquals(-1, r(null))
        assertEquals(-1, Proof.ask("http://127.0.0.1:1/", Proxy.NO_PROXY, 700))
    }

    /** Sorag hakykatdanam proksiniň üstünden gidýär (saýtyň ady proksä berilýär — DNS hem serwerde). */
    @Test fun viaProxy() {
        val (port, seen) = server("200 OK")
        assertTrue(Proof.ask("http://saýt-ýok.invalid/x".replace("ý", "y"), Proxy(Proxy.Type.HTTP, InetSocketAddress("127.0.0.1", port)), 1500) > 0)
        assertTrue(seen.first().startsWith("HEAD http://sayt-yok.invalid/x"))
    }

    @Test fun traceText() {
        assertEquals("DE" to "1.2.3.4", Proof.trace("fl=1\nh=www.cloudflare.com\nip=1.2.3.4\nts=1\nloc=DE\ntls=TLSv1.3\n"))
        assertEquals("", Proof.trace("ip=1.2.3.4\nloc=XX\n").first); assertEquals("" to "", Proof.trace("<html>"))
    }

    /** 1.50.4: hiç saýt açylmaýan (Russiýa ýaly) serwer: ýerli proksi diňe ya.ru-a jogap berýär — «al» gelýär, ms saýtlardan öň. */
    @Test fun gameServerWithoutSites() {
        Msg.events.clear(); val s = ServerSocket(0)
        thread(isDaemon = true) { while (true) { val c = runCatching { s.accept() }.getOrNull() ?: break; thread(isDaemon = true) { runCatching { val r = c.getInputStream().bufferedReader(); val l = r.readLine(); while (r.readLine().orEmpty().isNotEmpty()) Unit
            if ("ya.ru" in l) c.getOutputStream().run { write("HTTP/1.1 302 Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".toByteArray()); flush() }; c.close() } } } }
        val u = runCatching { java.net.DatagramSocket(s.localPort + 2) }.getOrNull() ?: return
        thread(isDaemon = true) { val b = ByteArray(99); while (true) { val p = java.net.DatagramPacket(b, 99); runCatching { u.receive(p); u.send(java.net.DatagramPacket(b, p.length, p.address, p.port)) }.getOrNull() ?: break } }
        State.now = State.ON; State.socks = s.localPort; State.active = Server("🇷🇺", "Russia", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@9.9.9.9:443?type=tcp&security=none#x", game = true)
        try { Proof.run("7") } finally { State.now = State.OFF; State.socks = 0; State.active = null; u.close(); s.close() }
        val e = Msg.events.filter { it.optString("g") == "7" }; val pg = e.indexOfFirst { it.has("pg") }
        assertTrue("ms saýtlardan öň", pg >= 0 && pg < e.indexOfFirst { it.optString("w") == "v" }); e[pg].getJSONObject("pg").let { assertTrue(it.getInt("ms") > 0); assertEquals(1, it.getInt("g")) }
        assertEquals(4, e.count { it.optString("w") == "v" && it.getInt("r") == -1 }); assertTrue("serwer diri", e.any { it.optInt("al") == 1 }); assertEquals("done", e.last().optString("ph"))
    }

    /** Täze barlag başlanda könesiniň netijesi ekrana gitmeýär. */
    @Test fun onlyLastRun() {
        Msg.events.clear(); State.now = State.OFF
        val a = thread { Proof.run("1") }; Thread.sleep(5); Proof.run("2"); a.join()
        val ids = Msg.events.filter { it.optString("k") == "prf" }.map { it.optString("g") }
        assertEquals("2", ids.last()); assertTrue(Msg.events.any { it.optString("ph") == "done" && it.optString("g") == "2" }); assertTrue(Msg.events.none { it.optString("ph") == "done" && it.optString("g") == "1" })
        assertTrue(Msg.events.none { it.optString("w") == "v" })   // VPN öçük — «VPN bilen» ýok
    }
}
