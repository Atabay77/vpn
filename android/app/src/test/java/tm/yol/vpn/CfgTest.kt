package tm.yol.vpn

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

/** 1.44.2: VLESS / XHTTP — TLS bölekleýji (fm / fragment) we «h3, http/1.1» alpn. */
@RunWith(RobolectricTestRunner::class)
class CfgTest {
    private val fmLink = "vless://2e69b088-6ef3-417f-8247-125cf257fafd@143.204.2.1:443?encryption=none&security=tls&sni=d1ivx1xk58pr8u.cloudfront.net&alpn=h3%2C%20http%2F1.1%2C%20h2&fp=chrome&type=xhttp&mode=auto&host=d1ivx1xk58pr8u.cloudfront.net&path=%2Fcf&fragment=3-3%2C0-1%2Ctlshello%2Cnull&fm=%7B%22tcp%22%3A%5B%7B%22settings%22%3A%7B%22delay%22%3A%220-1%22%2C%22length%22%3A%223-3%22%2C%22packets%22%3A%22tlshello%22%7D%2C%22type%22%3A%22fragment%22%7D%5D%7D#x"
    @Test fun vlessXhttpFragment() {
        val st = Cfg.outbound(fmLink).getJSONObject("streamSettings")
        assertEquals("xhttp", st.getString("network"))
        assertEquals(listOf("h3", "http/1.1", "h2"), st.getJSONObject("tlsSettings").getJSONArray("alpn").let { a -> (0 until a.length()).map { a.getString(it) } })
        val fr = st.getJSONObject("finalmask").getJSONArray("tcp").getJSONObject(0)
        assertEquals("fragment", fr.getString("type")); assertEquals("tlshello", fr.getJSONObject("settings").getString("packets"))
        // köne «fragment=…» (fm ýok)
        val st2 = Cfg.outbound(fmLink.replace(Regex("&fm=[^#]*"), "")).getJSONObject("streamSettings")
        val s2 = st2.getJSONObject("finalmask").getJSONArray("tcp").getJSONObject(0).getJSONObject("settings")
        assertEquals("3-3", s2.getString("length")); assertEquals("0-1", s2.getString("delay")); assertEquals("tlshello", s2.getString("packets"))
        System.getenv("CFG_OUT")?.let { java.io.File(it).writeText(Cfg.full(fmLink, false)) }
        assertTrue(JSONObject(Cfg.full(fmLink, false)).has("outbounds"))
    }

