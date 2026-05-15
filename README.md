# HERMES Scripts

Automation scripts untuk @YanRane di Freelancer.com.

## Freelancer Monitor

Cek notifikasi Freelancer setiap 30 menit via GitHub Actions, kirim alert ke Telegram.

### Setup Secrets

Tambahkan secrets berikut di repo GitHub (Settings → Secrets → Actions):

| Secret | Value |
|--------|-------|
| `FL_USER_ID` | `92648671` |
| `FL_SESSION2` | session cookie value |
| `FL_AUTH_HASH` | auth hash cookie value |
| `TELEGRAM_BOT_TOKEN` | Telegram bot token |
| `TELEGRAM_CHAT_ID` | `1305892184` |

### Yang dipantau

- Pesan baru dari client
- Bid berubah status jadi **Awarded**
