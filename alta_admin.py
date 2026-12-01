"""Genera el INSERT inicial para que lo ejecute quien administra MySQL."""
from getpass import getpass
from security.claves import codificar


if __name__ == "__main__":
    clave = getpass("Elige la contraseña de admin_atenea: ")
    if not clave.strip() or clave != getpass("Confirma la contraseña: "):
        raise SystemExit("Contraseña vacía o las dos entradas son distintas.")
    print("INSERT INTO usuarios (username,password_hash,rol,activo) "
          f"VALUES ('admin_atenea','{codificar(clave)}','admin',1);")