    /** 1.44.3: täze wersiýa salgydan (#tvul) — köne Drive setirleri bilen bile, iň täzesi saýlanýar; salgy işlemese birikmek gadagan däl. */
    /** 1.47.12: parolda «/» (hysteria2) we xhttp «extra». */
    @Test fun slashPasswordAndExtra() {
        val l = Cfg.link("hysteria2://z/yIxn3sBV03PkAxbnX8rg==@137.131.177.121:20000?security=tls&sni=a.b#BR")
        assertEquals("137.131.177.121", l.host); assertEquals(20000, l.port); assertEquals("z/yIxn3sBV03PkAxbnX8rg==", l.user)
        val v = Cfg.link("vless://u-1@1.2.3.4:443/?type=ws&path=%2Fx#n"); assertEquals("1.2.3.4", v.host); assertEquals(443, v.port); assertEquals("u-1", v.user)
        val x = Cfg.outbound("vless://u@1.2.3.4:443?type=xhttp&security=tls&path=%2F&mode=auto&extra=%7B%22mode%22%3A%22packet-up%22%7D#n").getJSONObject("streamSettings")
        assertEquals("packet-up", x.getJSONObject("xhttpSettings").getJSONObject("extra").getString("mode"))
    }
    /** 1.50.0: tools/hysteria_kur.sh berýän link (uly harply SHA-256 pin, köp nokatsyz) — hakyky serwer bilen synag üçin HY_LINK / HY_OUT. */
    @Test fun hysteriaPin() {
        val pin = "0163D314B2C4B845CDF40F5805559E87744EF640110318D93C16EF90B5C517CC"
        val st = Cfg.outbound("hysteria2://Ab12@203.0.113.9:31001?security=tls&sni=www.google.com&pinSHA256=$pin#MyHY2").getJSONObject("streamSettings")
        assertEquals("hysteria", st.getString("network")); assertEquals("Ab12", st.getJSONObject("hysteriaSettings").getString("auth"))
        assertEquals(pin, st.getJSONObject("tlsSettings").getString("pinnedPeerCertSha256")); assertEquals("www.google.com", st.getJSONObject("tlsSettings").getString("serverName"))
        System.getenv("HY_LINK")?.let { java.io.File(System.getenv("HY_OUT")!!).writeText(Cfg.full(it, true, 21500, 21501)) }
    }
    /** 1.50.3: Hysteria birikmesi diri saklanýar; linkiň öz «fm» sazlamalary (salamander, quicParams) üýtgemeýär. */
    @Test fun hysteriaKeepAlive() {
        fun fm(u: String) = Cfg.outbound(u).getJSONObject("streamSettings").getJSONObject("finalmask")
        assertEquals(10, fm("hysteria2://a@1.2.3.4:443?sni=x#x").getJSONObject("quicParams").getInt("keepAlivePeriod"))
        val o = fm("hysteria2://a@1.2.3.4:443?sni=x&obfs=salamander&obfs-password=pw#x"); assertEquals("pw", o.getJSONArray("udp").getJSONObject(0).getJSONObject("settings").getString("password")); assertEquals(10, o.getJSONObject("quicParams").getInt("keepAlivePeriod"))
        val q = fm("hysteria2://a@1.2.3.4:443?sni=x&fm=%7B%22quicParams%22%3A%7B%22congestion%22%3A%22bbr%22%2C%22keepAlivePeriod%22%3A25%7D%7D#x").getJSONObject("quicParams"); assertEquals("bbr", q.getString("congestion")); assertEquals(25, q.getInt("keepAlivePeriod"))
        assertEquals("başga görnüşlere degilmeýär", null, Cfg.outbound("vless://00000000-0000-0000-0000-000000000000@1.2.3.4:443?security=tls&type=ws#x").getJSONObject("streamSettings").optJSONObject("finalmask"))
    }
    /** 1.47.20: DNS her sorag üçin täze TCP birikmesi (uzak DoH birikmesi 1–2 minutdan sessiz kesilýärdi); DoH diňe ätiýaç. */
    @Test fun dnsTcpFirst() {
        val d = JSONObject(Cfg.full(fmLink, true)).getJSONObject("dns").getJSONArray("servers")
        assertEquals(listOf("tcp://1.1.1.1:53", "tcp://8.8.8.8:53", "https://1.1.1.1/dns-query"), (0 until d.length()).map { d.getString(it) })
        val r = JSONObject(Cfg.full(fmLink, true)).getJSONObject("routing").getJSONArray("rules").getJSONObject(0)
        assertEquals("dns-out", r.getString("outboundTag")); assertEquals("53", r.getString("port"))
    }
    @Test fun linkUpdate() {
        Sub.meta("#tvuall: 1.28.1 1BPHB4lyAUA6QAfpSzddTiS8rVoPpu7OR\n#tvul: 1.44.5 http://203.0.113.5:8091/TurkmenVPN-1.44.5.apk")
        assertEquals("1.44.5" to "http://203.0.113.5:8091/TurkmenVPN-1.44.5.apk", Upd.available("1.44.3"))
        assertEquals(null, Upd.available("1.44.5"))
        Sub.meta("#tvuall: 1.45.0 1BPHB4lyAUA6QAfpSzddTiS8rVoPpu7OR\n#tvul: 1.44.5 http://203.0.113.5:8091/a.apk")
        assertEquals("1.45.0", Upd.available("1.44.3")?.first)   // Drive-daky has täze
        Sub.meta("#tvul: 1.44.5 notalink")
        assertEquals(null, Upd.available("1.44.3"))
        Sub.meta("")
    }
}
