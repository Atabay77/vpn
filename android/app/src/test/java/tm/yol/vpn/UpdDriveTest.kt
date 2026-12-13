package tm.yol.vpn

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 13.12.2026: ön VPS TM'de kapalı — bot APK'yı Drive'a da koyar (#tvuall); aynı sürümde programma Drive'dan (www.googleapis.com) ýükleýär. */
@RunWith(RobolectricTestRunner::class)
class UpdDriveTest {
    @After fun reset() { Sub.meta("") }

    @Test fun driveWinsOverDeadVpsLinkSameVersion() {
        Sub.meta("#tvuall: 1.48.1 FIDALL0123456789abcdef\n#tvul: 1.48.1 http://45.92.160.234/TurkmenVPN-1.48.1.apk")
        assertEquals("1.48.1" to "FIDALL0123456789abcdef", Upd.available("1.48.0"))
    }

    @Test fun newerLinkStillWins() {
        Sub.meta("#tvuall: 1.48.1 FIDALL0123456789abcdef\n#tvul: 1.48.2 http://45.92.160.234/TurkmenVPN-1.48.2.apk")
        assertEquals("1.48.2", Upd.available("1.48.0")?.first)
    }
}
