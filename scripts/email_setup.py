"""Gmail setup: stores Gmail addresses + App Passwords in Windows Credential Manager and tests each login.
Run once per account; send_emails.py rotates between all saved accounts.

    python scripts/email_setup.py
"""
import getpass
import smtplib

import keyring

SERVICE = "web-agency-gmail"


def accounts():
    """All saved sender addresses; the first one is the main account (replies go there)."""
    main = keyring.get_password(SERVICE, "user")
    extra = (keyring.get_password(SERVICE, "accounts") or "").split(",")
    out = []
    for a in [main] + extra:
        if a and a not in out and keyring.get_password(SERVICE, a):
            out.append(a)
    return out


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


def setup_one():
    user = input("Gmail address: ").strip().lower()
    for _ in range(3):
        pw = "".join(getpass.getpass("App Password (16 letters, hidden as you type): ").split())
        if len(pw) != 16 or not pw.isalpha():
            print(f"That was {len(pw)} characters. An App Password is exactly 16 letters - try again.")
            continue
        err = try_login(user, pw)
        if err is None:
            keyring.set_password(SERVICE, user, pw)
            if not keyring.get_password(SERVICE, "user"):
                keyring.set_password(SERVICE, "user", user)
            keyring.set_password(SERVICE, "accounts", ",".join(dict.fromkeys(accounts() + [user])))
            print(f"Saved. Gmail login for {user} works.")
            return
        print(err, "Use a NEW App Password for THIS account (not your normal Gmail password).")
    print("This account was not saved. Create a fresh App Password at https://myaccount.google.com/apppasswords")


def main():
    while True:
        setup_one()
        print("Saved accounts:", ", ".join(accounts()) or "none")
        if input("Add another account? (y/n): ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()
