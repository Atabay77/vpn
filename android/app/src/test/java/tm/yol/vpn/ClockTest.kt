package tm.yol.vpn

import android.os.SystemClock
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.shadows.ShadowSystemClock
import java.time.Duration

/** 1.47.91: birikme wagty telefonyň senesini / sagadyny yza alyp uzaldylmaýar (wagt açylandan bäri işleýän sagat bilen). */
@RunWith(RobolectricTestRunner::class)
class ClockTest {
    @Test fun clockBackDoesNotExtend() {
        val ctx = RuntimeEnvironment.getApplication()
        // birikilenden soň sene 1 gün yza alyndy: başlangyç wagty (adaty sagat bilen) «ertir» bolup galýar
        Lic.setStart(ctx, System.currentTimeMillis() + 86_400_000L)
        assertTrue(Lic.used(ctx) < 1_000L)
        ShadowSystemClock.advanceBy(Duration.ofMinutes(10))
        val u = Lic.used(ctx)
        assertTrue("used=$u", u in 600_000L..601_000L)   // hakyky geçen wagt — 10 minut (1 gün goşulmaýar)
    }

    @Test fun rebootFallsBackToWallClock() {
        val ctx = RuntimeEnvironment.getApplication()
        Lic.setStart(ctx, System.currentTimeMillis() - 5 * 60_000L)
        ctx.getSharedPreferences("p", 0).edit().putLong("startEr", SystemClock.elapsedRealtime() + 3_600_000L).apply()   // telefon täzeden açyldy
        val u = Lic.used(ctx)
        assertTrue("used=$u", u in 300_000L..302_000L)
    }

    @Test fun noStart() {
        val ctx = RuntimeEnvironment.getApplication()
        Lic.setStart(ctx, 0)
        assertEquals(0L, Lic.used(ctx))
        assertEquals(0L, ctx.getSharedPreferences("p", 0).getLong("startEr", -1L))
    }
}
