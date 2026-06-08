from datetime import datetime

class Transaction:
    """
    Representa una transacción de cajero automático.
    """
    def __init__(self, tx_type: str, amount: float, success: bool, detail: str, date_str: str = None):
        self.date = date_str if date_str else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.type = tx_type.upper()
        self.amount = float(amount)
        self.success = bool(success)
        self.detail = detail

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "type": self.type,
            "amount": self.amount,
            "success": self.success,
            "detail": self.detail
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(
            tx_type=data.get("type", "UNKNOWN"),
            amount=data.get("amount", 0.0),
            success=data.get("success", False),
            detail=data.get("detail", ""),
            date_str=data.get("date")
        )


class Account:
    """
    Representa la cuenta bancaria de un cliente.
    """
    def __init__(self, card_number: str, pin_hash: str, owner: str, balance: float = 0.0,
                 is_blocked: bool = False, failed_attempts: int = 0, daily_withdrawals: dict = None,
                 history: list = None):
        self.card_number = card_number
        self.pin_hash = pin_hash
        self.owner = owner
        self._balance = float(balance)
        self.is_blocked = bool(is_blocked)
        self.failed_attempts = int(failed_attempts)
        
        # Estructura: {"date": "AAAA-MM-DD", "total_amount": 0.0}
        self.daily_withdrawals = daily_withdrawals if daily_withdrawals else {"date": "", "total_amount": 0.0}
        
        # Lista de objetos Transaction
        self.history = []
        if history:
            for tx_data in history:
                self.history.append(Transaction.from_dict(tx_data))

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float, detail: str = "Deposit") -> Transaction:
        """
        Deposita dinero en la cuenta.
        """
        if amount <= 0:
            tx = Transaction("DEPOSIT", amount, False, f"Invalid deposit amount: {amount}")
            self.history.append(tx)
            return tx
            
        self._balance += amount
        tx = Transaction("DEPOSIT", amount, True, detail)
        self.history.append(tx)
        return tx

    def check_daily_limit(self, amount: float, daily_limit: float) -> tuple[bool, float]:
        """
        Verifica si el retiro excede el límite diario.
        Retorna (permitido, total_retirado_hoy)
        """
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        # Restablecer el límite si la fecha cambió
        if self.daily_withdrawals.get("date") != today_str:
            self.daily_withdrawals = {"date": today_str, "total_amount": 0.0}
            
        current_today = self.daily_withdrawals["total_amount"]
        if current_today + amount > daily_limit:
            return False, current_today
            
        return True, current_today

    def withdraw(self, amount: float, daily_limit: float, detail: str = "Withdrawal") -> Transaction:
        """
        Intenta retirar dinero, aplicando verificaciones de saldo y límites diarios.
        """
        if amount <= 0:
            tx = Transaction("WITHDRAWAL", amount, False, "Invalid withdrawal amount")
            self.history.append(tx)
            return tx

        if amount > self._balance:
            tx = Transaction("WITHDRAWAL", amount, False, "Insufficient balance")
            self.history.append(tx)
            return tx

        limit_ok, current_today = self.check_daily_limit(amount, daily_limit)
        if not limit_ok:
            tx = Transaction("WITHDRAWAL", amount, False, f"Exceeds daily withdrawal limit of ${daily_limit:.2f} (withdrawn today: ${current_today:.2f})")
            self.history.append(tx)
            return tx

        # Ejecutar retiro
        self._balance -= amount
        self.daily_withdrawals["total_amount"] += amount
        tx = Transaction("WITHDRAWAL", amount, True, detail)
        self.history.append(tx)
        return tx

    def add_failed_attempt(self) -> int:
        self.failed_attempts += 1
        if self.failed_attempts >= 3:
            self.is_blocked = True
        return self.failed_attempts

    def reset_failed_attempts(self) -> None:
        self.failed_attempts = 0

    def block(self) -> None:
        self.is_blocked = True

    def to_dict(self) -> dict:
        return {
            "pin_hash": self.pin_hash,
            "owner": self.owner,
            "balance": self._balance,
            "is_blocked": self.is_blocked,
            "failed_attempts": self.failed_attempts,
            "daily_withdrawals": self.daily_withdrawals,
            "history": [tx.to_dict() for tx in self.history]
        }

    @classmethod
    def from_dict(cls, card_number: str, data: dict) -> "Account":
        return cls(
            card_number=card_number,
            pin_hash=data.get("pin_hash"),
            owner=data.get("owner"),
            balance=data.get("balance", 0.0),
            is_blocked=data.get("is_blocked", False),
            failed_attempts=data.get("failed_attempts", 0),
            daily_withdrawals=data.get("daily_withdrawals"),
            history=data.get("history", [])
        )
