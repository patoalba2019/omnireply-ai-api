# OmniReplyAIAPI

Paid multilingual business-reply API for WhatsApp, Telegram, Messenger,
Instagram, webchat, SMS and email workflows.

It helps businesses answer common customer messages with consistent tone,
language detection, intent classification, escalation flags, quick replies and
safe handoff recommendations. It is designed as a paid API product for
RapidAPI or another marketplace, not as a free public backend.

## What It Does

- Generates business-ready replies in English, Spanish, Portuguese, French,
  Italian, German and Japanese.
- Detects common intents: greetings, pricing, hours, location, shipping,
  appointments, refunds, complaints, human handoff and thanks.
- Works with WhatsApp, Telegram, Messenger, Instagram, webchat, SMS and email
  payloads.
- Normalizes Telegram webhook updates and Meta webhook payloads.
- Supports Meta webhook verification challenge for WhatsApp Business Platform.
- Flags risky conversations for human handoff instead of over-answering.
- Returns quick replies and recommended next actions.
- Blocks direct commercial endpoints unless the paid gateway secret is present.

## Access Model

Only `/`, `/health` and `/openapi.json` are public. Paid product endpoints
require a gateway secret sent by RapidAPI or another marketplace:

- `X-RapidAPI-Proxy-Secret`
- `X-API-Gateway-Secret`
- `X-OmniReplyAI-Secret`

Direct calls without the configured secret receive `402 Payment Required`.

## Important Channel Notes

This API can generate replies and normalize webhooks without owning the
customer's messaging accounts. Sending real outbound messages through WhatsApp,
Messenger, Instagram or Telegram requires the buyer to configure their own
official Meta or Telegram tokens.

The backend does not commit tokens, cookies, API keys or account credentials.
Webhook secrets should be configured as environment variables in the hosting
provider.

## Endpoints

### `GET /health`

Public health check with supported channels and languages.

### `POST /reply`

Generates one reply.

Example:

```bash
curl -X POST https://omnireply-ai-api.onrender.com/reply \
  -H "Content-Type: application/json" \
  -H "X-RapidAPI-Proxy-Secret: $GATEWAY_SECRET" \
  -d '{
    "channel": "whatsapp",
    "message": "Hola, cuanto cuesta el servicio?",
    "business": {
      "business_name": "Demo Shop",
      "pricing_note": "Los planes empiezan en USD 19 por mes.",
      "tone": "professional"
    }
  }'
```

### `POST /batch/reply`

Generates up to 25 replies in one request.

### `POST /webhooks/telegram/{tenant_id}`

Accepts Telegram Bot API webhook updates. The request must include
`X-Telegram-Bot-Api-Secret-Token`, matching `TELEGRAM_WEBHOOK_SECRET` or a
tenant-specific environment variable.

With `?telegram_inline_method=true`, the response includes a Telegram
`sendMessage` method object that can be returned directly to Telegram.

### `GET /webhooks/meta/{tenant_id}`

Handles the Meta webhook verification challenge.

### `POST /webhooks/meta/{tenant_id}`

Normalizes WhatsApp Cloud API and Messenger webhook payloads and returns reply
suggestions. Outbound sending should be connected only after the buyer
configures official Meta credentials.

## Local Development

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
REQUIRE_PAID_GATEWAY=false python server.py
```

Run tests:

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

## Render

Use the included `render.yaml` Blueprint. The free plan is enough for the first
deployment and product validation.

The plaintext gateway secret generated for this workspace is stored outside the
repository at:

```text
~/.config/patoapis/omnireply_ai_gateway_secret
```

Do not publish that file. Configure RapidAPI to send the same value as
`X-RapidAPI-Proxy-Secret`.

## Suggested RapidAPI Positioning

Title:

```text
OmniReply AI API
```

Short description:

```text
Paid multilingual AI reply API for WhatsApp, Telegram, Messenger, Instagram,
webchat, SMS and email customer-service workflows.
```

Long description:

```text
OmniReplyAIAPI helps businesses reply faster across WhatsApp, Telegram,
Messenger, Instagram, webchat, SMS and email. Send a customer message plus a
business profile and receive a polished multilingual reply, detected intent,
confidence, sentiment, quick replies, escalation flag and recommended action.

Use it for small-business support, appointment booking, ecommerce questions,
sales qualification, FAQ automation, agency chat tools, CRM inboxes and AI
assistant workflows.

The API is paid-gateway protected. It does not expose a free direct backend
endpoint, and real outbound WhatsApp/Meta/Telegram sending requires the buyer's
own official channel credentials.
```

Recommended pricing:

- Starter: USD 7.99/month, 2,000 requests
- Growth: USD 29.99/month, 20,000 requests
- Business: USD 79.99/month, 75,000 requests
- Agency: USD 199/month, 250,000 requests

No free public data or free production tier.

## Marketplace Tags

- whatsapp bot
- telegram bot
- ai customer support
- multilingual chatbot
- messenger automation
- instagram dm automation
- business replies
- ecommerce support
- crm inbox
- ai agent
