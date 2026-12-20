<div align="center">

# 🏨 QR Hotel Chat CRM

### Multi-tenant, real-time guest messaging for hotels. No app, no sign-up, just scan and chat.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white)
![Channels](https://img.shields.io/badge/Django_Channels-WebSocket-44B78B)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-1.25-009639?logo=nginx&logoColor=white)

<img src="docs/gifs/staff-cockpit-desktop.gif" alt="Staff cockpit demo" width="100%">

</div>

---

## 📖 Overview

**QR Hotel Chat CRM** lets hotel guests reach Guest Relations (GR) instantly by scanning a static QR code placed in rooms, lobbies or elevators. The guest lands directly in a chat interface in their phone's native browser (Safari / Chrome). There is **no app to install and no registration form**.

On the staff side, GR teams get a responsive real-time cockpit to answer guests, assign names, room numbers and status tags, use canned responses, and close stays with a single click.

The platform is built as a **multi-tenant SaaS** from the ground up: one deployment serves any number of hotels, with strict data isolation between them.

---

## 🏢 Multi-Tenant Architecture: One System, Many Hotels

> **Onboarding a new hotel takes minutes.** Create the hotel and its staff users, and the platform handles the rest: guest entry link, QR code flow, welcome message, chat sessions and isolated data.

The system uses the **Shared Database, Shared Schema** model. Every tenant-owned table (sessions, staff, canned responses, tags) carries a `hotel` foreign key, and every API endpoint and WebSocket consumer filters by the authenticated staff member's hotel.

~~~
                     ┌──────────────────────────────┐
                     │   Single Django deployment   │
                     └──────────────┬───────────────┘
        ┌───────────────────────────┼───────────────────────────┐
        ▼                           ▼                           ▼
  ┌───────────┐              ┌───────────┐               ┌───────────┐
  │  Hotel A  │              │  Hotel B  │               │  Hotel C  │
  │ staff     │              │ staff     │               │ staff     │
  │ sessions  │              │ sessions  │               │ sessions  │
  │ responses │              │ responses │               │ responses │
  └───────────┘              └───────────┘               └───────────┘
        └──────────── one PostgreSQL · one Redis · one stack ───────┘
~~~

| Concern | How it is handled |
|---|---|
| **Data isolation** | `hotel` FK on every tenant table; querysets filtered by `request.user.hotel` |
| **Staff scope** | Staff can only read and write their own hotel's chats |
| **Real-time isolation** | Each chat lives in its own Redis channel group; staff broadcasts are scoped per hotel |
| **Per-hotel settings** | Welcome / KVKK message, canned responses and active status are configured per hotel |
| **Operational cost** | One database, one deployment, no per-customer infrastructure |

---

## ✨ Features

### 👤 Guest Experience
- **Frictionless onboarding.** Scan, and you are in. No app, no name, no phone, no email.
- **Automatic chat start.** A welcome message including the **KVKK / privacy notice** is sent automatically and also appears in the GR panel.
- **Persistent sessions.** A `guest_uuid` is stored in the browser's LocalStorage. Closing the tab and returning days later restores the full conversation.
- **Resilient connection.** Silent auto-reconnect with exponential backoff, designed for elevators and weak Wi-Fi.
- **Clean slate after check-out.** Once a stay is archived, the same device receives a brand-new, empty chat.
- **iOS-native look.** Glassmorphism-style mobile UI.

### 🛎️ Guest Relations Cockpit
- **Responsive split view.** Two-column layout on desktop, layered single-column navigation on mobile.
- **Live conversation list.** New messages move the chat to the top, with sound and browser notifications.
- **Manual guest assignment.** Anonymous chats arrive as "Anonymous Chat"; staff assign guest name and room number when needed.
- **Status tags.** `VIP`, `HONEYMOON`, `RGT` (Repeat Guest) and more, updated live.
- **Canned responses.** One-click shortcut chips such as "Sending towels", "Technical team informed" or "Breakfast is 07:00–10:00".
- **Archive / Check-out.** Deactivates the guest UUID and resets the room for the next guest.

### 🌍 Auto-Translate
- Message schema stores both `content_original` and `content_translated`, with language fields.
- Self-hosted **LibreTranslate** service (EN, RU, DE, TR) is included in the stack, so there is no third-party API cost and guest data stays on your infrastructure.
- Guests can write in their own language while staff read and reply in theirs.

### 🔐 Security
- Tenant-scoped querysets on all endpoints and WebSocket consumers
- Brute-force protection with **django-axes**
- **Allowed-hosts origin validation** on WebSocket connections
- DRF **rate limiting** (throttling) for anonymous and authenticated users
- Secrets kept in `.env`; the app refuses to start with `DEBUG=False` and an insecure `SECRET_KEY`
- Session expiry, HttpOnly cookies, CSRF protection

---

## 🎬 Demo

### Staff Cockpit (Desktop)
<img src="docs/gifs/guestchatprofile.gif" alt="GR cockpit: live chat, tags, canned responses" width="100%">

*Live conversation list, assigning name / room / tag, and replying with canned responses.*

### Multi-Hotel Isolation & Check-out (Desktop)
<img src="docs/gifs/hotelandstaffmanagement.gif" alt="isolated data" width="100%">

**Isolated hotel staff console: user/tag management, QR & link generation, and canned responses.**

### Guest Experience (Mobile)
<p align="center">
  <img src="docs/gifs/guestmobile.gif" alt="Guest scans QR and chats on mobile" width="300">
</p>

*Scan → instant chat → KVKK welcome message → persistent session.*

---

## 🔄 How It Works

~~~
 ┌──────────┐   scan QR    ┌────────────────────┐   WebSocket   ┌──────────────────┐
 │  Guest   │ ───────────► │ Browser (no app)   │ ────────────► │ Django Channels  │
 │  phone   │              │ guest_uuid in      │               │ + Redis groups   │
 └──────────┘              │ LocalStorage       │               └────────┬─────────┘
                           └────────────────────┘                        │ hotel-scoped
                                                                         ▼ broadcast
                                                               ┌──────────────────┐
                                                               │ GR Staff Cockpit │
                                                               └──────────────────┘
~~~

**Connection logic when a guest opens the chat:**

| UUID state | Behavior |
|---|---|
| Not found | A new `ChatSession` is created, then the KVKK/welcome message is sent to guest and GR |
| Found, `Active` | History is loaded and the live connection resumes |
| Found, `Archived` | Connection is closed with code `4003`; the client generates a fresh UUID and starts a new chat |

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, Django 6, Django REST Framework |
| Real-time | Django Channels, Daphne (ASGI), Redis |
| Database | PostgreSQL 16 |
| Frontend | Vanilla JavaScript, custom CSS (iOS-style guest UI, responsive staff cockpit) |
| Translation | LibreTranslate (self-hosted) |
| Security | django-axes, DRF throttling, WhiteNoise |
| Infrastructure | Docker, Docker Compose, Nginx |

---

## 📂 Project Structure

~~~
.
├── accounts/            # Custom Staff user model (hotel-bound), auth API
├── hotels/              # Hotel (tenant) model, canned responses, API
├── chats/               # Sessions, messages, consumers, REST API
│   ├── consumers.py     # Guest & staff WebSocket consumers
│   ├── routing.py
│   ├── services/        # translation.py, token_service.py
│   ├── constants/       # glossary
│   └── static/          # Guest & staff JS/CSS, audio, favicon
├── config/              # settings, urls, asgi, wsgi
├── templates/           # guest_chat.html, staff_chat.html, admin overrides
├── nginx/nginx.conf     # Reverse proxy (HTTP + WebSocket)
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh        # migrate → collectstatic → daphne
├── requirements.txt
└── .env.example
~~~

---

## 🚀 Installation Guide (From Zero to Running)

### 1. Prerequisites

Install the following on your machine:

- [Git](https://git-scm.com/downloads)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows / macOS) or Docker Engine + Compose plugin (Linux)

Verify:

~~~bash
git --version
docker --version
docker compose version
~~~

> Make sure Docker is **running** before continuing. Port **80** must be free on your machine.

### 2. Clone the repository

~~~bash
git clone https://github.com/zeynelvardar/hotel-qr-crm.git
cd hotel-qr-crm
~~~

### 3. Create the environment file and Generate a Secret Key for Django

~~~bash
# Linux / macOS / Git Bash
cp .env.example .env
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(64))' 2>/dev/null || openssl rand -base64 48 | tr -d '\n')
sed -i.bak "s|^SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|" .env && rm -f .env.bak
grep '^SECRET_KEY=' .env

# Windows PowerShell
Copy-Item .env.example .env
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$bytes = New-Object byte[] 48
$rng.GetBytes($bytes)
$rng.Dispose()
$key = [Convert]::ToBase64String($bytes)
(Get-Content .env) -replace '^SECRET_KEY=.*', "SECRET_KEY=$key" | Set-Content .env
~~~

Open `.env` and review the values. The defaults work for local development. For **production**, you must change:

| Variable | Production value |
|---|---|
| `DEBUG` | `False` |
| `SECRET_KEY` | A new random key (see below) |
| `POSTGRES_PASSWORD` | A strong password |
| `ALLOWED_HOSTS` | Your domain(s) |
| `CSRF_TRUSTED_ORIGINS` | Your full origin(s), e.g. `https://chat.example.com` |


### 4. Build and start the stack

~~~bash
docker compose up --build
~~~

On first start, the `web` container automatically runs migrations, collects static files and starts the Daphne ASGI server. The LibreTranslate container downloads its language models on first run, which can take several minutes. The chat works meanwhile; translation becomes available once the model download finishes.

To run in the background:

~~~bash
docker compose up --build -d
docker compose logs -f web
~~~

### 5. Create the admin account

In a second terminal:

~~~bash
docker compose exec web python manage.py createsuperuser
~~~

### 6. Set up your first hotel

1. Open **http://localhost/admin/** and log in.
2. Create a **Hotel** (name, active status, welcome / KVKK message).
3. Create **Staff** users and assign them to that hotel.
4. (Optional) Add **Canned Responses** for the hotel.

Repeat for every additional hotel. Each hotel's staff only ever sees their own data.

### 7. Open the interfaces

| Interface | URL |
|---|---|
| Admin panel | http://localhost/admin/ |
| Staff cockpit | Log in as a hotel staff user, then open the staff chat page |
| Guest chat | The hotel's guest entry link (this is what the QR code points to) |

### 8. Generate and place the QR code

Take the hotel's guest entry link and turn it into a QR code with any QR generator (it is a plain URL). Print it and place it in rooms, lobbies or elevators. For real phones to reach it, the link must use your server's public domain or LAN address, not `localhost`.

### 9. Test the full flow

1. Open the guest link on your phone (or a second browser window). The chat starts and the KVKK welcome message appears.
2. Open the staff cockpit. The chat appears as an anonymous session in real time.
3. Assign a name, room number and tag, then reply with a canned response.
4. Press **Archive / Check-out**, then reload the guest page. A fresh, empty chat opens.

### 10. Useful commands

~~~bash
docker compose ps                                   # container status
docker compose logs -f web                          # follow app logs
docker compose restart web                          # restart the app
docker compose down                                 # stop everything
docker compose down -v                              # stop and DELETE all data
docker compose exec web python manage.py migrate    # run migrations manually
~~~

### 11. Troubleshooting

| Problem | Solution |
|---|---|
| `entrypoint.sh: no such file` or `\r` errors on Windows | Line endings must be LF. The repo ships a `.gitattributes`; run `git add --renormalize .` and rebuild |
| `CSRF verification failed` | Add your origin to `CSRF_TRUSTED_ORIGINS` in `.env` and restart |
| `Invalid HTTP_HOST header` | Add the host to `ALLOWED_HOSTS` in `.env` |
| App exits with `ImproperlyConfigured` | `DEBUG=False` with an insecure `SECRET_KEY`; set a real key |
| Port 80 already in use | Stop the other service or change the nginx port mapping in `docker-compose.yml` |
| Translation not working yet | Wait for LibreTranslate to finish downloading models (`docker compose logs libretranslate`) |

### 12. Going to production

- Set `DEBUG=False`, a strong `SECRET_KEY` and database password.
- Put the app behind HTTPS (required for secure WebSockets and for browser notifications on non-localhost origins). Add a TLS server block to `nginx/nginx.conf` and publish port 443 in `docker-compose.yml`.
- Update `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` to your domain.
- Back up the `postgres_data` volume regularly.

---

<div align="center">

**Built with Django, Channels and a lot of attention to the guest experience.**

</div>
