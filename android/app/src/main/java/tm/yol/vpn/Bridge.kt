package tm.yol.vpn

/** 13.12.2026: VPN-siz köpriler (srv.us, localhost.run …) — bot sanawy berýär (#tvrels: SID url…).
 *  Türkmenistanda biri bloklansa telefon özi barlaýar (/health + bazanyň kimligi) we işleýän indiki köprä geçýär.
 *  Bu ýerde diňe arassa funksiýalar (BridgeTest goraýar); barlag Msg.bridgeProbe-da. */
object Bridge {
    /** Telefonyň öň saýlan köprüsi sanawda bar bolsa — şol, ýogsa botuň esasy salgysy. */
    fun choose(primary: String, list: List<String>, saved: String): String = if (saved.isNotEmpty() && saved in list) saved else primary

    /** Häzirki köpri işleýän bolsa null (çalyşma). Işlemese — sanawdaky tertip boýunça ilkinji işleýän; hiç biri işlemese null
     *  (internet ýok bolsa hem şeýle — häzirkide galýar). */
    fun next(list: List<String>, cur: String, ok: (String) -> Boolean): String? {
        if (cur.isNotEmpty() && ok(cur)) return null
        for (u in list) if (u != cur && ok(u)) return u
        return null
    }

    /** 25.12.2026: jogap bazanyňky däl-de köpriniň (tuneliň) öz sahypasymy — trafik çägi doldy / ýapyldy. Relaýyň öz ýalňyşlary gysga sözler. */
    private val OWN = setOf("kop", "yok", "bad", "json", "bot", "uly", "doly")
    fun foreign(code: Int, head: String): Boolean = if (code in 200..299) head.isNotBlank() && !head.trimStart().startsWith("{") else code >= 400 && code != 413 && head.trim() !in OWN

    /** «ok 1.42 fs <kimlik>» — kimlik bazanyňky bilen deň bolmaly (başga biriniň tunelini / täzeden berlen salgyny ulanmaz ýaly). */
    fun healthOk(body: String, sid: String): Boolean {
        val p = body.trim().split(Regex("\\s+"))
        return sid.isNotEmpty() && p.firstOrNull() == "ok" && p.getOrNull(3) == sid
    }
}
