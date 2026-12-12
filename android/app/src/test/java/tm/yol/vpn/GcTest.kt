package tm.yol.vpn

import com.google.firebase.FirebaseApp
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import java.net.ServerSocket

/** 13.12.2026: Global chat Google-da — #tvgc, gq/ ýazmak, gs/last okamak, sq boşluklary, FCM taslamasy. */
@RunWith(RobolectricTestRunner::class)
class GcTest {
    private val META = "#tvgc: tvchat-1 AIzaSyDUMMYdummyDUMMYdummyDUMMYdummy12 1:123456789012:android:abcdef1234567890\nss://x@1.1.1.1:1#a"

    @Test fun meta() {
        Sub.meta(META)
        assertTrue(Gc.on()); assertEquals("tvchat-1", Sub.gcProj); assertEquals("1:123456789012:android:abcdef1234567890", Sub.gcApp)
        assertTrue(Sub.fsProj.isEmpty())                                    // diňe chat — Firestore (DM, profil) üýtgemeýär
        Sub.meta("#tvgc: tvchat-1 notakey 1:123456789012:android:abcdef1234567890\nss://x@1.1.1.1:1#a"); assertFalse(Gc.on())
        Sub.meta("#tvgc: tvchat-1 AIzaSyDUMMYdummyDUMMYdummyDUMMYdummy12\nss://x@1.1.1.1:1#a"); assertFalse(Gc.on())   // app-id ýok
        Sub.meta(META.replace("abcdef1234567890", "abcdef1234567890 default")); assertTrue(Gc.on()); assertEquals("default", Sub.gcDb)   // baza ady «default» bolup biler
        Sub.meta("ss://x@1.1.1.1:1#a"); assertFalse(Gc.on()); assertEquals("(default)", Sub.gcDb)   // tag ýok — öňki ýaly
        assertFalse(Msg.gcLive())
    }

    @Test fun liveNeedsPush() {
        // FCM belgisi + topic bar, ýöne bu açylyşda FCM-den chat setiri entek gelmedi — öňki ýol (habar serweri) dowam edýär
        Sub.meta(META); Push.ready = true; Push.topicOn = "x"
        assertFalse(Msg.gcLive())
        Push.ready = false; Push.topicOn = ""; Sub.meta("")
    }

    @Test fun rest() {
        val got = ArrayList<Triple<String, String, String>>()
        var code = 200
        val ss = ServerSocket(0)
        Thread {
            while (!ss.isClosed) {
                val sk = runCatching { ss.accept() }.getOrNull() ?: break
                sk.use { c ->
                    val inp = c.getInputStream().bufferedReader(Charsets.UTF_8)
                    val first = inp.readLine() ?: return@use
                    var len = 0
                    while (true) { val l = inp.readLine() ?: break; if (l.isEmpty()) break; if (l.lowercase().startsWith("content-length:")) len = l.substringAfter(':').trim().toInt() }
                    val buf = CharArray(len); var n = 0; while (n < len) { val r = inp.read(buf, n, len - n); if (r < 0) break; n += r }
                    val (m, uri) = first.split(" ").let { it[0] to it[1] }; synchronized(got) { got.add(Triple(m, uri, String(buf, 0, n))) }
                    val snap = JSONObject().put("sq", 7).put("l", JSONArray().put(JSONObject().put("id", "r5").put("time", 1700000000).put("message", "v1.x").put("sq", 7)))
                    val out = (if (uri.substringBefore('?').endsWith(":commit")) "{}" else if (uri.contains("mask.fieldPaths=sq")) "{\"fields\":{\"sq\":{\"integerValue\":\"7\"}}}"
                        else JSONObject().put("fields", JSONObject().put("b", JSONObject().put("stringValue", snap.toString())).put("sq", JSONObject().put("integerValue", "7"))).toString()).toByteArray()
                    val st = if (code == 200) "200 OK" else "$code X"
                    val o = c.getOutputStream()
                    o.write("HTTP/1.1 $st\r\nContent-Type: application/json\r\nContent-Length: ${out.size}\r\nConnection: close\r\n\r\n".toByteArray()); o.write(out); o.flush()
                }
            }
        }.apply { isDaemon = true; start() }
        try {
            Gc.api = "http://127.0.0.1:" + ss.localPort
            Sub.meta(META)
            assertTrue(Gc.put("abc123", "v1.zarf"))
            val (m, u, b) = got[0]
            assertEquals("POST", m)
            assertTrue(u, u.startsWith("/v1/projects/tvchat-1/databases/(default)/documents:commit?key=AIzaSyDUMMY"))
            val w = JSONObject(b).getJSONArray("writes").getJSONObject(0)
            assertEquals("projects/tvchat-1/databases/(default)/documents/gq/abc123", w.getJSONObject("update").getString("name"))
            assertEquals("v1.zarf", w.getJSONObject("update").getJSONObject("fields").getJSONObject("b").getString("stringValue"))
            assertEquals("REQUEST_TIME", w.getJSONArray("updateTransforms").getJSONObject(0).getString("setToServerValue"))
            assertEquals(false, w.getJSONObject("currentDocument").getBoolean("exists"))   // diňe döretmek (düzgünler)
            val s = Gc.snap()!!
            assertEquals("GET", got[1].first); assertTrue(got[1].second.startsWith("/v1/projects/tvchat-1/databases/(default)/documents/gs/last?key="))
            assertEquals(7L, s.getLong("sq")); assertEquals("r5", s.getJSONArray("l").getJSONObject(0).getString("id"))
            assertEquals(7L, Gc.snapSq()); assertTrue(got[2].second.startsWith("/v1/projects/tvchat-1/databases/(default)/documents/gs/last?mask.fieldPaths=sq&key="))
            val d = Gc.doc("gs/aa00000000001")!!                             // 13.12.2026: admin jogaby (gs/a<telefon>)
            assertTrue(got[3].second.startsWith("/v1/projects/tvchat-1/databases/(default)/documents/gs/aa00000000001?key=")); assertTrue(d.first.contains("\"sq\":7"))
            assertTrue(Msg.admGoogle())                                      // VPN ýapyk — admin paneli Google arkaly
            code = 429                                                       // gündelik çäk doldy — 10 minut synanyşylmaýar
            assertFalse(Gc.put("abc124", "v1.zarf")); assertTrue(Gc.quota())
            val n = got.size; assertFalse(Gc.put("abc125", "v1.zarf")); assertNull(Gc.snap()); assertNull(Gc.snapSq()); assertNull(Gc.doc("gs/ax")); assertEquals(n, got.size)
            assertFalse(Msg.admGoogle())                                     // çäk doldy — öňki ýol
        } finally { ss.close(); Gc.api = "https://firestore.googleapis.com"; Sub.meta("") }
    }

