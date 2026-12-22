package tm.yol.vpn

import android.app.DownloadManager
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import java.io.File

/**
 * Yeni sürüm: programmanyň özi arka fonda iner, inen dosya saklanır (tekrar indirilmez), sistemin kendi yükleyicisiyle kurulur.
 * 1.47.92: sessiz — kullanıcı sormadan, bildirimsiz iner (ilerleme yalnız Sazlamalar'da); VPN'i engellemez; ölçüm sırasında durur.
 * İnince programda «Täzele» çıkar.
 */
object Upd {
    private fun abi() = if (Build.SUPPORTED_ABIS.any { it == "arm64-v8a" }) "64" else "32"
    private fun p(ctx: Context) = ctx.getSharedPreferences("p", 0)

    /** Bu telefona uygun, kuruludan yeni sürüm: (sürüm, Drive dosyası) ya da null. */
    fun available(cur: String): Pair<String, String>? {
        val u = listOfNotNull(Sub.upd[abi()], Sub.upd["all"], Sub.upd["l"]?.takeIf { isLink(it.second) }).reduceOrNull { x, y -> if (newer(y.first, x.first)) y else x } ?: return null
        return if (newer(u.first, cur)) u else null
    }

    /** 1.44.3: täze wersiýa göni salgydan (meselem öz VPS) — «#tvul: wersiýa http://…»; Drive gerek däl. */
    fun isLink(f: String) = f.startsWith("http://") || f.startsWith("https://")

