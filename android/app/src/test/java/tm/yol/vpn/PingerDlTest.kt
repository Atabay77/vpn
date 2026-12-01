package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.ServerSocket
import java.net.Socket
import kotlin.concurrent.thread

/** 1.47.50: birikmezden öňki ýükleme barlagy (Pinger.dlKbps) — «ms bar, hiç zat açylmaýar» serwerler (maglumat başlap DURÝAR) erbet bolmaly;
 *  haýal, ýöne gelýän serwer — gowy; saýt jogap bermese — belli däl (serwer günäkär diýilmeýär). */
class PingerDlTest {
    /** Ýerli «serwer» (dokodemo-door-yň aňyrsy ýaly): her birikmä [serve] jogap berýär. */
    private fun server(serve: (Socket) -> Unit): ServerSocket {
        val ss = ServerSocket(0)
        thread(isDaemon = true) {
            while (true) {
                val c = runCatching { ss.accept() }.getOrNull() ?: break
                thread(isDaemon = true) { runCatching { c.use {
                    val r = it.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break }
                    serve(it)
                } } }
            }
        }
        return ss
    }
    private fun head(s: Socket, code: Int = 200) = s.getOutputStream().apply { write("HTTP/1.1 $code X\r\nContent-Length: 285314\r\nConnection: close\r\n\r\n".toByteArray()); flush() }

    @Test fun fastFullOk() {
        val ss = server { head(it); it.getOutputStream().apply { write(ByteArray(102400)); flush() } }
        val k = Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 4000); ss.close()
        assertTrue("tiz: $k", k >= Pinger.MIN_KBPS)
        assertTrue(Pinger.Full(100, true, "", k).ok)
    }
    /** DPI: ilkinji ~16 KB gelýär, soň hiç zat — öň «belli däl» (geçýärdi), indi 0 (erbet). */
    @Test fun freezeAfter16kbBad() {
        val ss = server { head(it); it.getOutputStream().apply { write(ByteArray(16000)); flush() }; Thread.sleep(6000) }
        val k = Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 5000); ss.close()
        assertEquals(0, k)
        assertFalse("doňýan serwer — Awtomatik birikmeýär", Pinger.Full(100, true, "", k).ok)
    }
    @Test fun cutMidwayBad() {
        val ss = server { head(it); it.getOutputStream().apply { write(ByteArray(20000)); flush() } }   // soň birikme ýapylýar
        assertEquals(0, Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 4000)); ss.close()
    }
    @Test fun missingFileUnknown() {
        val ss = server { head(it, 404) }
        val k = Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 4000); ss.close()
        assertEquals(-1, k)
        assertTrue("saýtyň günäsi — serwer erbet diýilmeýär", Pinger.Full(100, true, "", k).ok)
    }
    @Test fun noAnswerUnknown() {
        val ss = server { Thread.sleep(4000) }   // soragy okaýar, jogap ýok
        assertEquals(-1, Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 2000)); ss.close()
    }
    /** Haýal, ýöne gelýär (~13 KB/s) — wagt dolanda tizlik hasaplanýar, serwer gowy. */
    @Test fun slowButFlowingOk() {
        val ss = server { head(it); val o = it.getOutputStream(); repeat(40) { o.write(ByteArray(4096)); o.flush(); Thread.sleep(300) } }
        val k = Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 3000); ss.close()
        assertTrue("haýal, ýöne gelýär: $k", k >= Pinger.MIN_KBPS)
    }
    /** 1.47.51: birikmezden öň 500 KB — doly gelse gowy; 300 KB-dan soň doňsa (100 KB barlagdan geçýärdi) — erbet. */
    @Test fun big500kbOk() {
        val ss = server { head(it); it.getOutputStream().apply { write(ByteArray(Pinger.DL_BIG)); flush() } }
        val k = Pinger.dlKbps(ss.localPort, path = Pinger.DL_BIG_PATH, max = Pinger.DL_BIG, stallMs = 1500, deadlineMs = 5000); ss.close()
        assertTrue("500 KB geldi: $k", k >= State.GOOD_KBPS)
    }
    @Test fun big500kbFreezeAt300kbBad() {
        val ss = server { head(it); it.getOutputStream().apply { write(ByteArray(300_000)); flush() }; Thread.sleep(6000) }
        assertTrue("100 KB barlag muny görmeýärdi", Pinger.dlKbps(ss.localPort, stallMs = 1500, deadlineMs = 5000) >= Pinger.MIN_KBPS)
        val k = Pinger.dlKbps(ss.localPort, path = Pinger.DL_BIG_PATH, max = Pinger.DL_BIG, stallMs = 1500, deadlineMs = 5000); ss.close()
        assertEquals("500 KB barlag — doňdy", 0, k)
    }
    @Test fun deadUrlGone() {
        assertFalse(Pinger.DL_HOST == "cachefly.cachefly.net" || "100kb.test" in Pinger.DL_PATH)
    }
}
