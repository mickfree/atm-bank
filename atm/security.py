import hashlib
from datetime import datetime

def validate_luhn(card_number: str) -> bool:
    """
    Valida un número de tarjeta usando el algoritmo de Luhn.
    """
    # normalizacion
    card_number = card_number.replace(" ", "").replace("-", "")
    
    if not card_number.isdigit():
        return False
        
    digits = [int(d) for d in card_number]
    
    # Algoritmo de Luhn
    for i in range(len(digits) - 2, -1, -2):
        doubled = digits[i] * 2
        if doubled > 9:
            doubled -= 9
        digits[i] = doubled
        
    return sum(digits) % 10 == 0

def hash_pin(pin: str) -> str:
    """
    Genera un hash del PIN usando SHA-256 para una comparación segura.
    """
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()

def detect_suspicious_activity(amount: float, transaction_type: str) -> tuple[bool, str]:
    """
    Analiza una transacción en busca de patrones sospechosos.
    Retorna (es_sospechoso, razon)
    """
    # 1. Verificar montos anormalmente altos en una sola transacción
    if transaction_type.upper() == "WITHDRAWAL" and amount > 2000.0:
        return True, f"High-value withdrawal request: ${amount:.2f} (threshold: $2000.00)"
    
    if transaction_type.upper() == "DEPOSIT" and amount > 10000.0:
        return True, f"High-value deposit request: ${amount:.2f} (threshold: $10000.00)"
        
    # 2. Verificar operaciones durante horas de la noche / madrugada (ej. 23:00 a 05:00)
    current_hour = datetime.now().hour
    if current_hour >= 23 or current_hour < 5:
        # Marcar operaciones a horas inusuales como sospechosas, pero no bloquearlas por completo, solo marcarlas
        return True, f"Transaction performed at unusual hours ({current_hour:02d}:00)"
        
    return False, ""

def generate_valid_card(prefix: str = "400012") -> str:
    """
    Genera un número de tarjeta válido de 16 dígitos que cumple con el algoritmo de Luhn.
    """
    import random
    # Prefijo de 6 dígitos + 9 dígitos aleatorios = 15 dígitos
    while True:
        middle = "".join(str(random.randint(0, 9)) for _ in range(9))
        candidate = prefix + middle
        # Encontrar el dígito de verificación (0-9)
        for check_digit in range(10):
            full_card = candidate + str(check_digit)
            if validate_luhn(full_card):
                return full_card

