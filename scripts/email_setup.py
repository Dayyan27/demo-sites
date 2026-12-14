"""One-time Gmail setup: stores your Gmail address + App Password in Windows Credential Manager and tests login.

    python scripts/email_setup.py
"""
import getpass
import smtplib

import keyring

SERVICE = "web-agency-gmail"


def try_login(user, pw):
    """Return None on success, else a short error description. Tries port 465, then 587."""
    errors = []
    for port in (465, 587):
        try:
            if port == 465:
                s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30)
            else:
                s = smtplib.SMTP("smtp.gmail.com", 587, timeout=30)
                s.starttls()
            with s:
                s.login(user, pw)
            return None
        except smtplib.SMTPAuthenticationError as e:
            return f"Gmail rejected the login ({e.smtp_code})."
        except Exception as e:
            errors.append(f"port {port}: {type(e).__name__}")
    return "Gmail closed the connection (" + "; ".join(errors) + ")."


def main():
    user = input("Gmail address: ").strip()
    for attempt in range(1, 4):
        pw = "".join(getpass.getpass("App Password (16 letters, hidden as you type): ").split())
        if len(pw) != 16 or not pw.isalpha():
            print(f"That was {len(pw)} characters. An App Password is exactly 16 letters - try again.")
            continue
        err = try_login(user, pw)
        if err is None:
            keyring.set_password(SERVICE, "user", user)
            keyring.set_password(SERVICE, user, pw)
            print(f"Saved. Gmail login for {user} works.")
            return
        print(err, "Use a NEW App Password (not your normal Gmail password, not the revoked one).")
    print("Setup not completed. Create a fresh App Password at https://myaccount.google.com/apppasswords and rerun.")


if __name__ == "__main__":
    main()
