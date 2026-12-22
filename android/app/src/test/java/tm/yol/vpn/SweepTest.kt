package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.ServerSocket
import java.util.Collections
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

/** 1.48.10: köp kody ölçemegiň tertibi (Sweep). Wagtlar 100 esse kiçeldilen (7 sn → 70 ms). */
class SweepTest {
    private val got = ConcurrentHashMap<Int, Long>(); private val calls = ConcurrentHashMap<Int, AtomicInteger>()
    private val open = ConcurrentHashMap<Int, Boolean>()
    private val done = { i: Int, v: Long, o: Boolean -> got[i] = v; open[i] = o; calls.getOrPut(i) { AtomicInteger() }.incrementAndGet(); Unit }

    @Test fun everyCodeOnceAliveFound() {
        val s = Sweep(120, 12, 3, 10, tcp = { it % 4 != 0 }, ping = { i, _ -> Thread.sleep(2); if (i % 4 == 1) 100L + i else -1L }, done = done)
        s.run(20_000)
        assertEquals(120, got.size); assertTrue("her kod bir gezek", calls.values.all { it.get() == 1 })
        for (i in 0 until 120) assertEquals("kod $i", if (i % 4 == 1) 100L + i else -1L, got[i])
        assertTrue("porty ýapyk kodlar aýry bellenýär", (0 until 120).all { open[it] == (it % 4 != 0) })
    }

    @Test fun closedPortNeverTakesPingSlot() {
        val tcpN = ConcurrentHashMap<Int, AtomicInteger>(); val pinged = Collections.synchronizedSet(HashSet<Int>())
        Sweep(60, 12, 3, 12, tcp = { tcpN.getOrPut(it) { AtomicInteger() }.incrementAndGet(); it < 10 }, ping = { i, _ -> pinged.add(i); 50L }, done = done).run(10_000)
        assertEquals((0 until 10).toSet(), pinged)
        for (i in 10 until 60) { assertEquals("iki gezek barlanýar", 2, tcpN[i]!!.get()); assertEquals(-1L, got[i]) }
    }

    @Test fun lostSynGetsSecondChance() {   // gowşak hatda SYN ýitýär: birinji gezek açylmady, soňunda açyldy — kod tapylýar
        val n = ConcurrentHashMap<Int, AtomicInteger>()
        Sweep(30, 12, 3, 12, tcp = { n.getOrPut(it) { AtomicInteger() }.incrementAndGet() > 1 || it % 2 == 0 }, ping = { _, _ -> 80L }, done = done).run(10_000)
        assertEquals(30, got.values.count { it == 80L })
    }

    @Test fun everybodyFirstThenRetries() {
        val log = Collections.synchronizedList(ArrayList<Pair<Int, Int>>())
        Sweep(40, 6, 3, 6, tcp = null, ping = { i, r -> log.add(i to r); Thread.sleep(3); -1L }, done = done).run(20_000)
        assertEquals(120, log.size); assertTrue(got.values.all { it == -1L })
        val last1 = log.indexOfLast { it.second == 1 }; val first2 = log.indexOfFirst { it.second == 2 }
        assertTrue("ikinji synanyşyk diňe hemmäniň birinjisinden soň ($last1 / $first2)", first2 > last1 - 6)   // 6 ýer birbada: iň soňky toparyň içinde garyşyp biler
        assertEquals("birinji synanyşyk sanawyň tertibinde", (0 until 6).toSet(), log.take(6).map { it.first }.toSet())
    }

    @Test fun parallelLimits() {
        val act = AtomicInteger(); val late = AtomicInteger(); val maxA = AtomicInteger(); val maxL = AtomicInteger()
        Sweep(80, 12, 3, 12, tcp = null, ping = { i, r ->
            maxA.accumulateAndGet(act.incrementAndGet(), Math::max); if (r > 1) maxL.accumulateAndGet(late.incrementAndGet(), Math::max)
            Thread.sleep(4); if (r > 1) late.decrementAndGet(); act.decrementAndGet(); if (i % 2 == 0) 40L else -1L
        }, done = done).run(20_000)
        assertTrue("birbada ${maxA.get()}", maxA.get() in 8..12); assertTrue("gaýtadan synanyşyk ${maxL.get()}", maxL.get() <= 6)
    }

    @Test fun interruptedWritesNoMinusOne() {   // -1 bota gidýär we kody aýyrdýar: diňe hakykatdan synanylyp gutaran kod üçin
        val t0 = System.currentTimeMillis()
        Sweep(60, 12, 3, 12, tcp = null, ping = { i, _ -> Thread.sleep(40); if (i < 6) 30L else -1L }, done = done).run(20_000) { System.currentTimeMillis() - t0 > 100 }
        assertTrue("saklandy", System.currentTimeMillis() - t0 < 2_000)
        Thread.sleep(150)
        assertEquals("diňe ms berenler ýazyldy", (0 until 6).toSet(), got.keys.toSet())
        got.clear(); val t1 = System.currentTimeMillis()   // iň soňky synanyşygy ýarym ýolda kesilen kod — netijesiz galýar
        Sweep(60, 12, 1, 12, tcp = null, ping = { i, _ -> Thread.sleep(if (i < 24) 10 else 300); if (i < 6) 30L else -1L }, done = done).run(20_000) { System.currentTimeMillis() - t1 > 100 }
        Thread.sleep(400)
        assertEquals("gutaran 24 kod ýazyldy, kesilenler — ýok", (0 until 24).toSet(), got.keys.toSet())
    }

