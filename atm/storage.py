import os
import json

ACCOUNTS_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "accounts.json"))

def load_accounts() -> dict:
    """
    Carga las cuentas desde el archivo accounts.json.
    Retorna un diccionario vacío si el archivo no existe, está vacío o es inválido.
    """
    if not os.path.exists(ACCOUNTS_FILE):
        return {}
        
    try:
        with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except Exception as e:
        print(f"[SYSTEM ERROR] Could not read from accounts.json: {e}. Starting with empty accounts.")
        return {}

def save_accounts(accounts: dict) -> None:
    """
    Guarda el diccionario de cuentas en el archivo accounts.json.
    """
    try:
        with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
            json.dump(accounts, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"[SYSTEM ERROR] Could not save accounts.json: {e}")