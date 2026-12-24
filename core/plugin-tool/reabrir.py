import os
import sys


def reabrir_processo():
    try:
        os.execv(sys.executable, [sys.executable] + list(sys.argv))
    except OSError:
        return False
    return True
