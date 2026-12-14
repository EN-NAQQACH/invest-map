"""Initialisation locale par le propriétaire déjà connecté à la CLI Supabase."""
import json
import subprocess
import sys
from getpass import getpass

from sqlalchemy import text

from app.config import settings
from app.database import engine
from app.services.supabase import request


def main():
    check_only = "--check" in sys.argv
    if not settings.INVESTMAP_SUPABASE or (not check_only and not sys.stdin.isatty()):
        raise SystemExit("Utilisez un terminal interactif avec la configuration Supabase.")
    owner = json.loads(subprocess.check_output([sys.argv[1], "whoami", "--output-format", "json"]))
    with engine.connect() as conn:
        profile = conn.execute(text(
            "SELECT email, auth_id FROM investmap.users WHERE role='admin' AND auth_id IS NOT NULL"
        )).mappings().one()
    path = f"/auth/v1/admin/users/{profile['auth_id']}"
    result = request("GET", path, admin=True)
    if not result.is_success:
        raise SystemExit("Impossible de vérifier le compte Supabase Auth.")
    identity = result.json()
    if not (owner["email"].lower() == identity["email"].lower() == profile["email"].lower()):
        raise SystemExit("La session CLI ne correspond pas à l’administrateur associé.")
    if identity.get("email_confirmed_at") or identity.get("last_sign_in_at"):
        raise SystemExit("Compte déjà activé. Utilisez la connexion habituelle.")
    if check_only:
        print("L’identité CLI correspond au compte administrateur en attente d’activation.")
        return
    print("Activation du compte InvestMap associé au propriétaire connecté à la CLI.")
    password = getpass("Nouveau mot de passe InvestMap (12 caractères minimum) : ")
    if len(password) < 12 or password != getpass("Confirmer le mot de passe : "):
        raise SystemExit("Mot de passe trop court ou confirmation incorrecte.")
    result = request("PUT", path, admin=True, json={"password": password, "email_confirm": True})
    if not result.is_success or not result.json().get("email_confirmed_at"):
        raise SystemExit("Activation refusée. Vérifiez les exigences de mot de passe de Supabase Auth.")
    print("Compte activé. Connectez-vous avec votre adresse Supabase et ce mot de passe InvestMap.")


if __name__ == "__main__":
    main()
