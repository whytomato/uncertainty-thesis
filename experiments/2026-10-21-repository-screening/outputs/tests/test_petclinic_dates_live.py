"""Characterize date round-trip on the real Visits service in two JVM time zones.

This intentionally checks observed upstream behavior, including its date defect.
It does not silently normalize or correct dates in the test harness.
"""
import unittest
from live_support import Lab, REPOS, JAVA


class VisitDateLive(unittest.TestCase):
    def test_timezone_roundtrip(self):
        lab = Lab("petclinic-dates")
        self.addCleanup(lab.close)
        lab.require_free_ports([18888, 28082])
        lab.java("config-server", 18888, [
            "--spring.profiles.active=native",
            "--spring.cloud.config.server.native.search-locations=file:" + str(REPOS / "petclinic-config") + "/",
        ])
        lab.ready("http://127.0.0.1:18888/visits-service/default")
        folder = REPOS / "petclinic/spring-petclinic-visits-service"
        jar = next((folder / "target").glob("*.jar"))
        for timezone, observed_date in [("Asia/Shanghai", "2026-10-19"), ("UTC", "2026-10-20")]:
            lab.start("visits-date-probe", [
                JAVA, "-Xmx256m", "-Duser.timezone=" + timezone, "-jar", jar,
                "--server.address=127.0.0.1", "--server.port=28082",
                "--eureka.client.enabled=false",
                "--management.tracing.enabled=false",
            ], cwd=folder, env={"CONFIG_SERVER_URL": "http://127.0.0.1:18888/"})
            lab.ready("http://127.0.0.1:28082/actuator/health")
            status, created = lab.request("POST", "http://127.0.0.1:28082/owners/6/pets/7/visits",
                                           {"date": "2026-10-20", "description": "timezone probe"})
            self.assertEqual(status, 201)
            self.assertEqual(created["date"], "2026-10-20")
            status, visits = lab.request("GET", "http://127.0.0.1:28082/pets/visits?petId=7")
            self.assertEqual(status, 200)
            read = next(v for v in visits["items"] if v["id"] == created["id"])
            self.assertEqual(read["date"], observed_date)
            lab.record("timezone_observation", timezone=timezone, input="2026-10-20",
                       create_response=created["date"], read_response=read["date"])
            lab.stop("visits-date-probe")


if __name__ == "__main__":
    unittest.main(verbosity=2)
