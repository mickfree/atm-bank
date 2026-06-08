import sys
from atm.atm_engine import ATMEngine

def print_separator():
    print("=" * 60)

def print_header(title: str):
    print_separator()
    print(f"{title.center(60)}")
    print_separator()

def safe_input(prompt: str) -> str:
    """
    Lee la entrada del teclado y captura KeyboardInterrupt o EOFError
    para prevenir caídas del programa por interrupción del usuario.
    """
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        print("\n\nSesión interrumpida por el usuario. Volviendo al estado seguro...")
        return "INTERRUPTED"

def get_numeric_amount(prompt: str) -> float | None:
    """
    Solicita al usuario un monto monetario, capturando excepciones para entradas no numéricas inválidas.
    """
    user_str = safe_input(prompt)
    if user_str == "INTERRUPTED":
        return None
        
    try:
        amount = float(user_str)
        if amount <= 0:
            print("Error: El monto debe ser mayor que cero.")
            return None
        return amount
    except ValueError:
        print("Error: Entrada inválida. Por favor ingrese un número válido (ej. 100.50).")
        return None

def main_menu(engine: ATMEngine):
    while True:
        print_header("BIENVENIDO AL CAJERO AUTOMÁTICO SEGURO")
        print("1. Iniciar sesión")
        print("2. Crear cuenta nueva")
        print("3. Salir")
        print_separator()
        
        choice = safe_input("Por favor elija una opción (1-3): ")
        if choice == "INTERRUPTED":
            print("Saliendo de la aplicación de forma segura...")
            break
            
        if choice == "1":
            login_flow(engine)
        elif choice == "2":
            create_account_flow(engine)
        elif choice == "3":
            print("Gracias por usar el Cajero Automático Seguro. ¡Adiós!")
            break
        else:
            print("Opción inválida. Por favor elija un número entre 1 y 3.")
        print()

def login_flow(engine: ATMEngine):
    print_header("INICIAR SESIÓN EN EL CAJERO")
    card_number = safe_input("Ingrese su número de tarjeta de 16 dígitos: ")
    if card_number == "INTERRUPTED":
        return
        
    pin = safe_input("Ingrese su PIN de 4 dígitos: ")
    if pin == "INTERRUPTED":
        return
        
    if not card_number or not pin:
        print("Error: El número de tarjeta y el PIN no pueden estar vacíos.")
        return

    success, message = engine.authenticate(card_number, pin)
    print(message)
    
    if success:
        account_dashboard(engine)

def create_account_flow(engine: ATMEngine):
    print_header("CREAR CUENTA NUEVA")
    owner = safe_input("Ingrese el nombre del titular de la cuenta: ")
    if owner == "INTERRUPTED" or not owner:
        print("Creación de cuenta cancelada.")
        return
        
    pin = safe_input("Establezca un PIN de 4 dígitos: ")
    if pin == "INTERRUPTED" or len(pin) != 4 or not pin.isdigit():
        print("Error: El PIN debe ser de exactamente 4 dígitos. Creación de cuenta cancelada.")
        return
        
    initial_deposit = get_numeric_amount("Ingrese el monto del depósito inicial (opcional, presione Enter para 0): ")
    if initial_deposit is None:
        initial_deposit = 0.0
        
    success, message, card_number = engine.create_account(owner, pin, initial_deposit)
    print(message)
    if success:
        print_separator()
        print(f"  NÚMERO DE TARJETA: {card_number}")
        print("  ¡Por favor anote esto! Lo necesitará para iniciar sesión.")
        print_separator()


def account_dashboard(engine: ATMEngine):
    while engine.current_account is not None:
        acc = engine.current_account
        print_header(f"PANEL DE CONTROL DE LA CUENTA: {acc.owner}")
        print(f"1. Consultar saldo")
        print(f"2. Depositar efectivo")
        print(f"3. Retirar efectivo")
        print(f"4. Ver historial de transacciones")
        print(f"5. Cerrar sesión")
        print_separator()
        
        choice = safe_input("Por favor elija una opción (1-5): ")
        if choice == "INTERRUPTED" or choice == "5":
            engine.logout()
            print("Sesión cerrada exitosamente.")
            break
            
        if choice == "1":
            print_header("CONSULTA DE SALDO")
            print(f"Saldo disponible actual: ${acc.balance:.2f}")
            
        elif choice == "2":
            print_header("DEPOSITAR EFECTIVO")
            amount = get_numeric_amount("Ingrese el monto a depositar: ")
            if amount is not None:
                success, message = engine.deposit(amount)
                print(message)
                
        elif choice == "3":
            print_header("RETIRAR EFECTIVO")
            amount = get_numeric_amount("Ingrese el monto a retirar: ")
            if amount is not None:
                success, message = engine.withdraw(amount)
                print(message)
                
        elif choice == "4":
            print_header("HISTORIAL DE TRANSACCIONES")
            history = engine.get_transaction_history()
            if not history:
                print("No se encontraron transacciones para esta cuenta.")
            else:
                print(f"{'FECHA Y HORA':<20} | {'TIPO':<10} | {'MONTO':<10} | {'ESTADO':<7} | {'DETALLES'}")
                print("-" * 80)
                for tx in history:
                    status = "EXITOSO" if tx["success"] else "FALLIDO"
                    print(f"{tx['date']:<20} | {tx['type']:<10} | ${tx['amount']:<9.2f} | {status:<7} | {tx['detail']}")
        else:
            print("Opción inválida. Por favor elija un número entre 1 and 5.")
        print()

if __name__ == "__main__":
    # Crear motor con límite de retiro diario de $5000.00
    engine = ATMEngine(daily_withdrawal_limit=5000.0)
    
    try:
        main_menu(engine)
    except Exception as e:
        # Manejador de fallos global para que la app NUNCA se caiga bajo errores generales de Python
        print(f"\n[ERROR CRÍTICO] Ocurrió un error del sistema: {e}")
        print("Guardando el estado actual y apagando de forma segura...")
        engine.save_all_accounts()
        sys.exit(1)