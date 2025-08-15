# 🏋️ Automated Gym Booking Programme

Automate your gym class reservations so you never miss your preferred workout slots again!  
This Selenium-powered bot logs into your gym portal, checks the schedule, books classes (or joins waitlists) at your chosen time, and verifies them on your bookings page.

---

## ✨ Features
- **Automated Login** – Secure login using environment variables.
- **Targeted Booking** – Books only specific days (e.g., Tue & Thu) and times.
- **Waitlist Handling** – Joins waitlists when classes are full.
- **Retry Mechanism** – Automatically retries failed actions.
- **Verification** – Checks your "My Bookings" page for confirmation.
- **Persistent Session** – Uses a Chrome profile to keep you logged in between runs.

---

## 📦 Requirements
- Python 3.8+
- Google Chrome
- ChromeDriver (matching your Chrome version)
- Environment variables for email & password

---

## 🔧 Installation
1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/gym-booking-bot.git
   cd gym-booking-bot
