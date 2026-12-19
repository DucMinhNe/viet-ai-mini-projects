import importlib.util
import unittest
import unicodedata
from pathlib import Path


MAIN_PATH = Path(__file__).resolve().parents[1] / "main.py"
spec = importlib.util.spec_from_file_location("news_main", MAIN_PATH)
news_main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(news_main)


class NormalizeTests(unittest.TestCase):
    def test_nfd_decomposed_text_normalizes_like_nfc(self):
        nfc = "Đà Nẵng nước đẹp, tin tức nóng hổi"
        nfd = unicodedata.normalize("NFD", nfc)
        expected = "da nang nuoc dep, tin tuc nong hoi"
        self.assertEqual(news_main.normalize(nfc), expected)
        self.assertEqual(news_main.normalize(nfd), expected)

    def test_tokenize_nfd_matches_nfc_tokens(self):
        nfc = "Thành phố Hồ Chí Minh đẩy mạnh chuyển đổi số."
        nfd = unicodedata.normalize("NFD", nfc)
        expected = [
            "thanh", "pho", "ho", "chi", "minh",
            "day", "manh", "chuyen", "doi", "so",
        ]
        self.assertEqual(news_main.tokenize(nfc), expected)
        self.assertEqual(news_main.tokenize(nfd), expected)

    def test_summarize_works_on_nfd_decomposed_article(self):
        nfc = (
            "Thành phố Hồ Chí Minh đẩy mạnh chuyển đổi số trong hành chính công. "
            "Người dân nộp hồ sơ trực tuyến và theo dõi tiến độ nhanh hơn. "
            "Nhiều doanh nghiệp ứng dụng trí tuệ nhân tạo để phân tích dữ liệu bán hàng. "
            "Các chuyên gia đánh giá hiệu quả vận hành được cải thiện rõ rệt."
        )
        nfd = unicodedata.normalize("NFD", nfc)
        nfc_summary = news_main.summarize(nfc)
        nfd_summary = [unicodedata.normalize("NFC", s) for s in news_main.summarize(nfd)]
        self.assertEqual(len(nfc_summary), 3)
        self.assertEqual(nfd_summary, nfc_summary)


if __name__ == "__main__":
    unittest.main()
