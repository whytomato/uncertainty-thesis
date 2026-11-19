"""Real AKS order pipeline, with native RabbitMQ and MongoDB.

Uses upstream Vite development middleware, not the nginx production image.
No fake model, queue, database, or business service is used.
"""
import os
import pathlib
import socket
import subprocess
import time
import unittest
from live_support import Lab, REPOS, RUNTIME


class AKSOrders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = Lab(getattr(cls, "lab_name", "aks-orders"))
        cls.addClassCleanup(cls.lab.close)
        cls.lab.require_free_ports([3001, 3002, 13000, 18080, 18082, 15001, 25672, 35672, 37017])
        cls.data = RUNTIME / ("aks-orders-" + str(int(time.time())))
        cls.data.mkdir()
        if os.environ.get("RESEARCH_UI_HOLD") == "1":
            (RUNTIME / "aks-ui-finished").unlink(missing_ok=True)
        (cls.data / "mongo").mkdir()
        (cls.data / "rabbit.conf").write_text(
            "listeners.tcp.1 = 127.0.0.1:25672\n"
            "distribution.listener.interface = 127.0.0.1\n"
            "distribution.listener.port_range.min = 35672\n"
            "distribution.listener.port_range.max = 35672\n")
        (cls.data / "plugins").write_text("[].\n")
        (cls.data / "rabbit-env.conf").write_text("")
        cls.rabbit_env = {
            "RABBITMQ_CONF_ENV_FILE": str(cls.data / "rabbit-env.conf"),
            "RABBITMQ_CONFIG_FILE": str(cls.data / "rabbit"),
            "RABBITMQ_MNESIA_BASE": str(cls.data / "rabbit-data"),
            "RABBITMQ_LOG_BASE": str(cls.data / "rabbit-logs"),
            "RABBITMQ_PID_FILE": str(cls.data / "rabbit.pid"),
            "RABBITMQ_NODENAME": "research_aks@localhost",
            "RABBITMQ_ENABLED_PLUGINS_FILE": str(cls.data / "plugins"),
            "RABBITMQ_ERLANG_COOKIE": "disposable-local-research-cookie",
            "RABBITMQ_SERVER_ADDITIONAL_ERL_ARGS": "+S 2:2",
            "RABBITMQ_CTL_ERL_ARGS": "+S 1:1",
        }
        cls.lab.start("aks-orders-rabbit", ["/opt/homebrew/opt/rabbitmq/sbin/rabbitmq-server"],
                      env=cls.rabbit_env)
        cls.addClassCleanup(cls.stop_rabbit)
        cls.lab.start("aks-orders-mongo", [
            RUNTIME / "mongodb-macos-aarch64--8.0.14/bin/mongod",
            "--dbpath", cls.data / "mongo", "--bind_ip", "127.0.0.1", "--port", "37017"])
        for port in [25672, 37017]:
            deadline = time.monotonic() + 90
            while True:
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=1):
                        break
                except OSError:
                    if time.monotonic() > deadline:
                        raise RuntimeError(f"port {port} did not become ready")
                    time.sleep(1)
        source = REPOS / "aks-store/src"
        cls.lab.start("aks-orders-order", ["node", "node_modules/fastify-cli/cli.js", "start",
                      "-l", "info", "-a", "127.0.0.1", "-p", "13000", "app.js"],
                      cwd=source / "order-service", env={
                          "ORDER_QUEUE_HOSTNAME": "127.0.0.1", "ORDER_QUEUE_PORT": "25672",
                          "ORDER_QUEUE_USERNAME": "guest", "ORDER_QUEUE_PASSWORD": "guest",
                          "ORDER_QUEUE_NAME": "orders"})
        cls.lab.ready("http://127.0.0.1:13000/health")
        cls.start_makeline()
        cls.lab.start("aks-orders-product", [source / "product-service/target/debug/product-service"],
                      cwd=source / "product-service", env={"AI_SERVICE_URL": "http://127.0.0.1:15001"})
        cls.lab.start("aks-orders-ai", [RUNTIME / "ai-venv/bin/python", "-m", "uvicorn", "main:app",
                      "--host", "127.0.0.1", "--port", "15001"], cwd=source / "ai-service", env={
                          "USE_LOCAL_LLM": "True", "LOCAL_LLM_ENDPOINT": "http://127.0.0.1:11435/v1",
                          "LOCAL_LLM_MODEL": "qwen3-vl:8b", "TEMPERATURE": "0.7"})
        for name, port, variables in [
            ("store-front", 18080, {"VITE_ORDER_SERVICE_URL": "http://127.0.0.1:13000/"}),
            ("store-admin", 18082, {"VITE_MAKELINE_SERVICE_URL": "http://127.0.0.1:3001/"}),
        ]:
            cls.lab.start("aks-orders-" + name, ["node", "node_modules/vite/bin/vite.js",
                          "--host", "127.0.0.1", "--port", str(port), "--open", "false"],
                          cwd=source / name, env=variables | {"BROWSER": "none"})
        for port in [3002, 15001, 18080, 18082]:
            cls.lab.ready(f"http://127.0.0.1:{port}/health")

    @classmethod
    def stop_rabbit(cls):
        subprocess.run(["/opt/homebrew/opt/rabbitmq/sbin/rabbitmqctl", "stop"],
                       env=os.environ | cls.rabbit_env, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=30)

    @classmethod
    def start_makeline(cls):
        cls.lab.start("aks-orders-makeline", [RUNTIME / "makeline-service"], env={
            "ORDER_DB_URI": "mongodb://127.0.0.1:37017", "ORDER_DB_NAME": "research",
            "ORDER_DB_COLLECTION_NAME": "orders", "ORDER_QUEUE_NAME": "orders",
            "ORDER_QUEUE_URI": "amqp://127.0.0.1:25672",
            "ORDER_QUEUE_USERNAME": "guest", "ORDER_QUEUE_PASSWORD": "guest"})
        cls.lab.ready("http://127.0.0.1:3001/health")

    @classmethod
    def tearDownClass(cls):
        if os.environ.get("RESEARCH_UI_HOLD") == "1":
            release = RUNTIME / "aks-ui-finished"
            cls.lab.record("ui_ready", release_file=str(release))
            deadline = time.monotonic() + 600
            while not release.exists() and time.monotonic() < deadline:
                time.sleep(1)

    def await_customer(self, customer, count=1):
        end = time.monotonic() + 45
        while time.monotonic() < end:
            status, orders = self.lab.request("GET", "http://127.0.0.1:18082/api/makeline/order/fetch")
            self.assertEqual(status, 200)
            matches = [o for o in (orders or []) if o["customerId"] == customer]
            if len(matches) == count:
                return matches
            time.sleep(1)
        self.fail(f"Expected {count} persisted orders for {customer}")

    def test_01_ai_product_to_completed_order(self):
        l = self.lab
        status, description = l.request("POST", "http://127.0.0.1:18082/api/ai/generate/description",
                                       {"name": "Research Rope", "tags": ["cotton", "dog toy"]})
        self.assertEqual(status, 200)
        self.assertGreater(len(description["description"]), 20)
        status, product = l.request("POST", "http://127.0.0.1:18082/api/product", {
            "id": 0, "name": "Research Rope", "price": 12.5, "image": "knot.jpg",
            "description": description["description"]})
        self.assertEqual(status, 200)
        status, products = l.request("GET", "http://127.0.0.1:18080/api/products")
        self.assertEqual(status, 200)
        saved = next(p for p in products if p["id"] == product["id"])
        self.assertEqual(saved["description"], description["description"])
        customer = "full-pipeline-" + str(int(time.time()))
        payload = {"customerId": customer, "items": [
            {"productId": product["id"], "quantity": 2, "price": product["price"]}]}
        status, _ = l.request("POST", "http://127.0.0.1:18080/api/orders", payload)
        self.assertEqual(status, 201)
        order = self.await_customer(customer)[0]
        self.assertEqual(order["items"], payload["items"])
        self.assertEqual(order["status"], 0)
        order["status"] = 2
        status, _ = l.request("PUT", "http://127.0.0.1:18082/api/makeline/order", order)
        self.assertEqual(status, 200)
        status, actual = l.request("GET", "http://127.0.0.1:3001/order/" + order["orderId"])
        self.assertEqual(status, 200)
        self.assertEqual(actual["status"], 2)
        l.stop("aks-orders-makeline")
        self.start_makeline()
        status, persisted = l.request("GET", "http://127.0.0.1:3001/order/" + order["orderId"])
        self.assertEqual(status, 200)
        self.assertEqual(persisted, actual)
        l.record("assertion_passed", case="AI -> product -> frontend -> order -> RabbitMQ -> MongoDB -> complete -> restart read",
                 product_id=product["id"], order=actual)

    def test_02_consumer_outage_and_queue_recovery(self):
        self.lab.stop("aks-orders-makeline")
        customer = "queued-" + str(int(time.time()))
        status, _ = self.lab.request("POST", "http://127.0.0.1:18080/api/orders", {
            "customerId": customer, "items": [{"productId": 1, "quantity": 1, "price": 20}]})
        self.assertEqual(status, 201)
        self.start_makeline()
        order = self.await_customer(customer)[0]
        self.lab.record("assertion_passed", case="consumer stopped; queue accepts order; restart persists order", order=order)

    def test_03_admin_masks_rejected_update(self):
        payload = {"orderId": "not-a-number", "customerId": "probe", "items": [], "status": 2}
        status, response = self.lab.request("PUT", "http://127.0.0.1:3001/order", payload)
        self.assertEqual(status, 400)
        status, _ = self.lab.request("PUT", "http://127.0.0.1:18082/api/makeline/order", payload)
        self.assertEqual(status, 200)
        self.lab.record("observed_defect", case="Vite admin reports HTTP 200 for downstream rejected update",
                        downstream_status=400, downstream_response=response)

    def test_04_repeated_submission_creates_two_orders(self):
        customer = "repeat-" + str(int(time.time()))
        payload = {"customerId": customer, "items": [{"productId": 1, "quantity": 1, "price": 20}]}
        for _ in range(2):
            status, _ = self.lab.request("POST", "http://127.0.0.1:18080/api/orders", payload)
            self.assertEqual(status, 201)
        orders = self.await_customer(customer, 2)
        self.assertEqual(len({o["orderId"] for o in orders}), 2)
        self.lab.record("assertion_passed", case="identical resubmission persists two distinct orders",
                        order_ids=[o["orderId"] for o in orders])


if __name__ == "__main__":
    unittest.main(verbosity=2)
