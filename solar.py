
#!/usr/bin/python3

import serial
import json

# Konfiguracja portu RS485
PORT = '/dev/serial/by-id/usb-1a86_USB2.0-Serial-if00-port0'
BAUDRATE = 9600
TIMEOUT = 2

# Numery odczytywanych parametrów
SENSORS = {
    "panel": 1,
    "dol": 2,
    "gora": 3,
    "pompa": 4,
    "moc_chwilowa": 5,
    "energy_day": 6
}

# Protokół komunikacji Solarcomp 951
ZNAK_ODCZYT = bytearray(b'\x01\x01\x02\x03\x0a\x0b\x0c')
DATA_TEMPLATE = bytearray(b'\x81\x54\x01\x5A\x78\x78\x01\x78\x78\x78\x23')


def read_sensor(ser, sensor_idx, dzielnik=1, mnoznik=1):
    # Przygotowanie zapytania
    data = DATA_TEMPLATE[:]
    data[6] = ZNAK_ODCZYT[sensor_idx]

    # Wysłanie zapytania
    ser.write(data)
    ser.flush()

    # Odczyt odpowiedzi
    resp = ser.read(11)

    # Sprawdzenie poprawności długości odpowiedzi
    if len(resp) != 11:
        raise TimeoutError(
            f"Brak pełnej odpowiedzi RS485: "
            f"parametr {sensor_idx}, odebrano {len(resp)} bajtów"
        )

    # Przeliczenie odebranej wartości
    numer1 = resp[8]
    numer2 = resp[9]

    wartosc = float(f"{numer1}{numer2:02d}")

    return wartosc / dzielnik * mnoznik


def main():
    with serial.Serial(
        port=PORT,
        baudrate=BAUDRATE,
        parity=serial.PARITY_NONE,
        stopbits=serial.STOPBITS_ONE,
        bytesize=serial.EIGHTBITS,
        timeout=TIMEOUT,
        write_timeout=TIMEOUT
    ) as ser:

        data = {
            "panel": read_sensor(ser, SENSORS["panel"], dzielnik=10),
            "dol": read_sensor(ser, SENSORS["dol"], dzielnik=10),
            "gora": read_sensor(ser, SENSORS["gora"], dzielnik=10),
            "pompa": read_sensor(ser, SENSORS["pompa"]),
            "moctera": read_sensor(ser, SENSORS["moc_chwilowa"], mnoznik=100),
            "energyday": read_sensor(ser, SENSORS["energy_day"])
        }

        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
