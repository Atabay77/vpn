package tm.yol.vpn

import org.junit.Assert.*
import org.junit.Test

/** 1.49.5: programma täzeden açylanda onlaýn sany sanaw faýlyndaky köne sana düşmesin (300 → 80). */
class OnlineTest {
    @Test fun staleListKeepsLive() {
        Sub.online = 250; Sub.inApp = 300
        Sub.meta("#tvon: 60\n#tvin: 80\n#tvai: 1\n")
        assertEquals(250, Sub.online); assertEquals(300, Sub.inApp); assertTrue(Sub.ai)
    }
    @Test fun keepTenMinutes() {
        val now = 10_000_000L
        assertTrue(Msg.onKeep(now - 30_000L, now)); assertTrue(Msg.onKeep(now - 600_000L, now))
        assertFalse(Msg.onKeep(now - 600_001L, now)); assertFalse(Msg.onKeep(0L, now)); assertFalse(Msg.onKeep(now + 5_000L, now))   // sagat yza alnan
    }
}
