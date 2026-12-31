import unittest
from decimal import Decimal
from src.data.defi.pool_math import impermanent_loss
from src.data.onchain.review_primitives import execution_fee
from src.engines.funding_cashflow import funding_cashflow


class Web3PrimitivesTests(unittest.TestCase):
    def test_pool(self):
        self.assertAlmostEqual(impermanent_loss(4), -.2)

    def test_execution_fee(self):
        self.assertEqual(execution_fee(21000, 3), 63000)

    def test_funding(self):
        self.assertEqual(funding_cashflow(Decimal('100'), Decimal('.01')), Decimal('-1'))
