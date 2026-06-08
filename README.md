# Cajero Automático Seguro (Terminal)

Este es un sistema de cajero automático (ATM) seguro basado en consola, desarrollado en Python. Implementa validaciones criptográficas, algoritmos de validación estándar de la industria financiera (como el Algoritmo de Luhn) y detección automatizada de actividades sospechosas.

## Estructura del Proyecto

El proyecto está organizado de la siguiente manera:

*   `main.py`: Punto de entrada de la aplicación de consola. Maneja los menús principales e interactivos del usuario.
*   `test_atm.py`: Suite de pruebas unitarias para validar las funcionalidades clave del cajero.
*   `accounts.json`: Base de datos local y persistente (en formato JSON) donde se almacenan las cuentas, balances, hashes de PIN e historial de transacciones.
*   `seguridad_atm.log`: Registro de eventos de seguridad (auditorías, bloqueos, transacciones sospechosas).
*   `atm/`: Paquete que contiene la lógica interna del sistema:
    *   `__init__.py`: Inicializador del paquete ATM.
    *   `atm_engine.py`: Controlador y motor principal de operaciones (autenticación, retiros, depósitos).
    *   `models.py`: Modelos de datos para `Account` (Cuenta) y `Transaction` (Transacción).
    *   `security.py`: Funciones de seguridad (algoritmo de Luhn, hashing SHA-256 de PINs, detección de fraudes).
    *   `storage.py`: Capa de persistencia para cargar y guardar las cuentas en `accounts.json`.

---

## Funcionalidades Principales

### 1. Gestión de Cuentas y Seguridad de Acceso
*   **Creación de Cuentas:** Permite registrar un nuevo titular de cuenta. Genera un número de tarjeta de 16 dígitos único que cumple con el **Algoritmo de Luhn**.
*   **Hashing de PIN:** El PIN de 4 dígitos del usuario nunca se guarda en texto plano; se cifra usando el algoritmo criptográfico **SHA-256** antes de almacenarse en `accounts.json`.
*   **Validación de Formato Luhn:** Al iniciar sesión, el sistema valida la estructura del número de tarjeta usando Luhn antes de verificar la base de datos.
*   **Bloqueo de Cuenta:** Si un usuario introduce un PIN incorrecto 3 veces consecutivas, el estado de la cuenta cambia a `is_blocked = True` de manera persistente, impidiendo futuros accesos.

### 2. Operaciones Financieras
*   **Consulta de Saldo:** Muestra el balance disponible actual de la cuenta autenticada.
*   **Depósito de Efectivo:** Incrementa el saldo disponible y genera un registro de transacción exitoso.
*   **Retiro de Efectivo:** Permite retirar dinero siempre y cuando:
    1.  La cuenta tenga saldo suficiente.
    2.  No exceda el **límite de retiro diario** configurado (por defecto, $5000.00).

### 3. Detección de Actividad Sospechosa y Auditoría
El sistema analiza automáticamente cada transacción en tiempo real:
*   **Retiros de alto valor:** Montos mayores a $2000.00 en un solo retiro.
*   **Depósitos de alto valor:** Montos mayores a $10000.00 en un solo depósito.
*   **Horarios inusuales:** Operaciones realizadas durante altas horas de la noche o la madrugada (entre las 23:00 y las 05:00).
*   **Registro de Auditoría:** Todas las actividades críticas (inicios de sesión exitosos/fallidos, bloqueos, retiros, y actividades marcadas como sospechosas) se guardan en el archivo `seguridad_atm.log`.

---

## Cómo Ejecutar el Proyecto

### Requisitos
*   Python 3.10 o superior.

### Iniciar la Aplicación
Ejecuta el archivo principal desde tu terminal:
```bash
python main.py
```