package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.net.ServerSocket
import kotlin.concurrent.thread

/** 1.47.39: birikip durka 100 KB ýükleme barlagy (ýerli HTTP proksi arkaly).
 *  1.47.49: netije üç hili — true (geldi), false (gelmedi), null (belli däl: saýt 3xx/4xx bilen jogap berdi — faýl ýok, serwer günäkär däl). */
@RunWith(RobolectricTestRunner::class)
class DlTest {
    /** Ýerli «proksi»: her soraga salgysyna görä (kod, n baýt) jogap (Content-Length 102400 — n az bolsa birikme kesilýär). */
    private fun proxy(pick: (String) -> Pair<Int, Int>): ServerSocket {
        val ss = ServerSocket(0)
        thread(isDaemon = true) {
            while (true) {
                val c = runCatching { ss.accept() }.getOrNull() ?: break
                thread(isDaemon = true) { runCatching { c.use {
                    val r = it.getInputStream().bufferedReader(); val first = r.readLine() ?: ""
                    while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break }
                    val (code, n) = pick(first)
                    val o = it.getOutputStream()
                    o.write("HTTP/1.1 $code X\r\nContent-Length: 102400\r\nConnection: close\r\n\r\n".toByteArray()); o.write(ByteArray(n)); o.flush()
                } } }
            }
        }
        return ss
    }
    private fun proxy(n: Int, code: Int = 200) = proxy { code to n }
    private val one = listOf("http://example.invalid/100kb")

    @Test fun fullDownloadOk() { val p = proxy(102400); assertEquals(true, State.dlOk(p.localPort, one)); p.close() }
    @Test fun cutDownloadBad() { val p = proxy(30000); assertEquals(false, State.dlOk(p.localPort, one)); p.close() }
    @Test fun errorCodeBad() { val p = proxy(102400, 502); assertEquals(false, State.dlOk(p.localPort, one)); p.close() }   // Xray özi 502/503 berip biler — serwer işlemeýär
    @Test fun deadProxyBad() { val p = ServerSocket(0); val port = p.localPort; p.close(); assertEquals(false, State.dlOk(port, one)) }

    /** 1.47.49: cachefly 100kb.test aýryldy (404) — öň her serwer «ýüklenmedi» diýilip başga serwere geçirilýärdi. */
    @Test fun missingFileUnknown() { val p = proxy(0, 404); assertEquals(null, State.dlOk(p.localPort, one)); p.close() }
    @Test fun redirectUnknown() { val p = proxy(0, 301); assertEquals(null, State.dlOk(p.localPort, one)); p.close() }
    @Test fun firstMissingSecondOk() {
        val p = proxy { if ("/gone" in it) 404 to 0 else 200 to 102400 }
        assertEquals(true, State.dlOk(p.localPort, listOf("http://example.invalid/gone", "http://example.invalid/ok"))); p.close()
    }
    @Test fun missingAndCutStillUnknown() {   // biri 404 (saýt jogap berdi), beýlekisi kesildi — erbet diýilmeýär
        val p = proxy { if ("/gone" in it) 404 to 0 else 200 to 30000 }
        assertEquals(null, State.dlOk(p.localPort, listOf("http://example.invalid/gone", "http://example.invalid/cut"))); p.close()
    }

    /** 1.48.10: haýal hat (gowşak internet) — wagt dolýança 100 KB gelmedi, ýöne maglumat akyp durdy: serwer erbet däl. Doňan (16 KB-dan soň duran) — erbet. */
    private fun drip(chunk: Int, everyMs: Long, total: Int): ServerSocket {
        val ss = ServerSocket(0)
        thread(isDaemon = true) { while (true) { val c = runCatching { ss.accept() }.getOrNull() ?: break
            thread(isDaemon = true) { runCatching { c.use {
                val r = it.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break }
                val o = it.getOutputStream(); o.write("HTTP/1.1 200 X\r\nContent-Length: 102400\r\nConnection: close\r\n\r\n".toByteArray()); o.flush()
                var n = 0; while (n < total) { o.write(ByteArray(chunk)); o.flush(); n += chunk; Thread.sleep(everyMs) }
                Thread.sleep(1500)
            } } } } }
        return ss
    }
    @Test fun slowButFlowingOk() { val p = drip(4000, 60, 100_000); assertEquals(true, State.dlOk(p.localPort, one, maxMs = 900)); p.close() }
    @Test fun frozenBad() { val p = drip(4000, 20, 16_000); assertEquals(false, State.dlOk(p.localPort, one, maxMs = 900)); p.close() }

    /** Barlag salgylary: öli salgylar ýok, hemmesi uly CDN-lerdäki üýtgemeýän faýllar. */
    @Test fun urlsAlive() {
        assertFalse(State.DL_URLS.any { "100kb.test" in it || "tele2" in it })
        assertTrue(State.DL_URLS.size >= 3 && State.DL_URLS.all { it.startsWith("http://") })
    }
}
