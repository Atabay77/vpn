package tm.yol.vpn

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject

/** 13.12.2026: «fondan gaýdyp gelende programma donýar» (gar ýagýar, düwme / tizlik doňýar) — sebäbini ölçemek üçin.
 *  Esasy sapak ýa-da JS köprüsi (JavaBridge) 1.5 sn-dan köp bir ýerde garaşsa, şol ýeriň kody (stack) bota gidýär (/donma).
 *  JS ýüpüniň öz agyr işi (köprüsiz) — Main.jsProbe ölçeýär. Her işledilende iň köp 6 habar. */
object Stall {
    private const val LIMIT_MS = 1500L
    @Volatile private var beat = 0L
    @Volatile private var started = false
    @Volatile var backAt = 0L               // programma öňe çykan wagty (elapsedRealtime) — fondaky taýmer böküşi sanalmaýar
    private var sent = 0
    private val h = Handler(Looper.getMainLooper())

    fun start(c: Context) {
        if (started) return; started = true
        val app = c.applicationContext
        Thread({ loop(app) }, "stall").apply { isDaemon = true; priority = Thread.MIN_PRIORITY; start() }
    }

    private fun loop(app: Context) {
        var jb: Thread? = null
        var mainSince = 0L; var mainSt: List<String>? = null           // garaşyp duran ýeri — garaşmak gutaranda umumy wagt bilen iberilýär
        var jbSig = ""; var jbSince = 0L; var jbSt: List<String>? = null
        while (sent < 6) {
            h.post { beat = SystemClock.uptimeMillis() }
            runCatching { Thread.sleep(500) }
            val now = SystemClock.uptimeMillis()
            if (!Msg.visible) { mainSince = 0L; mainSt = null; jbSig = ""; jbSt = null; continue }
            // esasy sapak: soňky «urgy» 1.5 sn-dan köne
            if (beat > 0 && now - beat > LIMIT_MS) {
                if (mainSince == 0L) mainSince = beat
                if (mainSt == null) mainSt = frames(Looper.getMainLooper().thread)
                if (now - mainSince > 15_000L) { report(app, "main", now - mainSince, mainSt!!); mainSt = emptyList() }   // gutarmasa-da (ANR) — habar ýitmesin
            } else {
                mainSt?.let { if (it.isNotEmpty()) report(app, "main", beat - mainSince, it) }
                mainSince = 0L; mainSt = null
            }
            // JS köprüsi: biziň kodumyzda şol bir ýerde ≥ 1.5 sn
            if (jb == null || !jb.isAlive) jb = runCatching { Thread.getAllStackTraces().keys.firstOrNull { it.name.startsWith("JavaBridge") } }.getOrNull()
            val st = jb?.let { frames(it) } ?: emptyList()
            val sig = st.firstOrNull { it.startsWith("tm.yol.vpn") }?.let { st.take(3).joinToString("|") } ?: ""
            if (sig.isNotEmpty() && sig == jbSig) {
                if (jbSt == null && now - jbSince > LIMIT_MS) jbSt = st
            } else {
                jbSt?.let { report(app, "jsbridge", now - jbSince, it) }
                jbSig = sig; jbSince = now; jbSt = null
            }
        }
    }

    private fun frames(t: Thread): List<String> = runCatching {
        t.stackTrace.take(40).map { "${it.className}.${it.methodName}:${it.lineNumber}" }
            .filter { !it.startsWith("java.lang.Thread") && !it.startsWith("dalvik.") }.take(18)
    }.getOrDefault(emptyList())

    /** Main.jsProbe: öňe çykandan soň JS ýüp `ms` garaşdyrdy (öz agyr işi ýa-da köprä garaşmak); info — sahypa, soňky waka partiýasy, haçan. */
    fun js(app: Context, ms: Long, info: String) = report(app, "js", ms, listOf(info.take(120)))

    @Synchronized private fun report(app: Context, w: String, ms: Long, st: List<String>) {
        if (sent >= 6) return; sent++
        val back = SystemClock.elapsedRealtime() - backAt
        runCatching { Msg.send(app, JSONObject().put("k", "stall").put("w", w).put("ms", ms).put("back", back).put("st", JSONArray(st))) }
    }
}
