package tm.yol.vpn

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

/** 1.49.6: fonda ýygnanan wakalar (/donma: 23 «online» + 25 «srv») — gaýdyp gelende her görnüşden diňe soňkusy, beýlekileriň tertibi we sany üýtgemeýär. */
class SqueezeTest {
    private fun e(k: String, v: Int = 0) = JSONObject().put("k", k).put("v", v)
    private fun g(v: Int, vararg del: String) = e("g", v).put("list", JSONArray()).put("del", JSONArray(del.toList()))
    private fun ks(l: List<JSONObject>) = l.joinToString(" ") { it.getString("k") + it.optInt("v") }

    @Test fun lastOnly() {
        val l = ArrayList<JSONObject>(); for (i in 1..23) { l.add(e("online", i)); l.add(e("srv", i)) }; l.add(5, e("ph", 1)); l.add(e("dm", 2)); l.add(e("ph", 3))
        assertEquals("ph1 online23 srv23 dm2 ph3", ks(Msg.squeeze(l)))
    }
    @Test fun othersUntouched() {
        val l = listOf(e("dm", 1), e("dm", 2), e("ph", 3), e("img", 4), e("img", 4), e("adm", 5), e("spd", 6), e("spd", 7), e("prf", 8))
        assertEquals(ks(l), ks(Msg.squeeze(l))); assertEquals(0, Msg.squeeze(emptyList()).size)
    }
    @Test fun manualRefreshStays() = assertEquals("srv2 srv3", ks(Msg.squeeze(listOf(e("srv", 1), e("srv", 2).put("manual", true).put("ok", true), e("srv", 3)))))
    @Test fun deletedMerged() {
        val r = Msg.squeeze(listOf(g(1, "a"), e("dm", 1), g(2), g(3, "b", "c"), g(4, "d")))
        assertEquals("dm1 g4", ks(r)); assertEquals("""["a","b","c","d"]""", r[1].getJSONArray("del").toString())
        assertEquals("""["x"]""", Msg.squeeze(listOf(g(1, "x"), g(2)))[0].getJSONArray("del").toString())
        assertEquals("""["y"]""", Msg.squeeze(listOf(g(1, "y"), e("g", 2)))[0].getJSONArray("del").toString())   // «del» ýok bolsa hem
    }
}
