import unittest
from datetime import datetime

from access_control import check_access

class TestAccessControl(unittest.TestCase):

    #Client Tests
    def test_client_can_view_own_balance(self):
        self.assertTrue(
            check_access("Sasha Kim", "VIEW_OWN_BALANCE", "Sasha Kim")
        )

    def test_client_cannot_modify_portfolio(self):
        self.assertFalse(
            check_access("Sasha Kim", "MODIFY_OWN_PORTFOLIO",
                         "Sasha Kim")
        )

    def test_client_cannot_view_another_clients_balance(self):
        self.assertFalse(
            check_access("Sasha Kim", "VIEW_OWN_BALANCE",
                         "Emery Blake")
        )

    # Premium Client tests
    def test_premium_client_can_modify_own_portfolio(self):
        self.assertTrue(
            check_access("Noor Abbasi", "MODIFY_OWN_PORTFOLIO",
                         "Noor Abbasi")
        )

    def test_premium_client_can_view_planner(self):
        self.assertTrue(
            check_access("Noor Abbasi", "VIEW_PLANNER",
                         "Noor Abbasi")
        )

    def test_premium_client_cannot_view_money_market(self):
        self.assertFalse(
            check_access("Noor Abbasi", "VIEW_MONEY_MARKET")
        )

    # Financial Advisor tests
    def test_advisor_can_view_client_balance(self):
        self.assertTrue(
            check_access("Mikael Chen", "VIEW_CLIENT_BALANCE",
                         "Sasha Kim")
        )

    def test_advisor_can_modify_client_portfolio(self):
        self.assertTrue(
            check_access("Mikael Chen", "MODIFY_CLIENT_PORTFOLIO",
                         "Sasha Kim")
        )

    def test_advisor_can_view_private_consumer(self):
        self.assertTrue(
            check_access("Mikael Chen", "VIEW_PRIVATE_CONSUMER")
        )

    def test_advisor_cannot_view_money_market(self):
        self.assertFalse(
            check_access("Mikael Chen", "VIEW_MONEY_MARKET")
        )

    # Financial Planner tests
    def test_planner_can_view_money_market(self):
        self.assertTrue(
            check_access("Ellis Nakamura", "VIEW_MONEY_MARKET")
        )

    def test_planner_can_view_private_consumer(self):
        self.assertTrue(
            check_access("Ellis Nakamura", "VIEW_PRIVATE_CONSUMER")
        )

    def test_planner_can_modify_client_portfolio(self):
        self.assertTrue(
            check_access("Ellis Nakamura", "MODIFY_CLIENT_PORTFOLIO",
                         "Sasha Kim")
        )

    # Teller tests
    def test_teller_can_view_balance_during_business_hours(self):
        test_time = datetime(2026, 12, 3, 10, 0)

        self.assertTrue(
            check_access("Alex Hayes", "VIEW_CLIENT_BALANCE",
                         "Sasha Kim", test_time)
        )

    def test_teller_cannot_access_before_business_hours(self):
        test_time = datetime(2026, 12, 3, 8, 59)

        self.assertFalse(
            check_access("Alex Hayes", "VIEW_CLIENT_BALANCE",
                         "Sasha Kim", test_time)
        )

    def test_teller_cannot_access_after_business_hours(self):
        test_time = datetime(2026, 12, 3, 17, 0)

        self.assertFalse(
            check_access("Alex Hayes", "VIEW_CLIENT_BALANCE",
                         "Sasha Kim", test_time)
        )

    def test_teller_cannot_modify_client_portfolio(self):
        test_time = datetime(2026, 12, 3, 10, 0)

        self.assertFalse(
            check_access("Alex Hayes", "MODIFY_CLIENT_PORTFOLIO",
                         "Sasha Kim", test_time)
        )

    # General security tests
    def test_unknown_user_is_denied(self):
        self.assertFalse(
            check_access("Unknown User", "VIEW_OWN_BALANCE",
                         "Unknown User")
        )

    def test_undefined_operation_is_denied(self):
        self.assertFalse(
            check_access("Mikael Chen", "DELETE_DATABASE")
        )


if __name__ == "__main__":
    unittest.main()