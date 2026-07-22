"""Sadə parser vahid testləri (API açarı tələb olunmur)."""

from __future__ import annotations

import unittest

from src.parser import ParseError, parse_support_reply


class ParserTests(unittest.TestCase):
    def test_clean_json(self) -> None:
        raw = (
            '{"category":"billing","urgency":"low","sentiment":"neutral",'
            '"reply_az":"Ödənişiniz təsdiqləndi, təşəkkür edirik.",'
            '"suggested_actions":["qəbz göndər"]}'
        )
        reply = parse_support_reply(raw)
        self.assertEqual(reply.category, "billing")

    def test_markdown_wrapped(self) -> None:
        raw = """Cavab:
```json
{"category":"technical","urgency":"high","sentiment":"negative",
"reply_az":"Problemi qeydə aldıq, tezliklə yoxlayacağıq.",
"suggested_actions":["ticket aç"]}
```
"""
        reply = parse_support_reply(raw)
        self.assertEqual(reply.category, "technical")

    def test_garbage_raises(self) -> None:
        with self.assertRaises(ParseError):
            parse_support_reply("bu json deyil!!!")


if __name__ == "__main__":
    unittest.main()
