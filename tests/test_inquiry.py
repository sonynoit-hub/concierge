import unittest, json, io
from unittest.mock import patch
import inquiry


class TestInquiry(unittest.TestCase):
    def setUp(self):
        self.data = dict.fromkeys(inquiry.limits, "")
        self.data.update(
            person="Example",
            reply="test@example.com",
            message="訪問の相談",
            lang="ja",
            package="week",
        )
        inquiry.history.clear()

    def send(self, live=True):
        raw = json.dumps(self.data).encode()
        env = dict(
            PATH_INFO="/api/inquiry",
            REQUEST_METHOD="POST",
            HTTP_ORIGIN=inquiry.config["base"].rstrip("/"),
            CONTENT_TYPE="application/json",
            CONTENT_LENGTH=str(len(raw)),
        )
        env["wsgi.input"] = io.BytesIO(raw)
        status = []
        with patch.dict(inquiry.config, delivery=live):
            response = inquiry.application(env, lambda s, h: status.append(s))
            self.assertEqual(json.loads(response[0])["sent"], status[0] == "200 OK")
        return status[0]

    @patch("inquiry.deliver")
    def test_reject(self, deliver):
        self.assertTrue(self.send(False).startswith("503"))
        for key, value in [
            ("website", "bot"),
            ("reply", "abc\n@example.org"),
            ("message", " "),
            ("package", "unknown"),
        ]:
            with patch.dict(self.data, {key: value}):
                self.assertTrue(self.send().startswith("400"))
        deliver.assert_not_called()

    @patch("inquiry.deliver", side_effect=OSError())
    def test_failure(self, deliver):
        self.assertTrue(self.send().startswith("503"))

    @patch.dict(
        "os.environ",
        SMTP_HOST="example.org",
        SMTP_FROM="from@example.org",
        SMTP_USER="test",
        SMTP_PASSWORD="test",
    )
    @patch("inquiry.smtplib.SMTP_SSL")
    def test_mail(self, smtp):
        self.assertEqual(self.send(), "200 OK")
        msg = smtp.return_value.__enter__.return_value.send_message.call_args.args[0]
        self.assertEqual(msg["To"], inquiry.config["email"])
        self.assertEqual(msg["Reply-To"], self.data["reply"])
        self.assertIn(self.data["message"], msg.get_content())
        for i in range(4):
            self.send()
        self.assertTrue(self.send().startswith("429"))
