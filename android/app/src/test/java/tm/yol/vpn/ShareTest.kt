package tm.yol.vpn

import org.junit.Assert.*
import org.junit.Test

/** 02.01.2027: chat wagtlaýyn öçük (#tvgoff) we mugt PUBG → Premium PUBG (#tvpgp) — bot aýyrsa, belgi hem gidýär. */
class ShareTest {
    @Test fun offAndShared() {
        Sub.meta("#tvgoff: 1\n#tvpgp: 1.0.0.1:443,1.0.0.2:443,ýalňyş")
        assertTrue(Sub.gOff); assertTrue("1.0.0.1:443" in Sub.pgs && "1.0.0.2:443" in Sub.pgs)
        Sub.meta("#tvny: 1\n#tvon: 5")
        assertFalse(Sub.gOff); assertTrue(Sub.pgs.isEmpty())
    }
}
