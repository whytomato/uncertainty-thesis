"""Real database and broker outages against the pinned AKS processes."""
import os
import socket
import subprocess
import time
import unittest
import test_aks_orders_live as aks
from live_support import RUNTIME


class AKSRecovery(unittest.TestCase):
    lab_name = "aks-recovery"
    start_makeline = aks.AKSOrders.__dict__["start_makeline"]
    stop_rabbit = aks.AKSOrders.__dict__["stop_rabbit"]
    await_customer = aks.AKSOrders.await_customer

    @classmethod
    def setUpClass(cls):
        aks.AKSOrders.setUpClass.__func__(cls)

    def submit(self, customer):
        status, _ = self.lab.request("POST", "http://127.0.0.1:18080/api/orders", {
            "customerId": customer, "items": [{"productId": 1, "quantity": 1, "price": 9.99}]})
        self.assertEqual(status, 201)

    def test_01_database_outage_and_recovery(self):
        self.lab.stop("aks-orders-mongo")
        status, health = self.lab.request("GET", "http://127.0.0.1:3001/health")
        self.assertEqual(status, 200)
        self.lab.record("observed_defect", case="Makeline health stays HTTP 200 after database stops", health=health)
        customer = "database-outage-" + str(time.time_ns())
        self.submit(customer)
        status, response = self.lab.request("GET", "http://127.0.0.1:3001/order/fetch", timeout=45)
        self.assertEqual(status, 500)
        self.lab.record("observation", case="business read fails while health reports OK", response=response)
        self.lab.start("aks-orders-mongo", [RUNTIME / "mongodb-macos-aarch64--8.0.14/bin/mongod",
            "--dbpath", self.data / "mongo", "--bind_ip", "127.0.0.1", "--port", "37017"])
        self.lab.ready("http://127.0.0.1:3001/order/fetch", timeout=90)
        orders = self.await_customer(customer)
        self.lab.record("assertion_passed", case="order accepted during DB outage persists after real DB restart", orders=orders)

    def test_03_broker_restart_preserves_accepted_order(self):
        self.lab.stop("aks-orders-makeline")
        customer = "broker-restart-" + str(time.time_ns())
        self.submit(customer)
        query = subprocess.run(["/opt/homebrew/opt/rabbitmq/sbin/rabbitmqctl", "list_queues",
                                "name", "messages_ready", "--formatter", "json"],
                               env=os.environ | self.rabbit_env, capture_output=True, text=True, timeout=30)
        self.lab.record("broker_queue_before_restart", exit_code=query.returncode, output=query.stdout)
        self.assertEqual(query.returncode, 0)
        self.stop_rabbit()
        self.lab.stop("aks-orders-rabbit")
        self.lab.start("aks-orders-rabbit", ["/opt/homebrew/opt/rabbitmq/sbin/rabbitmq-server"], env=self.rabbit_env)
        deadline = time.monotonic() + 90
        while True:
            try:
                with socket.create_connection(("127.0.0.1", 25672), timeout=1):
                    break
            except OSError:
                if time.monotonic() > deadline:
                    self.fail("RabbitMQ did not restart")
                time.sleep(1)
        self.start_makeline()
        orders = self.await_customer(customer)
        self.lab.record("assertion_passed", case="broker restart retains accepted unconsumed order", orders=orders)

    def test_02_invalid_order_rejected_by_worker_after_http_success(self):
        from live_support import EVIDENCE
        log_path = EVIDENCE / "aks-orders-makeline.log"
        before = len(log_path.read_text())
        status, _ = self.lab.request("POST", "http://127.0.0.1:13000/", {
            "customerId": "malformed-" + str(time.time_ns()), "items": "not-an-array"})
        self.assertEqual(status, 201)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            log = log_path.read_text()[before:]
            if "cannot unmarshal string" in log and "rejecting" in log:
                self.lab.record("observed_defect", case="Order HTTP 201 precedes worker rejection of malformed items",
                                worker_error="cannot unmarshal string; message rejected")
                return
            time.sleep(1)
        self.fail("Expected real consumer rejection was not observed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
