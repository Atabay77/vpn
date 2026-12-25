package tm.yol.vpn

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 13.12.2026: VPN-siz köpriler — biri bloklansa telefon barlap indikä geçýär; işleýänini taşlamaýar. */
@RunWith(RobolectricTestRunner::class)
class BridgeTest {
    private val a = "https://a.srv.us"; private val b = "https://b.lhr.life"; private val c = "https://c.share.zrok.io"

    @After fun reset() { Sub.relPick = ""; Sub.meta("") }

    @Test fun keepsWorkingCurrent() {
        var asked = 0
        assertNull(Bridge.next(listOf(a, b), a) { asked++; true })
        assertEquals(1, asked)   // işleýän bolsa başgasy barlanmaýar
    }

    @Test fun movesToFirstWorkingInOrder() {
        assertEquals(c, Bridge.next(listOf(a, b, c), a) { it == c })
        assertEquals(b, Bridge.next(listOf(a, b, c), a) { it != a })
    }

    @Test fun staysWhenNothingWorks() {   // internet ýok — häzirkide galýar
        assertNull(Bridge.next(listOf(a, b), a) { false })
    }

    @Test fun healthNeedsSameBase() {
        assertTrue(Bridge.healthOk("ok 1.42 fs d9103d18aca4", "d9103d18aca4"))
        assertFalse(Bridge.healthOk("ok 1.42 fs ffffffffffff", "d9103d18aca4"))   // başga bazanyň tuneli
        assertFalse(Bridge.healthOk("<html>No tunnel here</html>", "d9103d18aca4"))
        assertFalse(Bridge.healthOk("ok 1.42 fs d9103d18aca4", ""))
    }

    @Test fun parsesListAndSavedPick() {
        Sub.meta("#tvrel: $a\n#tvdb: $a\n#tvrels: d9103d18aca4 $a $b/ http://1.2.3.4:8090")
        assertEquals(listOf(a, b), Sub.rels)   // diňe https
        assertEquals("d9103d18aca4", Sub.relSid)
        assertEquals(a, Sub.relay)
        Sub.relPick = b
        Sub.meta("#tvrel: $a\n#tvdb: $a\n#tvrels: d9103d18aca4 $a $b")
        assertEquals(b, Sub.relay)     // telefonyň saýlany — bot esasy salgyny gaýtalasa-da yzyna dönmeýär
        assertEquals(b, Sub.fsBase)
        Sub.meta("#tvrel: $a\n#tvdb: $a\n#tvrels: d9103d18aca4 $a")
        assertEquals(a, Sub.relay)     // saýlan köprüsi sanawdan aýryldy — botuňky
    }

    @Test fun oldSubWithoutList() {
        Sub.relPick = b
        Sub.meta("#tvrel: $a\n#tvdb: $a")
        assertEquals(a, Sub.relay); assertTrue(Sub.rels.isEmpty())
    }

    @Test fun quotaPageIsNotOurAnswer() {   // 25.12.2026: çägi dolan / ýapylan tunel — derrew indiki köprä; relaýyň öz ýalňyşy — ýok
        for (c in listOf(402, 403, 404, 429, 502, 503)) assertTrue(Bridge.foreign(c, "<!DOCTYPE html><html>"))
        assertTrue(Bridge.foreign(429, "Too many requests")); assertTrue(Bridge.foreign(503, "")); assertTrue(Bridge.foreign(200, "<html>Tunnel Password"))
        assertFalse(Bridge.foreign(429, "kop")); assertFalse(Bridge.foreign(404, "yok")); assertFalse(Bridge.foreign(400, "bad")); assertFalse(Bridge.foreign(413, "<html>413"))
        assertFalse(Bridge.foreign(200, "")); assertFalse(Bridge.foreign(200, "{\"id\": \"r1\"")); assertFalse(Bridge.foreign(200, "\n{\"id\""))
    }
}
