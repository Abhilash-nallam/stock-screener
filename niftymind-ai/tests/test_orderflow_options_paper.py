import unittest
from niftymind.orderflow import depth_metrics, depth_frame, footprint_status
from niftymind.options import normalize_chain, delta_exposure
from niftymind.paper import open_paper_trade, mark_to_market

class NiftyMindModuleTests(unittest.TestCase):
    def test_depth_imbalance(self):
        result = depth_metrics({"total_buy_quantity": 300, "total_sell_quantity": 100})
        self.assertEqual(result["imbalance_pct"], 50)
    def test_depth_rows(self):
        frame = depth_frame({"buy":[{"price":100,"quantity":5}],"sell":[{"price":101,"quantity":8}]})
        self.assertEqual(len(frame), 2)
    def test_footprint_is_not_fabricated(self):
        self.assertIn("trade-by-trade", footprint_status())
    def test_option_chain_greeks(self):
        frame = normalize_chain({"strikes":{"25000":{"CE":{"ltp":100,"greeks":{"delta":0.5}}}}})
        self.assertEqual(float(frame.iloc[0]["Delta"]), 0.5)
    def test_delta_exposure(self):
        self.assertEqual(delta_exposure(0.5, 2, 50), 50)
    def test_paper_trade(self):
        trade = open_paper_trade("NIFTY", "BUY", 100, 2)
        self.assertEqual(mark_to_market(trade, 110), 20)
        self.assertEqual(trade["status"], "OPEN")

if __name__ == "__main__":
    unittest.main()
