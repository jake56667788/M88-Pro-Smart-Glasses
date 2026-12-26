import asyncio
from ftplib import FTP
from bleak import BleakClient, BleakScanner

BASE = "0000{}-0000-1000-8000-00805f9b34fb"
FORBIDDEN_SERVICE = "fef5"
IP = "192.168.48.1"
FTP_USER = "bk7258"
FTP_PASS = "123456"


def assert_safe_uuid(uuid_or_short: str) -> None:
    if FORBIDDEN_SERVICE in uuid_or_short.lower():
        raise RuntimeError("Refusing to touch OTA/DFU service 0xFEF5.")


async def main():
    dev = await BleakScanner.find_device_by_filter(
        lambda d, ad: "m88 pro" in (d.name or "").lower(), timeout=15
    )
    if not dev:
        print("M88 Pro not found")
        return

    async with BleakClient(dev) as c:
        for svc in c.services:
            if FORBIDDEN_SERVICE in svc.uuid.lower():
                continue

        def got(name):
            return lambda _, data: print(name, data.hex(" "))

        for name in ("33f4", "33f6"):
            assert_safe_uuid(name)
            await c.start_notify(BASE.format(name), got(name))
        await asyncio.sleep(8)

        print(">>> opening glasses hotspot")
        assert_safe_uuid("33f3")
        cmd = bytes([0x54, 0x13, 0x01]) + bytes(17)
        await c.write_gatt_char(BASE.format("33f3"), cmd, response=True)

        await asyncio.to_thread(
            input, "Connect Wi-Fi to M88 Pro-B69E, then press Enter\n"
        )

    f = FTP()
    try:
        f.connect(IP, 21, timeout=6)
        f.login(FTP_USER, FTP_PASS)
        print("LOGIN OK:", FTP_USER)
        print(f.nlst())
        f.quit()
    except Exception as e:
        print("FTP failed:", e)
    finally:
        try:
            f.close()
        except Exception:
            pass


asyncio.run(main())
