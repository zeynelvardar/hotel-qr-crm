# 🏨 QR Hotel Chat CRM (Multi-Tenant SaaS)

![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![Django REST](https://img.shields.io/badge/DRF-ff1709?style=for-the-badge&logo=django&logoColor=white)
![Redis](https://img.shields.io/badge/redis-%23DD0031.svg?style=for-the-badge&logo=redis&logoColor=white)
![WebSocket](https://img.shields.io/badge/WebSocket-010101?style=for-the-badge&logo=socketdotio&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![Vanilla JS](https://img.shields.io/badge/Vanilla_JS-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

A highly scalable, multi-tenant Real-Time Customer Relationship Management (CRM) platform built for the hospitality industry. It bridges the gap between hotel guests and Guest Relations (GR) teams via a **frictionless, app-less QR code onboarding** experience powered by WebSockets.

---

## ✨ Core Architecture

This project is engineered as a **Multi-Tenant SaaS** platform using a *Shared Database, Shared Schema* approach. Data isolation is strictly enforced at the database and application levels.

### 🏢 Multi-Tenant Data Isolation
Every critical entity (`ChatSession`, `Message`, `Staff`, `CannedResponse`) is bound by a `hotel_id` Foreign Key. Custom DRF permissions, middleware, and query scoping guarantee strict tenant isolation. Staff members can only query, broadcast, and mutate data belonging to their specific property.

### ⚡ Frictionless QR Onboarding
1. Guest scans a static QR code located in their room or hotel amenities.
2. The browser evaluates `LocalStorage` for an existing cryptographic `guest_uuid`; generates one on the fly if missing.
3. Automatically upgrades HTTP to a secure `WSS` WebSocket tunnel.
4. Welcome message (GDPR/KVKK compliant) triggers instantly, rendering an anonymous session on the Staff Cockpit.

### 🔄 Session Lifecycle & Resilience
* **State Recovery:** Reopening the browser utilizes the persisted UUID to retrieve message history via REST and seamlessly reconnect the socket.
* **Network Resilience:** Client-side Exponential Backoff reconnection strategy handles network drops in elevators and dead zones.
* **Archiving & Check-out:** Archiving a session on checkout dispatches WS Close Code `4003`, flushing client-side storage for the incoming guest.

---

## 🛠️ Quick Start (Docker Deployment)

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-username/qr_hotel_chat.git
cd qr_hotel_chat
cp .env.example .env
```

### 2. Build & Launch Containers
```bash
docker compose up --build -d
```
*(The entrypoint script automatically handles database migrations and static asset collection.)*

> [!WARNING]
> **First Run Note:** The `libretranslate` container downloads language models (EN, RU, DE, TR) during initial startup (~2-3 GB). This process may take 5 to 15 minutes. Django will wait until the translation service is fully healthy before accepting traffic.

### 3. Create Superuser (Admin & Staff Access)
```bash
docker compose exec web python manage.py createsuperuser
```

### 4. Access URLs
* **Staff Cockpit:** `http://localhost:8000/chats/staff/cockpit/`
* **Django Admin:** `http://localhost:8000/admin/`
* **Guest Chat (Test Link):** Accessible directly from the QR/Link generator inside the Staff Cockpit.

---

### 📱 Local Mobile Testing (Ngrok)
Since this is a QR-based application, you will likely want to test it on your smartphone.
If you expose your local server using ngrok http 8000, ensure you update your .env file to allow the secure tunnel:

```bash
ALLOWED_HOSTS=localhost,127.0.0.1,web,your-ngrok-url.ngrok-free.app
CSRF_TRUSTED_ORIGINS=http://localhost:8000,https://your-ngrok-url.ngrok-free.app
```
---

## 🧠 System Sequence Flow

```mermaid
sequenceDiagram
    participant Guest as Guest (Browser)
    participant Auth as LocalStorage
    participant Django as Backend (Channels)
    participant Redis as Redis (Pub/Sub)
    participant Staff as GR Cockpit

    Guest->>Auth: Scans QR -> Check UUID
    alt No UUID
        Auth-->>Guest: Generate new crypto UUID
    end
    Guest->>Django: WSS Connection (UUID)
    Django->>Redis: Join Room Group (hotel_uuid)
    Django-->>Guest: Auto-Welcome Message (KVKK)
    Redis-->>Staff: Broadcast: "New Anonymous Chat"
    Staff->>Django: PATCH: Assign Room & Name
    Django->>Redis: Broadcast Meta Update
    Redis-->>Staff: Update UI (Tags, Room No)
    Staff->>Django: Click "Archive" (Check-out)
    Django->>Guest: WS Close Code 4003
    Guest->>Auth: Flush UUID (Ready for next guest)
```

---

## 🔒 Production Hardening
* **Environment Isolation:** Zero credentials in source control; strict `.env` loading.
* **Brute-Force Defense:** `django-axes` integration tracking IP and username attempts.
* **Static Asset Caching:** WhiteNoise with compressed manifest generation.
* **Strict CORS/CSRF:** Scoped explicitly to authorized domains and ngrok test tunnels.