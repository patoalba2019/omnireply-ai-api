import importlib
import os
import unittest


class OmniReplyAIAPITest(unittest.TestCase):
    def setUp(self):
        os.environ["REQUIRE_PAID_GATEWAY"] = "false"
        self.server = importlib.import_module("server")
        self.client = self.server.app.test_client()

    def tearDown(self):
        for key in (
            "REQUIRE_PAID_GATEWAY",
            "PAID_GATEWAY_SECRET",
            "PAID_GATEWAY_SECRETS",
            "PAID_GATEWAY_SECRET_HASHES",
            "OMNIREPLY_SECRET",
            "OMNIREPLY_SECRETS",
            "OMNIREPLY_SECRET_HASHES",
            "TELEGRAM_WEBHOOK_SECRET",
            "META_VERIFY_TOKEN",
            "DEFAULT_BUSINESS_NAME",
        ):
            os.environ.pop(key, None)

    def test_health_is_public(self):
        os.environ["REQUIRE_PAID_GATEWAY"] = "true"
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["api"], "OmniReplyAIAPI")
        self.assertIn("whatsapp", data["channels"])
        self.assertIn("telegram", data["channels"])

    def test_paid_gateway_blocks_reply_and_accepts_secret(self):
        os.environ["REQUIRE_PAID_GATEWAY"] = "true"
        os.environ["PAID_GATEWAY_SECRETS"] = "rapidapi-secret"
        blocked = self.client.post("/reply", json={"message": "hello"})
        self.assertEqual(blocked.status_code, 402)
        allowed = self.client.post(
            "/reply",
            headers={"X-RapidAPI-Proxy-Secret": "rapidapi-secret"},
            json={"message": "hello", "business": {"business_name": "Demo Shop"}},
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertIn("Demo Shop", allowed.get_json()["reply"])

    def test_generates_spanish_pricing_reply(self):
        response = self.client.post(
            "/reply",
            json={
                "channel": "whatsapp",
                "message": "Hola, cuanto cuesta el servicio?",
                "business": {
                    "business_name": "Clinica Norte",
                    "pricing_note": "Los planes empiezan en USD 19 por mes.",
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["locale"], "es")
        self.assertEqual(data["intent"], "pricing")
        self.assertIn("USD 19", data["reply"])
        self.assertFalse(data["escalation_required"])

    def test_negative_complaint_escalates(self):
        response = self.client.post(
            "/reply",
            json={"message": "Estoy muy molesto, esto parece una estafa y quiero hablar con un humano"},
        )
        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["sentiment"], "negative")
        self.assertTrue(data["escalation_required"])
        self.assertEqual(data["recommended_action"], "human_handoff")

    def test_batch_reply_limits_and_returns_count(self):
        response = self.client.post(
            "/batch/reply",
            json={
                "business": {"business_name": "Demo"},
                "messages": [
                    {"message": "hello", "channel": "webchat"},
                    {"message": "Necesito agendar un turno", "channel": "telegram"},
                ],
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["count"], 2)
        self.assertEqual(data["results"][1]["intent"], "appointment")

    def test_telegram_webhook_requires_secret_and_can_return_inline_method(self):
        os.environ["TELEGRAM_WEBHOOK_SECRET"] = "telegram-secret"
        blocked = self.client.post("/webhooks/telegram/demo", json={})
        self.assertEqual(blocked.status_code, 403)
        response = self.client.post(
            "/webhooks/telegram/demo?telegram_inline_method=true",
            headers={"X-Telegram-Bot-Api-Secret-Token": "telegram-secret"},
            json={
                "update_id": 123,
                "message": {
                    "message_id": 44,
                    "text": "Hello, what are your hours?",
                    "from": {"id": 5, "language_code": "en", "username": "buyer"},
                    "chat": {"id": 99},
                },
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["normalized"]["source"]["chat_id"], 99)
        self.assertEqual(data["telegram_method"]["method"], "sendMessage")

    def test_meta_verify_and_whatsapp_payload(self):
        os.environ["META_VERIFY_TOKEN"] = "meta-secret"
        verify = self.client.get(
            "/webhooks/meta/demo?hub.mode=subscribe&hub.verify_token=meta-secret&hub.challenge=abc123"
        )
        self.assertEqual(verify.status_code, 200)
        self.assertEqual(verify.text, "abc123")

        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "field": "messages",
                            "value": {
                                "metadata": {"phone_number_id": "123"},
                                "messages": [
                                    {
                                        "id": "wamid.1",
                                        "from": "15550000000",
                                        "text": {"body": "Hola, hacen envios?"},
                                    }
                                ],
                            },
                        }
                    ]
                }
            ]
        }
        response = self.client.post("/webhooks/meta/demo", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["messages"][0]["channel"], "whatsapp")
        self.assertEqual(data["replies"][0]["intent"], "shipping")


if __name__ == "__main__":
    unittest.main()
