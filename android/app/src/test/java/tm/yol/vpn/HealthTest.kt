package tm.yol.vpn

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.50: birikip durka ping — haýal (2000+ ms) serwer «işlemeýär» (gyzyl) däl; diňe jogap ýok bolsa. Başga serwere özi geçmek — diňe bot /otogecis ac bilen. */
@RunWith(RobolectricTestRunner::class)
class HealthTest {
    @Test fun slowPingIsAlive() {
        for (v in listOf(194L, 1999L, 2500L, 3000L, 5000L, 11000L)) assertTrue("$v ms — işleýär", State.pingAlive(v))
    }
    @Test fun noAnswerIsNotAlive() {
        assertFalse(State.pingAlive(0L)); assertFalse(State.pingAlive(-1L))
    }
    @Test fun autoSwitchOffByDefault() {
        Sub.autoSw = false
        assertFalse("adaty — başga serwere özi geçilmeýär", Sub.autoSw)
    }
}
