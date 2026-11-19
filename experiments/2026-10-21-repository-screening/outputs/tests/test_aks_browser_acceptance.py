"""Check the persisted result of a real browser-created and completed order.

Run while test_aks_orders_live.py is held with RESEARCH_UI_HOLD=1:
  AKS_BROWSER_ORDER_ID=<id shown by admin> python3 outputs/tests/test_aks_browser_acceptance.py

This is expected to FAIL against the pinned upstream: UI writes status 1,
but Go defines Processing=1 and Complete=2. Keep failure visible in reports.
"""
import os
import unittest
from live_support import Lab


class BrowserOrderAcceptance(unittest.TestCase):
    def test_ui_completed_order_is_complete_in_database(self):
        order_id = os.environ["AKS_BROWSER_ORDER_ID"]
        lab = Lab("aks-browser-acceptance")
        status, order = lab.request("GET", "http://127.0.0.1:3001/order/" + order_id)
        self.assertEqual(status, 200)
        lab.record("acceptance_observation", case="browser displayed Completed after Complete Order",
                   expected_backend_status=2, actual_backend_status=order["status"], order=order)
        self.assertEqual(order["status"], 2,
                         "UI reports Completed, but persisted status is not Go Complete=2")


if __name__ == "__main__":
    unittest.main(verbosity=2)
