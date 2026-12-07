package tm.yol.vpn

import android.app.NotificationManager
import android.app.job.JobScheduler
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf

/** 1.47.21: fon barlagy; 1.47.92: täze wersiýa sessiz ýüklenýär (bildirişsiz). */
@RunWith(RobolectricTestRunner::class)
class UpdNotifyTest {
    /** 1.47.92: täze wersiýa sessiz ýüklenýär — bildiriş ýok; ölçeg / saýt tertibi wagtynda başlamaýar; ýüklenenden soň gaýtadan ýüklenmeýär. */
    @Test fun autoSilent() {
        val ctx = RuntimeEnvironment.getApplication()
        val nm = ctx.getSystemService(NotificationManager::class.java)
        val body = ByteArray(150_000) { (it % 251).toByte() }
        val srv = java.net.ServerSocket(0, 5, java.net.InetAddress.getByName("127.0.0.1"))   // ýönekeý HTTP: her sorag — 200 + faýl
        Thread { runCatching { while (true) srv.accept().use { c ->
            val r = c.getInputStream().bufferedReader(); while (r.readLine()?.isNotEmpty() == true) {}
            c.getOutputStream().apply { write("HTTP/1.1 200 OK\r\nContent-Length: ${body.size}\r\nConnection: close\r\n\r\n".toByteArray()); write(body); flush() }
        } } }.apply { isDaemon = true; start() }
        val port = srv.localPort
        try {
            Sub.meta("#tvul: ${Msg.ver(ctx)} http://127.0.0.1:$port/a.apk")
            assertFalse("häzirki wersiýa — ýüklenmeýär", Upd.auto(ctx))
            Sub.meta("#tvul: 99.0.0 http://127.0.0.1:$port/a.apk")
            Sub.updSite = true; assertFalse("saýt tertibi — programmanyň içinde ýüklenmeýär", Upd.auto(ctx)); Sub.updSite = false
            Pinger.act.incrementAndGet(); assertFalse("ölçeg barka başlamaýar", Upd.auto(ctx)); Pinger.act.decrementAndGet()
            assertTrue(Upd.auto(ctx))
            Upd.join()
            assertTrue("doly ýüklendi", Upd.ready(ctx, "99.0.0"))
            assertEquals("bildiriş ýok", 0, shadowOf(nm).allNotifications.size)
            assertFalse("ýüklenen gaýtadan ýüklenmeýär", Upd.auto(ctx))
            repeat(3) { Upd.tried(ctx, "99.0.0") }; assertEquals(3, Upd.tries(ctx, "99.0.0"))
            Upd.drop(ctx); assertFalse("3 gezek gurnalmady — faýl pozulýar", Upd.ready(ctx, "99.0.0")); assertEquals(0, Upd.tries(ctx, "99.0.0"))
        } finally { srv.close() }
    }
    /** 1.47.27: ýükleme sahypasy botdan (#tvsite) — bloklansa çalşyp bolýar. */
    @Test fun siteFromBot() {
        Sub.meta("#tvsite: https://example-site.net/dl")
        assertEquals("https://example-site.net/dl", Sub.site)
        Sub.meta("#tvsite: javascript:alert(1)")
        assertEquals("nädogry salgy kabul edilmeýär", "https://example-site.net/dl", Sub.site)
    }
    @Test fun jobScheduledOnce() {
        val ctx = RuntimeEnvironment.getApplication()
        Upd.schedule(ctx); Upd.schedule(ctx)
        val jobs = ctx.getSystemService(JobScheduler::class.java).allPendingJobs
        assertEquals(1, jobs.size); assertTrue(jobs[0].isPeriodic); assertTrue(jobs[0].isPersisted)
    }
}
