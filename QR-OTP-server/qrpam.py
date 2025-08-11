import hashlib
import io
import struct
import uuid
import qrcode
import hmac
import json
import secrets


MAX_ATTEMPTS = 3
CONFIG_NAME = '.qrpam.conf'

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


def pam_sm_authenticate(pamHandle, flags, argv):
    try:
        user = pamHandle.get_user(None)
    except pamHandle.exception as e:
        return e.pam_result

    if user is None:
        pamHandle.conversation(pamHandle.Message(pamHandle.PAM_ERROR_MSG, 'User not found.\nAuthentication aborted.'))
        return pamHandle.PAM_ABORT

    conf = load_config_from_file(f'/home/{user}/{CONFIG_NAME}')
    rand_num = secrets.token_bytes().hex()

    msg = make_console_qr(json.dumps({'uuid': conf["uuid"], 'verification': str(rand_num)}))
    pamHandle.conversation(pamHandle.Message(pamHandle.PAM_PROMPT_ECHO_OFF, msg))

    passwd = get_otp(bytes.fromhex(conf["secret"]), bytes.fromhex(rand_num))

    for attempt in range(MAX_ATTEMPTS):
        response = pamHandle.conversation(pamHandle.Message(pamHandle.PAM_PROMPT_ECHO_OFF, 'OTP: '))

        if str(response.resp) == str(passwd):
            return pamHandle.PAM_SUCCESS
        else:
            if attempt < MAX_ATTEMPTS:
                pamHandle.conversation(
                    pamHandle.Message(pamHandle.PAM_ERROR_MSG, 'Permission denied, please try again.'))

    msg = pamHandle.Message(pamHandle.PAM_ERROR_MSG, '3 incorrect OTP attempts.')
    pamHandle.conversation(msg)
    return pamHandle.PAM_AUTH_ERR


def pam_sm_setcred(pamh, flags, argv):
    return pamh.PAM_SUCCESS


def pam_sm_acct_mgmt(pamh, flags, argv):
    return pamh.PAM_SUCCESS


def pam_sm_open_session(pamh, flags, argv):
    return pamh.PAM_SUCCESS


def pam_sm_close_session(pamh, flags, argv):
    return pamh.PAM_SUCCESS


def pam_sm_chauthtok(pamh, flags, argv):
    return pamh.PAM_SUCCESS
