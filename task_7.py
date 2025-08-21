from __future__ import annotations
import usb.core
import usb.util
from usb.core import USBError

def get_str(dev, idx):
    if not idx:
        return ""
    try:
        return usb.util.get_string(dev, idx) or ""
    except USBError:
        return ""
    except Exception:
        return ""

def hex4(n):
    try:
        return f"0x{int(n):04x}"
    except Exception:
        return "—"

def main():
    devices = list(usb.core.find(find_all=True))
    if not devices:
        print("Устройств не найдено. Убедитесь, что установлена библиотека libusb и есть права доступа.")
        return

    print(f"Найдено устройств: {len(devices)}\n")
    print(f"{'Bus':>3} {'Addr':>4} {'Ports':>10} {'VID:PID':>11}  {'Manufacturer':<20}  {'Product':<25}  {'Serial':<15}")
    print("-"*95)

    for dev in devices:
        bus   = getattr(dev, "bus", None)
        addr  = getattr(dev, "address", None)
        ports = getattr(dev, "port_numbers", None) or getattr(dev, "port_number", None)
        if isinstance(ports, (list, tuple)):
            ports_str = ".".join(str(p) for p in ports)
        else:
            ports_str = str(ports) if ports not in (None, 0) else ""

        man  = get_str(dev, dev.iManufacturer)
        prod = get_str(dev, dev.iProduct)
        sn   = get_str(dev, dev.iSerialNumber)

        print(f"{bus if bus is not None else '—':>3} "
              f"{addr if addr is not None else '—':>4} "
              f"{ports_str:>10} "
              f"{hex4(dev.idVendor)}:{hex4(dev.idProduct)}  "
              f"{man[:20]:<20}  {prod[:25]:<25}  {sn[:15]:<15}")

if __name__ == "__main__":
    main()