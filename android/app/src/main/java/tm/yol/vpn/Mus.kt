package tm.yol.vpn

import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer

/** 1.47.94: fon aýdymy — programma açylanda 30% ses bilen; Ýeni ýyl tertibinde gysga aýdym. Ulanyjy öçürip / açyp bilýär. */
object Mus {
    private var mp: MediaPlayer? = null
    private var cur = 0
    @Volatile var ny = true                     // Ýeni ýyl tertibi (UI-dan)
    fun on(ctx: Context) = ctx.getSharedPreferences("p", 0).getBoolean("mus", true)
    fun playing() = runCatching { mp?.isPlaying == true }.getOrDefault(false)

    fun setOn(ctx: Context, v: Boolean) {
        ctx.getSharedPreferences("p", 0).edit().putBoolean("mus", v).apply()
        if (v) start(ctx) else stop()
    }

    /** Programma öňe çykanda (onStart) we tertip üýtgände. */
    fun start(ctx: Context) {
        if (!on(ctx)) return
        val res = if (ny) R.raw.mus_ny else R.raw.mus_main
        if (mp != null && cur == res) { runCatching { if (mp?.isPlaying != true) mp?.start() }; return }
        stop()
        mp = runCatching {
            MediaPlayer.create(ctx.applicationContext, res, AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build(), 0)?.apply { isLooping = true; setVolume(0.3f, 0.3f); start() }
        }.getOrNull()
        cur = if (mp != null) res else 0
    }

    fun stop() { runCatching { mp?.stop(); mp?.release() }; mp = null; cur = 0 }
}
