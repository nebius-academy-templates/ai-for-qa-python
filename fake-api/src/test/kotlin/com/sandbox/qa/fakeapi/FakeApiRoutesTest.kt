package com.sandbox.qa.fakeapi

import io.ktor.client.request.get
import io.ktor.client.request.header
import io.ktor.client.request.post
import io.ktor.client.request.setBody
import io.ktor.client.statement.HttpResponse
import io.ktor.client.statement.bodyAsText
import io.ktor.http.ContentType
import io.ktor.http.HttpHeaders
import io.ktor.http.HttpStatusCode
import io.ktor.http.contentType
import io.ktor.server.testing.ApplicationTestBuilder
import io.ktor.server.testing.testApplication
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.boolean
import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.DisplayName
import org.junit.jupiter.api.Test
import kotlin.random.Random

/**
 * Route-level tests of the fake API itself (the server side, not course
 * material): zero simulated latency and a seeded Random keep them fast and
 * deterministic. The reference REST Assured tests for students live in the
 * api-tests module once that track lands.
 */
class FakeApiRoutesTest {
    private fun apiTest(block: suspend ApplicationTestBuilder.() -> Unit) {
        testApplication {
            application {
                fakeApiModule(
                    network = NetworkSimulation(baseDelayMs = 0, slowDelayMs = 0, spikeDelayMs = 0, random = Random(42)),
                )
            }
            block()
        }
    }

    private suspend fun ApplicationTestBuilder.obtainToken(sessionId: String? = null): String {
        val response =
            client.post("/auth/otp") {
                contentType(ContentType.Application.Json)
                sessionId?.let { header(BackendSessions.HEADER, it) }
                setBody("""{"phone":"+381 64 123 45 67","code":"1234"}""")
            }
        assertEquals(HttpStatusCode.OK, response.status)
        return response
            .jsonBody()
            .jsonObject["token"]!!
            .jsonPrimitive.content
    }

    private suspend fun ApplicationTestBuilder.enableState(condition: String) {
        val response =
            client.post("/sandbox/state") {
                contentType(ContentType.Application.Json)
                setBody("""{"condition":"$condition","enabled":true}""")
            }
        assertEquals(HttpStatusCode.OK, response.status)
    }

