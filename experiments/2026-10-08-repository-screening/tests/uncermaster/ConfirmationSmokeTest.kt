package research

import com.example.ecommerce.orderconfirmation.*
import com.example.ecommerce.proto.ShipmentRequest
import com.example.ecommerce.proto.ShipmentResponse
import com.example.ecommerce.proto.ShipmentStatus
import com.example.ecommerce.proto.ShippingServiceGrpc
import io.grpc.*
import io.grpc.netty.shaded.io.grpc.netty.NettyServerBuilder
import java.net.InetSocketAddress
import io.grpc.stub.StreamObserver
import org.junit.jupiter.api.*
import org.junit.jupiter.api.Assertions.*
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest
import org.springframework.boot.autoconfigure.domain.EntityScan
import org.springframework.context.annotation.Configuration
import org.springframework.data.jpa.repository.config.EnableJpaRepositories
import org.springframework.test.context.ContextConfiguration
import org.springframework.test.util.ReflectionTestUtils
import org.springframework.transaction.annotation.Propagation
import org.springframework.transaction.annotation.Transactional
import java.math.BigDecimal
import java.time.Instant
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

@Configuration(proxyBeanMethods = false)
@EntityScan(basePackageClasses = [OrderConfirmation::class])
@EnableJpaRepositories(basePackageClasses = [OrderConfirmationRepository::class])
class ConfirmationTestConfig

@DataJpaTest
@ContextConfiguration(classes = [ConfirmationTestConfig::class])
@Transactional(propagation = Propagation.NOT_SUPPORTED)
class ConfirmationSmokeTest {
    @Autowired lateinit var repository: OrderConfirmationRepository
    private lateinit var server: Server
    private lateinit var channel: ManagedChannel
    private lateinit var service: OrderConfirmationService
    private val calls = AtomicInteger()
    @Volatile private var fail = false
    @BeforeEach fun setup() {
        repository.deleteAll()
        calls.set(0)
        fail = false
        server = NettyServerBuilder.forAddress(InetSocketAddress("127.0.0.1", 0)).addService(object: ShippingServiceGrpc.ShippingServiceImplBase() {
            override fun createShipment(request: ShipmentRequest, observer: StreamObserver<ShipmentResponse>) {
                calls.incrementAndGet()
                if (fail) observer.onError(Status.UNAVAILABLE.withDescription("controlled downstream failure").asRuntimeException())
                else {
                    observer.onNext(ShipmentResponse.newBuilder().setOrderId(request.orderId).setShipmentId("shipment-1").setStatus(ShipmentStatus.CREATED).build())
                    observer.onCompleted()
                }
            }
        }).build().start()
        channel = ManagedChannelBuilder.forAddress("127.0.0.1",server.port).usePlaintext().build()
        service = OrderConfirmationService(repository)
        ReflectionTestUtils.setField(service,"shippingClient",ShippingServiceGrpc.newBlockingStub(channel).withDeadlineAfter(10,TimeUnit.SECONDS))
    }
    @AfterEach fun shutdown() {
        channel.shutdownNow().awaitTermination(5,TimeUnit.SECONDS)
        server.shutdownNow().awaitTermination(5,TimeUnit.SECONDS)
    }
    private fun event(status: String = "APPROVED") = PaymentCompletedEvent("pay-1","order-1","u1",BigDecimal("39.98"),"USD",null,status,"txn-1",0.1,Instant.now())
    @Test fun successPersistsShipmentAndReplayDoesNotDuplicateRpc() {
        val event = event()
        service.handlePaymentEvent(event)
        service.handlePaymentEvent(event)
        val row = repository.findByOrderId("order-1")!!
        assertEquals(OrderConfirmationStatus.SHIPMENT_REQUESTED,row.status)
        assertEquals("shipment-1",row.shipmentId)
        assertEquals(1L,repository.count())
        assertEquals(1,calls.get())
        println("CONFIRMATION success: rows=1, shipment=shipment-1, rpcCalls=1 after replay")
    }
    @Test fun rpcFailurePersistsCreatedAndReplaySkipsRecoveredShipping() {
        val event = event()
        fail = true
        val exception = assertThrows(StatusRuntimeException::class.java) { service.handlePaymentEvent(event) }
        assertEquals(Status.Code.UNAVAILABLE,exception.status.code)
        assertEquals(OrderConfirmationStatus.CREATED,repository.findByOrderId("order-1")!!.status)
        assertNull(repository.findByOrderId("order-1")!!.shipmentId)
        fail = false
        service.handlePaymentEvent(event)
        val row = repository.findByOrderId("order-1")!!
        assertEquals(OrderConfirmationStatus.CREATED,row.status)
        assertNull(row.shipmentId)
        assertEquals(1L,repository.count())
        assertEquals(1,calls.get())
        println("CONFIRMATION failed then replay: rows=1, state=CREATED, shipment=null, rpcCalls=1 despite recovery")
    }
    @Test fun rejectedPaymentIsKnownFailureAndDoesNotRequestShipping() {
        service.handlePaymentEvent(event("REJECTED"))
        assertEquals(OrderConfirmationStatus.FAILED,repository.findByOrderId("order-1")!!.status)
        assertEquals(0,calls.get())
        println("CONFIRMATION rejected: state=FAILED, rpcCalls=0")
    }
}
