import hashlib
import hmac
import secrets


def codificar(clave):
    sal = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), 600000)
    return f"pbkdf2-v1:{sal}:{digest.hex()}"


def coincide(clave, guardado):
    if len(guardado) == 64:
        anterior = hashlib.sha256(clave.strip().encode()).hexdigest()
        return hmac.compare_digest(anterior, guardado)
    try:
        version, sal, esperado = guardado.split(":")
        if version != "pbkdf2-v1":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), 600000)
        return hmac.compare_digest(digest.hex(), esperado)
    except (TypeError, ValueError):
        return False
