package tm.yol.vpn

/**
 * 1.48.10: köp serweri ölçemegiň tertibi (Xray-syz, arassa — SweepTest).
 * /olcum (22.12.2026, 10 telefon): jogap bermedik kodlaryň ~90 %-i TCP-de ýapyk (telefon başyna 45–130 kod), hersi 12 ýeriň birini 3 × 7 sn
 * saklaýardy — işleýän kodlar nobatda garaşýardy: ölçeg 77–190 sn, 2–24 kod jogapsyz galýardy.
 *  1) TCP elek: serwer porty açylýarmy (diňe SYN — trafik ýok diýen ýaly, birbada SIEVE); açylmadygy ölçeg ýerini tutmaýar, soňunda ýene bir gezek barlanýar;
 *  2) ilki hemmä BIR synanyşyk, soň diňe jogap bermediklere ikinjisi / üçünjisi (ýerleriň iň köp ýarysynda);
 *  3) birbada näçe ölçeg — hatyň özüne görä (2…par): gowşak hatda (5 KB/s) 12 TLS birden hiç biri 7 sn-da ýetişmeýär, ýekeleýin welin işleýär;
 *  4) «işlemeýär» (-1) diňe iň soňky synanyşykdan soň: ýarym galan ölçeg bota ýalňyş n/a ibermesin (bot şoňa görä kody aýyrýar).
 * tcp — null: elek ýok. ping(belgi, synanyşyk) → ms ýa-da -1. done(belgi, ms ýa-da -1, port açyldymy) — her kod üçin iň köp bir gezek.
 * skip — true: kod indi gerek däl (ölçeg wagtynda sanaw täzelendi) — ölçenmeýär, netije hem ýok.
 */
class Sweep(
    private val n: Int, private val par: Int, private val tries: Int, start: Int,
    private val tcp: ((Int) -> Boolean)?, private val ping: (Int, Int) -> Long, private val done: (Int, Long, Boolean) -> Unit,
    private val fastMs: Long = 2_500, private val slowMs: Long = 4_000, private val lostMs: Long = 6_500,
    private val skip: (Int) -> Boolean = { false },
) {
    private val lock = Object()
    private val sq = ArrayDeque<Int>(); private val again = ArrayDeque<Int>()
    private val ready = java.util.PriorityQueue<Long>()   // synanyşyk × M + belgi: ilki hemmäniň birinji synanyşygy
    private var left = n; private var first = 0
    private var act = 0; private var late = 0; private var over = false
    private var lim = start.coerceIn(minOf(MIN, par), par).toDouble()
    private val win = ArrayDeque<Boolean>()
    private var seen = 0
    /** Hatyň çekýän birbada ölçeg sany (indiki ölçeg şundan başlaýar); az ölçeg bolsa — null. */
    val learned: Int? get() = synchronized(lock) { if (seen >= WIN) lim.toInt() else null }

    fun run(maxMs: Long, stop: () -> Boolean = { false }) {
        if (n <= 0) return
        if (tcp == null) for (i in 0 until n) ready.add(M + i) else { for (i in 0 until n) sq.addLast(i); first = n }
        val ths = List(minOf(par, n)) { Thread({ pingLoop() }, "olc") } + if (tcp == null) emptyList() else List(minOf(SIEVE, n)) { Thread({ tcpLoop() }, "tcp") }
        ths.forEach { it.isDaemon = true; it.start() }
        val end = System.currentTimeMillis() + maxMs
        synchronized(lock) {
            while (left > 0 && System.currentTimeMillis() < end && !stop()) lock.wait(50)
            over = true; lock.notifyAll()
        }
    }

    private fun tcpLoop() {
        while (true) {
            var second = false
            val i = synchronized(lock) {
                while (!over && sq.isEmpty() && first > 0) lock.wait(200)
                if (over) return
                if (sq.isNotEmpty()) sq.removeFirst() else if (again.isNotEmpty()) { second = true; again.removeFirst() } else return
            }
            val no = skip(i); val ok = !no && runCatching { tcp!!(i) }.getOrDefault(true)   // belli däl — Xray özi görsün
            synchronized(lock) {
                if (!second) first--
                if (no) left-- else if (ok) ready.add(M + i) else if (!second) again.addLast(i)
                lock.notifyAll()
            }
            if (!no && !ok && second) finish(i, -1L, false)
        }
    }

    private fun pingLoop() {
        while (true) {
            val k = synchronized(lock) {
                var h: Long
                while (true) {
                    if (over || left == 0) return
                    h = ready.peek() ?: 0L; val p = lim.toInt()
                    if (h > 0L && act < p && (h < 2 * M || late < maxOf(1, p / 2))) break
                    lock.wait(200)
                }
                ready.poll(); act++; if (h >= 2 * M) late++
                h
            }
            val r = (k / M).toInt(); val i = (k % M).toInt()
            if (skip(i)) { synchronized(lock) { act--; if (r > 1) late--; left--; lock.notifyAll() }; continue }
            val t0 = System.nanoTime()
            val v = runCatching { ping(i, r) }.getOrDefault(-1L); val d = (System.nanoTime() - t0) / 1_000_000
            val end = v > 0 || r >= tries
            synchronized(lock) {
                act--; if (r > 1) late--
                if (!over) tune(r, v > 0, d)
                if (!end) ready.add((r + 1) * M + i)
                lock.notifyAll()
            }
            if (end) finish(i, if (v > 0) v else -1L, true)
        }
    }

    private fun finish(i: Int, v: Long, open: Boolean) {
        if (v <= 0 && synchronized(lock) { over }) return   // wagt doldy / saklandy, Xray ýapylýar — «işlemeýär» diýilmeýär
        runCatching { done(i, v, open) }
        synchronized(lock) { left--; lock.notifyAll() }
    }

    /** Birbada näçe ölçeg: çalt jogap — köpelýär; soňkularyň üçden ikisi haýal ýa-da wagty geçen — iki esse azalýar.
     *  Çalt ýalňyş (RST / EOF) we gaýtadan synanyşykdaky wagt geçmesi hasaba alynmaýar: hat däl, koduň özi erbet. */
    private fun tune(r: Int, ok: Boolean, ms: Long) {
        if (ok && ms < fastMs) lim = minOf(par.toDouble(), lim + 0.5)
        if (!ok && (r > 1 || ms < lostMs)) return
        seen++
        val slow = !ok || ms >= slowMs
        win.addLast(slow); while (win.size > WIN) win.removeFirst()
        if (slow && win.size >= minOf(WIN, maxOf(3, lim.toInt() / 2)) && win.count { it } * 3 >= win.size * 2) { lim = maxOf(minOf(MIN, par).toDouble(), lim / 2); win.clear() }
    }

    companion object {
        const val SIEVE = 24
        const val MIN = 2
        private const val WIN = 6
        private const val M = 1_000_000L
    }
}
