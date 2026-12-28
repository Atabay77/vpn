package tm.yol.vpn

import android.annotation.SuppressLint
import android.app.Activity
import android.app.ActivityManager
import android.app.AlertDialog
import android.app.DownloadManager
import android.app.StatusBarManager
import android.content.ClipData
import android.content.ClipboardManager
import android.content.ComponentName
import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.Icon
import android.net.TrafficStats
import android.net.Uri
import android.net.VpnService
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.Process
import android.view.WindowInsets
import android.webkit.ConsoleMessage
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.Toast
import libv2ray.Libv2ray
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

/**
 * 1.14: ekranlar tasarymyň özi (assets/ui, WebView içinde). VPN, serwerler, açar, täzelenme we habarlaşma şu ýerde (Kotlin).
 * Sahypa https://tvpn.local/ salgysyndan açylýar — faýllar programmanyň içinden berilýär (internet gerek däl).
 */
open class Main : Activity() {
    private lateinit var web: WebView
    private val h = Handler(Looper.getMainLooper())
    private var lastState = -1
    private var testing = false
    private var fileCb: ValueCallback<Array<Uri>>? = null
    private val listener: () -> Unit = { onState() }
    // tizlik
    private var lastRx = -1L; private var lastTx = -1L; private var lastT = 0L; private var rx0 = -1L; private var tx0 = -1L
    @Volatile private var dRate = 0L; @Volatile private var uRate = 0L; @Volatile private var rxSum = 0L; @Volatile private var txSum = 0L
    private var msAt = 0L

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        State.app = applicationContext
        Lang.init(this)
        runCatching { Libv2ray.initCoreEnv(filesDir.absolutePath, "") }
        runCatching { Snd.init(this) }
        Msg.start(this); Msg.gCached()   // 1.47.56: chat setirleri derrew (ticker hem)
        window.statusBarColor = Color.parseColor("#06100B"); window.navigationBarColor = Color.parseColor("#06100B")
        val root = FrameLayout(this).apply { setBackgroundColor(Color.parseColor("#06100B")) }
        web = WebView(this).apply { setBackgroundColor(Color.parseColor("#06100B")) }
        root.addView(web, FrameLayout.LayoutParams(-1, -1))
        // Android 15: ekranyň ýokarky/aşaky zolagy tasarymyň üstüne düşmesin
        // Android 11+: zolaklary we klawiaturany özümiz hasaplaýarys (her wersiýada birmeňzeş); köne wersiýalarda ulgam özi edýär
        if (Build.VERSION.SDK_INT >= 30) {
            window.setDecorFitsSystemWindows(false)
            root.setOnApplyWindowInsetsListener { v, ins ->
                val s = ins.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.ime()); v.setPadding(s.left, s.top, s.right, s.bottom); ins
            }
        }
        setContentView(root)
        with(web.settings) {
            javaScriptEnabled = true; domStorageEnabled = true; allowFileAccess = false; allowContentAccess = false
            mediaPlaybackRequiresUserGesture = false; textZoom = 100; setSupportZoom(false)
        }
        web.addJavascriptInterface(Bridge(), "NB")
        web.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(v: WebView, r: WebResourceRequest): WebResourceResponse? = asset(r.url)
            override fun shouldOverrideUrlLoading(v: WebView, r: WebResourceRequest): Boolean {
                if (r.url.host == HOST) return false
                runCatching { startActivity(Intent(Intent.ACTION_VIEW, r.url)) }; return true
            }
            /** 1.48.11: ekrany çyzýan bölek (WebView) öçse ozal Android tutuş programmany — VPN bilen — ýapýardy. Indi diňe ekran täzeden açylýar. */
            @android.annotation.TargetApi(26)
            override fun onRenderProcessGone(v: WebView, d: android.webkit.RenderProcessGoneDetail): Boolean {
                val now = System.currentTimeMillis(); val again = now - goneAt < 10_000L; goneAt = now
                android.util.Log.w("ui", "render gone, crash=" + d.didCrash())
                runCatching { (v.parent as? android.view.ViewGroup)?.removeView(v); v.destroy() }
                if (again) finish() else recreate()   // yzly-yzyna bolsa — ekran ýapylýar, VPN işlemegini dowam edýär
                return true
            }
        }
        web.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(v: WebView, cb: ValueCallback<Array<Uri>>, p: FileChooserParams): Boolean {
                fileCb?.onReceiveValue(null); fileCb = cb
                val vid = p.acceptTypes.any { it.contains("video") }   // 1.47: hekaýa — surat ýa-da gysga wideo (öň diňe surat saýlanýardy)
                val gi = Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .apply { if (vid) setType("*/*").putExtra(Intent.EXTRA_MIME_TYPES, arrayOf("image/*", "video/*")) else setType("image/*") }
                    .apply { if (p.mode == FileChooserParams.MODE_OPEN_MULTIPLE) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true) }   // 1.47.45: birnäçe surat birden
                return runCatching { startActivityForResult(gi, 7); true }
                    .getOrElse { fileCb = null; false }
            }
            override fun onConsoleMessage(m: ConsoleMessage): Boolean { android.util.Log.d("ui", m.message() + " @" + m.lineNumber()); return true }
        }
        Sub.load(this)
        runCatching { Upd.clean(this, Msg.ver(this)) }   // gurnalan wersiýanyň (ýa-da könäniň) ýüklemesi galmasyn
        Upd.schedule(this)   // 1.47.21 / 1.47.92: fon barlagy — täze wersiýa sessiz ýüklenýär (programma ýapyk bolsa-da)
        if (b == null && State.now != State.ON && State.now != State.WAIT) State.selectSameAuto(this)
        if (Build.VERSION.SDK_INT >= 33) requestPermissions(arrayOf("android.permission.POST_NOTIFICATIONS"), 2)
        web.loadUrl("https://$HOST/index.html" + (if (intent?.action == CHAT) "#chat" else ""))
        Thread {
            val z0 = System.currentTimeMillis(); var ok = Sub.refresh(this, 7000)
            val first = if (Sub.list.isEmpty()) Sub.why.ifEmpty { "?" } else ""
            push(JSONObject().put("k", "srv").put("ok", ok))
            if (!ok && Sub.list.isEmpty()) clockCheck()   // 1.47.31: täze telefon — sene/wagt nädogry bolsa serwerler ýüklenmeýär
            // 1.47.31: sanaw ýok — 15 sn-da bir (has uzyn garaşyp) gaýtadan synanyşýar (öň 1–5 minut garaşylýardy)
            var tries = 0
            while (!ok && Sub.list.isEmpty() && tries++ < 20 && !isDestroyed) {
                Thread.sleep(15_000L)
                ok = Sub.refresh(this, 20_000)
                push(JSONObject().put("k", "srv").put("ok", ok))
                if (!ok && tries == 2) clockCheck()
            }
            if (first.isNotEmpty() && Sub.list.isNotEmpty())   // 25.12.2026: sanaw birbada gelmedi — sebäbi we näçe sekunt garaşylandygy bota (/sifir)
                Msg.send(this, JSONObject().put("k", "zero").put("w", first).put("s", (System.currentTimeMillis() - z0) / 1000).put("src", Sub.src))
            // 1.13-den täzelenenler: ýatda saklanan açar heniz telefona baglanmadyk bolsa bota habar (1 açar = 1 telefon)
            Lic.saved(this)?.let { k -> val h = Lic.hash(k); if (ok && Sub.keys.containsKey(h) && Msg.dev(this) !in Lic.devs(h) && Lic.exp(this) != null) Msg.send(this, JSONObject().put("k", "ka").put("h", h)) }
            Stats.beat(this, false)
            Push.init(this)   // 1.38: FCM bildirişleri
            Reach.maybe(this)   // 1.37: VPN-siz haýsy hyzmatlar açylýar (günde bir gezek, arka fonda)
            loadAd()
            if (State.pings.isEmpty()) ui { measure(true, warm = true) }   // 1.47.74: açylyşdaky ölçeg Serwerler sahypasyndaky bilen şol bir (ilki Premium); «testing» — iki gezek başlamaýar
        }.start()
        if (b == null) handle(intent)
    }

    /** Programmanyň içindäki faýllar (assets/ui) we mahabat suraty. */
    private fun asset(u: Uri): WebResourceResponse? {
        if (u.host != HOST) return null
        val path = (u.path ?: "/").trimStart('/').ifEmpty { "index.html" }
        if (path == "ad.img") {
            val f = File(cacheDir, "ad_" + (Sub.ad?.first ?: "x"))
            return if (f.exists()) WebResourceResponse("image/jpeg", null, f.inputStream()) else WebResourceResponse("text/plain", null, 404, "yok", null, null)
        }
        if (path.contains("..")) return null
        val mime = when (path.substringAfterLast('.')) {
            "html" -> "text/html"; "js" -> "application/javascript"; "css" -> "text/css"; "png" -> "image/png"
            "jpg" -> "image/jpeg"; "svg" -> "image/svg+xml"; "webp" -> "image/webp"; "woff2" -> "font/woff2"; "json" -> "application/json"; else -> "application/octet-stream"
        }
        return runCatching { WebResourceResponse(mime, "utf-8", assets.open("ui/$path")) }.getOrNull()
    }

    override fun onNewIntent(i: Intent) { super.onNewIntent(i); handle(i) }

    private fun handle(i: Intent?) {
        when (i?.action) {
            INSTALL -> Upd.install(this)
            UPD -> askUpdate(false)   // 1.47.28: köne bildiriş (1.47.92-den bildiriş ýok)
            GO -> if (State.now != State.ON && State.now != State.WAIT) connect()
            CHAT -> push(JSONObject().put("k", "go").put("page", "chat"))
            GLOB -> push(JSONObject().put("k", "go").put("page", "global"))   // 1.47: @agzamak bildirişi
            ADMT -> push(JSONObject().put("k", "go").put("page", "adm_t").put("tid", i.getIntExtra("tid", 0)))
            PREQ -> push(JSONObject().put("k", "go").put("page", "main").put("rq", true))   // 1.44
            OWN -> push(JSONObject().put("k", "go").put("page", "own"))   // 1.49.3
        }
    }

    override fun onStart() {
        super.onStart(); State.subs += listener; Msg.visible = true; Msg.onlineOpen(this); Msg.kick(); onState(); backAt = android.os.SystemClock.elapsedRealtime()
        Stall.backAt = backAt; Stall.start(this); h.removeCallbacks(jsProbe); jsMax = 0L; jsMaxEv = ""; h.postDelayed(jsProbe, 200)   // 13.12.2026: donma ölçegi (/donma)
        Mus.ny = getSharedPreferences("p", 0).getBoolean("nyUi", true); Mus.start(this)   // 1.47.94: fon aýdymy
        h.removeCallbacks(tick); h.post(tick)
    }

    override fun onStop() {
        State.subs -= listener; h.removeCallbacks(tick); Msg.visible = false; Msg.watchG = false; Mus.stop()
        // 25.12.2026 (eýesi: «arka plana atınca da bağlanmaya devam etsin»): birikme Svc-de (foreground) dowam edýär — öň programmadan çykylanda ýatyrylýardy
        super.onStop()
    }

    @Deprecated("Activity API")
    override fun onBackPressed() {
        web.evaluateJavascript("window.NBack&&window.NBack()") { r -> if (r != "true") ui { @Suppress("DEPRECATION") super.onBackPressed() } }
    }

    @Deprecated("Activity API")
    override fun onActivityResult(req: Int, res: Int, data: Intent?) {
        super.onActivityResult(req, res, data)
        if (req == 1 && res == RESULT_OK) startVpn()
        if (req == 1 && res != RESULT_OK) vpnConflict()   // 1.47: rugsat berilmedi — köplenç başga VPN «hemişe açyk»
        if (req == 7) {   // 1.47.45: birnäçe surat (ClipData) hem
            val cd = data?.clipData
            val us = if (res != RESULT_OK) null else if (cd != null && cd.itemCount > 0) Array(minOf(cd.itemCount, 10)) { cd.getItemAt(it).uri } else data?.data?.let { arrayOf(it) }
            fileCb?.onReceiveValue(us); fileCb = null
        }
    }

    // ---------- ýagdaý ----------
    private fun onState() {
        val st = State.now
        if (lastState == State.WAIT && st == State.ON) { Snd.play(this, R.raw.on); msAt = System.currentTimeMillis() - 8000 }
        if (lastState == State.WAIT && st == State.FAIL && State.noNet) { State.noNet = false; info(noNet()) }
        if (lastState == State.WAIT && st == State.FAIL && State.noPing) State.noPing = false   // 14.12.2026: «3-5 minut» ýazgysy aýryldy (sanawda diňe işleýän kodlar)
        if (lastState == State.WAIT && st == State.FAIL && State.err == "izin yok") { State.err = ""; vpnConflict() }   // 1.47
        if (lastState == State.ON && st == State.OFF) Snd.play(this, R.raw.off)
        if (st != State.ON) { lastRx = -1; rx0 = -1; dRate = 0; uRate = 0 }
        lastState = st
    }

    /** 13.12.2026: fondan gaýdyp gelenden soň 15 sn JS ýüpüniň jogap wagty (evaluateJavascript → jogap) — 1.5 sn-dan uzak bolsa /donma.
     *  Gar (CSS) ýagsa-da düwme / tizlik doňýardy: JS ýüp başga iş bilen meşgul (ýa-da köprä garaşýar) — haýsy sahypa we haýsy wakalar. */
    private var jsMax = 0L; private var jsMaxEv = ""
    private val jsProbe = object : Runnable {
        override fun run() {
            val t0 = android.os.SystemClock.elapsedRealtime()
            if (!Msg.visible || t0 - backAt > 15_000L) { if (jsMax > 1500L) Stall.js(this@Main, jsMax, jsMaxEv); jsMax = 0L; return }
            web.evaluateJavascript("(window.__evs||'')") { r ->
                val d = android.os.SystemClock.elapsedRealtime() - t0
                if (d > jsMax) { jsMax = d; jsMaxEv = (r ?: "").trim('"') + " @" + (t0 - backAt) + "ms" }
                h.postDelayed(this, 300)
            }
        }
    }

    private val tick = object : Runnable {
        override fun run() {
            h.removeCallbacks(this)
            if (State.now == State.ON) {
                val uid = Process.myUid()
                val rx = TrafficStats.getUidRxBytes(uid); val tx = TrafficStats.getUidTxBytes(uid)
                if (rx0 < 0) { rx0 = rx; tx0 = tx }
                val now = android.os.SystemClock.elapsedRealtime()
                if (lastRx < 0 || rx < lastRx || tx < lastTx) { lastRx = rx; lastTx = tx; lastT = now }
                else if (now - lastT >= 800) {
                    val dt = now - lastT
                    dRate = (rx - lastRx) * 1000 / dt; uRate = (tx - lastTx) * 1000 / dt
                    rxSum = rx - rx0; txSum = tx - tx0
                    lastRx = rx; lastTx = tx; lastT = now
                }
                measureLive()
            }
            autoPing()   // 1.47.31
            if (android.os.SystemClock.elapsedRealtime() - updTry > 120_000L) { updTry = android.os.SystemClock.elapsedRealtime(); runCatching { Upd.auto(this@Main) } }   // 1.47.92: sessiz ýükleme (kesilse 2 minutdan dowam)
            watchDownload()
            h.postDelayed(this, 1000)
        }
    }

    /** Bağlıyken tünel içinden ms (10 sn'de bir). */
    private fun measureLive() {
        val now = System.currentTimeMillis()
        if (now - msAt < 10_000) return
        msAt = now
        Thread {
            val v = runCatching { State.core?.measureDelay(State.PING) ?: -1L }.getOrDefault(-1L)
            if (v > 0) { State.ms = v; State.hl.alive(); State.dead = State.hl.dead } else if (State.ms <= 0) State.ms = -1   // 1.48.10: jogapsyz — soňky ms galýar (işlemeýändigini Health aýdýar)
        }.start()
    }

    private fun push(o: JSONObject) { Msg.events.add(o) }
    /** 1.47.31: gowşak telefon (RAM ≤ 4 GB ýa-da az ýadro) — agyr effektler (bulanyk aýna, hemişelik animasiýalar) öçürilýär. */
    private fun lite(c: android.content.Context): Boolean = runCatching {
        val am = c.getSystemService(ActivityManager::class.java); val mi = ActivityManager.MemoryInfo().also { am.getMemoryInfo(it) }
        am.isLowRamDevice || mi.totalMem < (4L shl 30) - (256L shl 20) || Runtime.getRuntime().availableProcessors() <= 4
    }.getOrDefault(false)

    // ---------- JS köprüsi ----------
    inner class Bridge {
        @JavascriptInterface fun state(): String {
            val c = this@Main
            val left = Lic.left(c); val exp = Lic.exp(c)
            val upd = Upd.available(Msg.ver(c))
            val q = Upd.query(c)
            return JSONObject()
                .put("st", when (State.now) { State.ON -> "on"; State.WAIT -> "wait"; State.FAIL -> "fail"; else -> "off" }).put("ks", State.hold).put("dead", State.dead && State.now == State.ON)
                .put("act", State.active?.key ?: "").put("sel", State.selected(c)?.key ?: "").put("selp", State.selKey(c) == "auto:p").put("selb", State.selKey(c) == "auto:b").put("pubg", State.pubg(c))
                .put("ms", State.ms).put("left", if (left == null) -1 else left / 1000).put("kexp", if (exp == null) -1 else exp / 1000)
                .put("nolim", exp == null && Lic.unlim(c)).put("sess", Sub.sess)
                .put("dn", dRate).put("up", uRate).put("rxT", rxSum).put("txT", txSum).put("onAt", State.onAt)
                .put("testing", testing).put("upd", upd?.first?.takeIf { Sub.updSite || Upd.ready(c, it) } ?: "")   // 1.47.92: «täze wersiýa» diňe ýüklenip taýýar bolanda görünýär
                .put("dl", if (q != null && q.status != DownloadManager.STATUS_SUCCESSFUL && q.status != DownloadManager.STATUS_FAILED) q.pct else -1)
                .toString()
        }

        @JavascriptInterface fun info(): String {
            val c = this@Main
            val nw = JSONArray(); Sub.news.forEach { (id, ts, j) -> nw.put(JSONObject().put("id", id).put("ts", ts).put("j", j)) }
            return JSONObject().put("dev", Msg.dev(c)).put("code", Msg.code(c)).put("ver", Msg.ver(c)).put("lang", Lang.cur)
                .put("snd", Snd.on(c)).put("news", nw).put("ai", Sub.ai).put("online", Sub.online).put("inApp", Sub.inApp).put("why", if (Sub.list.isEmpty()) Sub.why else "").put("bans", JSONArray(Sub.bans.toList())).put("ubans", JSONArray(Sub.ubans.toList()))
                .put("key", Lic.saved(c) ?: "").put("model", Build.MANUFACTURER + " " + Build.MODEL).put("relay", Sub.relay.isNotEmpty() || Fs.on()).put("fs", Fs.on()).put("fsb", if (Fs.vps()) Sub.fsBase else Sub.fsProj)
                .put("osel", Sub.osel).put("tg", Sub.tg).put("rt", runCatching { JSONObject(Sub.rt) }.getOrNull() ?: JSONObject.NULL).put("pbuy", runCatching { JSONArray(Sub.pbuy) }.getOrNull() ?: JSONArray()).put("prem", Lic.prem(c)).put("mv", Lic.vpnMuted(c)).put("pexp", Lic.exp(c) ?: -1L).put("pdevs", JSONArray(Lic.premDevs().toList())).put("pfree", Sub.free.isNotEmpty())
                .put("dl", Sub.upd["l"]?.second?.takeIf { Upd.isLink(it) } ?: (Sub.upd["all"] ?: Sub.upd["64"] ?: Sub.upd["32"])?.let { runCatching { Sub.fileUrl(it.second) }.getOrNull() } ?: "")   // 1.44.3: salgy bar bolsa şol
                .put("roles", JSONObject().apply { Sub.roles.forEach { (d, rn) -> put(d, JSONArray().put(rn.first).put(rn.second)) } })
                .put("sct", JSONObject().apply { Sub.sct.forEach { (d, j) -> runCatching { put(d, JSONObject(j)) } } })   // 1.47.53
                .put("uban", Lic.banned(c)).put("clone", Lic.clone(c)).put("lite", lite(c)).put("gpin", runCatching { JSONObject(Sub.pin) }.getOrNull() ?: JSONObject.NULL)
                .put("nkb", Lic.bonus(c)).put("kson", Lic.kill(c)).put("pp", JSONArray(Sub.pp)).put("ny", Sub.ny)
                .put("tr", JSONObject().put("on", Sub.trOn).put("m", Sub.trMin).put("h", Sub.trH).put("at", maxOf((Sub.trUsed[Msg.dev(c).take(8)] ?: 0L) * 1000, Msg.trAt(c))))   // 1.47.57: synag Premium — soňky synag (ms)
                .put("disg", runCatching { packageManager.getComponentEnabledSetting(android.content.ComponentName(c, "tm.yol.vpn.Calc")) == android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_ENABLED }.getOrDefault(false))
                .put("adm", Msg.admPw(c) != null).put("admMe", Msg.admMe(c) ?: JSONObject()).toString()
        }

        @JavascriptInterface fun servers(): String {
            val a = JSONArray()
            val c = this@Main; val adm = Msg.admPw(c) != null; val prem = Lic.prem(c)   // 28.12.2026: bir gezek (öň her serwer üçin SHA-256)
            Sub.list.forEach { s -> a.put(JSONObject().put("key", s.key).put("flag", s.flag).put("country", s.country).put("title", s.title).put("proto", s.proto).put("game", s.game).put("ru", State.ruOf(s))
                .put("free", (Sub.free.isEmpty() && Sub.pkeys == null) || s.hp in Sub.free).put("lock", !State.allowed(c, s, prem)).put("both", s.hp in Sub.both)
                .put("noudp", State.noUdp(s))   // 1.47.44: PUBG-a ýaramaýar (UDP), ýöne işleýär
                .also { o -> if (adm) (State.why[s.key] ?: State.badWhy(s))?.let { o.put("err", it) } }) }   // 1.43: mugt / Premium (1.47.34: Hysteria n/a sebäbi — diňe adminlere)
            val p = JSONObject(); State.pings.forEach { (k, v) -> p.put(k, if (v > 0 && State.badKey(k)) -1L else v) }   // 1.47.32: barlagdan geçmedik — n/a (aşakda)
            val now = System.currentTimeMillis()
            Sub.list.forEach { s -> if ((State.pings[s.key] ?: -1L) <= 0) (State.crowdOf(s, now) ?: State.avgOf(s))?.let { v -> p.put(s.key, if (State.badKey(s.key)) -1L else v) } }   // 1.47.81: ähli telefonlaryň ortaça ms-i (öz ölçegi n/a / ýok bolsa); 1.48.4: öz ms-i bar bolsa — öz ms-i (bu telefonda işleýär)
            return JSONObject().put("list", a).put("pings", p).toString()
        }

        @JavascriptInterface fun take(): String = Msg.take(this@Main).toString()
        @JavascriptInterface fun toggle() = ui { when (State.now) { State.ON, State.WAIT -> startService(Intent(this@Main, Svc::class.java).setAction(Svc.STOP)); else -> connect() } }
        @JavascriptInterface fun connect() = ui { if (State.now == State.ON || State.now == State.WAIT) startVpn() else this@Main.connect() }
        @JavascriptInterface fun select(key: String) {
            val s = Sub.list.firstOrNull { it.key == key }
            if (s != null && !State.allowed(this@Main, s)) { Msg.events.add(JSONObject().put("k", "plock")); return }   // 1.43: Premium serwer
            val want = s?.key ?: if (key == "auto:p" || key == "auto:b") key else "auto"   // 1.46.4: Premium awtomatik (1.47.9: auto:b — ikisi)
            if (State.selKey(this@Main) == want) return
            State.select(this@Main, s, key == "auto:p", key == "auto:b")
            ui { if (State.now == State.ON || State.now == State.WAIT) startVpn() }
        }
        /** 1.47: baş sahypadaky PUBG düwmesi (birikme bar bolsa derrew täzeden birikýär). */
        @JavascriptInterface fun pubg(on: Boolean) {
            if (State.pubg(this@Main) == on) return
            if (!on) { State.setPubg(this@Main, false); ui { if (State.now == State.ON || State.now == State.WAIT) startVpn() }; return }
            State.setPubg(this@Main, true)
            Thread {   // 1.47.2: ilki PUBG serwerleri ölçülýär — hiç biri jogap bermese (N/A) düwme özi öçýär, birikme üýtgemeýär
                val gs = Sub.list.filter { it.game && State.allowed(this@Main, it) }
                val pool = java.util.concurrent.Executors.newFixedThreadPool(maxOf(1, minOf(gs.size, 6)))
                val ok = java.util.concurrent.atomic.AtomicBoolean(false)
                gs.forEach { s -> pool.execute { if (State.ping(s) > 0) ok.set(true) } }
                pool.shutdown(); pool.awaitTermination(12, java.util.concurrent.TimeUnit.SECONDS)
                if (!State.pubg(this@Main)) return@Thread
                if (!ok.get()) { State.setPubg(this@Main, false); push(JSONObject().put("k", "pgna")); return@Thread }
                State.selectSameAuto(this@Main)
                ui { if (State.now == State.ON || State.now == State.WAIT) startVpn() }
            }.start()
        }
        @JavascriptInterface fun test() = measure()
        @JavascriptInterface fun srvPage(on: Boolean) { srvPage = on; if (on && System.currentTimeMillis() - State.pingAt > (if (State.now == State.ON) Health.measureEvery(true, true) else 15_000L)) ui { measure(true) } }   // 1.47.31
        /** 1.19: açar satyn almak — töleg çekiniň suraty Firestore-a (gi/), sargyt bota. */
        @JavascriptInterface fun buy(json: String) {
            val o = runCatching { JSONObject(json) }.getOrNull() ?: return
            Thread {
                val ph = o.optString("ph"); val pid = Fs.newId()
                val ok = Fs.on() && ph.length in 1..110_000 && (Msg.enc(JSONObject().put("ph", ph).toString())?.let { Fs.write("gi/$pid", it) } ?: false)
                if (ok) Msg.send(this@Main, JSONObject().put("k", "buy").put("d", o.optInt("d")).put("pi", pid).put("n", o.optString("n").take(200)))
                push(JSONObject().put("k", if (ok) "buysent" else "buyfail"))
            }.start()
        }
        /** 1.47.6: «Admine ýaz» — surat (meselem töleg çeki): Firestore-a (gi/), bilete diňe belgisi. */
        @JavascriptInterface fun tkImg(json: String) {
            val o = runCatching { JSONObject(json) }.getOrNull() ?: return
            Thread {
                val ph = o.optString("ph"); val pid = Fs.newId()
                val ok = Fs.on() && ph.length in 1..110_000 && (Msg.enc(JSONObject().put("ph", ph).toString())?.let { Fs.write("gi/$pid", it) } ?: false)
                if (ok) Msg.send(this@Main, JSONObject().put("k", "tk").put("t", o.optString("t").take(1000)).put("pi", pid).put("nick", o.optString("nick").take(32)).put("tid", o.optInt("tid")))
                else push(JSONObject().put("k", "tkimgfail"))
            }.start()
        }
        /** 1.19: gizli nyşan — telefonda «Kalkulýator» bolup görünýär. */
        @JavascriptInterface fun disguise(on: Boolean) {
            val pm = packageManager
            val calc = android.content.ComponentName(this@Main, "tm.yol.vpn.Calc"); val norm = android.content.ComponentName(this@Main, "tm.yol.vpn.Main")
            pm.setComponentEnabledSetting(if (on) calc else norm, android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_ENABLED, android.content.pm.PackageManager.DONT_KILL_APP)
            pm.setComponentEnabledSetting(if (on) norm else calc, android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DISABLED, android.content.pm.PackageManager.DONT_KILL_APP)
        }
        @JavascriptInterface fun speed() { if (!Speed.busy) Thread { Speed.run() }.start() }
        @JavascriptInterface fun proof(id: String) { Thread { Proof.run(id) }.start() }   // 1.49.0: «VPN barlagy»
        @JavascriptInterface fun lang(l: String) { if (l in Lang.codes) Lang.set(this@Main, l) }
        @JavascriptInterface fun snd(on: Boolean) = Snd.setOn(this@Main, on)
        @JavascriptInterface fun tap() = Snd.play(this@Main, R.raw.tap, 0.4f)
        @JavascriptInterface fun mus(on: Boolean) = ui { Mus.setOn(this@Main, on) }   // 1.47.94: fon aýdymy
        @JavascriptInterface fun musOn(): Boolean = Mus.on(this@Main)
        @JavascriptInterface fun musNy(ny: Boolean) = ui { if (Mus.ny != ny) { Mus.ny = ny; getSharedPreferences("p", 0).edit().putBoolean("nyUi", ny).apply(); Mus.stop(); Mus.start(this@Main) } }
        @JavascriptInterface fun refresh() = Thread {
            val ok = Sub.refresh(this@Main)
            State.pings.clear(); push(JSONObject().put("k", "srv").put("ok", ok).put("manual", true))
        }.start()
        @JavascriptInterface fun update() = ui { if (Upd.available(Msg.ver(this@Main)) != null) askUpdate(false) else toast(t("Iň täze wersiýa gurnalan", "Установлена последняя версия", "En yeni sürüm kurulu")) }
        @JavascriptInterface fun tile() = ui { addTile() }
        /** 1.44: açar sahypasy — häzirki açar we ulanan açarlarym. */
        @JavascriptInterface fun keyInfo(): String {
            val c = this@Main; val k = Lic.saved(c); val o = JSONObject()
            if (k != null) o.put("k", k).put("st", Lic.status(c, k)).put("exp", Sub.keys[Lic.hash(k)] ?: -1L).put("prem", Lic.isPremKey(k))
            val pk = Lic.paused(c)   // 14.12.2026: Premium wagtynda duran açar (ana menýudaky 🔑 penjiresi)
            val a = JSONArray(); Lic.hist(c).reversed().forEach { (kk, t) -> a.put(JSONObject().put("k", kk).put("t", t).put("st", Lic.status(c, kk)).put("cur", kk == k).put("prem", Lic.isPremKey(kk))
                .put("pz", kk == pk).put("exp", Sub.keys[Lic.hash(kk)] ?: -1L)) }
            return o.put("hist", a).toString()
        }
        /** 1.44: açary bu telefondan aýyrmak — bot telefony açardan çözýär (başga telefonda ulanyp bolýar). */
        @JavascriptInterface fun keyDel() { val c = this@Main; val k = Lic.saved(c) ?: return; Msg.send(c, JSONObject().put("k", "kunbind").put("h", Lic.hash(k))); Lic.save(c, null) }
        /** 1.46: eýesi — bot tapan kodlary şu telefonda synamak (Türkmenistanyň interneti). */
        @JavascriptInterface fun probe(n: Int) {
            val ok = Probe.run(this@Main, n.coerceIn(1, 200), force = true) { t, g -> push(JSONObject().put("k", "probe").put("n", t).put("ok", g)) }
            if (!ok) push(JSONObject().put("k", "probe").put("n", -1))
        }
        // 1.47: köne programmadan göçmek
        @JavascriptInterface fun mig(): String = Msg.migInfo(this@Main)
        @JavascriptInterface fun migSend() { Msg.migSend(this@Main) }
        /** 1.47: «Işlet» — GOC kody göçürilýär we köne programma «Admine ýaz» sahypasynda açylýar (ulanyjy diňe goýup iberýär). */
        @JavascriptInterface fun migGo() = ui {
            val c = this@Main; Msg.migSend(c)
            runCatching { getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("GOC", Msg.migCode(c))) }
            runCatching { startActivity(Intent(CHAT).setClassName(Msg.OLD_PKG, Msg.OLD_PKG + ".MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                .onFailure { runCatching { packageManager.getLaunchIntentForPackage(Msg.OLD_PKG)?.let { startActivity(it) } } }
        }
        @JavascriptInterface fun migSkip() { Msg.migSkip(this@Main); ui { connect() } }
        @JavascriptInterface fun delOld() { runOnUiThread { runCatching { startActivity(Intent(Intent.ACTION_DELETE, Uri.parse("package:" + Msg.OLD_PKG))) } } }
        @JavascriptInterface fun key(raw: String) = Thread { push(JSONObject().put("k", "key").put("r", checkKey(raw))) }.start()
        @JavascriptInterface fun send(json: String) { runCatching { Msg.send(this@Main, JSONObject(json)) } }
        // 1.16: profil, hususy habarlar, Global chat suraty
        @JavascriptInterface fun profile(json: String) { runCatching { Chat.profile(this@Main, JSONObject(json)) } }
        @JavascriptInterface fun prof(dev: String) = Chat.prof(dev)
        @JavascriptInterface fun dmSend(peer: String, json: String, nick: String) { runCatching { Chat.send(this@Main, peer, JSONObject(json), nick) } }
        @JavascriptInterface fun dmOpen(peer: String) = Chat.open(this@Main, peer)
        @JavascriptInterface fun dmWatch(peer: String) { Chat.watch = peer.ifEmpty { null }; Msg.kick() }
        @JavascriptInterface fun dmPage(on: Boolean) { Msg.dmPage = on; if (on) Msg.kick() }
        @JavascriptInterface fun dmSt(peer: String, st: String) = Chat.setSt(this@Main, peer, st)
        @JavascriptInterface fun dmList(): String = Chat.list(this@Main).toString()
        @JavascriptInterface fun dmDel(j: String) = runCatching { val a = org.json.JSONArray(j); Chat.del(this@Main, (0 until a.length()).map { a.getString(it) }) }.let { }   // 1.47.29
        @JavascriptInterface fun nickBonus() = Lic.setBonus(this@Main)
        @JavascriptInterface fun killSw(on: Boolean) = Lic.setKill(this@Main, on)   // 1.28
        @JavascriptInterface fun vpnOff() = ui { startService(Intent(this@Main, Svc::class.java).setAction(Svc.STOP)) }
        @JavascriptInterface fun vpnSettings() = ui { runCatching { startActivity(Intent(android.provider.Settings.ACTION_VPN_SETTINGS)) } }   // 1.24: nik üýtgedildi → mugt wagt 1,5 sagat
        @JavascriptInterface fun codeOf(dev: String): String = if (Regex("^[0-9a-f]{12}$").matches(dev)) Msg.codeOf(dev) else ""
        @JavascriptInterface fun gsend2(json: String) { runCatching { Chat.gsend(this@Main, JSONObject(json)) } }
        @JavascriptInterface fun img(kind: String, id: String) = Chat.img(kind, id)
        @JavascriptInterface fun vid(id: String, vc: String) = Chat.vid(id, vc)   // 1.39: hekaýa wideosy
        @JavascriptInterface fun stView(owner: String, sid: String, nick: String) = Chat.stView(this@Main, owner, sid, nick)
        @JavascriptInterface fun adm(json: String) { runCatching { Msg.adm(this@Main, JSONObject(json)) } }
        @JavascriptInterface fun gsend(nick: String, text: String) = Msg.gsend(this@Main, nick, text)
        @JavascriptInterface fun gwatch(on: Boolean) { Msg.watchG = on; if (on) { Msg.gNewAt = System.currentTimeMillis(); Msg.gCached(); Msg.gNow() } }   // 1.39.1: açylanda derrew, soň 5 sn
        @JavascriptInterface fun photo(d: String) = Msg.photo(this@Main, d)
        @JavascriptInterface fun getPhoto(dev: String) = Msg.getPhoto(dev)
        @JavascriptInterface fun diag() = Thread { push(JSONObject().put("k", "diag").put("r", Msg.diag())) }.start()
        /** 1.49.3: klawiaturany açmak (ady basyp saklap @ goýlanda) — WebView-iň özi diňe barmak basylanda açýar. */
        @JavascriptInterface fun kbd() = ui { runCatching { web.requestFocus(); (getSystemService(INPUT_METHOD_SERVICE) as android.view.inputmethod.InputMethodManager).showSoftInput(web, 0) } }
        @JavascriptInterface fun copy(t: String) = ui { runCatching { getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("Türkmen VPN", t)) } }
        @JavascriptInterface fun share(t: String) = ui { runCatching { startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, t), null)) } }
        @JavascriptInterface fun open(url: String) = ui { if (url.startsWith("https://") || url.startsWith("http://")) runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }
        /** 1.47.92: Telegram kanaly — telefondaky Telegram programmalaryndan saýlanýar (Telegram, iMe, AyuGram, Nekogram…). «tg://» salgysy:
         *  Android 12+ «https://t.me» salgysyny diňe tassyklanan programma berýär (beýleki Telegram-lar saýlawda çykmaýar). Hiç biri ýok bolsa brauzerde. */
        @JavascriptInterface fun openTg(url: String) = ui {
            val m = Regex("^https://(?:t|telegram)\\.me/(?:(\\+|joinchat/)([A-Za-z0-9_\\-]+)|([A-Za-z0-9_]{3,64}))$").find(url) ?: run { openWeb(url); return@ui }
            val tg = Uri.parse(if (m.groupValues[2].isNotEmpty()) "tg://join?invite=${m.groupValues[2]}" else "tg://resolve?domain=${m.groupValues[3]}")
            val i = Intent(Intent.ACTION_VIEW, tg).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            val n = runCatching { packageManager.queryIntentActivities(i, 0).size }.getOrDefault(0)
            val ok = runCatching { startActivity(if (n > 1) Intent.createChooser(i, t("Haýsy programmada açmaly?", "Открыть в приложении", "Hangi uygulamada açılsın?")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK) else i); true }.getOrDefault(false)
            if (!ok) openWeb(url)
        }
        @JavascriptInterface fun mail(to: String) = ui { runCatching { startActivity(Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:$to"))) } }
        @JavascriptInterface fun toast(t: String) = ui { Toast.makeText(this@Main, t, Toast.LENGTH_SHORT).show() }
    }

    // ---------- açar ----------
    /** "ok" / "used" / "bad". Täze açar kabul edilse bot hem habarly bolýar (1 açar = 1 telefon). */
    private fun checkKey(raw: String): String {
        val k = Lic.norm(raw)
        if (k.length != 14) return "bad"
        if (Lic.exp(this) != null && Lic.prem(this) && Lic.saved(this)?.let { Lic.norm(it) } != k) return "prem"   // 14.12.2026: Premium wagtynda açar ýok (öňki açar durýar, soň dowam edýär)
        if (Sub.pkeys?.contains(Lic.hash(k)) == true && Msg.dev(this) !in Lic.devs(Lic.hash(k))) return "pprof"   // 14.12.2026: Premium açar bilen alynmaýar — diňe satyjy profilden berýär
        var st = Lic.status(this, k)
        if (st == "bad") { Sub.refresh(this); st = Lic.status(this, k) }
        if (st == "ok") {
            val first = Lic.saved(this) != k
            Lic.save(this, k)
            Sub.recheck(this)   // 1.47.16: Premium kodlary derrew açylsyn (gol zarpyndan)
            if (first || Msg.dev(this) !in Lic.devs(Lic.hash(k))) Msg.send(this, JSONObject().put("k", "ka").put("h", Lic.hash(k)))
        }
        return st
    }

    // ---------- bağlan ----------
    private fun connect() {
        if (Msg.migNeed(this)) { push(JSONObject().put("k", "mig")); return }   // 1.47: ilki köne programmadan göçmek (hökmany)
        if (Lic.banned(this)) { push(JSONObject().put("k", "in").put("m", JSONObject().put("k", "uban").put("on", true))); return }   // 1.47.21: gadagan — VPN ýok
        if (Lic.vpnMuted(this)) {   // 1.48.3: Global chatda sesi öçürildi — möhlet gutarýança VPN ýok (eýesiniň islegi); 25.12.2026: Premium-da VPN işleýär
            val m = ((Lic.muteLeft(this) + 59_999L) / 60_000L).toString()
            toast(t("Sesiňiz öçürildi — VPN $m minutdan soň açylar", "Вы в муте — VPN откроется через $m мин", "Susturuldunuz — VPN $m dakika sonra açılır")); return
        }
        // 1.47.92: täze wersiýa arka fonda sessiz ýüklenýär — şol wagt VPN adaty işleýär; ýüklenip taýýar bolanda zorunly täzelenme (bir basyş, garaşmak ýok)
        Upd.available(Msg.ver(this))?.let { u ->
            if (!Sub.updSite && Upd.ready(this, u.first) && Upd.tries(this, u.first) >= 3) Upd.drop(this)   // 3 gezek gurnalmady (faýl zaýa?) — täzeden ýüklensin, VPN-e rugsat
            if (if (Sub.updSite) siteShown != u.first else Upd.ready(this, u.first)) { askUpdate(true); return }   // 1.47.43: saýt açylandan soň birikmäge rugsat
        }
        if (State.now == State.OFF && State.warming() && !Lic.prem(this) && !State.freeKnown(this)) { toast(t("Birneme garaşyň — 1 minutdan täzeden synanyşyň", "Подождите немного — попробуйте через минуту", "Biraz bekleyin — 1 dakika sonra tekrar deneyin")); return }   // 1.47.9: açylyşdaky barlag gutarýança (1.47.81: Premium — garaşdyrylmaýar, ortaça ms bilen derrew); 14.12.2026: Free — öz ölçeginde ms beren kod bar bolsa garaşdyrylmaýar
        if (otherVpn()) toast(t("Telefonda başga VPN açyk — Türkmen VPN birikende ol öçýär", "В телефоне включён другой VPN — при подключении он отключится", "Telefonda başka VPN açık — bağlanınca o kapanır"))   // 1.47
        val i = VpnService.prepare(this)
        if (i != null) startActivityForResult(i, 1) else startVpn()
    }

    private fun startVpn() {
        val i = Intent(this, Svc::class.java)
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
    }

    /** 1.47.31: ähli serwerleriň (Free, Premium, PUBG) pingi — Happ ýaly bir Xray bilen; köne netijeler öçürilmeýär (sahypa «n/a» bilen ýalpyldamasyn).
     *  silent — awtomatik (sahypa açyk / fonda): netije ýok bolsa duýduryş görkezilmeýär. */
    private fun measure(silent: Boolean = false, warm: Boolean = false) {
        if (testing) return
        // 1.47.74: ilki Premium (hemmesi birden), soň PUBG, soň Free — State.measureAll (açylyşda hem şol)
        if (Sub.list.isEmpty()) return
        testing = true; if (warm) State.warmAt = System.currentTimeMillis()
        push(JSONObject().put("k", "srv"))
        Thread {
            var lastPush = 0L
            try {
                val upd: (Server, Long) -> Unit = { _, _ -> val n = System.currentTimeMillis(); if (n - lastPush > 250) { lastPush = n; push(JSONObject().put("k", "srv")) } }
                State.measureAll(this, upd) { push(JSONObject().put("k", "srv")) }
            } finally { testing = false; if (warm) State.warmAt = 0L }
            push(JSONObject().put("k", "srv")); State.report(this)
            if (!silent && State.pings.values.none { it > 0 } && !State.online(this)) ui { info(noNet()) }   // 14.12.2026: diňe «Internetiňiz ýok»
        }.start()
    }
    private var backAt = 0L
    @Volatile var srvPage = false   // 1.47.31: «Serwerler» sahypasy açyk — ping 30 sn-da bir özi täzelenýär
    private fun autoPing() {
        val now = System.currentTimeMillis()
        if (testing || State.warming() || Sub.list.isEmpty()) return
        val on = State.now == State.ON
        // 1.47.94: fondan gaýdyp gelende ekran ilki açylsyn (ölçeg 12 sn soň). 1.48.10: birikme şübheli (jogap gijä galýar) — öz ölçegimiz hatda päsgel bermesin
        if (on && (android.os.SystemClock.elapsedRealtime() - backAt < 12_000L || State.hl.shaky)) return
        if (now - State.pingAt > Health.measureEvery(on, srvPage)) { measure(true); return }
        if (!on && now - State.fullAt > 30 * 60_000L && now - fullTry > 5 * 60_000L && State.pings.values.any { it > 0 }) {   // 1.47.32: doly barlag 30 minutda bir — birikmezden öň bilinsin
            fullTry = now; testing = true
            // trafik az bolsun: diňe ulanyjynyň saýlap bilýän iň çalt 15 serweri (her biri ~100 KB) + ähli PUBG serwerleri (ýurt)
            val c = this
            val pick = Sub.list.filter { State.allowed(c, it) && (State.pings[it.key] ?: -1L) > 0 }.sortedBy { State.pings[it.key] ?: Long.MAX_VALUE }
            val list = (pick.filter { !it.game }.take(15) + pick.filter { it.game }.take(8)).distinctBy { it.key }
            Thread { try { State.fullAll(this, list, each = { _, _ -> push(JSONObject().put("k", "srv")) }) } finally { testing = false }; push(JSONObject().put("k", "srv")) }.start()
        }
    }
    @Volatile private var fullTry = 0L

    private fun addTile() {
        if (Build.VERSION.SDK_INT >= 33) {
            val sbm = getSystemService(StatusBarManager::class.java)
            sbm.requestAddTileService(ComponentName(this, Tile::class.java), getString(R.string.app_name), Icon.createWithResource(this, R.drawable.ic_tile), mainExecutor) { r ->
                toast(if (r == StatusBarManager.TILE_ADD_REQUEST_RESULT_TILE_ADDED || r == StatusBarManager.TILE_ADD_REQUEST_RESULT_TILE_ALREADY_ADDED)
                    t("Bildiriş paneline goşuldy", "Добавлено в шторку", "Bildirim paneline eklendi") else t("Goşulmady", "Не добавлено", "Eklenmedi"))
            }
        } else info(t("Bildiriş panelini aşak çekiň → ✏️ → «Türkmen VPN» düwmesini ýokaryk süýşüriň.", "Опустите шторку → ✏️ → перетащите «Türkmen VPN» наверх.", "Bildirim panelini aşağı çekin → ✏️ → «Türkmen VPN» düğmesini yukarı taşıyın."))
    }

    // ---------- täzelenme ----------
    /** 1.47.92: täze wersiýa sessiz ýüklenýär (Upd.auto); bu ýerde diňe ýüklenip taýýar bolsa «Täzele» soralýar. vpn — «Birik» basylanda (zorunly). */
    private fun askUpdate(vpn: Boolean) {
        val u = Upd.available(Msg.ver(this)) ?: return
        if (Sub.updSite) {   // 1.47.43: bot «/tazelenme site» — täze wersiýa saýtdan (brauzerde, Chrome ileri); programmanyň içinde ýüklenmeýär
            ask(t("Täze wersiýa ${u.first} bar. Ýükleme sahypasyny açaýynmy? (${Sub.site.removePrefix("https://")})", "Доступна версия ${u.first}. Открыть страницу загрузки? (${Sub.site.removePrefix("https://")})",
                "Yeni sürüm ${u.first} var. İndirme sayfası açılsın mı? (${Sub.site.removePrefix("https://")})"), t("Hawa", "Да", "Evet"), t("Ýok", "Нет", "Hayır")) { siteShown = u.first; openWeb(Sub.site) }
            return
        }
        if (!Upd.ready(this, u.first)) {   // heniz ýüklenýär — Sazlamalarda göterim görünýär
            if (!Upd.busy(this)) { Upd.clean(this, Msg.ver(this), u.first); Upd.start(this, u.first, u.second) }
            val p = Upd.query(this)?.pct ?: 0
            toast(t("Täze wersiýa ýüklenýär… $p%", "Новая версия загружается… $p%", "Yeni sürüm iniyor… %$p"))
            return
        }
        val msg = if (vpn) t("Täze wersiýa ${u.first} ýüklendi. VPN-i ulanmak üçin «Täzele» basyň.", "Новая версия ${u.first} загружена. Чтобы пользоваться VPN, нажмите «Обновить».",
            "Yeni sürüm ${u.first} indirildi. VPN'i kullanmak için «Güncelle»ye basın.")
        else t("Täze wersiýa ${u.first} taýýar. Täzeläýinmi?", "Новая версия ${u.first} готова. Обновить?", "Yeni sürüm ${u.first} hazır. Güncellensin mi?")
        ask(msg, t("Täzele", "Обновить", "Güncelle"), t("Soňra", "Позже", "Sonra")) { Upd.tried(this, u.first); installHint(); Upd.install(this, u.first) }
    }

    @Volatile private var siteShown: String? = null
    /** 1.47.43: salgy brauzerde — ilki Chrome (we belli brauzerler), SHAREit ýaly programmalar faýly «.apk»-syz ýazýar. */
    private fun openWeb(url: String) {
        val uri = Uri.parse(url)
        for (pk in listOf("com.android.chrome", "com.yandex.browser", "org.mozilla.firefox", "com.opera.browser", "com.sec.android.app.sbrowser", "com.mi.globalbrowser", "com.android.browser")) {
            if (runCatching { startActivity(Intent(Intent.ACTION_VIEW, uri).setPackage(pk).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true }.getOrDefault(false)) return
        }
        runCatching { startActivity(Intent(Intent.ACTION_VIEW, uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
    }

    private var updTry = 0L
    private var rdyAsked: String? = null
    /** 1.47.92: ýükleme sessiz (ýalňyşlyk / haýal internet hem aýdylmaýar — soňra galan ýerinden dowam edýär).
     *  Ýüklenip taýýar bolanda (ýa-da programma açylanda öň ýüklenen bolsa) bir gezek «Täzele» soralýar. */
    private fun watchDownload() {
        val st = Upd.query(this)?.status ?: -1
        if (st != lastDl) { lastDl = st; push(JSONObject().put("k", "dl").put("st", st)) }
        if (Sub.updSite || State.now == State.WAIT) return
        val u = Upd.available(Msg.ver(this)) ?: return
        if (rdyAsked != u.first && Upd.ready(this, u.first)) { rdyAsked = u.first; askUpdate(false) }
    }
    private var lastDl = -1

    private fun installHint() {
        if (Build.VERSION.SDK_INT >= 29) toast(t("Gurnalmasa: faýl dolandyryjyda «Download» bukjasyndaky TurkmenVPN faýlyny açyň",
            "Если не установится: откройте файл TurkmenVPN в папке «Download» через файловый менеджер",
            "Kurulmazsa: dosya yöneticisinde «Download» klasöründeki TurkmenVPN dosyasını açın"))
    }

    // ---------- mahabat ----------
    private fun loadAd() {
        val ad = Sub.ad ?: return
        val f = File(cacheDir, "ad_${ad.first}")
        if (!f.exists()) runCatching {
            val c = URL(Sub.fileUrl(ad.first)).openConnection() as HttpURLConnection
            c.connectTimeout = 8000; c.readTimeout = 15000
            val tmp = File(cacheDir, "ad_tmp")
            if (c.responseCode == 200) { c.inputStream.use { i -> tmp.outputStream().use { i.copyTo(it) } }; tmp.renameTo(f) }
            c.disconnect()
        }
        if (f.exists() && f.length() > 0) push(JSONObject().put("k", "ad").put("link", ad.second).put("id", ad.first))
    }

    // ---------- kömekçiler ----------
    private fun noNet() = t("Internetiňiz ýok. Telefonyň internetini (Wi-Fi ýa-da mobil internet) barlaň.",
        "Нет интернета. Проверьте Wi-Fi или мобильный интернет.", "İnternetiniz yok. Wi-Fi'yi ya da mobil veriyi kontrol edin.")
    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_LONG).show()
    /** 1.47: başga VPN programmasy bilen çaknyşyk — näme etmelidigi we VPN sazlamalaryna düwme. */
    private fun vpnConflict() = ask(t("VPN açylmady. Telefonda başga VPN programmasy açyk ýa-da «Hemişe açyk VPN» edilen bolmagy mümkin.\n\nSazlamalar → VPN bölüminde başga VPN-iň «Hemişe açyk» we «VPN-siz birikmeleri petiklemek» sazlamalaryny öçüriň, soň täzeden birigiň.",
        "VPN не включился. Возможно, в телефоне включён другой VPN или для него стоит «Постоянный VPN».\n\nВ Настройки → VPN отключите «Постоянный VPN» и «Блокировать соединения без VPN» у другого VPN, затем подключитесь снова.",
        "VPN açılmadı. Telefonda başka bir VPN açık ya da «Her zaman açık VPN» yapılmış olabilir.\n\nAyarlar → VPN bölümünde diğer VPN'in «Her zaman açık» ve «VPN'siz bağlantıları engelle» ayarlarını kapatın, sonra tekrar bağlanın."),
        t("VPN sazlamalary", "Настройки VPN", "VPN ayarları"), t("Ýap", "Закрыть", "Kapat")) {
        runCatching { startActivity(Intent(android.provider.Settings.ACTION_VPN_SETTINGS)) }.onFailure { runCatching { startActivity(Intent(android.provider.Settings.ACTION_WIRELESS_SETTINGS)) } }
    }
    /** 1.47: telefonda başga VPN açyk (biziňki däl). */
    private fun otherVpn(): Boolean = State.now != State.ON && runCatching {
        val cm = getSystemService(android.net.ConnectivityManager::class.java)
        @Suppress("DEPRECATION") cm.allNetworks.any { cm.getNetworkCapabilities(it)?.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN) == true }
    }.getOrDefault(false)
    private fun info(msg: String) = ask(msg, "OK", null) {}
    private fun ask(msg: String, yes: String, no: String?, onYes: () -> Unit) {
        if (isFinishing || isDestroyed) return
        val b = AlertDialog.Builder(this).setMessage(msg).setPositiveButton(yes) { _, _ -> onYes() }
        if (no != null) b.setNegativeButton(no, null)
        b.show()
    }
    private fun ui(f: () -> Unit) = runOnUiThread { if (!isDestroyed) f() }

    /** 1.47.31: telefonyň sagady — HTTP «Date» (TLS-siz, sene nädogry bolsa-da açylýar) bilen deňeşdirilýär.
     *  5 minutdan köp tapawut ýa-da awtomatik wagt öçük bolsa — «Sene we wagt» sazlamalaryna ugradylýar. */
    @Volatile private var clockAskAt = 0L
    private fun clockCheck() {
        if (System.currentTimeMillis() - clockAskAt < 120_000L) return
        val auto = runCatching { android.provider.Settings.Global.getInt(contentResolver, android.provider.Settings.Global.AUTO_TIME, 1) == 1 }.getOrDefault(true)
        var skew: Long? = null
        for (u in listOf("http://connectivitycheck.gstatic.com/generate_204", "http://www.google.com/generate_204")) {
            skew = runCatching {
                val c = URL(u).openConnection() as HttpURLConnection
                c.connectTimeout = 8000; c.readTimeout = 8000; c.instanceFollowRedirects = false
                try { c.responseCode; c.getHeaderFieldDate("Date", 0L).takeIf { it > 0 }?.let { System.currentTimeMillis() - it } } finally { c.disconnect() }
            }.getOrNull()
            if (skew != null) break
        }
        val bad = (skew != null && kotlin.math.abs(skew) > 5 * 60_000L) || (!auto && skew == null)
        if (!bad) return
        clockAskAt = System.currentTimeMillis()
        ui {
            ask(t("Telefonyňyzyň senesi ýa-da wagty nädogry — şonuň üçin serwerler ýüklenmeýär. «Awtomatik sene we wagt»-y açyň.",
                  "Неверная дата или время на телефоне — поэтому серверы не загружаются. Включите «Автоматические дата и время».",
                  "Telefonunuzun tarihi veya saati yanlış — bu yüzden sunucular yüklenmiyor. «Otomatik tarih ve saat»i açın."),
                t("Sazlamalar", "Настройки", "Ayarlar"), t("Soň", "Позже", "Sonra")) {
                runCatching { startActivity(Intent(android.provider.Settings.ACTION_DATE_SETTINGS)) }.onFailure { runCatching { startActivity(Intent(android.provider.Settings.ACTION_SETTINGS)) } }
            }
        }
    }

    companion object {
        private var goneAt = 0L   // 1.48.11: WebView soňky gezek haçan öçdi (10 sn içinde gaýtalansa täzeden açylmaýar)
        const val GO = "tm.yol.vpn.GO"
        const val INSTALL = "tm.yol.vpn.INSTALL"
        const val UPD = "tm.yol.vpn.UPD"
        const val CHAT = "tm.yol.vpn.CHAT"
        const val GLOB = "tm.yol.vpn.GLOB"
        const val ADMT = "tm.yol.vpn.ADMT"
        const val PREQ = "tm.yol.vpn.PREQ"
        const val OWN = "tm.yol.vpn.OWN"
        const val HOST = "tvpn.local"
    }
}
