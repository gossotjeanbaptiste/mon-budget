import jwt
import time


def jeton(app_id, cle):
    maintenant = int(time.time())
    return jwt.encode({"iss": "enablebanking.com", "aud": "api.enablebanking.com", "iat": maintenant, "exp": maintenant + 3600},
                      cle, algorithm="RS256", headers={"kid": app_id})
