import random
import string
import json
import os
from datetime import datetime

try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False

SAVE_FILE = "saved_passwords.json"

# ── Character pools ──────────────────────────────────────────────────────────
s1 = list(string.ascii_lowercase)
s2 = list(string.ascii_uppercase)
s3 = list(string.digits)
s4 = list(string.punctuation)


# ── Helpers ──────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")


def get_length(min_len: int = 8) -> int:
    while True:
        raw = input(f"  How many characters? (min {min_len}): ").strip()
        try:
            n = int(raw)
            if n < min_len:
                print(f"  ✖  Must be at least {min_len}. Try again.\n")
            else:
                return n
        except ValueError:
            print("  ✖  Numbers only. Try again.\n")


def generate_password(n: int, strength: str) -> str:
    random.shuffle(s1)
    random.shuffle(s2)
    random.shuffle(s3)
    random.shuffle(s4)

    result = []

    if strength == "weak":
        p1 = round(n * 0.6)
        p2 = round(n * 0.4)
        for x in range(p1):
            result.append(s1[x % len(s1)])
        for x in range(p2):
            result.append(s3[x % len(s3)])

    elif strength == "medium":
        p1 = round(n * 0.4)
        p2 = round(n * 0.2)
        for x in range(p1):
            result.append(s1[x % len(s1)])
            result.append(s2[x % len(s2)])
        for x in range(p2):
            result.append(s3[x % len(s3)])

    else:  # strong
        p1 = round(n * 0.3)
        p2 = round(n * 0.2)
        for x in range(p1):
            result.append(s1[x % len(s1)])
            result.append(s2[x % len(s2)])
        for x in range(p2):
            result.append(s3[x % len(s3)])
            result.append(s4[x % len(s4)])

    # pad if rounding left us short
    while len(result) < n:
        result.append(random.choice(s1 + s2 + s3 + s4))

    random.shuffle(result)
    return "".join(result[:n])


# ── Clipboard ────────────────────────────────────────────────────────────────
def copy_to_clipboard(password: str):
    if CLIPBOARD_AVAILABLE:
        pyperclip.copy(password)
        print("  ✔  Password copied to clipboard! Paste it anywhere (Ctrl+V).")
    else:
        print("  ⚠  pyperclip not installed.")
        print("     Run:  pip install pyperclip")
        print(f"     Your password: {password}")


# ── Save / Load ──────────────────────────────────────────────────────────────
def load_vault() -> list:
    if not os.path.exists(SAVE_FILE):
        return []
    with open(SAVE_FILE, "r") as f:
        return json.load(f)


def save_vault(vault: list):
    with open(SAVE_FILE, "w") as f:
        json.dump(vault, f, indent=2)


def save_password(password: str, strength: str, label: str = ""):
    vault = load_vault()
    entry = {
        "label":     label or "No label",
        "password":  password,
        "strength":  strength,
        "saved_at":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    vault.append(entry)
    save_vault(vault)
    print(f"  ✔  Saved to '{SAVE_FILE}' under label: '{entry['label']}'")


def view_saved():
    vault = load_vault()
    if not vault:
        print("  No saved passwords yet.")
        return
    print()
    print(f"  {'#':<4} {'Label':<20} {'Strength':<10} {'Saved at':<20} Password")
    print("  " + "─" * 72)
    for i, e in enumerate(vault, 1):
        print(f"  {i:<4} {e['label']:<20} {e['strength']:<10} {e['saved_at']:<20} {e['password']}")
    print()


def delete_saved():
    vault = load_vault()
    if not vault:
        print("  No saved passwords to delete.")
        return
    view_saved()
    raw = input("  Enter # to delete (or press Enter to cancel): ").strip()
    if not raw:
        return
    try:
        idx = int(raw) - 1
        removed = vault.pop(idx)
        save_vault(vault)
        print(f"  ✔  Deleted: {removed['label']}")
    except (ValueError, IndexError):
        print("  ✖  Invalid number.")


# ── Main menu ────────────────────────────────────────────────────────────────
def choose_strength() -> tuple[str, int]:
    print("""
  ┌─────────────────────────────────┐
  │   Choose password strength:     │
  │                                 │
  │   1 · Weak    (letters+digits)  │
  │   2 · Medium  (+ uppercase)     │
  │   3 · Strong  (+ symbols)       │
  └─────────────────────────────────┘""")
    mapping = {"1": ("weak", 8), "2": ("medium", 12), "3": ("strong", 16)}
    while True:
        choice = input("  Enter 1 / 2 / 3: ").strip()
        if choice in mapping:
            return mapping[choice]
        print("  ✖  Please enter 1, 2, or 3.\n")


def main():
    last_password = ""
    last_strength = ""

    while True:
        clear()
        print("""
  ╔══════════════════════════════════╗
  ║     🔐  Password Generator      ║
  ╠══════════════════════════════════╣
  ║  1 · Generate new password       ║
  ║  2 · Copy last password          ║
  ║  3 · Save last password          ║
  ║  4 · View saved passwords        ║
  ║  5 · Delete a saved password     ║
  ║  6 · Exit                        ║
  ╚══════════════════════════════════╝""")

        choice = input("  Choose an option: ").strip()

        if choice == "1":
            print()
            strength, min_len = choose_strength()
            print()
            n = get_length(min_len)
            password = generate_password(n, strength)
            last_password = password
            last_strength = strength
            print(f"\n  ✔  Your {strength.upper()} password:\n")
            print(f"     {password}\n")
            copy_to_clipboard(password)
            input("\n  Press Enter to continue...")

        elif choice == "2":
            print()
            if not last_password:
                print("  ✖  No password generated yet. Generate one first.")
            else:
                print(f"  Last password: {last_password}")
                copy_to_clipboard(last_password)
            input("\n  Press Enter to continue...")

        elif choice == "3":
            print()
            if not last_password:
                print("  ✖  No password generated yet. Generate one first.")
            else:
                print(f"  Password to save: {last_password}")
                label = input("  Label (e.g. Facebook, Gmail): ").strip()
                save_password(last_password, last_strength, label)
            input("\n  Press Enter to continue...")

        elif choice == "4":
            print()
            view_saved()
            input("  Press Enter to continue...")

        elif choice == "5":
            print()
            delete_saved()
            input("\n  Press Enter to continue...")

        elif choice == "6":
            print("\n  Goodbye! Keep your passwords safe. 🔐\n")
            break

        else:
            input("  ✖  Invalid option. Press Enter to try again...")


if __name__ == "__main__":
    main()