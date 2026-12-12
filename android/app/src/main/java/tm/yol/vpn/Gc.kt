package tm.yol.vpn

import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

/**
 * 13.12.2026: Global chat Google-da (Firebase) — öňdäki VPS chat ýolundan çykýar.
 * Sazlama «#tvgc: taslama API-açar app-id» (diňe chat üçin; DM, surat, profil, galan zatlar öňki ýaly VPS-de).
 *  - ýazmak: habar (Msg.send bilen birmeňzeş şifrli zarf, k=gp) → Firestore «gq/<id>» (diňe döretmek) → bot barlap chat-a goýýar;
 *  - okamak: bot her setiri FCM topic bilen iberýär (mugt), «gs/last» — soňky setirler (açylanda / boşluk bolanda 1 okalyş).
 * firestore.googleapis.com Türkmenistanda VPN-siz açylýar (docs/tm_acik_siteler.md).
 */
object Gc {
    fun on() = Sub.gcProj.isNotEmpty() && Sub.gcKey.isNotEmpty() && Sub.gcApp.isNotEmpty()
    @Volatile var api = "https://firestore.googleapis.com"   // synag üçin üýtgedip bolýar
    private fun root() = "projects/${Sub.gcProj}/databases/${Sub.gcDb}/documents"
    private fun base() = "$api/v1/" + root()

    @Volatile var lastCode = 0          // soňky jogap kody (429 — gündelik çäk doldy)
    @Volatile private var lastVia = false
    @Volatile private var quotaAt = 0L
    /** Google «çäk doldy» (429) diýse 10 minut synanyşylmaýar — öňki ýol (habar serweri) işleýär. */
    fun quota() = System.currentTimeMillis() - quotaAt < 600_000L

    /** null — ýetip bolmady ýa-da 2xx däl. VPN açyk bolsa tunel arkaly hem synanyşylýar (Fs ýaly). */
    private fun req(method: String, url: String, body: JSONObject?, to: Int): String? {
        val tries = if (State.now == State.ON && State.socks > 0) (if (lastVia) listOf(true, false) else listOf(false, true)) else listOf(false)
        for (t in tries) {
            val r = req1(method, url, body, to, t) ?: continue
            lastVia = t; return r.getOrNull()
        }
        return null
    }

    private fun req1(method: String, url: String, body: JSONObject?, to: Int, via: Boolean): Result<String>? = try {
        lastCode = 0   // ýetip bolmasa 0 galýar (404 — «ýok» bilen garyşmasyn)
        val u = url + (if (url.contains('?')) "&" else "?") + "key=" + URLEncoder.encode(Sub.gcKey, "UTF-8")
        val port = State.socks
        val c = (if (via && port > 0) URL(u).openConnection(java.net.Proxy(java.net.Proxy.Type.HTTP, java.net.InetSocketAddress("127.0.0.1", port))) else URL(u).openConnection()) as HttpURLConnection
        c.connectTimeout = to; c.readTimeout = to + 7000; c.requestMethod = method
        if (body != null) { c.doOutput = true; c.setRequestProperty("Content-Type", "application/json; charset=utf-8"); c.outputStream.use { it.write(body.toString().toByteArray()) } }
        val code = c.responseCode; lastCode = code
        val t = (if (code in 200..299) c.inputStream else c.errorStream)?.use { it.readBytes().toString(Charsets.UTF_8) } ?: ""
        c.disconnect()
        if (code == 429) quotaAt = System.currentTimeMillis()
        if (code in 200..299) Result.success(t) else Result.failure(IllegalStateException("$code"))
    } catch (e: Exception) { null }

    /** Bota chat habary: gq/<id> (diňe döretmek). */
    fun put(id: String, b: String): Boolean {
        if (!on() || quota()) return false
        val w = JSONObject().put("update", JSONObject().put("name", root() + "/gq/" + id).put("fields", JSONObject().put("b", JSONObject().put("stringValue", b))))
            .put("updateTransforms", JSONArray().put(JSONObject().put("fieldPath", "t").put("setToServerValue", "REQUEST_TIME")))
            .put("currentDocument", JSONObject().put("exists", false))
        return req("POST", base() + ":commit", JSONObject().put("writes", JSONArray().put(w)), 6000) != null
    }

    /** gs/last: {sq, l:[{id,time,message,sq}]} ýa-da null. */
    fun snap(): JSONObject? {
        if (!on() || quota()) return null
        val t = req("GET", base() + "/gs/last", null, 8000) ?: return null
        val b = runCatching { JSONObject(t).getJSONObject("fields").getJSONObject("b").getString("stringValue") }.getOrNull() ?: return null
        return runCatching { JSONObject(b) }.getOrNull()
    }

    /** 13.12.2026: bir resminama (gs/a<telefon> — admin jogaby): (b, updateTime) ýa-da null (ýok / okalmady). */
    fun doc(path: String): Pair<String, String>? {
        if (!on() || quota()) return null
        val t = req("GET", base() + "/" + path, null, 8000) ?: return null
        return runCatching { val j = JSONObject(t); j.getJSONObject("fields").getJSONObject("b").getString("stringValue") to j.optString("updateTime") }.getOrNull()
    }

    /** gs/last-daky FCM getirmeli bolan, ýöne getirmedik setirler (top0-dan soňky, 30 sn-dan köne). top0 < 0 — bilinmeýär (0). */
    fun missed(l: JSONArray, top0: Long, pend: Set<Long>, nowS: Long): Int {
        if (top0 < 0) return 0
        var n = 0
        for (i in 0 until l.length()) { val x = l.optJSONObject(i) ?: continue; val q = x.optLong("sq", -1); if (q > top0 && q !in pend && x.optLong("time") < nowS - 30) n++ }
        return n
    }

    /** gs/last-yň diňe sq meýdany (mask — az trafik: aýlyk 10 GB mugt çäk). null — okalmady. */
    fun snapSq(): Long? {
        if (!on() || quota()) return null
        val t = req("GET", base() + "/gs/last?mask.fieldPaths=sq", null, 8000) ?: return null
        return runCatching { JSONObject(t).getJSONObject("fields").getJSONObject("sq").getString("integerValue").toLong() }.getOrNull()
    }

    /**
     * FCM-den gelen setirleriň sany (sq) — haýsysy ýetmedi? Bot her setire yzygiderli sq berýär.
     * Ýetmedik bolsa (FCM ýitirdi / gijikdi) telefon gs/last-y okaýar. Arassa funksiýalar — synag üçin.
     */
    class Seq {
        var top = -1L                                  // şu sana çenli ähli setirler bar (-1 — entek gs/last okalmady)
        val pend = java.util.TreeSet<Long>()           // top-dan soň gelenler (arada boşluk bar)
        /** Täze setiriň sq-sy. Dönüş: true — arada boşluk bar (gs/last okamaly). */
        fun got(sq: Long): Boolean {
            if (top < 0 || sq <= top) return pend.isNotEmpty()
            pend.add(sq)
            while (pend.isNotEmpty() && pend.first() == top + 1) { top = pend.pollFirst()!! }
            while (pend.size > 200) pend.pollFirst()?.let { top = maxOf(top, it) }
            return pend.isNotEmpty()
        }
        /** gs/last okaldy: indi şu sana çenli hemme zat bar. */
        fun snap(sq: Long) { top = sq; pend.removeAll { it <= sq } ; if (pend.isNotEmpty() && pend.first() == top + 1) got(pend.pollFirst()!!) }
        fun gap() = pend.isNotEmpty()
    }
}