    @Test
    @DisplayName("Valid phone and OTP issue a token that opens ride options")
    fun testAuthChainAndRideOptions() =
        apiTest {
            val otpSent =
                client.post("/auth/phone") {
                    contentType(ContentType.Application.Json)
                    setBody("""{"phone":"+381 64 123 45 67"}""")
                }
            assertEquals(HttpStatusCode.OK, otpSent.status)
            assertEquals(
                "otp_sent",
                otpSent
                    .jsonBody()
                    .jsonObject["status"]!!
                    .jsonPrimitive.content,
            )

            val token = obtainToken()
            val response =
                client.get("/rides/options?from=Center&to=Airport") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.OK, response.status)
            val options = response.jsonBody().jsonObject["options"]!!.jsonArray
            assertEquals(3, options.size)
            val pricesByName =
                options.associate {
                    it.jsonObject["name"]!!.jsonPrimitive.content to it.jsonObject["price"]!!.jsonPrimitive.int
                }
            assertEquals(mapOf("Yellow" to 2970, "Turquoise" to 3454, "Minivan" to 3905), pricesByName)
        }

    @Test
    @DisplayName("Phone with fewer than 8 digits is rejected")
    fun testShortPhoneRejected() =
        apiTest {
            val response =
                client.post("/auth/phone") {
                    contentType(ContentType.Application.Json)
                    setBody("""{"phone":"1234567"}""")
                }
            assertEquals(HttpStatusCode.BadRequest, response.status)
        }

    @Test
    @DisplayName("Wrong OTP returns 401 with the shared error copy")
    fun testWrongOtpRejected() =
        apiTest {
            val response =
                client.post("/auth/otp") {
                    contentType(ContentType.Application.Json)
                    setBody("""{"phone":"+381 64 123 45 67","code":"0000"}""")
                }
            assertEquals(HttpStatusCode.Unauthorized, response.status)
            assertEquals(
                "Invalid code",
                response
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )
        }

    @Test
    @DisplayName("OTP exchange validates the phone before checking the code")
    fun testOtpExchangeRejectsShortPhone() =
        apiTest {
            val response =
                client.post("/auth/otp") {
                    contentType(ContentType.Application.Json)
                    setBody("""{"phone":"","code":"0000"}""")
                }
            assertEquals(HttpStatusCode.BadRequest, response.status)
            assertEquals(
                SeedData.PHONE_VALIDATION_ERROR,
                response
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )
        }

    @Test
    @DisplayName("Bearer tokens are isolated by backend session")
    fun testBearerTokensAreSessionIsolated() =
        apiTest {
            val token = obtainToken("auth-session-a")

            val ownSession =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    header(BackendSessions.HEADER, "auth-session-a")
                }
            assertEquals(HttpStatusCode.OK, ownSession.status)

            val otherSession =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    header(BackendSessions.HEADER, "auth-session-b")
                }
            assertEquals(HttpStatusCode.Unauthorized, otherSession.status)
        }

    @Test
    @DisplayName("Data endpoints reject missing and forged tokens")
    fun testDataEndpointsRequireToken() =
        apiTest {
            val noToken = client.get("/orders")
            assertEquals(HttpStatusCode.Unauthorized, noToken.status)

            val forged =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer sandbox-forged")
                }
            assertEquals(HttpStatusCode.Unauthorized, forged.status)
        }

    @Test
    @DisplayName("Ride options require both from and to query parameters")
    fun testRideOptionsValidateQueryParams() =
        apiTest {
            val token = obtainToken()
            val response =
                client.get("/rides/options?from=Center") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.BadRequest, response.status)
        }

    @Test
    @DisplayName("Order history returns the three seeded orders with prices")
    fun testOrderHistory() =
        apiTest {
            val token = obtainToken()
            val response =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.OK, response.status)
            val prices =
                response.jsonBody().jsonObject["orders"]!!.jsonArray.map {
                    it.jsonObject["price"]!!.jsonPrimitive.int
                }
            assertEquals(listOf(2970, 1450, 980), prices)
        }

    @Test
    @DisplayName("car_unavailable grays out the Minivan tariff until reset")
    fun testMinivanUnavailableState() =
        apiTest {
            val token = obtainToken()
            enableState(SandboxStates.CAR_UNAVAILABLE)

            val degraded =
                client.get("/rides/options?from=Center&to=Airport") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            val degradedOptions = degraded.jsonBody().jsonObject["options"]!!.jsonArray
            assertEquals(3, degradedOptions.size)
            val availability =
                degradedOptions.associate {
                    it.jsonObject["name"]!!.jsonPrimitive.content to
                        it.jsonObject["available"]!!
                            .jsonPrimitive.content
                            .toBoolean()
                }
            assertEquals(mapOf("Yellow" to true, "Turquoise" to true, "Minivan" to false), availability)

            assertEquals(HttpStatusCode.OK, client.post("/sandbox/reset").status)
            val restored =
                client.get("/rides/options?from=Center&to=Airport") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            val restoredAvailability =
                restored.jsonBody().jsonObject["options"]!!.jsonArray.map {
                    it.jsonObject["available"]!!
                        .jsonPrimitive.content
                        .toBoolean()
                }
            assertEquals(listOf(true, true, true), restoredAvailability)
        }

    @Test
    @DisplayName("A completed ride is added to order history and sandbox reset removes it")
    fun testRideLifecycle() =
        apiTest {
            val token = obtainToken()
            val created =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Oak Avenue","to":"Market Street","rideOptionId":1}""")
                }
            assertEquals(HttpStatusCode.Created, created.status)
            val ride = created.jsonBody().jsonObject
            assertEquals("driver_found", ride["status"]!!.jsonPrimitive.content)
            assertEquals("Alex Morgan", ride["driver"]!!.jsonObject["name"]!!.jsonPrimitive.content)
            val rideId = ride["id"]!!.jsonPrimitive.int

            val completed =
                client.post("/rides/$rideId/complete") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.OK, completed.status)
            assertEquals(
                2970,
                completed
                    .jsonBody()
                    .jsonObject["order"]!!
                    .jsonObject["price"]!!
                    .jsonPrimitive.int,
            )

            val history =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            val orders = history.jsonBody().jsonObject["orders"]!!.jsonArray
            assertEquals(4, orders.size)
            assertEquals(
                "Market Street",
                orders
                    .first()
                    .jsonObject["to"]!!
                    .jsonPrimitive.content,
            )

            assertEquals(HttpStatusCode.OK, client.post("/sandbox/reset").status)
            val resetHistory =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(
                3,
                resetHistory
                    .jsonBody()
                    .jsonObject["orders"]!!
                    .jsonArray.size,
            )
        }

    @Test
    @DisplayName("driver_not_found rejects ride creation without changing history")
    fun testDriverNotFound() =
        apiTest {
            val token = obtainToken()
            enableState(SandboxStates.DRIVER_NOT_FOUND)

            val rejected =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Oak Avenue","to":"Market Street","rideOptionId":1}""")
                }
            assertEquals(HttpStatusCode.Conflict, rejected.status)
            assertEquals(
                "No cars found for this route",
                rejected
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )

            val history =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(
                3,
                history
                    .jsonBody()
                    .jsonObject["orders"]!!
                    .jsonArray.size,
            )
        }

    @Test
    @DisplayName("One active ride occupies the session slot until complete or cancel")
    fun testSingleActiveRideLifecycle() =
        apiTest {
            val token = obtainToken()

            val empty =
                client.get("/rides/active") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.NotFound, empty.status)
            assertEquals(
                "No active ride",
                empty
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )

            val created =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Oak Avenue","to":"Market Street","rideOptionId":1}""")
                }
            assertEquals(HttpStatusCode.Created, created.status)
            val rideId =
                created
                    .jsonBody()
                    .jsonObject["id"]!!
                    .jsonPrimitive.int

            val active =
                client.get("/rides/active") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.OK, active.status)
            assertEquals(
                rideId,
                active
                    .jsonBody()
                    .jsonObject["id"]!!
                    .jsonPrimitive.int,
            )

            val duplicate =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Pine Street","to":"River Road","rideOptionId":2}""")
                }
            assertEquals(HttpStatusCode.Conflict, duplicate.status)
            assertEquals(
                RideStore.ACTIVE_RIDE_EXISTS_CODE,
                duplicate
                    .jsonBody()
                    .jsonObject["code"]!!
                    .jsonPrimitive.content,
            )

            val completed =
                client.post("/rides/$rideId/complete") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.OK, completed.status)
            assertEquals(
                HttpStatusCode.NotFound,
                client
                    .get("/rides/active") {
                        header(HttpHeaders.Authorization, "Bearer $token")
                    }.status,
            )

            val replacement =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Pine Street","to":"River Road","rideOptionId":2}""")
                }
            assertEquals(HttpStatusCode.Created, replacement.status)
            val replacementId =
                replacement
                    .jsonBody()
                    .jsonObject["id"]!!
                    .jsonPrimitive.int

            val cancelled =
                client.post("/rides/$replacementId/cancel") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.OK, cancelled.status)
            assertEquals(
                HttpStatusCode.NotFound,
                client
                    .get("/rides/active") {
                        header(HttpHeaders.Authorization, "Bearer $token")
                    }.status,
            )
        }

    @Test
    @DisplayName("Ride-order conflicts follow the documented precedence")
    fun testRideOrderConflictPrecedence() =
        apiTest {
            val token = obtainToken()

            enableState(SandboxStates.DRIVER_NOT_FOUND)
            enableState(SandboxStates.CAR_UNAVAILABLE)
            val unavailable =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Oak Avenue","to":"Market Street","rideOptionId":3}""")
                }
            assertEquals(HttpStatusCode.Conflict, unavailable.status)
            assertEquals(
                "Selected ride option is unavailable",
                unavailable
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )

            assertEquals(HttpStatusCode.OK, client.post("/sandbox/reset").status)
            val created =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Oak Avenue","to":"Market Street","rideOptionId":1}""")
                }
            assertEquals(HttpStatusCode.Created, created.status)

            enableState(SandboxStates.DRIVER_NOT_FOUND)
            enableState(SandboxStates.CAR_UNAVAILABLE)
            val activeRide =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Pine Street","to":"River Road","rideOptionId":3}""")
                }
            assertEquals(HttpStatusCode.Conflict, activeRide.status)
            assertEquals(
                RideStore.ACTIVE_RIDE_EXISTS_CODE,
                activeRide
                    .jsonBody()
                    .jsonObject["code"]!!
                    .jsonPrimitive.content,
            )

            enableState(SandboxStates.REGION_UNAVAILABLE)
            val unavailableRegion =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Pine Street","to":"River Road","rideOptionId":3}""")
                }
            assertEquals(HttpStatusCode.Conflict, unavailableRegion.status)
            assertEquals(
                "Service is not available in this region yet",
                unavailableRegion
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )
        }

    @Test
    @DisplayName("Active rides are session isolated and reset releases the slot")
    fun testActiveRideSessionIsolationAndReset() =
        apiTest {
            val sessionA = "active-session-a"
            val sessionB = "active-session-b"
            val tokenA = obtainToken(sessionA)
            val tokenB = obtainToken(sessionB)

            val createdA =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $tokenA")
                    header(BackendSessions.HEADER, sessionA)
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Oak Avenue","to":"Market Street","rideOptionId":1}""")
                }
            assertEquals(HttpStatusCode.Created, createdA.status)

            val activeA =
                client.get("/rides/active") {
                    header(HttpHeaders.Authorization, "Bearer $tokenA")
                    header(BackendSessions.HEADER, sessionA)
                }
            assertEquals(HttpStatusCode.OK, activeA.status)

            val activeB =
                client.get("/rides/active") {
                    header(HttpHeaders.Authorization, "Bearer $tokenB")
                    header(BackendSessions.HEADER, sessionB)
                }
            assertEquals(HttpStatusCode.NotFound, activeB.status)

            val createdB =
                client.post("/rides") {
                    header(HttpHeaders.Authorization, "Bearer $tokenB")
                    header(BackendSessions.HEADER, sessionB)
                    contentType(ContentType.Application.Json)
                    setBody("""{"from":"Pine Street","to":"River Road","rideOptionId":2}""")
                }
            assertEquals(HttpStatusCode.Created, createdB.status)

            val resetA =
                client.post("/sandbox/reset") {
                    header(BackendSessions.HEADER, sessionA)
                }
            assertEquals(HttpStatusCode.OK, resetA.status)
            assertEquals(
                HttpStatusCode.NotFound,
                client
                    .get("/rides/active") {
                        header(HttpHeaders.Authorization, "Bearer $tokenA")
                        header(BackendSessions.HEADER, sessionA)
                    }.status,
            )
            assertEquals(
                HttpStatusCode.OK,
                client
                    .get("/rides/active") {
                        header(HttpHeaders.Authorization, "Bearer $tokenB")
                        header(BackendSessions.HEADER, sessionB)
                    }.status,
            )
        }

    @Test
    @DisplayName("backend_error turns data endpoints into HTTP 500")
    fun testBackendErrorState() =
        apiTest {
            val token = obtainToken()
            enableState(SandboxStates.BACKEND_ERROR)
            val response =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $token")
                }
            assertEquals(HttpStatusCode.InternalServerError, response.status)
            assertEquals(
                "Internal Server Error",
                response
                    .jsonBody()
                    .jsonObject["error"]!!
                    .jsonPrimitive.content,
            )
        }

    @Test
    @DisplayName("region_unavailable flips the region status endpoint")
    fun testRegionUnavailableState() =
        apiTest {
            val before = client.get("/region/status")
            assertTrue(
                before
                    .jsonBody()
                    .jsonObject["available"]!!
                    .jsonPrimitive.boolean,
            )

            enableState(SandboxStates.REGION_UNAVAILABLE)
            val after = client.get("/region/status")
            assertEquals(
                false,
                after
                    .jsonBody()
                    .jsonObject["available"]!!
                    .jsonPrimitive.boolean,
            )
        }

    @Test
    @DisplayName("Unknown condition id is rejected with 400")
    fun testUnknownConditionRejected() =
        apiTest {
            val response =
                client.post("/sandbox/state") {
                    contentType(ContentType.Application.Json)
                    setBody("""{"condition":"chaos_monkey","enabled":true}""")
                }
            assertEquals(HttpStatusCode.BadRequest, response.status)
        }

    @Test
    @DisplayName("Sandbox state snapshot lists all six states, disabled by default")
    fun testStateSnapshot() =
        apiTest {
            val response = client.get("/sandbox/state")
            assertEquals(HttpStatusCode.OK, response.status)
            val snapshot = response.jsonBody().jsonObject
            assertEquals(SandboxStates.ALL.toSet(), snapshot.keys)
            assertTrue(snapshot.values.none { it.jsonPrimitive.boolean })
        }

    @Test
    @DisplayName("Sandbox state and ride data are isolated between emulator sessions")
    fun testEmulatorSessionIsolation() =
        apiTest {
            val deviceA = "emulator-a"
            val deviceB = "emulator-b"
            val tokenA = obtainToken(deviceA)
            val tokenB = obtainToken(deviceB)
            val backendErrorSnapshot =
                SandboxStates.ALL.associateWith { it == SandboxStates.BACKEND_ERROR }

            val enabled =
                client.post("/sandbox/state/snapshot") {
                    header(BackendSessions.HEADER, deviceA)
                    contentType(ContentType.Application.Json)
                    setBody(Json.encodeToString(backendErrorSnapshot))
                }
            assertEquals(HttpStatusCode.OK, enabled.status)

            val failedA =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $tokenA")
                    header(BackendSessions.HEADER, deviceA)
                }
            assertEquals(HttpStatusCode.InternalServerError, failedA.status)

            val healthyB =
                client.get("/orders") {
                    header(HttpHeaders.Authorization, "Bearer $tokenB")
                    header(BackendSessions.HEADER, deviceB)
                }
            assertEquals(HttpStatusCode.OK, healthyB.status)
            assertEquals(
                3,
                healthyB
                    .jsonBody()
                    .jsonObject["orders"]!!
                    .jsonArray.size,
            )
        }

    @Test
    @DisplayName("Malformed request body returns 400, not 500")
    fun testMalformedBodyRejected() =
        apiTest {
            val response =
                client.post("/auth/phone") {
                    contentType(ContentType.Application.Json)
                    setBody("not json at all")
                }
            assertEquals(HttpStatusCode.BadRequest, response.status)
        }
}

private suspend fun HttpResponse.jsonBody() = Json.parseToJsonElement(bodyAsText())
