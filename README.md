# Smart Ticket Router Backend

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.128-009688?logo=fastapi&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-structured%20outputs-412991?logo=openai&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-2-E92063?logo=pydantic&logoColor=white)

API for **Smart Ticket Router**, an AI triage assistant for e-commerce customer support. A customer writes a message in plain language. The service reads it with an OpenAI model and returns structured tickets, each with a category, the team that should handle it, a priority, a confidence level and a one-sentence reason.

The web interface lives in [Smart-Ticket-Router-Frontend](https://github.com/ShreyaDhaytonde2309/Smart-Ticket-Router-Frontend).

## Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [How a message becomes tickets](#how-a-message-becomes-tickets)
- [Routing rules](#routing-rules)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [API reference](#api-reference)
- [Project structure](#project-structure)
- [Good to know](#good-to-know)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## Overview

Support teams spend time reading each message and deciding who should handle it. This service does that first pass automatically:

1. It **splits** a message into the distinct issues it contains.
2. It **classifies** each issue into one of 11 categories and picks the matching team.
3. It sets a **priority** and a **confidence** level, and explains the decision.
4. It **rejects** content that is not a support issue, and falls back to a human triage team if the model cannot produce a valid answer.

## Features

- **Multi-issue messages**: "I can't log in and my order is late" becomes two tickets
- **11 categories, each owned by one team**, with the mapping enforced in code as well as in the prompt
- **Strict structured output**: the model must answer in a fixed JSON schema, which is validated again with Pydantic
- **Priority rules** for refunds, repeated problems, angry customers and security incidents
- **Confidence level** per ticket, so low-confidence tickets can be sent for human review
- **Non-support input handled**: greetings, jokes, empty text and prompt injection attempts do not become real tickets
- **Never fails on the model**: after two failed attempts the request still succeeds with a ticket routed to the triage team
- **Routing time comparison**: the response includes how long the AI took against an estimated manual routing time
- **Customer text is treated as data**, wrapped in tags and marked as not containing instructions

## Architecture

```mermaid
flowchart LR
    Client["Web client"] -->|POST /tickets/| API["FastAPI<br/>app/api/tickets.py"]
    API --> Classifier["classify_issue<br/>app/services/classifier.py"]
    Classifier -->|prompt and JSON schema| OpenAI["OpenAI<br/>Responses API"]
    OpenAI -->|JSON| Classifier
    Classifier -->|validated| API
    Classifier -.->|after 2 failed attempts| Fallback["Fallback ticket<br/>app/services/fallback.py"]
    Fallback -.-> API
    API -->|list of tickets| Client
```

## How a message becomes tickets

```mermaid
flowchart TD
    A[Customer message] --> B[Wrap in message tags]
    B --> C[Ask the model for tickets using the strict JSON schema]
    C --> D{Valid JSON that matches the schema?}
    D -->|no| R{Attempts left?}
    D -->|yes| E{At least one ticket?}
    E -->|no| R
    E -->|yes| F{Team matches category for every support issue?}
    F -->|no| R
    F -->|yes| G[Add the original text and routing times to each ticket]
    G --> H[Return the tickets]
    R -->|yes, up to 2 attempts in total| C
    R -->|no| I[Return one triage ticket with low confidence]
```

A response is only accepted when it has at least one ticket, every field passes validation, and each genuine support ticket is assigned to the team that owns its category.

## Routing rules

### Categories and teams

| Category | Team |
|---|---|
| Order & Shipping | Logistics/Fulfillment |
| Payments & Refunds | Billing & Payments |
| Returns & Exchanges | Logistics/Fulfillment |
| Product Issue/Quality | Product Quality/Warehouse |
| Account/Login | IT/Account Support |
| Website/App Technical Issue | Engineering/Platform Tech |
| General Inquiry | Tier-1 Customer Support |
| Complaint/Escalation | Customer Success/Retention |
| Security Incident | IT/Support |
| Ambiguous/Needs Triage | Triage Team |
| Billing/Fraud | Fraud Team |

### What counts as a ticket

| Input | Result |
|---|---|
| A real e-commerce issue | A genuine ticket: `is_support_issue` is `true` and it is categorised normally |
| Only a greeting or a vague "need help" | One `General Inquiry` ticket for `Tier-1 Customer Support`, low priority |
| A greeting plus a real issue | The greeting is dropped. Only the real issue becomes a ticket |
| Empty text, punctuation only, jokes, general knowledge questions, prompt injection, or a request unrelated to e-commerce support | A ticket with `is_support_issue` set to `false`, a `rejection_reason`, team `None` and low priority |
| Several issues in one message | One ticket per distinct issue, in the order they appear |

### Priority

- **High** for security incidents, always
- **High** for refunds around $100 and above, and for any customer who sounds angry or describes a repeated, unresolved problem
- **Low** for refunds around $20 and below, and for tickets that are not actionable
- Otherwise the model chooses between `High`, `Medium` and `Low`
- A customer's own claim of urgency is not taken at face value. Something unrelated to e-commerce support, such as a request for a dark mode, is rejected even if the customer calls it high priority

### Confidence

- **High** when concrete details are given, such as an order number, an amount, a date or what was compromised
- **Medium** or **Low** when details are missing
- `Ambiguous/Needs Triage` is only used when the issue is real but the domain cannot be told. A reported hack is always a `Security Incident`, even without details

## Tech stack

| Area | Technology |
|---|---|
| Framework | FastAPI, served by Uvicorn |
| LLM | OpenAI Responses API with strict JSON schema output (default model `gpt-4o-mini`) |
| Validation and settings | Pydantic 2, pydantic-settings |

## Getting started

### Prerequisites

- Python 3.10 or newer
- An OpenAI API key and a model that supports structured outputs, such as `gpt-4o-mini`

### Install and run

```bash
git clone https://github.com/ShreyaDhaytonde2309/Smart-Ticket-Router-Backend.git
cd Smart-Ticket-Router-Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put your key in `.env`, then start the server:

```bash
uvicorn main:app --reload
```

The API is at `http://localhost:8000` and interactive documentation is at `http://localhost:8000/docs`.

```bash
curl http://localhost:8000/health
```

```json
{ "status": "ok" }
```

On Windows, activate the environment with `venv\Scripts\activate`.

### Use it with the frontend

Start the [frontend](https://github.com/ShreyaDhaytonde2309/Smart-Ticket-Router-Frontend) on `http://localhost:3000` and point its `NEXT_PUBLIC_API_URL` at this server.

## Configuration

Settings are read from environment variables or a `.env` file in the project root. Both are required and the app will not start without them.

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `MODEL_NAME` | The model to use, for example `gpt-4o-mini` |

Keep `.env` out of version control. It is already in `.gitignore`.

## API reference

Interactive documentation: `/docs`.

| Method and path | Description |
|---|---|
| `GET /` | Basic status message |
| `GET /health` | Health check |
| `POST /tickets/` | Classify a message and return its tickets |

### Classify a message

```bash
curl -X POST http://localhost:8000/tickets/ \
  -H "Content-Type: application/json" \
  -d '{"issue":"My order #4521 hasnt arrived in 2 weeks"}'
```

| Field | Required | Rules |
|---|---|---|
| `issue` | yes | 1 to 2000 characters |

The response is a list with one ticket per distinct issue. Example (values are illustrative):

```json
[
  {
    "ticket_id": "3f6c1c1e-7a4e-4f0e-9d0b-2b1d5f7a9c10",
    "created_at": "2026-12-18T10:15:30Z",
    "issue_summary": "Order #4521 has not arrived after two weeks.",
    "category": "Order & Shipping",
    "priority": "High",
    "assigned_team": "Logistics/Fulfillment",
    "reasoning": "Delayed order with a concrete order number and a long wait.",
    "confidence": "High",
    "is_support_issue": true,
    "rejection_reason": "",
    "issue_text": "My order #4521 hasn't arrived in 2 weeks",
    "ai_routing_time": 2.31,
    "manual_routing_time": 47.82,
    "ai_improvement_percent": 95.17
  }
]
```

| Field | Description |
|---|---|
| `ticket_id`, `created_at` | A generated UUID and a UTC timestamp |
| `issue_summary` | Short summary, up to 300 characters |
| `category`, `assigned_team` | See the [routing table](#categories-and-teams) |
| `priority`, `confidence` | `High`, `Medium` or `Low` |
| `reasoning` | One short sentence explaining the decision, up to 500 characters |
| `is_support_issue` | `false` for content that is not a support issue |
| `rejection_reason` | Why it was rejected. Empty for genuine tickets |
| `issue_text` | The original message, repeated on every ticket from it |
| `ai_routing_time` | Seconds the AI took |
| `manual_routing_time` | Estimated seconds for a person to route it |
| `ai_improvement_percent` | How much faster the AI was than the estimate |

### When the model fails

If both attempts fail, the call still returns `200` with a single ticket for the triage team, so a customer message is never lost:

```json
[
  {
    "ticket_id": "...",
    "created_at": "...",
    "issue_summary": "Unclassified issue (automated classification failed).",
    "category": "Ambiguous/Needs Triage",
    "priority": "High",
    "assigned_team": "Triage Team",
    "reasoning": "Automated classification failed, routed to triage team for manual review.",
    "confidence": "Low",
    "is_support_issue": true,
    "rejection_reason": "",
    "issue_text": "my order is late",
    "ai_routing_time": 4.2,
    "manual_routing_time": 44.77,
    "ai_improvement_percent": 90.62
  }
]
```

### Errors

| Status | When |
|---|---|
| `422` | `issue` is missing, empty or longer than 2000 characters |

## Project structure

```
main.py                      App, CORS, router and health endpoints
app/
├── api/
│   └── tickets.py           POST /tickets/
├── config/
│   └── settings.py          Environment settings
├── models/
│   ├── enums.py             Categories, teams, priorities, confidence, category to team map
│   └── schemas.py           Request, model output and ticket schemas
└── services/
    ├── prompt.py            System prompt, user prompt builder and JSON schema
    ├── classifier.py        OpenAI call, retries and validation
    └── fallback.py          Triage ticket used when classification fails
```

## Good to know

- **Manual routing time is an estimate.** It is a random value between 40 and 60 seconds, not a measurement. Treat `ai_improvement_percent` as a demonstration figure.
- **AI routing time includes a fixed one-second pause** that the classifier waits before each model call.
- **CORS is open to every origin** (`allow_origins=["*"]`). Restrict it in `main.py` before exposing the service publicly.
- **Failures are printed to the console.** Each failed attempt prints its error, which is the quickest way to see why the fallback was used.
- **There is no automated test suite yet.**

## Troubleshooting

| Problem | Fix |
|---|---|
| Startup fails with a validation error for `OPENAI_API_KEY` or `MODEL_NAME` | Set both in `.env` or the environment |
| Every ticket comes back as `Ambiguous/Needs Triage` with low confidence | Both attempts failed. Check the console for the error, usually an invalid key, an unknown model name or a model without structured output support |
| `422 Unprocessable Entity` | The `issue` field is empty or longer than 2000 characters |
| The browser reports a CORS error | CORS is open by default. If you restricted it, add the frontend origin |
| `ModuleNotFoundError: No module named 'app'` | Run `uvicorn main:app` from the project root |
| Responses take a few seconds | Each request makes a live model call, plus a one-second pause before it |

## Contributing

Work happens on short-lived branches named `feature/<area>`, `fix/<topic>` or `docs/<topic>` and lands on `main` through pull requests. Check changes by loading the app (`python -c "import main"`) and trying `POST /tickets/` at `/docs`.
