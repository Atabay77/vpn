package tm.yol.vpn

import android.app.PendingIntent
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.drawable.Icon
import android.net.VpnService
import android.os.Build
import android.service.quicksettings.Tile as QsTile
import android.service.quicksettings.TileService

/** Bildirim panelindeki Aç/Kapat kısayolu.
 *  14.12.2026 (eýesiniň islegi): programma açylmazdan göni birikýär / öçýär. Programma diňe gerek bolanda açylýar:
 *  VPN rugsady entek berilmedik, köne programmadan göçmek, gadagan / sesi öçürilen, täzelenme taýýar, Free açylyşdaky barlag gutarmadyk
 *  ýa-da ulgam fonda hyzmaty başlatmaga ýol bermedi. */
class Tile : TileService() {
    override fun onStartListening() { State.app = applicationContext; Lang.init(this); draw() }

    override fun onClick() {
        State.app = applicationContext; Lang.init(this)
        if (State.now == State.ON || State.now == State.WAIT) {
            runCatching { startService(Intent(this, Svc::class.java).setAction(Svc.STOP)) }.onFailure { openApp() }
            return
        }
        if (!direct()) openApp()
    }

    /** Göni birikmek (programmasyz). Başarmasa false — programma açylýar (Main.connect şol barlaglary görkezýär). */
    private fun direct(): Boolean {
        val c = applicationContext
        if (Sub.list.isEmpty()) runCatching { Sub.load(c) }   // programma ýapyk (täze proses) — sanaw, açarlar, Premium
        if (Msg.migNeed(c) || Lic.banned(c) || Lic.vpnMuted(c)) return false
        if (Upd.available(Msg.ver(c))?.let { u -> Sub.updSite || Upd.ready(c, u.first) } == true) return false
        if (State.warming() && !Lic.prem(c) && !State.freeKnown(c)) return false
        if (VpnService.prepare(c) != null) return false   // rugsat penjiresi diňe programmadan
        return runCatching {
            val i = Intent(c, Svc::class.java)
            if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
        }.isSuccess
    }

    private fun openApp() {
        val i = Intent(this, MainActivity::class.java).setAction(Main.GO).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        if (Build.VERSION.SDK_INT >= 34)
            startActivityAndCollapse(PendingIntent.getActivity(this, 3, i, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT))
        else @Suppress("DEPRECATION") startActivityAndCollapse(i)
    }

    private fun draw() {
        val t = qsTile ?: return
        t.state = when (State.now) { State.ON -> QsTile.STATE_ACTIVE; else -> QsTile.STATE_INACTIVE }
        t.label = getString(R.string.app_name)
        if (Build.VERSION.SDK_INT >= 29) t.subtitle = when (State.now) {
            State.ON -> t("Birikdirildi", "Подключено", "Bağlandı"); State.WAIT -> t("Birikdirilýär…", "Подключение…", "Bağlanıyor…"); else -> t("Öçük", "Выключено", "Kapalı")
        }
        t.icon = Icon.createWithResource(this, R.drawable.ic_tile)
        t.updateTile()
    }

    companion object {
        fun refresh(ctx: Context) = runCatching {
            requestListeningState(ctx, ComponentName(ctx, Tile::class.java))
        }
    }
}