    @Test fun removedCodesSkipped() {
        val pinged = Collections.synchronizedSet(HashSet<Int>())
        Sweep(50, 12, 2, 12, tcp = { true }, ping = { i, _ -> pinged.add(i); 20L }, done = done, skip = { it >= 20 }).run(10_000)
        assertEquals((0 until 20).toSet(), pinged); assertEquals(20, got.size)
        got.clear(); pinged.clear()
        Sweep(50, 12, 2, 12, tcp = null, ping = { i, _ -> pinged.add(i); 20L }, done = done, skip = { it >= 20 }).run(10_000)
        assertEquals(20, got.size); assertEquals(20, pinged.size)
    }

    /** Umumy inçe hat: ölçeg 6 KB geçirmeli, hat W KB/s, işleýän ölçegler deň paýlaşýar; 7 sn-da ýetişmese — ýalňyş. Wagt 50 esse çalt. */
    private class Line(val kbs: Double) {
        private val n = AtomicInteger()
        fun ping(limitMs: Long): Long {
            n.incrementAndGet()
            try {
                val t0 = System.nanoTime(); var p = t0; var kb = 6.0
                while (true) {
                    Thread.sleep(1); val t = System.nanoTime(); val el = (t - t0) / 1_000_000.0 * 50
                    kb -= kbs * (t - p) / 1e9 * 50 / n.get(); p = t
                    if (kb <= 0) return maxOf(1L, el.toLong()); if (el >= limitMs) return -1L
                }
            } finally { n.decrementAndGet() }
        }
    }
    private fun onLine(w: Double, par: Int, start: Int): Pair<Int, Int?> {
        got.clear(); val l = Line(w)
        val s = Sweep(60, par, 3, start, tcp = { Thread.sleep(6); it % 2 == 0 }, ping = { _, r -> l.ping(if (r > 1) 10_000L else 7_000L) }, done = done, fastMs = 50, slowMs = 80, lostMs = 130)
        s.run(120_000L / 50)
        return got.values.count { it > 0 } to s.learned
    }
    @Test fun weakLineStillFindsCodes() {
        val (good, l1) = onLine(60.0, 12, 10); assertEquals("gowy hatda hemmesi", 30, good); assertTrue("gowy hat: $l1", (l1 ?: 0) >= 8)
        val (weak, l2) = onLine(3.0, 12, 10)   // 12 birden: 12 × 6 KB / 3 = 24 sn > 7 sn — uýgunlaşma bolmasa hiç biri ýetişmeýär
        assertTrue("gowşak hatda hem köpüsi tapylýar: $weak / 30", weak >= 15); assertTrue("gowşak hat az birden: $l2", (l2 ?: 99) <= 6)
    }

    // ---- Pinger.sweep: hakyky soketler bilen (Xray-syz) ----
    private fun srv(port: Int) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@127.0.0.1:$port?type=tcp&security=none#x")
    private fun http(ok: Boolean): ServerSocket { val ss = ServerSocket(0)
        thread(isDaemon = true) { runCatching { while (true) { val c = ss.accept(); thread(isDaemon = true) { runCatching { c.use {
            val inp = c.getInputStream().bufferedReader(); val out = c.getOutputStream()
            while (true) { while (true) { val l = inp.readLine() ?: return@use; if (l.isEmpty()) break }
                if (!ok) return@use
                out.write("HTTP/1.1 204 No Content\r\nContent-Length: 0\r\n\r\n".toByteArray()); out.flush() }
        } } } } } }
        return ss }
    @Test fun pingerSweepWithSockets() {
        val code = ServerSocket(0); val closed = ServerSocket(0).let { val p = it.localPort; it.close(); p }   // koduň porty: açyk / ýapyk
        val ok = http(true); val no = http(false)   // Xray-iň ýerli girişi: jogap berýär / birikmäni ýapýar
        val a = srv(code.localPort); val z = srv(code.localPort).copy(flag = "🇫🇷"); val d = srv(closed); val x = srv(code.localPort).copy(flag = "🇳🇱")
        val list = listOf(d, a, z, x); val res = ConcurrentHashMap<String, Long>(); val seen = Collections.synchronizedList(ArrayList<Pair<String, Long>>())
        Pinger.err.clear()
        Pinger.sweep(list, mapOf(0 to ok.localPort, 1 to ok.localPort, 2 to no.localPort, 3 to ok.localPort), res, Pinger.HOST, Pinger.PATH, 12, 20_000, { s, v -> seen.add(s.key to v) }, null, 3, true, null) { it == x }
        try {
            assertTrue("işleýän: ${res[a.key]}", res[a.key]!! > 0); assertEquals(-1L, res[z.key]); assertEquals(-1L, res[d.key]); assertNull("aýrylan kod", res[x.key])
            assertEquals(Pinger.TCP_WHY, Pinger.err[d.key]); assertEquals("jogap ýok", Pinger.err[z.key]); assertFalse(Pinger.err.containsKey(a.key))
            assertEquals(3, seen.size)
        } finally { listOf(code, ok, no).forEach { it.close() }; Pinger.err.clear() }
    }

    @Test fun tcpSieveRules() {
        val ss = ServerSocket(0); val closed = ServerSocket(0).let { val p = it.localPort; it.close(); p }
        assertTrue(Pinger.tcpOpen(srv(ss.localPort))); assertFalse(Pinger.tcpOpen(srv(closed), 500)); ss.close()
        val hy = Server("🇩🇪", "X", "t", "Hysteria", "hysteria2://pw@127.0.0.1:$closed?sni=x.com#x"); assertTrue("UDP — TCP bilen bilip bolmaýar", Pinger.tcpOpen(hy, 500))
        val h3 = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@127.0.0.1:$closed?type=xhttp&security=tls&alpn=h3#x"); assertTrue(Pinger.tcpOpen(h3, 500))
    }
}
