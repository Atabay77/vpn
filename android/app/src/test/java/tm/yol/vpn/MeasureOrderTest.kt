package tm.yol.vpn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.47.74: Serwerler sahypasynyň ölçeg tertibi — açylan Premium kodlar sanawyň soňunda bolsa-da ilki ölçülýär we nobatda galmaýar. */
@RunWith(RobolectricTestRunner::class)
class MeasureOrderTest {
    private fun srv(ip: String, game: Boolean = false) = Server("🇩🇪", "X", "t", "VLESS", "vless://11111111-1111-4111-8111-111111111111@$ip:443?type=tcp&security=none#x", game = game)

    @Test fun premiumFirstEvenWhenLastInList() {
        val f1 = srv("1.0.0.1"); val f2 = srv("1.0.0.2"); val g1 = srv("2.0.0.1", game = true)
        val p1 = srv("3.0.0.1"); val p2 = srv("3.0.0.2")
        Sub.free = setOf(f1.hp, f2.hp)
        val gs = State.groups(listOf(f1, g1, f2, p1, p2)) { true }   // Sub.expandPrem: Premium iň soňunda
        assertEquals(listOf(p1, p2, g1), gs[0])
        assertEquals(listOf(f1, f2), gs[1])
    }

    @Test fun bothCodesWithPremium() {   // kanal kody iki bölümde hem — Premium bölüminde «…» galmasyn
        val f1 = srv("1.0.0.1"); val b1 = srv("4.0.0.1"); val p1 = srv("3.0.0.1")
        Sub.free = setOf(f1.hp, b1.hp); Sub.both = setOf(b1.hp)
        try {
            val gs = State.groups(listOf(f1, b1, p1)) { true }
            assertEquals(listOf(b1, p1), gs[0]); assertEquals(listOf(f1), gs[1])
        } finally { Sub.both = emptySet() }
    }

    @Test fun lockedNotMeasured() {
        val f1 = srv("1.0.0.1"); val ph = Server("🇩🇪", "X", "t", "VLESS", "vless://x@10.255.255.255:900#Premium")   // Premium-syz telefondaky ýer tutujy
        Sub.free = setOf(f1.hp)
        val gs = State.groups(listOf(f1, ph)) { it.hp in Sub.free }
        assertTrue(gs[0].isEmpty()); assertEquals(listOf(f1), gs[1])
        assertFalse(gs.flatten().contains(ph))
    }

    @Test fun sequentialUserFirst() {   // 1.47.80: /olcum — Free we Premium bir wagtda ölçülende Premium 4/40 (Termux-da ýeke özi 12–14/33): yzly-yzyna
        assertEquals(listOf(0, 1), State.order(true))    // Premium-ly — ilki Premium (+PUBG)
        assertEquals(listOf(1, 0), State.order(false))   // beýlekiler — ilki Free
    }

    @Test fun limitedParallel() {   // 1.47.77: Termux synagy — hemmesi birden ölçülse Türkmen internetinde hat dykylýar
        for (n in listOf(1, 20, 33, 100)) assertTrue("birbada iň köp ${State.PAR}", State.par(0, n) <= State.PAR && State.par(1, n) <= State.PAR)
        assertEquals(5, State.par(0, 5))
        assertTrue("bir synanyşyk ýeterlik däl", State.TRIES >= 2)
        assertTrue("gaýtadan synanyşyklara wagt", State.waitFor(12, 12) >= 12_000L + 9_000L * (State.TRIES - 1))
    }
}
