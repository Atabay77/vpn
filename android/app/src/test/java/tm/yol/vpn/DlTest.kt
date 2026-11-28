package tm.yol.vpn

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.net.ServerSocket
import kotlin.concurrent.thread

/** 1.47.39: birikip durka 100 KB ýükleme barlagy (ýerli HTTP proksi arkaly). */
@RunWith(RobolectricTestRunner::class)
class DlTest {
    /** Ýerli «proksi»: her soraga n baýt jogap (Content-Length 102400 — n az bolsa birikme kesilýär). */
    private fun proxy(n: Int, code: Int = 200): ServerSocket {
        val ss = ServerSocket(0)
        thread(isDaemon = true) {
            while (true) {
                val c = runCatching { ss.accept() }.getOrNull() ?: break
                thread(isDaemon = true) { runCatching { c.use {
                    val r = it.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break }
                    val o = it.getOutputStream()
                    o.write("HTTP/1.1 $code OK\r\nContent-Length: 102400\r\nConnection: close\r\n\r\n".toByteArray()); o.write(ByteArray(n)); o.flush()
                } } }
            }
        }
        return ss
    }

    @Test fun fullDownloadOk() { val p = proxy(102400); assertTrue(State.dlOk(p.localPort, listOf("http://example.invalid/100kb"))); p.close() }
    @Test fun cutDownloadBad() { val p = proxy(30000); assertFalse(State.dlOk(p.localPort, listOf("http://example.invalid/100kb"))); p.close() }
    @Test fun errorCodeBad() { val p = proxy(102400, 502); assertFalse(State.dlOk(p.localPort, listOf("http://example.invalid/100kb"))); p.close() }
    @Test fun deadProxyBad() { val p = ServerSocket(0); val port = p.localPort; p.close(); assertFalse(State.dlOk(port, listOf("http://example.invalid/100kb"))) }
}
