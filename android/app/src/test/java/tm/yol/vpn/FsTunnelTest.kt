package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.io.File
import java.net.ServerSocket
import java.net.Socket
import java.net.URL
import kotlin.concurrent.thread

/** 1.47.35: öňdäki VPS göni açylmasa (Türkmen interneti) — VPN birikdirilen bolsa Fs tunel (ýerli HTTP proksi) arkaly gidýär. */
@RunWith(RobolectricTestRunner::class)
class FsTunnelTest {
    @Test fun viaTunnelWhenDirectFails() {
        val relay = listOf("../../relay/relay.py", "../relay/relay.py", "relay/relay.py").map { File(it) }.firstOrNull { it.exists() }
        assumeTrue("relay.py tapylmady", relay != null)
        val port = ServerSocket(0).use { it.localPort }
        val dead = ServerSocket(0).use { it.localPort }   // ýapyk port — «göni ýetip bolmaýar»
        val data = kotlin.io.path.createTempDirectory("tvrelay").toFile()
        val pb = ProcessBuilder("python3", relay!!.absolutePath).redirectErrorStream(true)
        pb.environment()["PORT"] = port.toString(); pb.environment()["DATA"] = data.absolutePath
        val pr = pb.start()
        // «tunel»: HTTP proksi ýaly — gelen birikmäni relaýa geçirýär
        val px = ServerSocket(0); var used = 0
        thread(isDaemon = true) {
            while (true) {
                val a = runCatching { px.accept() }.getOrNull() ?: break; used++
                val b = Socket("127.0.0.1", port)
                thread(isDaemon = true) { runCatching { a.getInputStream().copyTo(b.getOutputStream()) } }
                thread(isDaemon = true) { runCatching { b.getInputStream().copyTo(a.getOutputStream()); a.close() } }
            }
        }
        try {
            for (i in 0 until 50) { if (runCatching { URL("http://127.0.0.1:$port/health").readText().startsWith("ok ") }.getOrDefault(false)) break; Thread.sleep(100) }
            Sub.meta("#tvdb: http://127.0.0.1:$dead\n#tvrel: http://127.0.0.1:$dead\nss://x@1.1.1.1:1#a")
            State.now = State.OFF; State.socks = 0
            assertFalse("VPN ýok — göni ýol işlemeýär", Fs.write("g/aaa", "v1.one"))
            State.now = State.ON; State.socks = px.localPort
            assertTrue("VPN bar — tunel arkaly", Fs.write("g/aaa", "v1.one"))
            assertEquals(listOf("aaa"), Fs.query("", "g", null, 10)!!.map { it.first })
            assertFalse("serwer jogap berdi (bar) — beýleki ýola geçilmeýär", Fs.write("g/aaa", "v1.two"))
            assertTrue(used >= 2)
        } finally { State.now = State.OFF; State.socks = 0; px.close(); pr.destroy(); data.deleteRecursively() }
    }
}
