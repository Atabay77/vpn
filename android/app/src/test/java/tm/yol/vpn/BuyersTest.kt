package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.41: Premium alanlaryň sanawy «#tvpq» (öň «#tvpb» Premium zarpy bilen çaknyşyp boş görünýärdi); doly gadaganlar «#tvuban». */
@RunWith(RobolectricTestRunner::class)
class BuyersTest {
    private fun b64(s: String) = java.util.Base64.getUrlEncoder().withoutPadding().encodeToString(s.toByteArray())

    @Test fun buyersAndBans() {
        val js = """[{"d":"aaaaaa000001","n":"Aman"},{"d":"aaaaaa000002","n":"Merdan"}]"""
        Sub.meta("#tvpq: ${b64(js)}\n#tvpb: ${b64("zarp")}\n#tvuban: aaaaaa000009,aaaaaa000008")
        assertEquals(js, Sub.pbuy)   // Premium zarpy («#tvpb») sanawy bozmaýar
        assertTrue("aaaaaa000009" in Sub.ubans && "aaaaaa000008" in Sub.ubans)
        Sub.meta("#tvpb: ${b64("zarp")}")
        assertEquals("", Sub.pbuy)   // köne tag — sanaw däl
    }

    /** 1.47.43: täze wersiýa ýoly botdan — «#tvupm: site» bolsa saýt, ýok bolsa programmanyň içi. */
    @Test fun updMode() {
        Sub.meta("#tvupm: site\n#tvsite: https://da.gd/tmvpn2")
        assertTrue(Sub.updSite); assertEquals("https://da.gd/tmvpn2", Sub.site)
        Sub.meta("#tvsite: https://da.gd/tmvpn2")
        assertTrue(!Sub.updSite)
        assertTrue(!Sub.autoSw)   // 1.47.47: awtomatik serwer çalyşmak adaty öçük
        Sub.meta("#tvasw: 1"); assertTrue(Sub.autoSw)
    }
}