    /** 13.12.2026: «Täzele» SHAREit-e däl, sistemanyň paket gurnaýjysyna gidýär. */
    @Test fun installer() {
        assertEquals("com.miui.packageinstaller", Upd.pickInstaller(listOf("com.lenovo.anyshare.gps", "com.miui.packageinstaller")))
        assertEquals("com.google.android.packageinstaller", Upd.pickInstaller(listOf("com.google.android.packageinstaller")))
        assertNull(Upd.pickInstaller(listOf("com.lenovo.anyshare.gps")))   // tapylmasa — öňki ýaly (saýlaw Android-e)
        assertNull(Upd.pickInstaller(emptyList()))
    }

    @Test fun seq() {
        val q = Gc.Seq()
        assertFalse(q.got(5))                                               // gs/last entek okalmady — boşluk bilinmeýär
        q.snap(10)
        assertFalse(q.got(11)); assertFalse(q.got(12)); assertEquals(12L, q.top)
        assertTrue(q.got(14))                                               // 13 ýok — boşluk
        assertTrue(q.got(15)); assertTrue(q.gap())
        assertFalse(q.got(13)); assertEquals(15L, q.top)                    // gijä galan geldi — boşluk ýapyldy
        assertFalse(q.got(15))                                              // gaýtalanan
        assertTrue(q.got(20)); q.snap(20); assertFalse(q.gap()); assertEquals(20L, q.top)   // gs/last okaldy
        assertTrue(q.got(23)); q.snap(21); assertTrue(q.gap())              // gs/last 21: 22 heniz ýok
        assertFalse(q.got(22)); assertEquals(23L, q.top)
        q.snap(3); assertEquals(3L, q.top); assertFalse(q.gap())           // bot täzeden başlady (sq kiçeldi)
    }

    @Test fun missed() {
        val now = 1_700_000_100L
        fun r(sq: Long, t: Long) = JSONObject().put("id", "r$sq").put("time", t).put("message", "v1").put("sq", sq)
        val l = JSONArray().put(r(8, now - 200)).put(r(9, now - 100)).put(r(10, now - 60)).put(r(11, now - 5))
        assertEquals(0, Gc.missed(l, -1, emptySet(), now))                  // öň gs/last okalmadyk — hasaplanmaýar
        assertEquals(2, Gc.missed(l, 8, emptySet(), now))                   // 9, 10 FCM bilen gelmeli eken (11 — entek ýolda)
        assertEquals(1, Gc.missed(l, 8, setOf(10L), now))                   // 10 geldi (boşlukdan soň)
        assertEquals(0, Gc.missed(l, 10, emptySet(), now))
    }

    @Test fun push() {
        val c = RuntimeEnvironment.getApplication()
        Sub.meta("#tvfs: true-oarlock-494218-n7 AIzaSyDUMMYdummyDUMMYdummyDUMMYdummy12\n#tvfcm: 1:351476140662:android:145cad3e7702f27f9a2d57\n$META")
        Push.init(c)                                                        // Google chat taslamasy bar — FCM şonuňky
        assertEquals("tvchat-1", FirebaseApp.getInstance().options.projectId)
        assertEquals("123456789012", FirebaseApp.getInstance().options.gcmSenderId)
        assertEquals("tvchat-1", c.getSharedPreferences("p", 0).getString("fcmProj", ""))
        Msg.gcPush("{\"id\":\"r1\",\"time\":1,\"message\":\"v1.x\",\"sq\":1}", null)   // programma açylmadyk — hiç zat etmeýär, çökmeýär
        FirebaseApp.getApps(c).forEach { it.delete() }; Push.ready = false   // beýleki synaglar (PushTest) arassa başlasyn
        Sub.meta("")
    }
}
