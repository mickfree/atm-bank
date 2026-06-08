import os
from datetime import datetime

# El archivo de log estará ubicado en la raíz del proyecto
LOG_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "atm_security.log"))

def log_event(event_type: str, account: str, detail: str) -> None:
    """
    Registra un evento de seguridad en atm_security.log.
    Formato: [FECHA Y HORA - TIPO DE EVENTO - CUENTA - DETALLE]
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    account_str = account if account else "SYSTEM"
    log_line = f"[{now} - {event_type.upper()} - {account_str} - {detail}]\n"
    
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"[SYSTEM ERROR] Could not write to seguridad_atm.log: {e}")