    fun newer(a: String, b: String): Boolean {
        val x = a.split('.').map { it.toIntOrNull() ?: 0 }; val y = b.split('.').map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(x.size, y.size)) {
            val d = x.getOrElse(i) { 0 } - y.getOrElse(i) { 0 }
            if (d != 0) return d > 0
        }
        return false
    }

    private fun file(ctx: Context, ver: String) = File(ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "TurkmenVPN-$ver.apk")
    private fun part(ctx: Context, ver: String) = File(ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "TurkmenVPN-$ver.part")

    // 1.14.5: programmanyň özi ýükleýär (Android-yň «ýükleme dolandyryjysy» VPN içinden haýal geçýär, käbir telefonda 0%-da galýar).
    // Programma VPN-den daşarda, şonuň üçin googleapis.com-a göni we çalt barýar; kesilse galan ýerinden dowam edýär.
    @Volatile private var th: Thread? = null
    @Volatile private var st = Info(DownloadManager.STATUS_PENDING, 0, 0, 0)

    /** Ýükleme dowam edýärmi. */
    fun busy(ctx: Context): Boolean = th?.isAlive == true

    class Info(val status: Int, val reason: Int, val done: Long, val total: Long) {
        val pct get() = if (total > 0) (done * 100 / total).toInt() else 0
    }

    /** Häzirki ýagdaý: ýüklenýär / ýüklendi / bolmady ýa-da null (hiç zat ýok). */
    fun query(ctx: Context): Info? {
        if (busy(ctx)) return st
        val v = p(ctx).getString("dlv", null) ?: return null
        if (ready(ctx, v)) { val f = file(ctx, v); return Info(DownloadManager.STATUS_SUCCESSFUL, 0, f.length(), f.length()) }
        return if (st.status == DownloadManager.STATUS_FAILED) st else null
    }

    /** Köne/başga wersiýanyň faýllary pozulýar (gurnalan wersiýadan täze bolmadyk ýa-da garaşylmaýan). */
    fun clean(ctx: Context, cur: String, want: String? = null) {
        val dir = ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: return
        dir.listFiles()?.forEach { f ->
            val v = Regex("^TurkmenVPN-(.+)\\.(apk|part)$").find(f.name)?.groupValues?.get(1) ?: return@forEach
            if (!(newer(v, cur) && (want == null || want == v))) f.delete()
        }
        val v = p(ctx).getString("dlv", null)
        if (v != null && !(newer(v, cur) && (want == null || want == v))) p(ctx).edit().remove("dlv").remove("dlok").remove("dl").apply()
        // köne wersiýalaryň Android ýüklemesi galan bolsa
        val id = p(ctx).getLong("dl", -1); if (id >= 0) { runCatching { ctx.getSystemService(DownloadManager::class.java).remove(id) }; p(ctx).edit().remove("dl").apply() }
    }

    /** Bu wersiýa doly ýüklendimi. */
    fun ready(ctx: Context, ver: String): Boolean {
        val f = file(ctx, ver)
        return p(ctx).getString("dlv", null) == ver && p(ctx).getLong("dlok", -1) == f.length() && f.length() > 100_000
    }

    /** Faýl ýüklenen bolsa gurýar, ýogsa ýüklemäge başlaýar. Dönüş: gurnamak penjiresi açyldymy. */
    fun start(ctx: Context, ver: String, fid: String): Boolean {
        if (ready(ctx, ver)) { install(ctx, ver); return true }
        if (busy(ctx)) return false
        val app = ctx.applicationContext
        p(app).edit().putString("dlv", ver).remove("dlok").putLong("dlAt", System.currentTimeMillis()).apply()
        st = Info(DownloadManager.STATUS_PENDING, 0, 0, 0)
        th = Thread({ download(app, ver, fid) }, "upd").apply { isDaemon = true; start() }
        return false
    }

    /** 1.47.92: serwer ölçegi / birikme barýarka ýükleme garaşýar (30 KB/s hat dykylmasyn, ms ýoýulmasyn; iň köp 3 minut). */
    private fun pause() {
        val t0 = System.currentTimeMillis()
        while ((Pinger.act.get() > 0 || State.now == State.WAIT || State.now == State.ON && State.hl.shaky) && System.currentTimeMillis() - t0 < 180_000L) Thread.sleep(500)
    }

    /**
     * 1.47.92: täze wersiýa sessiz ýüklenýär — soralmaýar, bildiriş ýok, VPN işläp dur. Programma açylanda / UpdJob (3 sagatda bir) çagyrýar;
     * kesilse indiki gezek galan ýerinden dowam edýär. «/tazelenme site» bolsa programmanyň içinde ýüklenmeýär.
     */
    fun auto(ctx: Context): Boolean {
        if (Sub.updSite || busy(ctx)) return false
        val cur = Msg.ver(ctx)
        val u = available(cur) ?: return false
        if (ready(ctx, u.first)) return false
        if (Pinger.act.get() > 0 || State.warming()) return false   // açylyşdaky ölçeg gutarsyn
        clean(ctx, cur, u.first)
        start(ctx, u.first, u.second)
        return true
    }

    /** 1.47.92: «Täzele» basylan sany (wersiýa üçin) — 3 gezek gurnalmasa faýl zaýa diýip pozulýar (zorunly täzelenme VPN-i hemişelik ýapmasyn). */
    fun tries(ctx: Context, ver: String) = if (p(ctx).getString("insV", "") == ver) p(ctx).getInt("insN", 0) else 0
    fun tried(ctx: Context, ver: String) { p(ctx).edit().putString("insV", ver).putInt("insN", tries(ctx, ver) + 1).apply() }
    fun drop(ctx: Context) {
        val v = p(ctx).getString("dlv", null) ?: return
        file(ctx, v).delete(); part(ctx, v).delete()
        p(ctx).edit().remove("dlv").remove("dlok").remove("insV").remove("insN").apply()
    }

    /** UpdJob: ýükleme gutarýança garaşýar (iş öňünden gutarsa proses ýapylyp ýükleme ölýär). */
    fun join() { runCatching { th?.join() } }

    private fun download(ctx: Context, ver: String, fid: String) {
        val tmp = part(ctx, ver); val out = file(ctx, ver)
        var lastErr = 0
        for (attempt in 0 until 6) {
            val r = runCatching {
                pause()
                val have = if (tmp.exists()) tmp.length() else 0L
                val c = java.net.URL(if (isLink(fid)) fid else Sub.fileUrl(fid)).openConnection() as java.net.HttpURLConnection
                c.instanceFollowRedirects = true
                c.connectTimeout = 15_000; c.readTimeout = 30_000
                if (have > 0) c.setRequestProperty("Range", "bytes=$have-")
                val code = c.responseCode
                if (code != 200 && code != 206) { lastErr = code; c.disconnect(); return@runCatching false }
                val append = code == 206 && have > 0
                val total = (if (append) have else 0L) + c.contentLengthLong.coerceAtLeast(0)
                var done = if (append) have else 0L
                st = Info(DownloadManager.STATUS_RUNNING, 0, done, total)
                c.inputStream.use { i -> java.io.FileOutputStream(tmp, append).use { o ->
                    val buf = ByteArray(64 * 1024)
                    while (true) { pause(); val n = i.read(buf); if (n < 0) break; o.write(buf, 0, n); done += n; st = Info(DownloadManager.STATUS_RUNNING, 0, done, total) }
                } }
                c.disconnect()
                if (total > 0 && done < total) return@runCatching false
                out.delete(); tmp.renameTo(out)
                p(ctx).edit().putLong("dlok", out.length()).apply()
                true
            }.getOrDefault(false)
            if (r) {
                st = Info(DownloadManager.STATUS_SUCCESSFUL, 0, out.length(), out.length())   // 1.47.92: bildiriş ýok — programmada «Täzele» çykýar
                return
            }
            if (lastErr == 403 || lastErr == 404) break
            runCatching { Thread.sleep(3000L * (attempt + 1)) }
        }
        st = Info(DownloadManager.STATUS_FAILED, lastErr, st.done, st.total)
    }

    /**
     * Sistemiň gurujysyny açýar (bilinmeýän çeşme rugsady şol ýerde soralýar).
     * Faýl programmanyň öz bukjasyndan ApkProvider arkaly berilýär.
     */
    fun install(ctx: Context, ver: String = p(ctx).getString("dlv", "") ?: "") {
        val f = file(ctx, ver)
        if (!f.exists()) return
        val uri = Uri.parse("content://${ctx.packageName}.apk/${f.name}")
        val i = Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
        // 13.12.2026: SHAREit (ýa-da başga programma) APK-ny «adaty boýunça» açýan bolsa — «Täzele» SHAREit-iň faýl brauzerini açýardy
        // (SHAREit pozulmasa gurnalmaýardy). Indi sistemanyň öz paket gurnaýjysy göni saýlanýar; tapylmasa öňki ýaly.
        installer(ctx, i)?.let { i.setPackage(it) }
        if (runCatching { ctx.startActivity(i) }.isFailure) runCatching { ctx.startActivity(i.setPackage(null)) }
    }

    /** Sistemanyň paket gurnaýjysy (com.google.android.packageinstaller, com.miui.packageinstaller…) ýa-da null. */
    internal fun installer(ctx: Context, i: Intent): String? = runCatching {
        val l = ctx.packageManager.queryIntentActivities(i, android.content.pm.PackageManager.MATCH_SYSTEM_ONLY).map { it.activityInfo.packageName }
        pickInstaller(l)
    }.getOrNull()
    internal fun pickInstaller(l: List<String>): String? = l.firstOrNull { it.contains("packageinstaller", true) } ?: l.firstOrNull { it.contains("installer", true) }

    /** 1.47.21: 3 sagatda bir fon barlagy (telefon täzeden açylsa hem dowam edýär). */
    fun schedule(ctx: Context) = runCatching {
        val js = ctx.getSystemService(android.app.job.JobScheduler::class.java)
        if (js.getPendingJob(JOB) != null) return@runCatching
        js.schedule(android.app.job.JobInfo.Builder(JOB, android.content.ComponentName(ctx, UpdJob::class.java))
            .setPeriodic(3 * 3600_000L).setRequiredNetworkType(android.app.job.JobInfo.NETWORK_TYPE_ANY).setPersisted(true).build())
    }
    private const val JOB = 4721

    /** Köne wersiýalaryň Android ýüklemesi gutaranda (indi ulanylmaýar, manifestde galýar). */
    class Done : BroadcastReceiver() {
        override fun onReceive(ctx: Context, i: Intent) {}
    }
}

