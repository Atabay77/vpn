package tm.yol.vpn

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment

/** 1.47.48: telefonyň öz ikili programmasy (başga Android ulanyjysy) — klon, programma işlemeýär. */
@RunWith(RobolectricTestRunner::class)
class CloneTest {
    @Test fun dualAppUserIsClone() {
        val c = RuntimeEnvironment.getApplication()
        Dev.uidOverride = 0
        assertFalse(Dev.multi()); assertFalse(Lic.clone(c)); assertFalse(Lic.banned(c))
        for (u in listOf(999, 10, 95, 150)) {   // Xiaomi Dual apps, Ikinji giňişlik / Iş profili, Samsung Dual Messenger, Gizlin bukja
            Dev.uidOverride = u
            assertTrue(Dev.multi()); assertTrue(Lic.clone(c)); assertTrue(Lic.banned(c))
        }
        Dev.uidOverride = null
    }
}
