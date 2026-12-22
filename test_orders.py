import unittest
from products import Product
from store import Store


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.a = Product("A", 10, 5)
        self.b = Product("B", 20, 2)
        self.store = Store([self.a, self.b])

    def test_invalid_second_item_preserves_first_stock(self):
        with self.assertRaises(ValueError):
            self.store.order([(self.a, 2), (self.b, 3)])
        self.assertEqual(self.a.quantity, 5)
        self.assertEqual(self.b.quantity, 2)

    def test_duplicate_rows_are_validated_together(self):
        with self.assertRaises(ValueError):
            self.store.order([(self.a, 3), (self.a, 3)])
        self.assertEqual(self.a.quantity, 5)

    def test_successful_order_aggregates_rows(self):
        self.assertEqual(self.store.order([(self.a, 1), (self.a, 2), (self.b, 1)]), 50)
        self.assertEqual(self.a.quantity, 2)
        self.assertEqual(self.b.quantity, 1)

    def test_unknown_product_rejected(self):
        outsider = Product("Other", 1, 1)
        with self.assertRaises(ValueError):
            self.store.order([(outsider, 1)])
        self.assertEqual(outsider.quantity, 1)

    def test_zero_stock_starts_inactive(self):
        self.assertFalse(Product("Empty", 1, 0).is_active())


    def test_limited_product_cannot_be_split_to_bypass_limit(self):
        from products import LimitedProduct
        limited = LimitedProduct("Shipping", 10, 5, 1)
        self.store.add_product(limited)
        with self.assertRaises(ValueError):
            self.store.order([(limited, 1), (limited, 1)])
        self.assertEqual(limited.quantity, 5)

    def test_nonstocked_product_remains_available(self):
        from products import NonStockedProduct
        license = NonStockedProduct("License", 20)
        self.store.add_product(license)
        self.assertEqual(self.store.order([(license, 2)]), 40)
        self.assertTrue(license.is_active())

    def test_promotion_applies_to_combined_quantity(self):
        from promotions import SecondHalfPrice
        self.a.set_promotion(SecondHalfPrice())
        self.assertEqual(self.store.order([(self.a, 1), (self.a, 1)]), 15)
