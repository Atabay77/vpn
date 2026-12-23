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

    /** Täze barlag başlanda könesiniň netijesi ekrana gitmeýär. */
    @Test fun onlyLastRun() {
        Msg.events.clear(); State.now = State.OFF
        val a = thread { Proof.run("1") }; Thread.sleep(5); Proof.run("2"); a.join()
        val ids = Msg.events.filter { it.optString("k") == "prf" }.map { it.optString("g") }
        assertEquals("2", ids.last()); assertTrue(Msg.events.any { it.optString("ph") == "done" && it.optString("g") == "2" }); assertTrue(Msg.events.none { it.optString("ph") == "done" && it.optString("g") == "1" })
        assertTrue(Msg.events.none { it.optString("w") == "v" })   // VPN öçük — «VPN bilen» ýok
    }
}
