package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** 1.50.3: birikme asylanda şol serwere täzeden birikmek — haçan (Keep). Başga serwere geçilmeýär. */
class KeepRuleTest {
    @Test fun networkChange() {
        val k = Keep(); assertFalse("ilkinji habar — çalyşma däl", k.net(11, 1_000)); assertFalse("şol tor", k.net(11, 2_000)); assertFalse(k.moving(3_000))
        assertTrue("Wi-Fi → mobil", k.net(12, 10_000)); assertTrue("30 sn gyzyl ýok", k.moving(39_000)); assertFalse(k.moving(41_000))
        k.forget(); assertFalse("öçürip-ýakyldy — täzeden ilkinji", k.net(13, 50_000))
    }
    @Test fun missOnlyWhenSilentAndRare() {
        val k = Keep(); assertFalse("maglumat gelýär — degilmeýär", k.again("miss", 5_000, 1_000)); assertTrue(k.again("miss", 100, 1_000))
        assertFalse(k.may("miss", 0, 60_000)); assertTrue("soramak hasaby harçlamaýar", k.may("miss", 0, 130_000) && k.may("miss", 0, 130_000))
        assertFalse("2 minutda bir", k.again("miss", 0, 60_000)); assertTrue("tor çalşyldy — garaşdyrmaýar", k.again("net", 0, 60_000)); assertFalse(k.again("net", 0, 65_000))
        assertFalse(k.again("miss", 0, 170_000)); assertTrue(k.again("miss", 0, 181_000)); k.reset(); assertTrue("täze serwer — täze hasap", k.again("miss", 0, 182_000))
    }
    @Test fun quickSecondChangeWaits() {   // Wi-Fi → mobil → Wi-Fi 10 sekuntda: ikinjisi hem barlanmaly, diňe birneme soň
        val k = Keep(); assertEquals(1_500L, k.after(5_000)); assertTrue(k.again("net", 0, 5_000)); val d = k.after(8_000); assertEquals(7_000L, d); assertTrue(k.again("net", 0, 8_000 + d)); assertEquals(1_500L, k.after(60_000))
    }
    @Test fun resultOnce() {
        val k = Keep(); assertNull("täzeleme ýok", k.result(true, false)); k.again("miss", 0, 1_000); assertEquals("miss", k.why)
        assertNull("entek belli däl", k.result(false, false)); assertEquals(true, k.result(true, false)); assertNull("bir gezek aýdylýar", k.result(true, false))
        k.again("net", 0, 200_000); assertEquals(false, k.result(false, true))
    }
}
