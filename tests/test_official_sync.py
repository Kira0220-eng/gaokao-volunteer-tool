import unittest

import requests

from backend.official_sync import _decode_html_response


class OfficialSyncTests(unittest.TestCase):
    def test_decode_html_response_prefers_utf8_when_header_is_latin1(self):
        response = requests.Response()
        response._content = "<title>浙江省2025年普通高校招生</title>".encode("utf-8")
        response.encoding = "ISO-8859-1"
        response.headers["Content-Type"] = "text/html"

        self.assertIn("浙江省2025年普通高校招生", _decode_html_response(response))


if __name__ == "__main__":
    unittest.main()