/** 1.47.21: fon barlagy — abuna faýlyny okaýar; 1.47.92: täze wersiýa bar bolsa sessiz ýükleýär (bildiriş ýok). */
class UpdJob : android.app.job.JobService() {
    override fun onStartJob(params: android.app.job.JobParameters): Boolean {
        Thread {
            runCatching { State.app = applicationContext; Lang.init(this); Sub.load(this); Sub.refresh(this, 15_000); Upd.auto(this); Upd.join() }
            jobFinished(params, false)
        }.start()
        return true
    }
    override fun onStopJob(params: android.app.job.JobParameters) = true
}

/** İnen APK'yı sistem yükleyicisine verir (kendi dosyalarımız, sadece okuma). */
class ApkProvider : android.content.ContentProvider() {
    override fun onCreate() = true
    override fun openFile(uri: Uri, mode: String): android.os.ParcelFileDescriptor? {
        val ctx = context ?: return null
        val name = uri.lastPathSegment ?: return null
        if (name.contains("/") || !name.endsWith(".apk")) return null
        val f = File(ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), name)
        return android.os.ParcelFileDescriptor.open(f, android.os.ParcelFileDescriptor.MODE_READ_ONLY)
    }
    override fun getType(uri: Uri) = "application/vnd.android.package-archive"
    override fun query(u: Uri, p: Array<String>?, s: String?, a: Array<String>?, o: String?): android.database.Cursor? {
        val ctx = context ?: return null
        val f = File(ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), u.lastPathSegment ?: return null)
        return android.database.MatrixCursor(arrayOf(android.provider.OpenableColumns.DISPLAY_NAME, android.provider.OpenableColumns.SIZE)).apply { addRow(arrayOf(f.name, f.length())) }
    }
    override fun insert(u: Uri, v: android.content.ContentValues?) = null
    override fun delete(u: Uri, s: String?, a: Array<String>?) = 0
    override fun update(u: Uri, v: android.content.ContentValues?, s: String?, a: Array<String>?) = 0
}
