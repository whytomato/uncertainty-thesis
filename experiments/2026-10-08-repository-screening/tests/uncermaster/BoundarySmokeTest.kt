package research

import com.example.ecommerce.checkout.ExchangeRateService
import com.example.ecommerce.fraud.ExternalFraudClient
import io.micrometer.core.instrument.simple.SimpleMeterRegistry
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.MockResponse
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.Assertions.*
import org.mockito.Mockito.mock
import org.springframework.boot.web.client.RestTemplateBuilder
import org.springframework.jdbc.core.JdbcTemplate

class BoundarySmokeTest {
    private fun service(server: MockWebServer, ttl: Long) = ExchangeRateService(
        RestTemplateBuilder(), server.url("/").toString().trimEnd('/'), ttl,
        "USD", "USD,EUR", 28800000, 3, 0, 424242,
        mock(JdbcTemplate::class.java), SimpleMeterRegistry())

    @Test fun liveThenFailureChangesIdenticalConversion() {
        MockWebServer().use { server ->
            server.enqueue(MockResponse().setHeader("Content-Type", "application/json").setBody("{\"rates\":{\"EUR\":0.8}}"))
            server.enqueue(MockResponse().setResponseCode(503))
            val fx = service(server, 0)
            assertEquals(0.8, fx.getRate("USD", "EUR").toDouble())
            assertEquals(0.92, fx.getRate("USD", "EUR").toDouble())
            assertEquals(2, server.requestCount)
        }
    }
    @Test fun missingUnsupportedRateSilentlyReturnsOne() {
        MockWebServer().use { server ->
            server.enqueue(MockResponse().setHeader("Content-Type", "application/json").setBody("{\"rates\":{}}"))
            assertEquals(1.0, service(server, 0).getRate("USD", "GBP").toDouble())
            assertEquals(1, server.requestCount)
        }
    }
    @Test fun warmCacheAvoidsSecondHttpRequest() {
        MockWebServer().use { server ->
            server.enqueue(MockResponse().setHeader("Content-Type", "application/json").setBody("{\"rates\":{\"EUR\":0.8}}"))
            val fx = service(server, 28800)
            assertEquals(0.8, fx.getRate("USD", "EUR").toDouble())
            assertEquals(0.8, fx.getRate("USD", "EUR").toDouble())
            assertEquals(1, server.requestCount)
        }
    }
    @Test fun externalFraudSignalIsDeterministicForFixedInput() {
        val client = ExternalFraudClient()
        val expected = client.check("u1", 100.0)
        repeat(100) { assertEquals(expected, client.check("u1", 100.0)) }
    }
}
