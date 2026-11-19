package org.springframework.samples.petclinic.api.boundary.web;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webflux.test.autoconfigure.WebFluxTest;
import org.springframework.cloud.circuitbreaker.resilience4j.ReactiveResilience4JAutoConfiguration;
import org.springframework.context.annotation.Import;
import org.springframework.samples.petclinic.api.application.CustomersServiceClient;
import org.springframework.samples.petclinic.api.application.VisitsServiceClient;
import org.springframework.samples.petclinic.api.dto.OwnerDetails;
import org.springframework.samples.petclinic.api.dto.PetDetails;
import org.springframework.samples.petclinic.api.dto.Visits;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.reactive.server.WebTestClient;
import reactor.core.publisher.Mono;
import java.net.ConnectException;
import java.util.ArrayList;
import java.util.List;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.mockito.Mockito.when;

@WebFluxTest(controllers = ApiGatewayController.class)
@Import({ReactiveResilience4JAutoConfiguration.class, CircuitBreakerConfiguration.class})
class GatewayUncertaintySmokeTest {
    @MockitoBean CustomersServiceClient customers;
    @MockitoBean VisitsServiceClient visits;
    @Autowired WebTestClient client;

    private OwnerDetails owner() {
        var pet = PetDetails.PetDetailsBuilder.aPetDetails()
            .id(20).name("Research synthetic pet").visits(new ArrayList<>()).build();
        return OwnerDetails.OwnerDetailsBuilder.anOwnerDetails().pets(List.of(pet)).build();
    }

    private String response() {
        byte[] body = client.get().uri("/api/gateway/owners/1").exchange()
            .expectStatus().isOk().expectBody().jsonPath("$.pets[0].visits").isEmpty()
            .returnResult().getResponseBody();
        assertNotNull(body);
        return new String(body, java.nio.charset.StandardCharsets.UTF_8);
    }

    @Test
    void actualEmptyVisitsAndUnavailableServiceProduceIdenticalHttpBody() {
        when(customers.getOwner(1)).thenAnswer(invocation -> Mono.just(owner()));
        when(visits.getVisitsForPets(List.of(20))).thenReturn(Mono.just(new Visits(List.of())));
        String actualEmpty = response();
        when(visits.getVisitsForPets(List.of(20))).thenReturn(Mono.error(new ConnectException("injected unavailable boundary")));
        String unavailable = response();
        assertEquals(actualEmpty, unavailable, "Characterization: callers cannot distinguish empty from unavailable");
    }
}
