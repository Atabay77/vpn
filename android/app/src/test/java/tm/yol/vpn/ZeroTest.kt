package tm.yol.vpn

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.security.cert.CertPathValidatorException
import java.security.cert.CertificateException
import java.security.cert.CertificateNotYetValidException
import javax.net.ssl.SSLException
import javax.net.ssl.SSLHandshakeException

/** 25.12.2026: «0 serwer» — sebäp kody, ikinji çeşme (GitLab seed), ekransyz başlan proses. */
@RunWith(RobolectricTestRunner::class)
class ZeroTest {
    @After fun reset() { State.app = null }

    @Test fun whyNet() {
        assertEquals("NET", Sub.whyOf(UnknownHostException("x")))
        assertEquals("NET", Sub.whyOf(SocketTimeoutException("x")))
        assertEquals("NET", Sub.whyOf(IOException("x")))
        assertEquals("NET", Sub.whyOf(SSLException("reset", java.net.SocketException("Connection reset"))))   // bloklananda TLS ortasynda üzülýär — sene / şahadatnama däl
    }
    @Test fun whyClockAndCert() {
        assertEquals("WAGT", Sub.whyOf(SSLHandshakeException("x").apply { initCause(CertificateException("y", CertificateNotYetValidException())) }))
        assertEquals("TLS", Sub.whyOf(SSLHandshakeException("x").apply { initCause(CertificateException(CertPathValidatorException("Trust anchor for certification path not found."))) }))
        assertEquals("LIB", Sub.whyOf(ExceptionInInitializerError(UnsatisfiedLinkError("yolsec"))))
        assertEquals("IllegalStateException", Sub.whyOf(IllegalStateException()))
    }

    @Test fun seedList() {
        assertEquals(listOf("https://a.srv.us", "https://b.lhr.life:8443"), Sub.seedUrls("#tvrels: SID1 https://a.srv.us/ https://b.lhr.life:8443 http://1.2.3.4 https://a.srv.us javascript:x https://x.y/z?q"))
        assertTrue(Sub.seedUrls(null).isEmpty()); assertTrue(Sub.seedUrls("<html>404</html>").isEmpty()); assertTrue(Sub.seedUrls("#tvrels: SID1").isEmpty())
    }

    @Test fun backgroundStartSetsApp() {   // FCM: State.app boş — Sub.load özi goýýar
        State.app = null; Sub.load(RuntimeEnvironment.getApplication()); assertNotNull(State.app)
    }
}
