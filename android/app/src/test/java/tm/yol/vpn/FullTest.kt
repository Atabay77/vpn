package tm.yol.vpn

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.ServerSocket
import kotlin.concurrent.thread

class FullTest {
    @Test fun fullConfigHasFourPortsPerServer() {
        val s = Server("🇩🇪", "G", "A", "VLESS", "vless://11111111-2222-3333-4444-555555555555@1.2.3.4:443?type=tcp&security=tls&sni=x.com#A")
        val (cfg, used) = Pinger.config(listOf(s), intArrayOf(41001, 41002, 41003, 41004), full = true)
        val j = JSONObject(cfg); val ins = j.getJSONArray("inbounds")
        assertEquals(4, ins.length()); assertEquals(41001, used[0])
        val addrs = (0 until 4).map { ins.getJSONObject(it).getJSONObject("settings").getString("address") }
        assertEquals(listOf("www.gstatic.com", "1.1.1.1", "ip-api.com", "ajax.googleapis.com"), addrs)   // 1.47.50: cachefly 100kb.test aýryldy
        assertEquals(4, j.getJSONObject("routing").getJSONArray("rules").getJSONObject(0).getJSONArray("inboundTag").length())
    }

    private fun httpServer(body: ByteArray, reqs: Int = 1): ServerSocket {
        val ss = ServerSocket(0)
        thread { runCatching { repeat(reqs) { ss.accept().use { c -> val r = c.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break }
            c.getOutputStream().write("HTTP/1.1 200 OK\r\nContent-Length: ${body.size}\r\n\r\n".toByteArray() + body); c.getOutputStream().flush() } } } }
        return ss
    }

    @Test fun okNeedsDnsAndDownload() {
        assertTrue(Pinger.Full(100, true, "DE", 200).ok)
        assertFalse(Pinger.Full(100, false, "DE", 200).ok)   // DNS ýok — hiç zat açylmaýar
        assertTrue(Pinger.Full(100, true, "DE", -1).ok)     // 1.47.46: ýükleme jogaby gelmedi — belli däl, n/a däl
        assertFalse(Pinger.Full(100, true, "DE", 0).ok)     // ölçendi: diýen ýaly hiç zat gelmedi
        assertTrue(Pinger.Full(100, true, "DE", 6).ok)      // haýal, ýöne işleýär (parallel barlag)
        assertFalse(Pinger.Full(-1, true, "DE", 200).ok)
    }

    /** 1.47.86: birikmezden öňki doly barlag (big) — DNS / ýurt ýükleme bilen bir wagtda (yzly-yzyna däl), netijeler ýitmeýär. */
    @Test fun bigCheckParallel() {
        fun srv(h: (java.net.Socket) -> Unit) = ServerSocket(0).also { ss -> thread(isDaemon = true) { while (true) { val c = runCatching { ss.accept() }.getOrNull() ?: break
            thread(isDaemon = true) { runCatching { c.use(h) } } } } }
        val ping = srv { c -> val r = c.getInputStream().bufferedReader(); val o = c.getOutputStream()
            while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) { o.write("HTTP/1.1 204 No Content\r\nContent-Length: 0\r\n\r\n".toByteArray()); o.flush() } } }
        val dns = srv { c -> val inp = java.io.DataInputStream(c.getInputStream()); val n = inp.readUnsignedShort(); val q = ByteArray(n); inp.readFully(q)
            Thread.sleep(300); q[2] = 0x81.toByte(); q[3] = 0x80.toByte(); q[7] = 1; c.getOutputStream().write(byteArrayOf((n shr 8).toByte(), n.toByte()) + q) }
        val head = { c: java.net.Socket -> val r = c.getInputStream().bufferedReader(); while (true) { val l = r.readLine() ?: break; if (l.isEmpty()) break } }
        val cc = srv { c -> head(c); Thread.sleep(1500); c.getOutputStream().apply { write("HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nDE".toByteArray()); flush() } }
        val dl = srv { c -> head(c); Thread.sleep(1500); c.getOutputStream().apply { write("HTTP/1.1 200 OK\r\nContent-Length: ${Pinger.DL_BIG}\r\n\r\n".toByteArray()); write(ByteArray(Pinger.DL_BIG)); flush() } }
        val ports = intArrayOf(ping.localPort, dns.localPort, cc.localPort, dl.localPort, 1, 1)
        val t0 = System.currentTimeMillis()
        val f = Pinger.fullCheck(ports, 0, game = false, big = true)
        val dt = System.currentTimeMillis() - t0
        listOf(ping, dns, cc, dl).forEach { it.close() }
        assertTrue("ms: ${f.ms}", f.ms > 0); assertTrue(f.dns); assertEquals("DE", f.cc); assertTrue("kbps: ${f.kbps}", f.kbps >= State.GOOD_KBPS); assertTrue(f.ok)
        assertTrue("ýurt (1.5 sn) we ýükleme (1.5 sn) bir wagtda: $dt ms", dt < 2700)
    }

    @Test fun tcpDnsAnswered() {
        val ss = ServerSocket(0)
        thread { ss.accept().use { c -> val inp = java.io.DataInputStream(c.getInputStream()); val n = inp.readUnsignedShort(); val q = ByteArray(n); inp.readFully(q)
            q[2] = 0x81.toByte(); q[3] = 0x80.toByte(); q[7] = 1; c.getOutputStream().write(byteArrayOf((n shr 8).toByte(), n.toByte()) + q) } }
        assertTrue(Pinger.tcpDns(ss.localPort)); ss.close()
    }
}
