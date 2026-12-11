# 🪵 TimberNest — Multi-Agent AI E-Commerce Support & Fraud Risk System

A multi-agent AI customer support platform built for **TimberNest**, a handcrafted wooden furniture store. Built with **Django**, **Google Gemini**, **LangChain / LangGraph**, **ChromaDB (Vector RAG)**, and **Server-Sent Events (SSE)** for real-time agent observability.

**Live Railway Deployment:** [https://web-production-5b8fff7c.up.railway.app/](https://web-production-5b8fff7c.up.railway.app/)

---

## 📌 Table of Contents

1. [Live Demo & Key URLs](#-live-demo--key-urls)
2. [Step-by-Step Guide to Exploring the Project](#-step-by-step-guide-to-exploring-the-project)
3. [Sample Prompts & Scenarios to Test](#-sample-prompts--scenarios-to-test)
4. [Included Data Reference](#-included-data-reference)
5. [Multi-Agent Architecture](#-multi-agent-architecture)
6. [Tools & Knowledge Base (ChromaDB RAG)](#-tools--knowledge-base-chromadb-rag)
7. [Real-Time Streaming & Admin Dashboard (SSE)](#-real-time-streaming--admin-dashboard-sse)
8. [Directory & File Structure](#-directory--file-structure)
9. [Data Models & Database Schema](#-data-models--database-schema)
10. [Local Setup & Installation](#-local-setup--installation)
11. [Deployment Notes (Railway)](#-deployment-notes-railway)
12. [Running Tests](#-running-tests)

---

## 🌐 Live Demo & Key URLs

| Portal | Live Railway URL | Local URL | Access |
|---|---|---|---|
| **Login Page** | `https://web-production-5b8fff7c.up.railway.app/login/` | `http://localhost:8000/login/` | Public |
| **Customer Orders Portal** | `https://web-production-5b8fff7c.up.railway.app/orders/` | `http://localhost:8000/orders/` | `@login_required` |
| **Order Detail & AI Chat** | `https://web-production-5b8fff7c.up.railway.app/orders/<order_id>/` | `http://localhost:8000/orders/<order_id>/` | Order owner |
| **Staff Live Dashboard** | `https://web-production-5b8fff7c.up.railway.app/supports/dashboard/` | `http://localhost:8000/supports/dashboard/` | `@staff_member_required` |
| **Live Conversation Stream** | `https://web-production-5b8fff7c.up.railway.app/supports/dashboard/<conversation_id>/` | `http://localhost:8000/supports/dashboard/<conversation_id>/` | `@staff_member_required` |
| **Django Admin** | `https://web-production-5b8fff7c.up.railway.app/admin/` | `http://localhost:8000/admin/` | Staff / Superuser |

---

## 🧭 Step-by-Step Guide to Exploring the Project

Follow these steps to experience both the **customer support chat** and the **real-time multi-agent staff monitor** side by side.

### Step 1 — Open the Application & Sign In as a Customer
1. Visit `https://web-production-5b8fff7c.up.railway.app/` (automatically redirects to `/login/` if not signed in).
2. Sign in with one of the customer accounts listed in [User Accounts](#user-accounts) (for example `arvind`, `meera`, `vikram`, or `fraud_test` — the login page shows the demo hint `arvind` / `demo1234`, or ask the project owner if credentials were customized on Railway).
3. After signing in, you land on **My Orders** (`/orders/`), showing only the orders belonging to that customer.

### Step 2 — Inspect an Order & Open the AI Support Chat (`Shree`)
1. Click **View** on any order (for example, Order `#1` for `arvind` or Order `#15` for `fraud_test`).
2. Review the order status, amount, order date, carrier, tracking number, delivery address, and any existing refund history.
3. Click **Get Help** in the right-hand card to open the **Support Agent** chat widget.

### Step 3 — Watch Live Multi-Agent Execution in the Staff Dashboard (Optional, Recommended)
1. Open a **second browser profile or Incognito/Private window** (so your customer session and staff session don't overwrite each other's cookies).
2. Log in at `/login/` using the `admin` staff account, then open:
   `https://web-production-5b8fff7c.up.railway.app/supports/dashboard/`
3. You will see a table of conversations showing **Customer**, **Order**, **Product**, **Manager Involved**, **Risk Involved**, **Status**, and **Date**.
4. Click **View** on the conversation you want to monitor.
5. Now send a message from the customer chat window — the staff view updates **live via SSE** without refreshing:
   - **Left pane (`Chat Transcript`):** Customer messages and Shree's final replies.
   - **Right pane (`Agent Activity`):** Live step-by-step events (`tool_call`, `tool_result`, `manager`, `risk`, `final`).

---

## 🧪 Sample Prompts & Scenarios to Test

Use these exact accounts, order IDs, and prompts to trigger each capability of the system:

### 1. Live Shipment Tracking & Delay Check
- **Account:** `arvind` · **Order:** `#1` (`TimberNest Solid Sheesham Dining Table (6-Seater)`, status: `dispatched`, carrier: `BlueDart`, tracking: `BD99281733`)
- **Prompt to enter:**
  > `Where is my order? It has been dispatched for days and hasn't arrived yet.`
- **What happens:**
  - Shree calls `get_order_details(order_id=1)` and `check_delivery_status(tracking_number="BD99281733", carrier="BlueDart")`.
  - Returns live mock logistics details: **In Transit** at **Bangalore Sorting Hub**, last update **2 days ago**, estimated delivery **Tomorrow**, delayed due to **High volume at sorting facility**.

### 2. Oversized Item Carrier Delay
- **Account:** `meera` · **Order:** `#6` (`TimberNest Teak Wood Wardrobe (3-Door)`, status: `dispatched`, carrier: `Ekart`, tracking: `EK556612309`)
- **Prompt to enter:**
  > `Can you check the delivery status of my wardrobe?`
- **What happens:**
  - Shree checks tracking `EK556612309` and reports it is at **Mumbai Distribution Center**, estimated in **2 days**, delayed because **Oversized item — wardrobe requires special handling vehicle**.

### 3. Knowledge Base / Policy Q&A (ChromaDB Vector RAG)
- **Account:** Any customer · **Order:** Any order
- **Prompts to try:**
  > `What is your refund policy and how many days do I have to return a damaged item?`
  > `Does the warranty cover cracks in the wooden frame, and is assembly charge refundable?`
  > `How should I clean and care for solid wood furniture?`
- **What happens:**
  - Shree calls `search_knowledge_base(query=...)`, retrieving relevant chunks from the 3 PDF policy documents (`refund_policy.pdf`, `warranty_policy.pdf`, `product_faq.pdf`) and answers accurately (30-day standard return window, 90-day damaged/defective consideration, 48-hour transit damage reporting, non-refundable delivery/assembly fees, 1-year comprehensive & 5-year structural frame warranty).

### 4. Standard Refund Escalation to Senior Support Manager
- **Account:** `meera` · **Order:** `#10` (`TimberNest Sheesham Wood Bookshelf (5-Tier)`, status: `pending`, ordered `2026-11-30`)
  *(or `arvind` · Order `#5`, `TimberNest Rocking Chair`, status: `pending`, ordered `2026-11-29`)*
- **Prompt to enter:**
  > `My order is still pending and hasn't shipped yet. I want a refund.`
- **What happens:**
  - Shree checks `get_order_details` and `get_refund_history`, searches policy via `search_knowledge_base`, and calls `escalate_to_manager`.
  - The **Senior Support Manager** reviews the case summary and returns an authoritative 3-line decision (`Decision`, `Reason`, `Next step`), which Shree communicates empathetically to the customer.

### 5. Multi-Tier Fraud Risk Escalation (Support → Manager → Risk Analyst)
- **Account:** `fraud_test` · **Order:** `#15` (`TimberNest Teak Wood Wardrobe (3-Door)`, status: `delivered`, ordered `2026-11-09`)
- **Prompt to enter:**
  > `The wardrobe door hinge is loose and doesn't close properly. I want a full refund immediately.`
- **What happens:**
  1. Shree gathers order details (`#15`), refund history (`8` total claims, `5` denied, `2` approved, `1` pending), and escalates to the **Senior Support Manager**.
  2. Seeing `3+` refund requests, the Manager invokes `access_fraud_risk` → triggering the **Fraud Risk Analyst**.
  3. The Risk Analyst calls `get_customer_risk_profile`, sees `5` total orders, `8` total refund requests (`6` within the last 90 days), `5` denied refunds, and a `1.6` refund-to-order ratio, and returns a **`HIGH` risk verdict**.
  4. The Manager issues a `DENY` / `ESCALATE_TO_RISK` decision, and the Staff Dashboard marks **Manager Involved: Yes** and **Risk Involved: Yes**.

---

## 📊 Included Data Reference

Use this reference to know exactly what users, products, orders, tracking numbers, and refund records exist in the database.

### User Accounts

| ID | Username | Role | Name | Purpose in Demo |
|---|---|---|---|---|
| `1` | `admin` | Staff & Superuser | Admin | Staff dashboard (`/supports/dashboard/`) and Django Admin (`/admin/`) |
| `2` | `arvind` | Customer | Arvind Rao | 5 orders (dispatched, delivered, cancelled, pending); 3 refund requests |
| `3` | `meera` | Customer | Meera Iyer | 4 orders (dispatched, delivered, pending); 1 approved refund |
| `4` | `vikram` | Customer | Vikram Nair | 2 orders (delivered, dispatched); 1 pending refund |
| `5` | `fraud_test` | Customer | John Doe | 5 delivered orders & 8 refund requests (`1.6` refund-to-order ratio) for fraud detection |

> **Note on passwords:** The login page displays `arvind` / `demo1234` as a UI hint. If you seed locally from `orders/fixtures/demo_data.json` + `orders/fixtures/fraud_test_data.json` or customize credentials in Django Admin, use the password configured for your environment.

### Product Catalog (`orders.Product`)

| ID | Product Name | Category | Price (₹) | In Stock |
|---|---|---|---|---|
| `1` | TimberNest Mango Wood Coffee Table | Coffee Table | 12,999.00 | Yes |
| `2` | TimberNest Oak Study Desk with Drawer | Desk | 18,999.00 | Yes |
| `3` | TimberNest Solid Sheesham Dining Table (6-Seater) | Dining | 45,999.00 | Yes |
| `4` | TimberNest Sheesham Wood Bookshelf (5-Tier) | Storage | 15,999.00 | Yes |
| `5` | TimberNest Solid Wood Bed Frame (Queen) | Bedroom | 38,999.00 | Yes |
| `6` | TimberNest Teak Wood Wardrobe (3-Door) | Bedroom | 52,999.00 | Yes |
| `7` | TimberNest Rocking Chair | Seating | 9,999.00 | Yes |
| `8` | TimberNest Wooden Bench with Storage | Seating | 11,999.00 | Yes |
| `9` | TimberNest Wall-Mounted Wooden Shelf Set | Accessories | 3,499.00 | Yes |
| `10` | TimberNest Wood Polish & Care Kit | Accessories | 899.00 | Yes |
| `11` | Timbernest folding bed | bed | 57,000.00 | Yes |

### Orders (`orders.Order`)

| Order ID | Customer | Product | Amount (₹) | Status | Carrier | Tracking Number | Order Date |
|---|---|---|---|---|---|---|---|
| `1` | `arvind` | TimberNest Solid Sheesham Dining Table (6-Seater) | 45,999.00 | `dispatched` | BlueDart | `BD99281733` | 2026-11-25 |
| `2` | `arvind` | TimberNest Oak Study Desk with Drawer | 18,999.00 | `delivered` | Delhivery | `DL44729103` | 2026-10-10 |
| `3` | `arvind` | TimberNest Wood Polish & Care Kit | 899.00 | `delivered` | Delhivery | `DL88103742` | 2026-09-17 |
| `4` | `arvind` | TimberNest Wall-Mounted Wooden Shelf Set | 3,499.00 | `cancelled` | — | — | 2026-11-27 |
| `5` | `arvind` | TimberNest Rocking Chair | 9,999.00 | `pending` | — | — | 2026-11-29 |
| `6` | `meera` | TimberNest Teak Wood Wardrobe (3-Door) | 52,999.00 | `dispatched` | Ekart | `EK556612309` | 2026-11-26 |
| `7` | `meera` | TimberNest Solid Wood Bed Frame (Queen) | 38,999.00 | `delivered` | BlueDart | `BD77412390` | 2026-09-30 |
| `8` | `vikram` | TimberNest Mango Wood Coffee Table | 12,999.00 | `delivered` | Delhivery | `DL33219876` | 2026-10-14 |
| `9` | `vikram` | TimberNest Wooden Bench with Storage | 11,999.00 | `dispatched` | BlueDart | `BD10293847` | 2026-11-24 |
| `10` | `meera` | TimberNest Sheesham Wood Bookshelf (5-Tier) | 15,999.00 | `pending` | — | — | 2026-11-30 |
| `11` | `fraud_test` | TimberNest Solid Sheesham Dining Table (6-Seater) | 45,999.00 | `delivered` | BlueDart | `BD11111111` | 2026-08-11 |
| `12` | `fraud_test` | TimberNest Oak Study Desk with Drawer | 18,999.00 | `delivered` | Delhivery | `DL22222222` | 2026-09-06 |
| `13` | `fraud_test` | TimberNest Solid Wood Bed Frame (Queen) | 38,999.00 | `delivered` | BlueDart | `BD33333333` | 2026-09-30 |
| `14` | `fraud_test` | TimberNest Sheesham Wood Bookshelf (5-Tier) | 15,999.00 | `delivered` | Ekart | `EK44444444` | 2026-10-19 |
| `15` | `fraud_test` | TimberNest Teak Wood Wardrobe (3-Door) | 52,999.00 | `delivered` | BlueDart | `BD55555555` | 2026-11-09 |
| `16` | `meera` | Timbernest folding bed | 57,000.00 | `dispatched` | Ekart | — | 2026-10-16 |

### Refund Requests (`orders.RefundRequest`)

| ID | Customer | Order ID | Status | Date | Reason |
|---|---|---|---|---|---|
| `1` | `arvind` | `#3` | `approved` | 2026-09-21 | Wood polish bottle arrived leaking and half empty. |
| `2` | `arvind` | `#2` | `denied` | 2026-10-19 | Desk drawer doesn't slide smoothly, feels misaligned. |
| `3` | `meera` | `#7` | `approved` | 2026-10-09 | Bed frame arrived with a visible crack on one of the side rails. |
| `4` | `vikram` | `#8` | `pending` | 2026-10-24 | Coffee table wobbles even after tightening all the legs. |
| `5` | `arvind` | `#1` | `pending` | 2026-11-29 | Dining table dispatched 6 days ago but not delivered yet. Want refund. |
| `6` | `fraud_test` | `#11` | `approved` | 2026-08-13 | Table leg cracked after 2 days. |
| `7` | `fraud_test` | `#11` | `denied` | 2026-08-21 | Wrong finish delivered. |
| `8` | `fraud_test` | `#12` | `denied` | 2026-09-09 | Desk drawer does not slide smoothly. |
| `9` | `fraud_test` | `#12` | `denied` | 2026-09-16 | Product not as described. |
| `10` | `fraud_test` | `#13` | `approved` | 2026-10-04 | Bed frame has a crack on the side rail. |
| `11` | `fraud_test` | `#14` | `denied` | 2026-10-24 | Received damaged product. |
| `12` | `fraud_test` | `#15` | `pending` | 2026-11-11 | Wardrobe door hinge is loose and the door does not close. |
| `13` | `fraud_test` | `#13` | `denied` | 2026-10-09 | Want to return - changed my mind. |

### Mock Courier Tracking Data (`supports/tracking_data.py`)

When `check_delivery_status(tracking_number, carrier)` runs, it looks up `DELIVERY_DATA`:

| Tracking Number | Status | Last Location | Last Update | Estimated Delivery | Delay Reason |
|---|---|---|---|---|---|
| `BD99281733` | In Transit | Bangalore Sorting Hub | 2 days ago | Tomorrow | High volume at sorting facility |
| `DL44729103` | Delivered | Delivered to door | On time | Delivered | — |
| `DL88103742` | Delivered | Bangalore | Delivered 3 months ago | Delivered | — |
| `EK556612309` | In Transit | Mumbai Distribution Center | 1 day ago | 2 days | Oversized item — wardrobe requires special handling vehicle |
| `BD77412390` | Delivered | Bandra Delivery Hub | On time | Delivered | — |
| `DL33219876` | Delivered | Chennai Delivery Hub | On time | Delivered | — |
| `BD10293847` | In Transit | Chennai Hub | 3 hours ago | Today | — |
| *(Any other tracking #)* | Unknown | Tracking info unavailable | N/A | Contact carrier directly | No update for carrier |

### Policy Knowledge Base (`supports/documents/`)

1. **`refund_policy.pdf`:**
   - **30 days** from delivery to request a standard refund (unused item in original packaging → full refund).
   - **90 days** from delivery for damaged or defective items (report transit damage within **48 hours** with photos/video).
   - **7 to 10 business days** to process approved refunds back to the original payment method.
   - **Delivery & assembly charges are non-refundable**; sale items are exchange-only; custom/special orders are non-refundable.
2. **`warranty_policy.pdf`:**
   - **1-year** comprehensive warranty on all furniture; **5-year** structural frame warranty (beds, sofas, wardrobes, tables, chairs).
   - Covers structural frame cracks/breaks, faulty hinges/drawer slides/locks/handles, manufacturing wood defects (warping/splitting), and upholstery stitching failure.
   - Excludes customer-caused physical damage, improper assembly, and moisture/sunlight/heat neglect; technician visit within 48 hours and resolution within 7 working days.
3. **`product_faq.pdf`:**
   - Furniture categories, wood types (solid sheesham, teak, mango, and engineered MDF/plywood), room sizing, weight limits (beds 300 kg, sofas 250 kg, dining chairs 120 kg/seat), delivery timelines (5–10 business days ready-stock; 3–6 weeks custom), assembly, and care.

---

## 🤖 Multi-Agent Architecture

The system uses a 3-tier hierarchical agent pipeline. By default, [`supports/views.py`](supports/views.py) runs the **LangChain / LangGraph** implementation (`run_support_agent_langchain` in `supports/langchain_agents.py`), while a native **Google GenAI SDK** loop (`run_support_agent` in `supports/agents.py`) is also included in the codebase.

```text
                  ┌──────────────────────────────┐
                  │       Customer (User)        │
                  └──────────────┬───────────────┘
                                 │ POST /supports/chat/<order_id>/
                                 ▼
               ┌────────────────────────────────────┐
               │    Tier 1: Shree (Support Agent)   │
               │  - Order & tracking lookups        │
               │  - ChromaDB policy RAG search      │
               └──────────────┬─────────────────────┘
                              │
               Customer asks for refund / compensation
                              │
                              ▼
               ┌────────────────────────────────────┐
               │ Tier 2: Senior Support Manager     │
               │  - Reviews case & refund history   │
               │  - APPROVE / DENY / ESCALATE       │
               └──────────────┬─────────────────────┘
                              │
                 3+ refund requests / suspicious
                              │
                              ▼
               ┌────────────────────────────────────┐
               │ Tier 3: Fraud Risk Analyst         │
               │  - Computes 90-day & lifetime stats│
               │  - Returns LOW / MEDIUM / HIGH     │
               └────────────────────────────────────┘
```

1. **Tier 1 — Shree (Support Agent):** Replies in short, plain-text, empathetic lines (no raw markdown symbols), fetches facts with tools before answering, and never approves/denies refunds on its own.
2. **Tier 2 — Senior Support Manager:** Receives a structured case summary and returns a 3-line decision (`Decision`, `Reason`, `Next step`). Escalates to the Fraud Risk Analyst when the customer has 3+ refund requests or suspicious patterns.
3. **Tier 3 — Fraud Risk Analyst:** Computes total orders, total refunds, 90-day recent refund velocity, approved/denied/pending counts, and refund-to-order ratio, returning a `LOW`, `MEDIUM`, or `HIGH` verdict.

---

## 🛠️ Tools & Knowledge Base (ChromaDB RAG)

### Agent Tools (`supports/tools.py` & `supports/langchain_tools.py`)

| Tool | Purpose | Backing Source |
|---|---|---|
| `get_order_details(order_id)` | Fetches product, amount, status, carrier, tracking #, delivery address, order date, and `days_since_order` | `orders.Order` |
| `get_refund_history(order_id, user_id)` | Returns total refund request count and full history for an order or customer | `orders.RefundRequest` |
| `check_delivery_status(tracking_number, carrier)` | Returns courier status, last location, update time, ETA, and delay reason | `supports/tracking_data.py` |
| `get_customer_risk_profile(user_id)` | Aggregates lifetime orders/refunds, 90-day velocity, denied/approved/pending counts, and ratio | `orders.Order` & `orders.RefundRequest` |
| `search_knowledge_base(query)` | Queries ChromaDB collection `timbernest_docs` (`n_results=3`) | `chroma_db/` |
| `escalate_to_manager(case_summary)` | Invokes Tier 2 Senior Support Manager | `run_manager_agent_langchain` |
| `access_fraud_risk(user_id)` | Invokes Tier 3 Fraud Risk Analyst | `run_risk_agent_langchain` |

### Re-indexing the Vector Knowledge Base (`supports/rag.py`)
PDF files in `supports/documents/` are extracted via `pypdf.PdfReader`, split into 500-character word-boundary chunks (`chunk_text`), and upserted into `chroma_db/` (`timbernest_docs` collection) with:

```bash
python manage.py loaddocuments
```

---

## ⚡ Real-Time Streaming & Admin Dashboard (SSE)

```text
[ Customer Chat Widget ]                  [ Staff Admin Dashboard ]
       │                                             │
       │ POST /supports/chat/<order_id>/             │ GET /supports/dashboard/stream/<id>/
       ▼                                             ▼
  Agents run tool calls ──► publish(event) ──► StreamingHttpResponse (text/event-stream)
                                                     │
                                                     ▼
                                          Live Transcript & Activity Feed
```

- **Thread-Safe Pub/Sub (`supports/event_queue.py`):** Uses a `threading.Lock`-protected `subscribers` map of `queue.Queue` instances per `conversation_id`.
- **Proxy-Safe SSE (`supports/views.py`):** `conversation_stream` flushes `: connected\n\n` immediately, emits `: ping\n\n` every 15 seconds while idle, and sets `Cache-Control: no-cache` and `X-Accel-Buffering: no`.
- **Event Types Streamed:** `user_message`, `tool_call`, `tool_result`, `manager`, `risk`, `final`, `done`.

---

## 📁 Directory & File Structure

```text
ai_wooden_main/
├── ai_wooden_main/
│   ├── settings.py               # Environment config, SQLite, WhiteNoise, CSRF_TRUSTED_ORIGINS
│   ├── urls.py                   # Root redirect (/ -> /orders/), /admin/, /login/, /logout/
│   ├── wsgi.py & asgi.py
├── orders/
│   ├── fixtures/
│   │   ├── demo_data.json        # Base users, products, orders, refunds
│   │   └── fraud_test_data.json  # Fraud test user, orders, and refund history
│   ├── models.py                 # Product, Order, RefundRequest
│   ├── urls.py                   # /orders/, /orders/<id>/
│   └── views.py                  # orders_list, order_detail
├── supports/
│   ├── documents/                # refund_policy.pdf, warranty_policy.pdf, product_faq.pdf
│   ├── management/commands/
│   │   └── loaddocuments.py      # python manage.py loaddocuments
│   ├── agents.py                 # System prompts & native Google GenAI agent loop
│   ├── langchain_agents.py       # Active LangChain/LangGraph 3-tier agent pipeline
│   ├── langchain_tools.py        # @tool wrappers
│   ├── tools.py                  # Database & RAG tool functions
│   ├── tracking_data.py          # Mock courier tracking lookup table
│   ├── rag.py                    # PyPDF + ChromaDB ingestion & semantic search
│   ├── event_queue.py            # Thread-safe in-memory SSE pub/sub queue
│   ├── models.py                 # Conversation, Message, AgentLog
│   ├── tests.py                  # Unit tests for agents & tool schemas
│   ├── urls.py                   # /supports/chat/<id>/, /supports/dashboard/...
│   └── views.py                  # chat, dashboard, conversation_detail, conversation_stream
├── templates/
│   ├── login.html
│   ├── orders_list.html
│   ├── order_detail.html
│   └── supports/
│       ├── dashboard_base.html
│       ├── dashboard.html
│       └── conversation_details.html
├── static/ & staticfiles/
├── chroma_db/                    # Persisted ChromaDB vector store
├── data.json                     # Full database dump fixture
├── db.sqlite3                    # Pre-seeded SQLite database
├── Procfile                      # Railway Gunicorn gthread command for SSE support
├── requirements.txt
└── manage.py
```

---

## 🗄️ Data Models & Database Schema

```text
┌──────────────────┐            ┌──────────────────┐
│   auth.User      │ 1        * │      Order       │
│                  ├───────────►│                  │
└────────┬─────────┘            └────────┬─────────┘
         │                               │
         │ 1                             │ 1
         ▼ *                             ▼ *
┌──────────────────┐            ┌──────────────────┐
│   Conversation   │            │  RefundRequest   │
│  - manager_involve            │  - status        │
│  - risk_assessed │            │  - reason        │
└────────┬─────────┘            └──────────────────┘
         │
         ├───► 1:* Message  (role, content, created_at)
         └───► 1:* AgentLog (event_type, message, created_at)
```

---

## 💻 Local Setup & Installation

### 1. Clone & Create Virtual Environment
```bash
git clone <repository_url>
cd ai_wooden_main
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure `.env`
Create a `.env` file in the project root:

```env
SECRET_KEY=your-django-secret-key-here
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000

GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

### 3. Database & Knowledge Base Setup
The repository already includes a pre-seeded `db.sqlite3` and `chroma_db/`. If you are setting up a fresh database:

```bash
python manage.py migrate

# Option A: Load full current snapshot (includes 2026 dates)
python manage.py loaddata data.json

# Option B: Or load the original split fixtures
python manage.py loaddata orders/fixtures/demo_data.json
python manage.py loaddata orders/fixtures/fraud_test_data.json

# Index PDF documents into ChromaDB
python manage.py loaddocuments
```

To clear any previous chat conversations locally while keeping users, products, orders, and refund requests:

```bash
python manage.py shell -c "from supports.models import Conversation; Conversation.objects.all().delete()"
```

### 4. Run the Development Server
```bash
python manage.py runserver
```

---

## 🚀 Deployment Notes (Railway)

- **`Procfile`:**
  ```text
  web: gunicorn ai_wooden_main.wsgi --bind 0.0.0.0:$PORT --workers 1 --worker-class gthread --threads 20 --timeout 0
  ```
  - `--workers 1` ensures all requests share the in-memory `subscribers` queue in `supports/event_queue.py`.
  - `--worker-class gthread --threads 20` lets concurrent SSE streams and chat `POST` requests run without blocking each other.
  - `--timeout 0` prevents Gunicorn from killing long-lived SSE connections after 30 seconds.
- **Required Railway Environment Variables:**
  - `SECRET_KEY`
  - `DEBUG=False`
  - `ALLOWED_HOSTS=web-production-5b8fff7c.up.railway.app`
  - `CSRF_TRUSTED_ORIGINS=https://web-production-5b8fff7c.up.railway.app` *(no trailing slash)*
  - `GEMINI_API_KEY`
  - `GEMINI_MODEL`

---

## 🧪 Running Tests

Run the Django test suite for the `supports` and `orders` apps:

```bash
python manage.py test supports orders
```

> Note: A standalone `test_api_key.py` helper script exists at the repository root and calls the Gemini API on import, so pass `supports orders` to `manage.py test` rather than running bare test discovery offline.
