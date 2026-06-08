from .security import hash_pin, validate_luhn, detect_suspicious_activity, generate_valid_card
from .storage import load_accounts, save_accounts
from .models import Account, Transaction
from .logger import log_event

class ATMEngine:
    """
    Controlador principal para las operaciones del cajero automático y la gestión del estado.
    daily_withdrawal_limit: limite diario de retiro
    """
    def __init__(self, daily_withdrawal_limit: float = 5000.0):
        self.daily_withdrawal_limit = daily_withdrawal_limit
        self.accounts = {}
        self.current_account = None
        self.load_all_accounts()

    def load_all_accounts(self) -> None:
        """
        Carga todas las cuentas desde el almacenamiento persistente en objetos Account.
        """
        raw_data = load_accounts()
        self.accounts = {
            card_num: Account.from_dict(card_num, acc_data)
            for card_num, acc_data in raw_data.items()
        }

    def save_all_accounts(self) -> None:
        """
        Guarda todos los objetos Account de regreso en el almacenamiento persistente.
        """
        raw_data = {
            card_num: acc.to_dict()
            for card_num, acc in self.accounts.items()
        }
        save_accounts(raw_data)

    def create_account(self, owner: str, pin: str, initial_deposit: float = 0.0) -> tuple[bool, str, str]:
        """
        Registra una nueva cuenta bancaria con un número de tarjeta generado que pasa el algoritmo de Luhn.
        Retorna (success, message, card_number)
        """
        if not owner.strip():
            return False, "Owner name cannot be empty.", ""
        if len(pin) != 4 or not pin.isdigit():
            return False, "PIN must be exactly 4 digits.", ""
        if initial_deposit < 0:
            return False, "Initial deposit cannot be negative.", ""

        # Generar un número de tarjeta único y válido
        card_number = generate_valid_card()
        while card_number in self.accounts:
            card_number = generate_valid_card()

        # Crear un nuevo objeto Account
        new_acc = Account(
            card_number=card_number,
            pin_hash=hash_pin(pin),
            owner=owner.strip()
        )
        
        if initial_deposit > 0:
            new_acc.deposit(initial_deposit, "Initial account setup deposit")

        self.accounts[card_number] = new_acc
        self.save_all_accounts()

        log_event("ACCOUNT_CREATION", card_number, f"Account created for {owner} with initial deposit of ${initial_deposit:.2f}")
        return True, f"Account successfully created for {owner}.", card_number

    def authenticate(self, card_number: str, pin: str) -> tuple[bool, str]:
        """
        Autentica a un usuario mediante su número de tarjeta y PIN.
        Retorna (success, message)
        """
        # Limpiar espacios
        card_number = card_number.replace(" ", "").replace("-", "")

        # 1. Validación
        if not validate_luhn(card_number):
            log_event("SECURITY_AUDIT", card_number, "Luhn algorithm check failed on login attempt")
            return False, "Invalid card number format (Luhn validation failed)."

        self.load_all_accounts()

        # 2. Existencia de cuenta
        if card_number not in self.accounts:
            log_event("AUTH_FAILURE", card_number, "Login attempted on non-existent card")
            return False, "Invalid card number or PIN."

        account = self.accounts[card_number]

        # 3. Verificación de estado de bloqueo
        if account.is_blocked:
            log_event("SECURITY_AUDIT", card_number, "Login attempted on a BLOCKED account")
            return False, "This card has been blocked. Please contact customer service."

        # 4. Verificación de PIN
        hashed_input_pin = hash_pin(pin)
        if hashed_input_pin == account.pin_hash:
            account.reset_failed_attempts()
            self.current_account = account
            self.save_all_accounts()
            log_event("AUTH_SUCCESS", card_number, f"User '{account.owner}' successfully logged in")
            return True, f"Welcome back, {account.owner}!"
        else:
            attempts = account.add_failed_attempt()
            self.save_all_accounts()
            log_event("AUTH_FAILURE", card_number, f"Incorrect PIN entered (Attempt {attempts}/3)")
            
            if account.is_blocked:
                log_event("SECURITY_AUDIT", card_number, "Account BLOCKED due to 3 consecutive failed PIN attempts")
                return False, "Incorrect PIN. Your card has been BLOCKED due to 3 consecutive failed attempts."
            
            return False, f"Incorrect PIN. Attempts remaining: {3 - attempts}."

    def logout(self) -> None:
        """
        Cierra la sesión activa actual.
        """
        if self.current_account:
            card_num = self.current_account.card_number
            owner = self.current_account.owner
            self.current_account = None
            log_event("AUTH_LOGOUT", card_num, f"User '{owner}' logged out")

    def deposit(self, amount: float) -> tuple[bool, str]:
        """
        Deposita la cantidad especificada en la cuenta que inició sesión.
        Verifica si hay actividad sospechosa.
        """
        if not self.current_account:
            return False, "No active session."

        if amount <= 0:
            return False, "Deposit amount must be greater than zero."

        card_num = self.current_account.card_number

        # Verificar si hay actividad sospechosa
        is_suspicious, reason = detect_suspicious_activity(amount, "DEPOSIT")
        if is_suspicious:
            log_event("SUSPICIOUS_ACTIVITY", card_num, reason)

        # Realizar el depósito
        tx = self.current_account.deposit(amount, f"Deposit: ${amount:.2f}")
        self.save_all_accounts()

        if tx.success:
            log_event("DEPOSIT_SUCCESS", card_num, f"Deposited ${amount:.2f}. New balance: ${self.current_account.balance:.2f}")
            warning_msg = f" (Warning: Flagged as suspicious activity: {reason})" if is_suspicious else ""
            return True, f"Deposit of ${amount:.2f} completed successfully.{warning_msg}"
        else:
            log_event("DEPOSIT_FAILURE", card_num, f"Failed deposit: {tx.detail}")
            return False, tx.detail

    def withdraw(self, amount: float) -> tuple[bool, str]:
        """
        Retira la cantidad especificada de la cuenta que inició sesión.
        """
        if not self.current_account:
            return False, "No active session."

        if amount <= 0:
            return False, "Withdrawal amount must be greater than zero."

        card_num = self.current_account.card_number

        # Verificar si hay actividad sospechosa
        is_suspicious, reason = detect_suspicious_activity(amount, "WITHDRAWAL")
        if is_suspicious:
            log_event("SUSPICIOUS_ACTIVITY", card_num, reason)

        # Realizar el retiro (aplica verificación de saldo y límite diario)
        tx = self.current_account.withdraw(amount, self.daily_withdrawal_limit, f"Withdrawal: ${amount:.2f}")
        self.save_all_accounts()

        if tx.success:
            log_event("WITHDRAWAL_SUCCESS", card_num, f"Withdrew ${amount:.2f}. New balance: ${self.current_account.balance:.2f}")
            warning_msg = f" (Warning: Flagged as suspicious activity: {reason})" if is_suspicious else ""
            return True, f"Withdrawal of ${amount:.2f} completed successfully.{warning_msg}"
        else:
            log_event("WITHDRAWAL_FAILURE", card_num, f"Failed withdrawal: {tx.detail}")
            return False, tx.detail

    def get_transaction_history(self) -> list[dict]:
        """
        Retorna el historial de transacciones para la cuenta con sesión iniciada.
        """
        if not self.current_account:
            return []
        return [tx.to_dict() for tx in self.current_account.history]
