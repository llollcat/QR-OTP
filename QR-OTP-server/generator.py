import hashlib
import io
import json
import secrets
import struct
import uuid
import qrcode
import hmac

from pathlib import Path


MAX_ATTEMPTS = 3
CONFIG_NAME = '.qrpam.conf'
config_path = str(Path.home()) + '//' + CONFIG_NAME


def generate_config() -> dict:
    data = dict()
    data['uuid'] = str(uuid.uuid4().hex)
    data['secret'] = str(secrets.token_bytes().hex())
    return data


def make_console_qr(data):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L)
    qr.add_data(data)
    f = io.StringIO()
    qr.print_ascii(out=f)
    f.seek(0)
    return f.read()


def save_config_to_file(config: dict, filename="auth.conf"):
    with open(filename, "w") as f:
        json_data = json.dumps(config)
        f.write(json_data)


def load_config_from_file(filename="auth.conf") -> dict:
    with open(filename, "r") as f:
        return json.loads(f.read())


def get_otp(secret: bytes, seed: bytes):

    hmac_digest = hmac.new(secret, seed, hashlib.sha1).digest()

    offset = hmac_digest[-1] & 0x0F

    # Извлекаем 4 байта и преобразуем в беззнаковое целое
    code = struct.unpack(">I", hmac_digest[offset:offset + 4])[0]

    # Применяем маску 0x7FFFFFFF (важно для соответствия с RFC)
    code &= 0x7FFFFFFF

    # Оставляем последние 6 цифр
    return code % 10 ** 6

def main():
    option = input('Generate new config for current user?\n"Y" - yes, "N" - no\n').strip().lower()
    if option == 'y' or option == 'yes':
        conf = generate_config()

        qr_str = make_console_qr(json.dumps(conf))
        print(qr_str)
        input("Press any key to continue\n")
        while True:
            rand_num = secrets.token_bytes().hex()

            print(make_console_qr(json.dumps({'uuid': conf["uuid"], 'verification': str(rand_num)})))

            passwd = get_otp(bytes.fromhex(conf["secret"]), bytes.fromhex(rand_num))
            if str(input("Input OTP from app\n")).strip() == str(passwd):
                save_config_to_file(conf, config_path)
                print(f"Successful, saved at {config_path}")
                break
            else:
                print("Error, try again")

    print("Goodbye")


if __name__ == '__main__':
    main()

