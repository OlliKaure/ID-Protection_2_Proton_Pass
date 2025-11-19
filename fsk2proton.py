import json
import csv
import time


# -------------------------------------------------------------
#  Täydellinen F-Secure → Proton Pass konvertteri
#  - Salasanat → passwords_proton.csv  (Generic CSV import)
#  - Luottokortit → creditcards_proton.csv (Proton creditCard JSON-import)
# -------------------------------------------------------------


def load_fsecure(input_file):
    """Lataa F-Secure JSON/FSK-datan."""
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # F-Secure export -rakenteet (data tai items)
    if "data" in data:
        return list(data["data"].values())
    if "items" in data:
        return data["items"]

    raise ValueError("JSON ei sisällä 'data' tai 'items' kenttää.")


# ------------------------
# LUOTTOKORTTI TUNNISTUS
# ------------------------

def is_creditcard(e):
    """Tunnistaa F-Secure creditcard-exportin rakenteen."""

    # sinun korttiformaatti:
    if e.get("style") == "creditcard":
        return True

    if e.get("type") == 2 and (
        e.get("creditNumber") or e.get("creditExpiry") or e.get("creditCvv")
    ):
        return True

    if e.get("creditNumber"):
        return True

    if e.get("creditExpiry"):
        return True

    if e.get("creditCvv"):
        return True

    return False


# ------------------------
# EXPIRY MUUNTO
# ------------------------

def convert_expiry(raw):
    """
    Muuntaa '09-29' → '2029-09' Proton Passia varten.
    """
    if not raw:
        return ""

    if "-" in raw:
        m, y = raw.split("-")
        if len(y) == 2:
            y = "20" + y  # esim 29 → 2029
        return f"{y}-{m}"

    return raw


# ------------------------
# PASSWORD CSV
# ------------------------

def export_passwords(entries, out_file):
    fieldnames = ["name", "url", "email", "username",
                  "password", "note", "totp", "vault"]

    with open(out_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()

        for e in entries:
            if is_creditcard(e):
                continue  # ohitetaan kortit

            w.writerow({
                "name": e.get("service", ""),
                "url": e.get("url", ""),
                "email": "",
                "username": e.get("username", ""),
                "password": e.get("password", ""),
                "note": e.get("notes", ""),
                "totp": "",
                "vault": "Personal"
            })

    print(f"✓ passwords_proton.csv luotu")


# ------------------------
# CREDIT CARD CSV
# ------------------------

def export_creditcards(entries, out_file):
    fieldnames = [
        "type", "name", "url", "email", "username",
        "password", "note", "totp", "createTime", "modifyTime", "vault"
    ]

    now = int(time.time())

    with open(out_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()

        for e in entries:
            if not is_creditcard(e):
                continue

            # Proton Pass creditCard JSON-blob
            note_json = {
                "cardholderName": e.get("username", ""),
                "cardType": 0,
                "number": e.get("creditNumber", ""),
                "verificationNumber": e.get("creditCvv", ""),
                "expirationDate": convert_expiry(e.get("creditExpiry", "")),
                "pin": e.get("password", ""),
                "note": e.get("notes", "")
            }

            # stringify JSON Proton Pass -tyyliin
            note_blob = json.dumps(note_json)

            w.writerow({
                "type": "creditCard",
                "name": e.get("service", ""),
                "url": "",
                "email": "",
                "username": "",
                "password": "",
                "note": note_blob,
                "totp": "",
                "createTime": now,
                "modifyTime": now,
                "vault": "Personal"
            })

    print(f"✓ creditcards_proton.csv luotu")


# ------------------------
# KOKO KONVERSIO
# ------------------------

def convert(input_file):
    print("→ Ladataan F-Secure data…")
    entries = load_fsecure(input_file)

    print("→ Kirjoitetaan salasanat…")
    export_passwords(entries, "passwords_proton.csv")

    print("→ Kirjoitetaan luottokortit…")
    export_creditcards(entries, "creditcards_proton.csv")

    print("\n🎉 Valmis!")
    print("Importointi Proton Passiin:")
    print("  • passwords_proton.csv → Generic CSV")
    print("  • creditcards_proton.csv → Generic CSV (EI Credit Cards -import)")
    print("    Proton Pass tunnistaa type=creditCard automaattisesti\n")


if __name__ == "__main__":
    import sys
    convert(sys.argv[1])
