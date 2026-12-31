#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Planning PDF
------------
Lit un ou plusieurs « Bulletins de commande » (PDF sous forme de tableau
Date / Utilisation / Composition) et remplit un planning mensuel.

Fonctionne sous Windows, macOS et Linux.
Dépendances : pdfplumber, Pillow (voir requirements.txt) - Tkinter est fourni avec Python.
"""

import calendar
import datetime as dt
import io
import json
import os
import math
import re
import sys
import urllib.parse
import tempfile
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

# dossier du programme (à côté de l'exe si version .exe)
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
#  Règles communes au programme PC et à la version mobile : regles.json
#  (couleurs, codes de repos, thèmes)
# ---------------------------------------------------------------------------
# icône des fenêtres (calendrier + train), PNG 32 et 64 px en base64 (même dessin que icone.ico)
ICONE_32 = (
    "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAGX0lEQVR42r2Xa4xVVxXHf2vvfc69d6YDzEyHefAUppagRRCo"
    "WqOpVK0JxqaYMY3URyLapEajX0xMEyeURhM/tSQYY2gT0qrEprFa64tog01sTUupjWBFKQwwdGaYBzBzZ+495+y9/HDPvHjO"
    "1OBOdnLPuWfv9d9r/dd/rQ2zRrfhho/ZNmT2HzsDdNn2zaXPIHwyaFghilVU3okpQVRFvMGcVtEDfaWeZzl4MJu2NQWg9qJl"
    "/f3vc7HdK8ZuAkE1TG8mAqrodY0CIqjqjLW1Q4eQvk6afLXv8P5XJ20K3d2GnTvD4o2fv80Y9xcxdpFmSTa5Vb4fmQ9Ya5gL"
    "An/5twqKuNgR/CjB3/n2oZ++RleXFeg2Gze+bXspvyouXqc+SUGiafSQZZ76uhLjlSpGrh2NEJS6ugLl8gTOWXQWYE3FxlHw"
    "yZvFereh5+DKxMDOcJbxrSYqrMtPHgEYwIlQqaSsXt7OH57cxWfvvoOx8gTWGCR3z+S0xjBWnuDTd93OgScfYc3qZUxUEpwI"
    "06yTSLMks664plIO98DOYHL/bAXRSUoIUEEoi2Uiy2hta6a9eSErlrVSDUomQsrsmYlQCcqKpa20Ny+kra2Z8cxTFksFmcF2"
    "oUYm3QrgagB0mWoQQExufJWmfN0PsSC7wM3+PGeD4eO+TKfvw/kJ1PtLQm9J/XlWhDHOBMM3/Hnuy/oYCxP8SBs4JjEllACi"
    "qiLCsikAzPBSAGKUh8MQG0m4aD3FwT5IKtSf66eJKmgFZmRIbaEBEqKBPjSp8K7BfjpsRoMv00HCl2wbfkbeq9ZsuktTKEFY"
    "QsZSPINYtK6O6olTFLfvIBm5QGhYACog9nIGNizA/PEF4ldeo3JuCOrqqSh04GnTjJMSUbgkjdyVmKyqZNWEiJCjFio9ZxDn"
    "uE4SoAqVi6NIFEGaIkAKaFFnyd7VAaiCc8QrlxEJmHydiABKCEoI4YrGjTEYU8uLSSHKn2DIQqbXAWAETVLs4haW/uwHlIoF"
    "vPeI1FgcghLHDhvZK2tAGqgmKcYImp/FGCHNMtz2h9CTZ6EQXz8EQM3dztWM59JaKll6+0d46pd/ZmBwBGtrQLwP3Ny0kO33"
    "bmF5exOVxOfSDWKEa0XNXTOYoTYDgchZ3jrVz9Yvf4++4TFaWprxWS0VrbMMDg7zxP7f8/y+h1m9vI0k9dPJFfQdAJgOICEo"
    "zhn27HuOkXLCj3/yGKX6eoIPU7GvVit865vf4bEnnmXPrgfRxNdEReBaLnBzKqs59XvO9LO6cxULFjUyMjyCdXkIMk9TcyO3"
    "3NLJqd6BqRoyl+HmU9/j2DEyMoAILGxcxMxyJyKMDI/Q3H7TvHqGeQIocPL4W+x5dDeLF7fi07TGgchxbnCQ4/8+xtqVH7px"
    "AIxApoYX/vQy41mKFmohkKqnzjmSYDDz7J3mBWA8UVa1wv5HSvz6uZjhA2UMyk2fqGfbNscXu8cYr+oNAJDvWSoWKUWe2zrh"
    "aJPnYlbBAMXGIus6HXVxRrFQnMriuRBxjllQE5sH7tvC1gN/ZcU941xILGN2EQD1zygP/WaC0Wo9P9x1F96H/z0LZjeVgjGG"
    "D77/VvZ+/wF273seQadqeMi15sH7P8VHb38PCkgWrrjXVQBc/oWzFu9DrcF0huMnTvHiS4fo7T3Lto+twfvZS6wVjr15hMfP"
    "D/GROzaxfOkSvA+oCs7aq0htDkCQ0yJGQ1CNI0dv3xD/+NdJPrDh3YBldKzM628cYf17b+XOD28mXOVEIsLF0VH+/sZRWlua"
    "WbigpgmHj5zgVO8AhThCVdWIKHBmhgfkd8BXQDFiSELga9/dzbd33EtHazNJktHYsoSxxHCh/2KNlDJDh2b8ttbQ1LqUF1/5"
    "J3Ec0XdumEcf/xVJmlEqxrl8ixjMb/Ol3Wbt2qNuqBQdNq6wNvgkNWKiJE0Zn0hw1iAiBFU0BObSkYgxmLyCZj5QKsYU4ogQ"
    "QmZc5IJP/xO5ZN2Zl39REbq6LE8/7Ts2fWGDihzE2IaQJZkRgzEis7w9V5HR2RkUVAkhqLGRU3Rcvd/Sf+ipv+UXk+mrWdv6"
    "z20mKu011q0DvSZ753VHlLwv8ulRn6U7Bg7//KXJG9n0mfIXrO2KOxrqtgWvd4MuV1Wbd6HzNKuAqIh4QU4jciAeOPlMT8/B"
    "yqTXr3t1/n9cz/8LzRzsj6W7ADsAAAAASUVORK5CYII=")
ICONE_64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAN6UlEQVR42tWba3Bd1XXHf2vvc859SLIsS7b8wNgEbIH8IhgI"
    "LQwGSms6TZuQjCCAcQNMyIOmzHQoE5JJHHeaFqaPNJMmlEcIDJApOEAILwNugsiEQgsYm/oVzMPBxpYsS7Lu1X2dc/bqh3tl"
    "y5Yl69oWlvfM+XDnnrvvXv+91n899tpC1WOFYclLBi6C7E5hPIzaaQovQftFDlYqoMf6L4QlSzxOlFFeq4xOsMONtjbLqlXx"
    "wMfp51w716lZgLhZ6tyE4y+tQUSzGNmG8H+7Xntw03BrrxYAgRUCK93JC65uKKW8L4rjahVdJMbzRcz42nVVXBzGwNsiPOKK"
    "el/H+oc6YYUZySxkBGAUoPnsZdeJmJXG+jPVxaiLQInL3+s4QkAEwYrxEGNxcdiB6t/tev3BH+/jLla60QAggLa2tgV70sl7"
    "rBcs1zhEXRwhGBAZrX0dDz0AVRQnxnpifTQuPRb1F764e+OqLGAANxIAQlubOW1txstObHrSeMmlLswPCG44oYYqEBkv6bu4"
    "9Ns4Xbhsd3tr7mBzMAcRnmHVqjhTP+le4yeXuqhQQsSrVngRGQMFl+pNAvFdVAiNTZxvs4mHYaWjre0AWezBjDl18bLl1k+u"
    "cFEhBAmOZJFx7PA8i+qx4QhjDFEUY4xgRKpkHrHqwtD4qdZ08xnd/Wv+81Xa2iwbN+pgExCAWYv+sr7oxZvFmMmqMdXsvIhQ"
    "LIVYa6ivq6Gzq5d0KnFMAMjli0xurCfbn6cURiQTQbXgOkTAkY2Nadn9vw90DNiJqQQOFtCiF19n/ESzuthVK3wYRTQ3TeTn"
    "d36T9kdu5+brP0O+UMQYOaqdz+WLfOmqy2h/5HaevHcFs2ZMoRSG1ZqEwTln/GCCceFXAa3IXOGA9vYYEEWXq4u1wvSjHtYY"
    "Mtk813z2Yj61aC67Orv5mxsu56RpkymVwiPiBBEhDCOaJk3glhs/T1f3XubPnckNVy4lk81jTZWcLBh1kYJcs3jxjf6AzKbs"
    "H9GTzlt2qiDz1UVSZv3DQVomkMFPOhHQ05slk81RKJaoSQSIc0PeG+1j1FGTCCiVQvqyOXp6syQDH0/kwPdGh4BRFyPGnrpT"
    "8vMBpa3NeCx5ydCOi0I9U7zA0yiMkUHkeIggQYB+hLCClIchhyGn4FmDMeVwoVehF0sSg6uSugxCCUugAiJYY/CsoaBKDsNe"
    "DBGKAzygpuLedeQoITbW8zQqnQWspbNTPLgIaAeR2SJmxPBOKlFEAeE8LXCB5qnDgXjkXA8XaY68CILio9zqeuh1e7AuqLjl"
    "6nQ2diE1cUyqsqQ8wh9qgX9wu0m7CFxEP4ZXJMlvJUUCxYwIQsW6xZ0CQLZFvIGUVtXV7XtpmEBPgQjhNtfDVa5v358ZscQu"
    "Q72W6KrEWcY5Pq05Si6DHAkAIqgL8TTAd+V8pqRwGiFNLoN1Hs7FCHAtfTwhtXzPTsKNGKZKJUSSuoE0elCKKyOu0AK9GL7k"
    "9nK920vHICsRLJEakmKwybLrs6kUe2OlKLZiKNVrgIrFd0pNKgkIXiKgJIYeNXhYtDKnAldphk5n+YFpoB5HPPLcw0SCI+AW"
    "AZOI+ZzL0otFDiIrP50k89waGnp7mLdgLqXVLxLt+Agv8LGq1ZOgKp7v43Z3UXjqOVpbP8HkYp7ML1fjpxIYPZBcu7F81vUz"
    "lYhSFcmKN1oASggzNaKRmOhg5JxDEgmKv9tKx7VfJpg6hdyGzYjnHYHtD52365/+ndRza4i6uil9tBOTSoFzB6wvBuqJma4R"
    "XZLA36cfxwCAgz3AcLmHpFJE3T2Euzox6dTRCT84y00E5NZvQDwPk04fIHz1FZ6jAGBUO+Z5iO+PuMgjSexMOl0G9FjOe0QA"
    "jDYCM2OQPYscJkjVMQZAFe3Pjas60GDRHQ7SjQwfxh0NAKpIIkGyZeF4LQXhC8i2AuRjGGUSNjoAjKD5Iv7s2cx46I4j8urK"
    "6DlRpHoyU4XAQrB8Be7NTVCTGhVfVG8CYUS1Jw9x7DDWkAi8w+aZqlAqRUSxw1pTxdIUpXq36x0REVWxKIB0OiCKlQ+2d5Ir"
    "FMtVHR06raqSCAJmTp9MOuFRKEbVlcOOIO0es9MeVUVESASWBx//NT9d9SLvf9hBKYwqAunQ0FcV37OcPGMy115+CTdcuZQo"
    "jnFOx6TOOKYAAHhWuPm7d3Pnw8+STibAxaP6XW9fPze9eSevrt3Cj//+a/u0YyxAGBMA4tiRTvn8232/5EcPPk1z40REhDkt"
    "c0mmkpUdHWr7xgjFYol3tvyOmlTAA4+tYdZJU/jOX3+BXD7E2hMAAFUlCDx2d2f4j4eeZWJdDV7g89Wv38SCRQtwzg1P8Vqu"
    "A27ZvIUfff+HNEyI+ckjL3Bd2x8zo3kSpTA+5lpwzMM15xTPCm+8vZVdu3uIo5DzL7yAs845i0xfhlwuR65/mCeXo6+vj/kL"
    "53PxpZcQRyE9vVlefXMzxgjO6YnDAV3de4ljh2+FxsbGcnHUSLlcdphRKpaY1DQJESF2jt3dfRUFOfYAjNlx12BVjePqVFdE"
    "iOP4aLzb+PACg+v7qOKcOywQ6hRVxRhzzE6WjosGDKistYbNGzdhrCWVSuH5Hr7vH/LxfJ9EMoEfBGzasGlU5jKuNcA5RzJV"
    "y1tvrOX+e+7j4ksvwXp2+DhaQJ3jNy/9htdeeZVUOkV/oe/EBWDALfpBwAvPPs/Lv27HD0aoEAtEYUQ+lyOZSn0s/RcfW+NT"
    "XV0a5xxRqUDs5JCBkDWKMUJdXQ1R5D6WdX1sAOzpc6DgeZa6pOIUdAAFVTwL2YIhjMqljbpUVXWN8UmCAyOK4W8/p/zsO8rS"
    "Tzq6CoIzIKqIKhjoygsXtjoe/pby7S8oY9Ls93Fng56Fvpxw41Llu19TCOHSBcLNtxT48+29JINKKauoPNY0kTtuTdDUpHAJ"
    "lEL451+AtYypOxwzABKBXz7ijmHu9Iom9EDNJGFJQ4lPvZ9HgnJdwIbKnvoSjQ1J4h7FNkHLSRC7soomAv/EAUAqxY4z5pxM"
    "KpkkcI67VgsXLlJOmwWPrlZu2VLHubU+SRQViGqFV95PED6lLP9TeP9d+OFTQjpQnPOZ1zKrUpk7AbJBY4RCKWLenJlceO5C"
    "nvnVa2zvrueyb0VMbYKt28tdCS+bNAO5jQgkPcctP4G7nhe6eiBT9CgU+rjgnPksnn8axWI8JoHR2JCgloOg7926nOnNTWQz"
    "eylGwrs7DKmEIekb6gUaTPmZKJDwDDVJw3sfGXIlIZ/rY2J9HXfcdj3WCE7Hxi2OCQDGCKUwZs7saTxz/0ouOf+TxC6mWMzR"
    "m8nR25ejJ3Pg09tX/q5YzBHFMX+weB7P/HQlC0+fRaEUjVlYPCYFEefKOUDP3n6mNU3gu1//PE+t+W9yJSXbXxg2IVJVatJJ"
    "0oFw2UVnc8pJTXT3ZqlJp8qVZSPHvCAyCACV0RDcYV2f5+FVIpifrXqBd957n8DzqUknmd5Yi9P0SAUhjAh9mX6eX/MyTz//"
    "K06eMZ0vX3clYIkdhPuKqke2xoNl9cqXDQCR7L6AfJiJwyjCOYcpO+cDEx9VUgmPDz7cyVvrNrCndy9vrdtAQ0M9U5ubCMOY"
    "XGE0J/dKkEgwtbaGXZ17eHvDZu6+/1GmNE1iXmsLcz4xk0JxKAhSWUMZoBHIqfx2WdbsTvHgpYEZtlEmGjlUmSsR+HywvYNt"
    "OzppOWU6hWKEtfuDVSPQ2dXNk8+8yNp1GzhzQStLLjiXMIqJY1f9SQ/QMmEC88+Yw86O3Tz57BreeW8by678CyY1NAwpwiYC"
    "y46ObrZu+4hEIkAPSZrlcrwI2wCo3aJe+ZpJO1ZZ5+JooENsSKOQtYbevn6+f88T3H37X+H7HqUwqhQyhXyhwJvrNjG5sZHr"
    "ll3BeeecSRBYVI+8ojOgZHHseO2N9fz+wx2sXb+Zc85aSG1NulwjFPA9i7WGH9z3C7p6+mioryWO3aHktxpHKLoWgClTdH+r"
    "7IoVMvXprevE+vPURY5D5CLGCJlsnq8s+zO+edMVTJyQZjyMbH+Bf7nnCf713ieoSSeHCZ3ViXjiXPT7usl7WrauXl3cX21b"
    "ssSjvT1qXnzNN6yf/EcXFqJyl/ghXJwIvZl+Tps9nQvObqWhvnbfTqnqvj8/1m7LVQ46RfZ7AhHYm8nxyhub2Pzuh9TX1Qyf"
    "N6hGxk96Lircsev1h78xIPMBzdLTFl/V6MRuETETK3xwSCmsNRQKJXKFInqcmwVEIJVMkEoGh1b7fZQiqmjBEp7+0euPbB+4"
    "DrTfOve1y1/9FeOn73RRPgTxR3I3xghynC+PKIo6xY24ExoaL+XHYf62jjcevn3wZaoDV1/5onnxssetn7z8cCCcGEND4yV9"
    "Fxb/a9enT/0TNm4UVq1yAz5x6JUZVkjzwndTkpDnjQ3OL1+cwBvb6vxYZSRavjITld7yvMIfbX91VQ/7O37L5jz0d+3S37G+"
    "lJrY8qhYaTVeYp6qE1SjMlzjHQh1KDFirPGS1kWlF4xkPrPjfx7vLnfGt494aaoy9l8xm3b28psV+bbxvEZ1EepiUKKReoqP"
    "y2YjIFgRK2I9XBzuFXV37Hz9odvLL4z+2twB5gAr3aRFbTP8IHWjoFcIcrqY8WgRisYRqmwFfq5W7up47YEPBslY1cXJIcRY"
    "jhdWeNOK2xa6KD4TZLboOLg6a0CULCLbVO1btb271m/duro4ZO1Hie4JeHl6xagbwauKO2hrM3S2jk8inLJRB7u40Yz/B/gf"
    "YiTMKZxwAAAAAElFTkSuQmCC")

FICHIER_REGLES = "regles.json"


def _chemin_regles():
    """regles.json intégré à l'exe (PyInstaller --add-data), sinon à côté du programme."""
    for base in (getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__)), APP_DIR):
        if base and os.path.exists(os.path.join(base, FICHIER_REGLES)):
            return os.path.join(base, FICHIER_REGLES)
    raise FileNotFoundError(f"{FICHIER_REGLES} introuvable : il doit se trouver à côté de planning_pdf.py.")


def _tuples(v):
    """Listes JSON -> tuples (couleurs RVB), récursivement dans les dictionnaires."""
    if isinstance(v, list):
        return tuple(v)
    if isinstance(v, dict):
        return {k: _tuples(x) for k, x in v.items()}
    return v


with open(_chemin_regles(), encoding="utf-8") as _f:
    REGLES = json.load(_f)


def dossier_donnees():
    """Dossier où le planning est mémorisé entre deux utilisations."""
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    elif sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Application Support")
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    d = os.path.join(base, "PlanningPDF")
    os.makedirs(d, exist_ok=True)
    return d


FICHIER_ETAT = "planning.json"
FICHIER_PREFS = "preferences.json"


# ---------------------------------------------------------------------------
#  Mise à jour automatique de PlanningPDF.exe
#  La recette GitHub intègre version_build.json : {"version": N, "depot": "pseudo/planning-commandes-maj"}.
#  Dépôt public des mises à jour : fiche releases/latest/download/maj.json
#    {"version": N, "nom": "2.8.0", "tag": "v2.8.0-28", "notes": "…", "fichiers": {"PlanningPDF.exe": {"sha256": …}, …}}
#  (ancien format, encore lu si la fiche manque : release « exe » avec version.json = {"version": N}).
# ---------------------------------------------------------------------------
FICHIER_VERSION = "version_build.json"


def version_build():
    """(numéro de fabrication GitHub, dépôt) de cet exe, ou (None, "") s'il n'a pas été fabriqué par GitHub."""
    for base in (getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__))):
        if not base:
            continue
        try:
            with open(os.path.join(base, FICHIER_VERSION), encoding="utf-8") as f:
                d = json.load(f)
            v, depot = d.get("version"), str(d.get("depot") or "").strip()
            if isinstance(v, int) and re.fullmatch(r"[\w.-]+/[\w.-]+", depot):
                return v, depot
        except (OSError, ValueError, AttributeError):
            pass
    return None, ""


def version_appli():
    """Numéro de version du projet (fichier VERSION, ex. « 2.0.0 »), intégré à l'exe ; « dev » s'il manque."""
    for base in (getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__))):
        if not base:
            continue
        try:
            with open(os.path.join(base, "VERSION"), encoding="utf-8") as f:
                v = f.read().strip()
            if v:
                return v
        except OSError:
            pass
    return "dev"


def _adresse_release(depot, fichier):
    return f"https://github.com/{depot}/releases/download/exe/{fichier}"


def _ouvrir_url(adresse, delai=20):
    """Réponse HTTP (redirections suivies) ; essaie aussi les certificats de « certifi » si présents."""
    import ssl
    import urllib.error
    import urllib.request
    contextes = [ssl.create_default_context()]
    try:
        import certifi
        contextes.append(ssl.create_default_context(cafile=certifi.where()))
    except ImportError:
        pass
    req = urllib.request.Request(adresse, headers={"User-Agent": "PlanningPDF"})
    derniere = None
    for ctx in contextes:
        try:
            return urllib.request.urlopen(req, timeout=delai, context=ctx)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise _Absent("aucune version publiée trouvée")
            raise OSError(f"réponse {e.code} de GitHub")
        except urllib.error.URLError as e:
            derniere = e
            if not isinstance(getattr(e, "reason", None), ssl.SSLError):
                break
    raison = getattr(derniere, "reason", derniere)
    if isinstance(raison, ssl.SSLError):
        raise OSError("connexion sécurisée impossible")
    if "timed out" in str(raison):
        raise OSError("GitHub ne répond pas (délai dépassé)")
    raise OSError("pas de connexion Internet")


class _Absent(OSError):
    """Fichier absent sur GitHub (404)."""


_PUBLICATIONS = {}          # dépôt -> dernière fiche lue (tag, empreintes) pour le téléchargement


def lire_fiche_maj(texte):
    """Fiche maj.json → dict (version, nom, tag, notes, fichiers) ; None si elle est illisible."""
    try:
        d = json.loads(texte)
        v, tag = int(d.get("version")), str(d.get("tag") or "")
        if v <= 0 or not re.fullmatch(r"[\w.-]+", tag):
            return None
        return {"version": v, "nom": str(d.get("nom") or ""), "tag": tag, "notes": str(d.get("notes") or ""),
                "fichiers": d.get("fichiers") if isinstance(d.get("fichiers"), dict) else {}, "fiche": True}
    except (ValueError, TypeError, AttributeError):
        return None


def publication(depot):
    """Dernière version publiée : fiche maj.json du dépôt des mises à jour, sinon ancien version.json."""
    try:
        with _ouvrir_url(f"https://github.com/{depot}/releases/latest/download/maj.json") as r:
            p = lire_fiche_maj(r.read(262144).decode("utf-8", "replace"))
        if p is None:
            raise OSError("fiche de version illisible")
    except _Absent:
        try:
            with _ouvrir_url(_adresse_release(depot, "version.json")) as r:
                p = {"version": int(json.loads(r.read(65536).decode("utf-8")).get("version")), "nom": "", "tag": "",
                     "notes": "", "fichiers": {}, "fiche": False}
        except _Absent:
            raise OSError("aucune version publiée trouvée")
        except (ValueError, TypeError, AttributeError):
            raise OSError("fichier de version illisible")
    _PUBLICATIONS[depot] = p
    return p


def version_publiee(depot):
    """Numéro de la dernière version de l'exe publiée sur GitHub."""
    return publication(depot)["version"]


def telecharger_exe(depot, destination, progression=None):
    """Télécharge la nouvelle PlanningPDF.exe dans « destination » (vérifie que c'est bien un programme Windows,
    et son empreinte SHA-256 si la fiche maj.json la donne)."""
    import hashlib
    pub = _PUBLICATIONS.get(depot) or publication(depot)
    adresse = (f"https://github.com/{depot}/releases/download/{pub['tag']}/{NOM_EXE}" if pub.get("fiche")
               else _adresse_release(depot, NOM_EXE))
    attendu = str((pub.get("fichiers", {}).get(NOM_EXE) or {}).get("sha256") or "").lower()
    with _ouvrir_url(adresse, delai=60) as r:          # même variante
        total = int(r.headers.get("Content-Length") or 0)
        lu, dernier = 0, -1
        with open(destination + ".tmp", "wb") as f:
            while True:
                bloc = r.read(1 << 16)
                if not bloc:
                    break
                f.write(bloc)
                lu += len(bloc)
                pct = lu * 100 // total if total else -1
                if progression and pct != dernier and pct % 10 == 0:
                    dernier = pct
                    progression(pct)
    with open(destination + ".tmp", "rb") as f:
        if f.read(2) != b"MZ" or lu < 1_000_000:
            os.remove(destination + ".tmp")
            raise OSError("le fichier téléchargé n'est pas un programme Windows")
    if attendu:
        h = hashlib.sha256()
        with open(destination + ".tmp", "rb") as f:
            for bloc in iter(lambda: f.read(1 << 20), b""):
                h.update(bloc)
        if h.hexdigest() != attendu:
            os.remove(destination + ".tmp")
            raise OSError("le fichier téléchargé est abîmé (empreinte différente) : réessayez")
    os.replace(destination + ".tmp", destination)


def script_remplacement(exe, nouveau, pids):
    """Petit .bat qui attend la fermeture du programme, remplace l'exe et le relance."""
    attente = "\r\n".join(
        f'tasklist /FI "PID eq {p}" 2>nul | find "{p}" >nul && (ping -n 2 127.0.0.1 >nul & goto attente)' for p in pids)
    return ("@echo off\r\nchcp 65001 >nul\r\n:attente\r\n" + attente + "\r\n"
            "set /a essais=0\r\n:remplacer\r\n"
            f'move /y "{nouveau}" "{exe}" >nul 2>nul && goto relancer\r\n'
            "set /a essais+=1\r\nif %essais% geq 20 goto fin\r\nping -n 2 127.0.0.1 >nul\r\ngoto remplacer\r\n"
            f':relancer\r\nstart "" "{exe}"\r\n:fin\r\n(goto) 2>nul & del "%~f0"\r\n')


def lire_prefs():
    try:
        with open(os.path.join(dossier_donnees(), FICHIER_PREFS), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def ecrire_pref(cle, valeur):
    try:
        prefs = lire_prefs()
        prefs[cle] = valeur
        chemin = os.path.join(dossier_donnees(), FICHIER_PREFS)
        with open(chemin + ".tmp", "w", encoding="utf-8") as f:
            json.dump(prefs, f, ensure_ascii=False, indent=1)
        os.replace(chemin + ".tmp", chemin)
    except OSError:
        pass
NOM_PIECE_JOINTE = "planning_donnees.json"     # données glissées dans le PDF de sortie

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS_COURT = ["Janv.", "Févr.", "Mars", "Avril", "Mai", "Juin",
              "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc."]
MOIS_LONG = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
             "août", "septembre", "octobre", "novembre", "décembre"]

# Codes affichés en gris (repos, congés…)
CODES_REPOS = tuple(REGLES["codes_repos"])

# ---------------------------------------------------------------------------
#  Codes spéciaux : lus dans le fichier « codes.txt » à côté du programme
# ---------------------------------------------------------------------------
FICHIER_CODES = "codes.txt"

CODES_TXT_DEFAUT = """\
# ==================================================================
#  CODES SPÉCIAUX DU PLANNING
#  Modifiez ce fichier avec le Bloc-notes, enregistrez :
#  le planning se met à jour tout seul (pas besoin de refaire l'exe).
# ==================================================================
#
#  Une ligne par code, 4 colonnes séparées par des ;
#
#    CODE DU BULLETIN ; NOM AFFICHÉ ; COULEUR DE FOND ; gros
#
#  - CODE DU BULLETIN : tel qu'écrit dans la colonne « Utilisation ».
#  - NOM AFFICHÉ      : ce qui apparaît dans le planning
#                       (remettez le même code pour ne pas le renommer).
#                       [date] = afficher l'intitulé écrit sous la date
#                       dans le bulletin (ex. « GRAISSAGE MONTCLAIR »).
#                       On peut y ajouter du texte : [date] Montclair
#  - COULEUR DE FOND  : un nom parmi
#                       bleu, vert, violet, orange, jaune, rose, rouge,
#                       turquoise, gris, beige, marron, blanc,
#                       noir, gris foncé, bleu foncé, vert foncé, rouge foncé
#                       (sur une couleur foncée, le texte s'écrit en blanc)
#                       ou trois nombres R,V,B (ex. 255,240,200)
#                       ou #code hexadécimal (ex. #FFF0C8)
#                       ou rien pour ne pas colorer la case.
#  - gros             : facultatif. Écrivez  gros  pour afficher le nom
#                       en très gros au centre de la case (comme RP).
#                       Sinon le nom s'affiche juste après le chiffre du jour.
#
#  Les lignes qui commencent par # sont ignorées.
#
# CODE     ; NOM     ; COULEUR  ; gros
VAL002     ; S-VAL   ; bleu
VAL001     ; M-VAL   ; vert
ZBELLE     ; DISPO   ; violet
RP         ; RP      ; orange   ; gros
BLR303T    ; [date]  ;
BLRRTM     ; [date]  ;
BLR302T    ; [date] Montclair ;
"""

COULEURS = _tuples(REGLES["couleurs"])   # voir regles.json

# codes dont la couleur de fond est imposée (regles.json, « fond_bloque ») : repos, congés, fêtes…
_FB = REGLES["fond_bloque"]
# bulletins « Contrairement » (regles.json) : reconnus à leur nom de fichier
_CONTR = REGLES.get("contrairement", {})
MOT_CONTRAIREMENT = _CONTR.get("mot", "contrairement")
VIOLET_MODIFIE = {k: tuple(v) for k, v in _CONTR.get("couleur_modifie", {"clair": [123, 31, 162], "sombre": [225, 180, 255]}).items()}
AVIS_FOND = "#%02x%02x%02x" % tuple(_CONTR.get("avis_fond", [255, 245, 157]))
AVIS_TEXTE = "#%02x%02x%02x" % tuple(_CONTR.get("avis_texte", [198, 40, 40]))
MAX_ALERTES = 40


def est_contrairement(nom):
    return MOT_CONTRAIREMENT in (nom or "").lower()
FOND_BLOQUE = tuple(COULEURS[_FB["couleur"]])
CODES_FOND_BLOQUE = frozenset(c.upper() for c in list(_FB["codes"]) + list(CODES_REPOS))
_MOTIF_FOND_BLOQUE = re.compile(_FB["motif"], re.I) if _FB.get("motif") else None


def fond_bloque(code):
    """Vrai si la couleur de fond de ce code est imposée (non modifiable)."""
    c = (code or "").strip().upper()
    return bool(c) and (c in CODES_FOND_BLOQUE or bool(_MOTIF_FOND_BLOQUE and _MOTIF_FOND_BLOQUE.match(c)))


# code du bulletin (MAJUSCULES) -> {"nom": str, "fond": (r,v,b)|None, "gros": bool}
CODES = {}
_codes_etat = {"mtime": None, "erreurs": []}


_DOSSIER_PROG = {}


def _codes_par_defaut(chemin):
    """codes.txt absent, ou jamais modifié (créé tout seul par un exe lancé ailleurs, ex. dans Téléchargements)."""
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            return f.read().strip() == CODES_TXT_DEFAUT.strip()
    except (OSError, UnicodeDecodeError):
        return not os.path.exists(chemin)


def dossier_programme():
    """Dossier des fichiers de l'utilisateur (codes.txt, dossier « commande », polices…).
    En principe celui du programme. Mais si l'exe est lancé ailleurs (ex. téléchargé dans « Téléchargements »,
    sans les codes à côté) : le dossier habituel, retenu lors d'un lancement précédent ou indiqué par l'utilisateur."""
    if "d" in _DOSSIER_PROG:
        return _DOSSIER_PROG["d"]
    d = APP_DIR
    if not _codes_par_defaut(os.path.join(APP_DIR, FICHIER_CODES)):
        if lire_prefs().get("dossier_programme") != APP_DIR:
            ecrire_pref("dossier_programme", APP_DIR)            # retenu pour un exe lancé ailleurs plus tard
    else:
        connu = str(lire_prefs().get("dossier_programme") or "")
        if connu and os.path.normcase(connu) != os.path.normcase(APP_DIR) and os.path.isfile(os.path.join(connu, FICHIER_CODES)):
            d = connu
    _DOSSIER_PROG["d"] = d
    return d


def changer_dossier_programme(d):
    ecrire_pref("dossier_programme", d)
    _DOSSIER_PROG["d"] = d
    _codes_etat["mtime"] = None                                   # codes.txt relu au prochain affichage


def chemin_codes():
    return os.path.join(dossier_programme(), FICHIER_CODES)


def _couleur(txt):
    txt = txt.strip().lower()
    if not txt or txt in ("aucune", "non", "-", "none"):
        return None
    if txt in COULEURS:
        return COULEURS[txt]
    if txt.startswith("#") and len(txt) == 7:
        return tuple(int(txt[i:i + 2], 16) for i in (1, 3, 5))
    parts = [x for x in re.split(r"[,\s]+", txt) if x]
    if len(parts) == 3 and all(x.isdigit() and int(x) <= 255 for x in parts):
        return tuple(int(x) for x in parts)
    raise ValueError(f"couleur inconnue « {txt} »")


def lire_codes(texte):
    codes, erreurs = {}, []
    for n, ligne in enumerate(texte.splitlines(), 1):
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        cols = [c.strip() for c in ligne.split(";")]
        try:
            if not cols[0]:
                raise ValueError("code manquant")
            nom = cols[1] if len(cols) > 1 and cols[1] else cols[0]
            fond = _couleur(cols[2]) if len(cols) > 2 else None
            gros = len(cols) > 3 and cols[3].lower() in ("gros", "oui", "x", "1")
            if fond_bloque(cols[0]):
                fond = FOND_BLOQUE                       # couleur imposée, quoi qu'en dise codes.txt
            codes[cols[0].upper()] = {"nom": nom, "fond": fond, "gros": gros}
        except Exception as ex:
            erreurs.append(f"ligne {n} : {ex}")
    return codes, erreurs


def codes_a_jour():
    """(Re)lit codes.txt s'il a changé ; le crée s'il n'existe pas."""
    chemin = chemin_codes()
    if not os.path.exists(chemin):
        try:
            with open(chemin, "w", encoding="utf-8-sig") as f:
                f.write(CODES_TXT_DEFAUT)
        except OSError:
            pass
    try:
        mtime = os.path.getmtime(chemin)
    except OSError:
        mtime = "defaut"
    if mtime == _codes_etat["mtime"]:
        return
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            texte = f.read()
    except UnicodeDecodeError:
        with open(chemin, encoding="cp1252") as f:      # enregistré en ANSI par le Bloc-notes
            texte = f.read()
    except OSError:
        texte = CODES_TXT_DEFAUT
    codes, erreurs = lire_codes(texte)
    CODES.clear()
    CODES.update(codes)
    _codes_etat.update(mtime=mtime, erreurs=erreurs)


def palette_couleurs():
    """Palette de l'éditeur de codes : lignes de 12 teintes, de la plus pâle à la plus
    foncée, puis une ligne de gris."""
    import colorsys
    lignes = []
    for lum, sat in ((0.92, 0.75), (0.84, 0.70), (0.72, 0.65), (0.55, 0.70), (0.36, 0.70)):
        ligne = []
        for k in range(12):
            r, v, b = colorsys.hls_to_rgb(k / 12, lum, sat)
            ligne.append((round(r * 255), round(v * 255), round(b * 255)))
        lignes.append(ligne)
    lignes.append([(g, g, g) for g in (255, 238, 222, 205, 185, 165, 140, 115, 90, 70, 50, 25)])
    return lignes


def lire_codes_fichier():
    """Contenu actuel de codes.txt : [(code, nom, fond, gros)] dans l'ordre du fichier."""
    codes_a_jour()
    try:
        with open(chemin_codes(), encoding="utf-8-sig") as f:
            texte = f.read()
    except UnicodeDecodeError:
        with open(chemin_codes(), encoding="cp1252") as f:
            texte = f.read()
    except OSError:
        texte = CODES_TXT_DEFAUT
    codes, _ = lire_codes(texte)
    return [(k, v["nom"], v["fond"], v["gros"]) for k, v in codes.items()]


def nom_couleur(fond):
    """(r, v, b) -> nom de couleur connu, sinon #RRVVBB ; None -> ''."""
    if not fond:
        return ""
    for nom, rvb in COULEURS.items():
        if tuple(rvb) == tuple(fond) and not nom.endswith(" fonce"):   # forme avec accent
            return nom
    return "#%02X%02X%02X" % tuple(fond)


def ecrire_codes_fichier(lignes):
    """Réécrit codes.txt à partir de [(code, nom, fond, gros)] (l'en-tête d'aide est conservé)."""
    entete = "".join(l + "\n" for l in CODES_TXT_DEFAUT.splitlines() if l.startswith("#"))
    corps = []
    for code, nom, fond, gros in lignes:
        if fond_bloque(code):
            fond = FOND_BLOQUE
        cols = [f"{code:<10}", f"{nom:<16}", f"{nom_couleur(fond):<10}"]
        if gros:
            cols.append("gros")
        corps.append(" ; ".join(cols).rstrip())
    chemin = chemin_codes()
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig") as f:
        f.write(entete + "\n".join(corps) + "\n")
    os.replace(tmp, chemin)


def infos_code(code):
    """Réglages d'un code (code du bulletin, ou nom affiché pour les anciennes données)."""
    if not code:
        return None
    c = code.upper()
    if c in CODES:
        return CODES[c]
    v = next((v for v in CODES.values() if v["nom"].upper() == c), None)
    if v is None and fond_bloque(c):                     # absent de codes.txt : couleur imposée quand même
        v = {"nom": code.strip(), "fond": FOND_BLOQUE, "gros": False}
    return v


def code_affiche(code):
    i = infos_code(code)
    return i["nom"] if i else code


def nom_affiche(sv):
    """Nom à afficher pour un service. [date] dans codes.txt est remplacé par
    l'intitulé écrit sous la date dans le bulletin (ex. « GRAISSAGE MONTCLAIR ») ;
    on peut y ajouter du texte, ex. « [date] Montclair » -> « NUCLEAIRE Montclair »."""
    i = infos_code(sv["code"])
    if not i:
        return sv["code"]
    nom = i["nom"]
    if "[date]" in nom.lower():
        remplacement = sv.get("intitule") or sv["code"]
        nom = re.sub(r"\[date\]", lambda m: remplacement, nom, flags=re.I)
        nom = re.sub(r"\s+", " ", nom).strip()
    return nom

R_DATE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
R_HEURE = re.compile(r"^\d{1,2}[:h]\d{2}$")
R_JOUR = re.compile(r"^(lun|mar|mer|jeu|ven|sam|dim)\.?$", re.I)


# ---------------------------------------------------------------------------
#  Données : un « service » = ce qui s'affiche dans une case du planning
#     {"code": "VAL002", "horaires": "13:28 – 22:35",
#      "libelle": "Agent circulation Valmont - STV", "source": "pdf"|"manuel"}
# ---------------------------------------------------------------------------
def service(code="", horaires="", libelle="", source="manuel", intitule=""):
    # intitule : texte écrit sous la date dans le bulletin (ex. « GRAISSAGE MONTCLAIR »)
    return {"code": code, "horaires": horaires, "libelle": libelle, "source": source,
            "intitule": intitule}


def joli(texte):
    """« AGENT CIRCULATION VALMONT - STV » -> « Agent circulation Valmont - STV »."""
    texte = re.sub(r"\s+", " ", texte).strip()
    if texte and texte.isupper():
        petits = {"A", "À", "DU", "DE", "DES", "LA", "LE", "LES", "ET", "AU", "AUX", "EN", "D", "L"}
        mots = texte.split(" ")
        out = []
        for i, m in enumerate(mots):
            if i == 0:
                out.append(m.capitalize())
            elif m in petits:
                out.append(m.lower().replace("a", "à") if m == "A" else m.lower())
            elif len(m) <= 3 and m.isalpha() and m not in petits:
                out.append(m)                    # sigles : STV, PRS…
            else:
                out.append(m.capitalize())
        texte = " ".join(out)
    return texte


# ---------------------------------------------------------------------------
#  Lecture du bulletin de commande
# ---------------------------------------------------------------------------
def _lignes(mots, tol=3):
    """Regroupe des mots (pdfplumber) en lignes selon leur position verticale."""
    lignes = []
    for w in sorted(mots, key=lambda w: (w["top"], w["x0"])):
        if lignes and abs(lignes[-1][0]["top"] - w["top"]) <= tol:
            lignes[-1].append(w)
        else:
            lignes.append([w])
    return [sorted(l, key=lambda w: w["x0"]) for l in lignes]


def lire_bulletin(chemin):
    """
    Renvoie un dict :
      {"agent": str, "edition": datetime|None, "debut": date|None, "fin": date|None,
       "jours": {date: [service, ...]}}
    """
    import pdfplumber

    info = {"agent": "", "edition": None, "debut": None, "fin": None, "jours": {},
            "fichier": os.path.abspath(chemin), "empreinte": ""}
    try:
        info["empreinte"] = _empreinte(chemin)
    except OSError:
        pass
    with pdfplumber.open(chemin) as pdf:
        texte_total = "\n".join((p.extract_text() or "") for p in pdf.pages)
        if not texte_total.strip():
            raise ValueError("Ce PDF ne contient pas de texte lisible (document scanné ?).")

        m = re.search(r"Agent\s*:\s*(.+)", texte_total)
        if m:
            info["agent"] = m.group(1).strip()
        m = re.search(r"Edition le\s*(\d{2}/\d{2}/\d{4})\s*,?\s*(\d{1,2}:\d{2})?", texte_total)
        if m:
            info["edition"] = dt.datetime.strptime(
                m.group(1) + " " + (m.group(2) or "00:00"), "%d/%m/%Y %H:%M")
        m = re.search(r"allant du\s*(\d{2}/\d{2}/\d{4})\s*au\s*(\d{2}/\d{2}/\d{4})", texte_total)
        if m:
            info["debut"] = dt.datetime.strptime(m.group(1), "%d/%m/%Y").date()
            info["fin"] = dt.datetime.strptime(m.group(2), "%d/%m/%Y").date()

        # Lignes brutes de chaque jour : [(date, colonne, [mots])]
        blocs = []           # [date, [lignes utilisation], [lignes composition]]
        col_util = col_comp = None
        entete_p1 = []            # mots du haut de la 1re page (répétés en haut des pages suivantes)

        def meme_mot(a, b):
            return a["text"] == b["text"] and abs(a["x0"] - b["x0"]) < 3 and abs(a["top"] - b["top"]) < 3

        for n_page, page in enumerate(pdf.pages):
            mots = page.extract_words(keep_blank_chars=False)
            # en-tête du tableau (répété ou non sur chaque page)
            entete = next((w for w in mots if w["text"] == "Utilisation"), None)
            haut = entete["bottom"] + 1 if entete else 0
            if entete:
                col_util = entete["x0"] - 10
                if not entete_p1:
                    entete_p1 = [w for w in mots if w["top"] < entete["top"] - 2]
            elif entete_p1:
                # page sans en-tête de tableau : on saute le cartouche répété
                # (« BULLETIN DE COMMANDE », « Agent : … », « N° CP : … »)
                repetes = [w for w in mots if any(meme_mot(w, e) for e in entete_p1)]
                if repetes:
                    haut = max(w["bottom"] for w in repetes) + 1
            if col_util is None:
                continue          # pas de tableau sur cette page

            # fin du tableau : « Fin d'impression », « Signature » ou pied de page
            bas = page.height
            for i, w in enumerate(mots):
                suivant = mots[i + 1]["text"] if i + 1 < len(mots) else ""
                if w["top"] > haut and (
                        w["text"].startswith("Signature")
                        or (w["text"] == "Fin" and suivant.lower().startswith("d'impression"))
                        or (w["text"] == "SOCIETE" and suivant == "NATIONALE")
                        or (w["text"] == "Page" and w["top"] > page.height * 0.85)):
                    bas = min(bas, w["top"] - 1)
            # coordonnées verticales continues d'une page à l'autre (tri correct
            # d'un jour coupé entre deux pages)
            decal = n_page * 100000
            zone = [dict(w, top=w["top"] + decal, bottom=w["bottom"] + decal)
                    for w in mots if haut < w["top"] < bas]
            haut, bas = haut + decal, bas + decal

            # colonne Composition : bord gauche des textes situés nettement
            # à droite du début de la colonne Utilisation
            if entete or col_comp is None:
                cand = [w["x0"] for w in zone if w["x0"] > col_util + 50]
                if cand:
                    col_comp = min(cand) - 3
            if col_comp is None:
                continue

            # débuts de jour : dates (et libellés Lun/Mar…) dans la 1re colonne
            debuts = []
            for w in zone:
                if w["x0"] < col_util and R_DATE.match(w["text"]):
                    j, mo, a = map(int, R_DATE.match(w["text"]).groups())
                    # le libellé du jour (Lun…) est juste au-dessus
                    lab = [x for x in zone if x["x0"] < col_util and R_JOUR.match(x["text"])
                           and 0 <= w["top"] - x["top"] < 18]
                    y = min([x["top"] for x in lab] + [w["top"] - 12])
                    debuts.append((y - 2, dt.date(a, mo, j)))
            debuts.sort()

            # mots situés avant la 1re date de la page -> suite du jour précédent
            limites = [(haut, None)] + debuts + [(bas, "FIN")]
            for (y0, date), (y1, _) in zip(limites, limites[1:]):
                ms = [w for w in zone if y0 <= w["top"] < y1 and w["x0"] >= col_util]
                # intitulé écrit sous la date (ex. « GRAISSAGE MONTCLAIR »)
                md = [w for w in zone if y0 <= w["top"] < y1 and w["x0"] < col_util
                      and not R_DATE.match(w["text"]) and not R_JOUR.match(w["text"])]
                if date is None:
                    if not blocs or not (ms or md):
                        continue
                    bloc = blocs[-1]
                else:
                    bloc = [date, [], [], []]
                    blocs.append(bloc)
                bloc[1] += [w for w in ms if w["x0"] < col_comp]
                bloc[2] += [w for w in ms if w["x0"] >= col_comp]
                bloc[3] += md

    # Interprétation de chaque jour
    for date, m_util, m_comp, m_date in blocs:
        intitule = " ".join(" ".join(w["text"] for w in l) for l in _lignes(m_date))
        l_util = [" ".join(w["text"] for w in l) for l in _lignes(m_util)]
        code = next((l for l in l_util if not l.lower().startswith("du ")), "")
        code = code.split(" ")[0] if code else ""

        # Toutes les lignes horaires, dans l'ordre du bulletin :
        #   « AUTO 12:38 13:28 » -> « AUTO 12:38 – 13:28 », « PS 13:28 », « FS 22:35 », « K 12:00 – 13:00 »…
        libelle, horaires = [], []
        for l in _lignes(m_comp):
            t = [w["text"] for w in l]
            if t[0].lower().startswith("fin"):
                continue
            heures = [x.replace("h", ":") for x in t if R_HEURE.match(x)]
            if heures:
                etiquette = " ".join(x for x in t if not R_HEURE.match(x))
                horaires.append(f"{etiquette} {' – '.join(heures)}".strip())
            else:
                libelle.append(" ".join(t))
        info["jours"].setdefault(date, []).append(
            service(code, " / ".join(horaires), joli(" ".join(libelle)), "pdf", intitule))
    return info


# ---------------------------------------------------------------------------
#  Dossier « commande » : renommage automatique des bulletins
# ---------------------------------------------------------------------------
DOSSIER_COMMANDES = "commande"
R_PERIODE = re.compile(r"allant\s+du\s*(\d{2})/(\d{2})/(\d{4})\s*au\s*(\d{2})/(\d{2})/(\d{4})", re.I)
# Nom classé : « 2026-10-02 au 2026-10-13 - Commande.pdf »
R_DEJA_NOMME = re.compile(r"^(\d{4})-(\d{2})-\d{2} au \d{4}-\d{2}-\d{2} - Commande( \(.*\))?\.pdf$", re.I)
# Bulletins « Contrairement » : « Contrairement Commande allant du 29-09-2026 au 29-09-2026.pdf »
R_DEJA_NOMME_C = re.compile(r"^Contrairement Commande allant du \d{2}-(\d{2})-(\d{4}) au \d{2}-\d{2}-\d{4}( \(.*\))?\.pdf$", re.I)
R_EDITION = re.compile(r"Edition\s+le\s*(\d{2})/(\d{2})/(\d{4})\s*,?\s*(\d{1,2}):(\d{2})", re.I)


def dossier_commandes():
    d = os.path.join(dossier_programme(), DOSSIER_COMMANDES)
    os.makedirs(d, exist_ok=True)
    return d


def sous_dossier(annee, mois):
    """« 2026\\10 - Octobre » : rangement par année puis par mois de début."""
    return os.path.join(f"{annee:04d}", f"{mois:02d} - {MOIS_LONG[mois - 1].capitalize()}")


def nom_commande(chemin, contrairement=False):
    """Renvoie (nom, édition, (année, mois)) d'après le bulletin, ou (None, None, None).
    Nom : « 2026-10-02 au 2026-10-13 - Commande » (date inversée : tri chronologique),
    ou, pour un bulletin « Contrairement » :
          « Contrairement Commande allant du 29-09-2026 au 29-09-2026 »."""
    import pdfplumber
    with pdfplumber.open(chemin) as pdf:
        texte = (pdf.pages[0].extract_text() or "") if pdf.pages else ""
    m = R_PERIODE.search(texte)
    if not m:
        return None, None, None
    j1, m1, a1, j2, m2, a2 = m.groups()
    if contrairement:
        nom = f"Contrairement Commande allant du {j1}-{m1}-{a1} au {j2}-{m2}-{a2}"
    else:
        nom = f"{a1}-{m1}-{j1} au {a2}-{m2}-{j2} - Commande"
    e = R_EDITION.search(texte)
    edition = f"édition du {e.group(3)}-{e.group(2)}-{e.group(1)} {int(e.group(4)):02d}h{e.group(5)}" if e else ""
    return nom, edition, (int(a1), int(m1))


_EMPREINTES = {}          # chemin -> ((taille, date de modif.), md5) : évite de relire les PDF


def _empreinte(f):
    """Empreinte md5 du fichier, recalculée seulement s'il a changé."""
    import hashlib
    st = os.stat(f)
    cle = (st.st_size, st.st_mtime_ns)
    deja = _EMPREINTES.get(f)
    if deja and deja[0] == cle:
        return deja[1]
    with open(f, "rb") as fh:
        md5 = hashlib.md5(fh.read()).hexdigest()
    _EMPREINTES[f] = (cle, md5)
    return md5


# DII archivées avec les commandes (« 2026-11-03 - DII envoyée - NOM Prénom.pdf », « … - DII avis de l'établissement… »)
R_DII_ARCHIVE = re.compile(r"^\d{4}-\d{2}-\d{2} - DII ", re.I)


def _tous_les_pdf(dossier, avec_dii=False):
    """PDF du dossier « commande » ; les DII archivées n'en font partie que pour les copies (ZIP, sauvegarde)."""
    for racine, _, fichiers in os.walk(dossier):
        for f in fichiers:
            if f.lower().endswith(".pdf") and (avec_dii or not R_DII_ARCHIVE.match(f)):
                yield os.path.join(racine, f)


def archiver_dii(octets, jour, quoi, dossier=None):
    """Range une DII dans le dossier « commande », comme les bulletins : commande\2026\11 - Novembre\
    « 2026-11-03 - DII envoyée - NOM Prénom.pdf » ou « 2026-11-03 - DII avis de l'établissement.pdf ».
    quoi : fin du nom (« envoyée - NOM Prénom »…). Même contenu déjà rangé : rien. Renvoie le chemin (ou "")."""
    import hashlib
    dossier = dossier or dossier_commandes()
    jour = jour if isinstance(jour, dt.date) else dt.date.fromisoformat(str(jour))
    cible = os.path.join(dossier, sous_dossier(jour.year, jour.month))
    os.makedirs(cible, exist_ok=True)
    md5 = hashlib.md5(octets).hexdigest()
    for f in os.listdir(cible):
        g = os.path.join(cible, f)
        if R_DII_ARCHIVE.match(f) and os.path.getsize(g) == len(octets):
            with open(g, "rb") as x:
                if hashlib.md5(x.read()).hexdigest() == md5:
                    return g
    base = re.sub(r'[\\/:*?"<>|\r\n]', "_", f"{jour.isoformat()} - DII {quoi}").strip()
    for k in range(1, 50):
        g = os.path.join(cible, base + (f" ({k})" if k > 1 else "") + ".pdf")
        if not os.path.exists(g):
            with open(g, "wb") as f:
                f.write(octets)
            return g
    return ""


def ajouter_au_dossier(chemin, dossier=None):
    """Copie un bulletin dans le dossier « commande » (l'original reste en place),
    puis le range et le renomme d'après sa période. Renvoie le nouveau chemin
    relatif, ou None si le fichier y était déjà (même contenu)."""
    import shutil
    dossier = dossier or dossier_commandes()
    abs_d = os.path.normcase(os.path.abspath(dossier))
    if os.path.normcase(os.path.abspath(chemin)).startswith(abs_d + os.sep):
        return None                                    # déjà dans le dossier
    taille, emp = os.path.getsize(chemin), None
    for g in _tous_les_pdf(dossier):
        if os.path.getsize(g) == taille:
            emp = emp or _empreinte(chemin)
            if _empreinte(g) == emp:
                return None                            # déjà copié auparavant
    base, k = os.path.basename(chemin), 1
    dst = os.path.join(dossier, base)
    while os.path.exists(dst):
        k += 1
        dst = os.path.join(dossier, f"{os.path.splitext(base)[0]} ({k}).pdf")
    shutil.copy2(chemin, dst)
    renommes, _, _ = ranger_commandes(dossier)
    rel = os.path.relpath(dst, dossier)
    for ancien, nouveau in renommes:
        if ancien == rel:
            return nouveau
    return None


def zip_bulletins(chemin_zip, dossier=None):
    """ZIP de tous les PDF du dossier « commande », avec leurs sous-dossiers (« Planning Commandes/2026/10 - Octobre/… »,
    même arborescence que l'export ZIP du téléphone). Renvoie le nombre de bulletins."""
    import zipfile
    dossier = dossier or dossier_commandes()
    fichiers = sorted(_tous_les_pdf(dossier, avec_dii=True))
    with zipfile.ZipFile(chemin_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for f in fichiers:
            rel = os.path.relpath(f, dossier).replace(os.sep, "/")
            z.write(f, "Planning Commandes/" + rel)
    return len(fichiers)


def copier_bulletins(destination, dossier=None):
    """Sauvegarde du dossier « commande » vers un autre support (NAS Synology ou QNAP par le réseau, \\\\NAS\\partage,
    lecteur réseau, dossier kDrive synchronisé, disque USB…) : mêmes sous-dossiers année / mois ; seuls les bulletins
    absents ou différents (taille) sont copiés, rien n'est effacé à la destination.
    Renvoie (copiés, total, erreurs [texte])."""
    import shutil
    dossier = dossier or dossier_commandes()
    if not destination or not os.path.isdir(destination):
        raise OSError(f"dossier de sauvegarde introuvable : {destination or '(aucun)'} (NAS éteint, lecteur réseau déconnecté ?)")
    if os.path.normcase(os.path.abspath(destination)).startswith(os.path.normcase(os.path.abspath(dossier)) + os.sep):
        raise OSError("le dossier de sauvegarde ne peut pas être dans le dossier « commande »")
    copies, total, erreurs = 0, 0, []
    for f in sorted(_tous_les_pdf(dossier, avec_dii=True)):
        total += 1
        rel = os.path.relpath(f, dossier)
        dst = os.path.join(destination, rel)
        try:
            if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(f):
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(f, dst)
            copies += 1
        except OSError as ex:
            erreurs.append(f"{rel} : {ex.strerror or ex}")
    return copies, total, erreurs


def ranger_commandes(dossier=None):
    """Range les PDF du dossier « commande » (et de ses sous-dossiers) :
        commande\\2026\\10 - Octobre\\2026-10-02 au 2026-10-13 - Commande.pdf
    Deux bulletins de même période : l'édition est ajoutée au nom.
    Renvoie (rangés [(ancien, nouveau) relatifs], non reconnus [nom], erreurs [texte])."""
    dossier = dossier or dossier_commandes()
    renommes, inconnus, erreurs = [], [], []

    for src in sorted(_tous_les_pdf(dossier)):
        rel = os.path.relpath(src, dossier)
        f = os.path.basename(src)
        contrairement = "contrairement" in f.lower()
        m = R_DEJA_NOMME.match(f)
        mc = R_DEJA_NOMME_C.match(f)
        if m and os.path.normcase(os.path.dirname(rel)) == \
                os.path.normcase(sous_dossier(int(m.group(1)), int(m.group(2)))):
            continue                                   # déjà bien rangé et bien nommé
        if mc and os.path.normcase(os.path.dirname(rel)) == \
                os.path.normcase(sous_dossier(int(mc.group(2)), int(mc.group(1)))):
            continue
        try:
            nom, edition, annee_mois = nom_commande(src, contrairement)
        except Exception as ex:
            erreurs.append(f"{rel} : illisible ({ex})")
            continue
        if not nom:
            if os.path.dirname(rel) == "":
                inconnus.append(rel)
            continue
        cible = os.path.join(dossier, sous_dossier(*annee_mois))
        os.makedirs(cible, exist_ok=True)
        candidats = [nom + ".pdf"]
        if edition:
            candidats.append(f"{nom} ({edition}).pdf")
        candidats += [f"{nom} ({edition or 'copie'} {k}).pdf" for k in range(2, 50)]
        for c in candidats:
            dst = os.path.join(cible, c)
            if os.path.normcase(dst) == os.path.normcase(src):
                break
            if not os.path.exists(dst):
                import time
                for essai in range(4):          # antivirus / aperçu Windows : on réessaie
                    try:
                        os.replace(src, dst)
                        renommes.append((rel, os.path.relpath(dst, dossier)))
                        break
                    except OSError as ex:
                        if essai == 3:
                            erreurs.append(f"{rel} : OUVERT dans un autre programme, pas encore rangé "
                                           f"(fermez-le puis cliquez sur « Dossier commande ») [{ex.__class__.__name__}]")
                        else:
                            time.sleep(0.4)
                break
            if _empreinte(dst) == _empreinte(src):     # doublon exact déjà présent
                erreurs.append(f"{rel} : identique à « {os.path.relpath(dst, dossier)} » (laissé tel quel)")
                break
    return renommes, inconnus, erreurs


# Numéro à augmenter quand la lecture des bulletins est améliorée :
# tous les bulletins du dossier sont alors relus automatiquement.
VERSION_LECTURE = 4


def trouver_bulletin(sv, dossier=None):
    """Chemin actuel du bulletin d'où vient un service (retrouvé par son empreinte
    dans le dossier « commande », sinon à son emplacement d'origine), ou None."""
    emp = sv.get("empreinte", "")
    if emp:
        try:
            for f in _tous_les_pdf(dossier or dossier_commandes()):
                if _empreinte(f) == emp:
                    return f
        except OSError:
            pass
    f = sv.get("fichier", "")
    return f if f and os.path.exists(f) else None


# ---------------------------------------------------------------------------
#  Commandes reçues par mail (IMAP, Free par défaut) → dossier « commande »
#  (même fonctionnement que l'application Android : ReleveMail / CourrierImap)
# ---------------------------------------------------------------------------
def _version_mail():
    """Version de l'exe, inscrite par la recette GitHub dans version_build.json (« mail ») :
    PlanningPDF.exe = version manuelle, SANS mail (comme avant) ; PlanningPDF-mail.exe = avec les commandes par mail.
    Sans ce fichier (planning_pdf.py lancé directement, exe fabriqué sur le PC) : avec les commandes par mail."""
    for base in (getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__))):
        if not base:
            continue
        try:
            with open(os.path.join(base, FICHIER_VERSION), encoding="utf-8") as f:
                return bool(json.load(f).get("mail", True))
        except (OSError, ValueError, AttributeError):
            pass
    return True


MAIL_DISPONIBLE = _version_mail()          # False : version manuelle (aucune fonction mail : ni menu, ni relevé)
NOM_EXE = "PlanningPDF-mail.exe" if MAIL_DISPONIBLE else "PlanningPDF.exe"   # nom publié sur GitHub (même version)
MAIL_SERVEUR, MAIL_PORT = "imap.free.fr", 993
MAIL_JOURS_DEPART = 30                     # premier relevé : messages des 30 derniers jours
# Conditions pour garder un PDF : expéditeur EXACTEMENT l'un des expéditeurs choisis, et nom du fichier contenant
# l'un de ces mots (sans majuscules, accents, « _ » ni « - »). Mêmes valeurs que CourrierImap.NOMS_PDF (Android).
MAIL_NOMS_PDF = ("bulletin de commande", "contrairement")
MAIL_INTERVALLE_MS = 60 * 60 * 1000        # puis toutes les heures, tant que le programme est ouvert


def proteger(texte):
    """Mot de passe protégé par Windows (DPAPI : lisible seulement par ce compte Windows, sur ce PC)."""
    import base64
    if sys.platform.startswith("win"):
        import ctypes
        from ctypes import wintypes

        class BLOB(ctypes.Structure):
            _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]
        donnees = texte.encode("utf-8")
        entree = BLOB(len(donnees), ctypes.cast(ctypes.create_string_buffer(donnees, len(donnees)), ctypes.POINTER(ctypes.c_char)))
        sortie = BLOB()
        if not ctypes.windll.crypt32.CryptProtectData(ctypes.byref(entree), "PlanningPDF", None, None, None, 0, ctypes.byref(sortie)):
            raise OSError("protection du mot de passe impossible")
        try:
            return "dpapi:" + base64.b64encode(ctypes.string_at(sortie.pbData, sortie.cbData)).decode()
        finally:
            ctypes.windll.kernel32.LocalFree(sortie.pbData)
    return "b64:" + base64.b64encode(texte.encode("utf-8")).decode()      # hors Windows (essais)


def deproteger(protege):
    import base64
    if protege.startswith("dpapi:"):
        import ctypes
        from ctypes import wintypes

        class BLOB(ctypes.Structure):
            _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]
        donnees = base64.b64decode(protege[6:])
        entree = BLOB(len(donnees), ctypes.cast(ctypes.create_string_buffer(donnees, len(donnees)), ctypes.POINTER(ctypes.c_char)))
        sortie = BLOB()
        if not ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(entree), None, None, None, None, 0, ctypes.byref(sortie)):
            raise OSError("mot de passe à ressaisir (Commandes par mail)")
        try:
            return ctypes.string_at(sortie.pbData, sortie.cbData).decode("utf-8")
        finally:
            ctypes.windll.kernel32.LocalFree(sortie.pbData)
    if protege.startswith("b64:"):
        return base64.b64decode(protege[4:]).decode("utf-8")
    raise OSError("mot de passe à ressaisir (Commandes par mail)")


def _quoter_imap(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _normaliser_nom(s):
    import unicodedata
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[_\-.]+", " ", s.lower())).strip()


def nom_pdf_accepte(nom):
    """Le nom de la pièce jointe contient « bulletin de commande » ou « contrairement »."""
    n = _normaliser_nom(nom)
    return any(mot in n for mot in MAIL_NOMS_PDF)


NB_EXPEDITEURS = 3          # expéditeurs des commandes surveillés (mail), au plus


def expediteur_accepte(de, expediteurs):
    """L'adresse de l'en-tête From est exactement l'un des expéditeurs choisis."""
    from email.utils import parseaddr
    adresse = parseaddr(de or "")[1].strip().lower()
    return any(adresse == e.strip().lower() for e in expediteurs)


def pdf_du_message(brut, expediteurs=None):
    """Bulletins joints à un message (y compris dans une commande transférée) : [(nom, octets)].
    Gardés seulement si l'expéditeur est l'un de « expediteurs » (si donné) et si le nom du PDF le permet."""
    import email
    from email import policy
    msg = email.message_from_bytes(brut, policy=policy.default)
    pieces = []
    if expediteurs is not None and not expediteur_accepte(str(msg.get("From", "")), expediteurs):
        return pieces
    for partie in msg.walk():
        if partie.is_multipart():
            continue
        nom = partie.get_filename() or ""
        type_ = partie.get_content_type()
        if type_ != "application/pdf" and not (nom.lower().endswith(".pdf") and type_.startswith("application/")):
            continue
        donnees = partie.get_payload(decode=True) or b""
        if donnees[:4] == b"%PDF" and nom_pdf_accepte(nom):
            pieces.append((re.sub(r'[\\/:*?"<>|\r\n]', "_", nom).strip() or "commande.pdf", donnees))
    return pieces


def infos_message(brut):
    """De quoi répondre à un mail reçu (confirmation de réception) : adresse de réponse (Reply-To, sinon From),
    Message-ID et sujet."""
    import email
    from email import policy
    from email.utils import parseaddr
    try:
        msg = email.message_from_bytes(brut, policy=policy.default)
        rep = str(msg.get("Reply-To", "") or "") or str(msg.get("From", "") or "")
        return {"expediteur": parseaddr(rep)[1].strip().lower(), "message_id": str(msg.get("Message-ID", "") or "").strip(),
                "sujet": str(msg.get("Subject", "") or "")}
    except Exception:
        return {"expediteur": "", "message_id": "", "sujet": ""}


def relever_mail(adresse, mot_de_passe, expediteurs, uid_validite=0, dernier_uid=0,
                 serveur=MAIL_SERVEUR, port=MAIL_PORT, ssl=True, infos=None):
    """Lit la boîte (sans rien modifier : lecture seule, BODY.PEEK) ; renvoie
    ([(uid, nom, octets)], uid_validite, dernier_uid). Lève OSError avec un message clair.
    infos : dict complété par {uid: infos_message} (pour la confirmation de réception)."""
    import imaplib
    if not expediteurs:
        raise OSError("aucun expéditeur indiqué")
    try:
        imap = imaplib.IMAP4_SSL(serveur, port, timeout=30) if ssl else imaplib.IMAP4(serveur, port, timeout=30)
    except (OSError, imaplib.IMAP4.error) as ex:
        raise OSError(f"serveur {serveur} injoignable ({ex})")
    try:
        try:
            imap.login(adresse, mot_de_passe)
        except imaplib.IMAP4.error:
            raise OSError("connexion refusée : adresse ou mot de passe incorrect")
        typ, _ = imap.select("INBOX", readonly=True)
        if typ != "OK":
            raise OSError("boîte de réception introuvable")
        validite = int((imap.response("UIDVALIDITY")[1] or [b"0"])[0] or 0)
        neuf = not uid_validite or validite != uid_validite
        dernier = 0 if neuf else dernier_uid
        critere = "OR " * (len(expediteurs) - 1) + " ".join("FROM " + _quoter_imap(e) for e in expediteurs)
        if neuf:
            depuis = (dt.date.today() - dt.timedelta(days=MAIL_JOURS_DEPART))
            depuis = f"{depuis.day}-{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][depuis.month - 1]}-{depuis.year}"
            typ, data = imap.uid("SEARCH", None, f"SINCE {depuis} {critere}")
        else:
            typ, data = imap.uid("SEARCH", None, f"UID {dernier + 1}:* {critere}")
        if typ != "OK":
            raise OSError("recherche refusée par le serveur")
        uids = [int(x) for x in (data[0] or b"").split()]
        pieces, plus_grand = [], dernier
        for uid in uids:
            if not neuf and uid <= dernier_uid:
                continue                                  # « n:* » renvoie toujours le dernier message
            plus_grand = max(plus_grand, uid)
            typ, data = imap.uid("FETCH", str(uid), "(BODY.PEEK[])")
            brut = next((x[1] for x in data if isinstance(x, tuple)), None) if typ == "OK" else None
            if brut:
                trouves = [(uid, nom, octets) for nom, octets in pdf_du_message(brut, expediteurs)]
                pieces += trouves
                if trouves and infos is not None:
                    infos[uid] = infos_message(brut)
        return pieces, validite, plus_grand
    finally:
        try:
            imap.logout()
        except Exception:
            pass


# ---------------------------------------------------------------------------
#  Commandes manquantes : jours sans commande et recherche approfondie dans la boîte mail
# ---------------------------------------------------------------------------
JOURS_VERIFICATION = 365          # période vérifiée : les 12 derniers mois (au plus) jusqu'au dernier jour connu
MARGE_RECHERCHE = 60              # une commande arrive avant la période qu'elle couvre : on cherche 60 jours plus tôt
RECHERCHE_MAX_DOSSIER, RECHERCHE_MAX_PIECES = 3000, 400
_R_DOSSIER_IGNORE = re.compile(r"sent|envoy|draft|brouillon|outbox|boite d.envoi|notes|calendar|calendrier|contacts", re.I)


def bornes_verification(jours, aujourdhui=None):
    """(début, fin) de la vérification : du premier jour connu (au plus 12 mois avant aujourd'hui) au dernier jour
    connu ; None sans aucun jour."""
    connus = sorted(d for d, sv in jours.items() if sv)
    if not connus:
        return None
    aujourdhui = aujourdhui or dt.date.today()
    return max(connus[0], aujourdhui - dt.timedelta(days=JOURS_VERIFICATION)), connus[-1]


def periodes_sans_commande(jours, du, au):
    """Périodes de jours consécutifs sans aucun service entre du et au : [(début, fin, nombre de jours)]."""
    res, debut, d, dn = [], None, du, avec_dn(jours)
    while d <= au:
        vide = not dn.get(d)                   # descente de nuit (lendemain de la dernière nuit) : couverte
        if vide and debut is None:
            debut = d
        if not vide and debut is not None:
            res.append((debut, d - dt.timedelta(days=1), (d - debut).days))
            debut = None
        d += dt.timedelta(days=1)
    if debut is not None:
        res.append((debut, au, (au - debut).days + 1))
    return res


def bornes_annee(annee, aujourdhui=None):
    """Vérification d'une année (impôts) : du 1er janvier au 31 décembre, ou à aujourd'hui pour l'année en cours ;
    None si l'année n'a pas commencé."""
    aujourdhui = aujourdhui or dt.date.today()
    debut, fin = dt.date(annee, 1, 1), min(dt.date(annee, 12, 31), aujourdhui)
    return (debut, fin) if fin >= debut else None


def depuis_recherche(periodes, bornes):
    """Date de départ de la recherche dans la boîte : 60 jours avant la première période sans commande."""
    base = periodes[0][0] if periodes else (bornes[0] if bornes else dt.date.today() - dt.timedelta(days=JOURS_VERIFICATION))
    return base - dt.timedelta(days=MARGE_RECHERCHE)


def _utf7_imap(nom):
    """Nom de dossier IMAP (UTF-7 modifié, « &AOk- ») → texte lisible."""
    import base64

    def dec(m):
        b = m.group(1)
        if not b:
            return "&"
        b = b.replace(",", "/")
        try:
            return base64.b64decode(b + "=" * (-len(b) % 4)).decode("utf-16-be")
        except Exception:
            return m.group(0)
    return re.sub(r"&([A-Za-z0-9+,]*)-", dec, nom)


def _dossiers_imap(imap):
    """Dossiers à fouiller : tous ceux qu'on peut ouvrir, sauf envoyés, brouillons et autres non-courrier.
    [(nom brut, nom lisible)], la boîte de réception d'abord."""
    typ, data = imap.list()
    res = []
    if typ != "OK":
        return [("INBOX", "INBOX")]
    lignes, i = list(data or []), 0
    for x in lignes:
        if isinstance(x, tuple):                       # nom en littéral
            ligne = x[0].decode("utf-8", "replace") + '"' + x[1].decode("utf-8", "replace").replace('"', '\\"') + '"'
        elif isinstance(x, bytes):
            ligne = x.decode("utf-8", "replace")
        else:
            continue
        m = re.match(r'^\(([^)]*)\) (NIL|"(?:[^"\\]|\\.)*") (.+)$', ligne.strip())
        if not m:
            continue
        drapeaux, nom = m.group(1).lower(), m.group(3).strip()
        if nom.startswith('"') and nom.endswith('"'):
            nom = nom[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        if "\\noselect" in drapeaux or "\\nonexistent" in drapeaux or "\\sent" in drapeaux or "\\drafts" in drapeaux:
            continue
        lisible = _utf7_imap(nom)
        if nom.upper() != "INBOX" and _R_DOSSIER_IGNORE.search(lisible) and "\\junk" not in drapeaux and "\\trash" not in drapeaux:
            continue
        res.append((nom, lisible))
    res.sort(key=lambda x: (x[0].upper() != "INBOX", x[1].lower()))
    return res or [("INBOX", "INBOX")]


def _date_imap(d):
    return f"{d.day}-{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.month - 1]}-{d.year}"


def rechercher_commandes(adresse, mot_de_passe, expediteurs, depuis, connus=(), serveur=MAIL_SERVEUR, port=MAIL_PORT,
                         ssl=True, infos=None, avance=None):
    """Recherche approfondie (lecture seule) de bulletins dans TOUS les dossiers de la boîte depuis la date donnée,
    quel que soit le dernier relevé : PDF « bulletin de commande »/« contrairement » de n'importe quel expéditeur, et
    tout PDF des expéditeurs choisis (à vérifier : « nom_ok » faux). connus : md5 des PDF déjà là (ignorés).
    Renvoie (pièces [(clé, nom, octets, dossier, nom_ok)], rapport {dossiers [{nom, messages, trouves}], autres
    {adresse: nb}, deja, examines, limite}). avance(texte) : progression."""
    import imaplib
    import hashlib
    import email
    from email import policy
    from email.utils import parseaddr
    expediteurs = [e.strip().lower() for e in expediteurs if e and e.strip()]
    connus = set(connus)
    try:
        imap = imaplib.IMAP4_SSL(serveur, port, timeout=60) if ssl else imaplib.IMAP4(serveur, port, timeout=60)
    except (OSError, imaplib.IMAP4.error) as ex:
        raise OSError(f"serveur {serveur} injoignable ({ex})")
    pieces, rapport = [], {"dossiers": [], "autres": {}, "deja": 0, "examines": 0, "limite": False}
    vus = set()
    try:
        try:
            imap.login(adresse, mot_de_passe)
        except imaplib.IMAP4.error:
            raise OSError("connexion refusée : adresse ou mot de passe incorrect")
        for brut_nom, nom in _dossiers_imap(imap):
            if avance:
                avance(f"Dossier « {nom} »…")
            try:
                if imap.select(_quoter_imap(brut_nom), readonly=True)[0] != "OK":
                    continue
                typ, data = imap.uid("SEARCH", None, f"SINCE {_date_imap(depuis)}")
            except imaplib.IMAP4.error:
                continue
            if typ != "OK":
                continue
            uids = sorted(int(x) for x in (data[0] or b"").split())
            if len(uids) > RECHERCHE_MAX_DOSSIER:
                uids, rapport["limite"] = uids[-RECHERCHE_MAX_DOSSIER:], True
            info_d = {"nom": nom, "messages": len(uids), "trouves": 0}
            rapport["dossiers"].append(info_d)
            rapport["examines"] += len(uids)
            candidats = []
            for i in range(0, len(uids), 100):
                lot = ",".join(map(str, uids[i:i + 100]))
                try:
                    typ, data = imap.uid("FETCH", lot, "(UID BODYSTRUCTURE BODY.PEEK[HEADER.FIELDS (FROM)])")
                except imaplib.IMAP4.error:
                    continue
                if typ != "OK":
                    continue
                for bloc in _reponses_fetch(data):
                    m = re.search(r"\bUID (\d+)", bloc)
                    if not m:
                        continue
                    lit = re.search(r"HEADER\.FIELDS \([^)]*\)\]\s*\{(\d+)\}", bloc, re.I)
                    if lit:                                   # en-tête From en littéral, avant ou après la structure
                        n = int(lit.group(1))
                        entete = bloc[lit.end():lit.end() + n]
                        structure = bloc[:lit.start()] + bloc[lit.end() + n:]
                    else:
                        structure, entete = bloc, ""
                    de = re.search(r"From:(.*(?:\r?\n[ \t].*)*)", entete, re.I)
                    adr = parseaddr(de.group(1).replace("\r\n", " ").strip())[1].lower() if de else ""
                    if (adr in expediteurs and "pdf" in structure.lower()) or _bodystructure_commande(structure):
                        candidats.append(int(m.group(1)))
            for uid in candidats:
                if len(pieces) >= RECHERCHE_MAX_PIECES:
                    rapport["limite"] = True
                    break
                try:
                    typ, data = imap.uid("FETCH", str(uid), "(BODY.PEEK[])")
                except imaplib.IMAP4.error:
                    continue
                brut = next((x[1] for x in data if isinstance(x, tuple)), None) if typ == "OK" else None
                if not brut:
                    continue
                msg = email.message_from_bytes(brut, policy=policy.default)
                adr = parseaddr(str(msg.get("From", "")))[1].strip().lower()
                du_bon = adr in expediteurs
                cle = f"{nom}:{uid}"
                for partie in msg.walk():
                    if partie.is_multipart():
                        continue
                    nom_pj = partie.get_filename() or ""
                    type_ = partie.get_content_type()
                    if type_ != "application/pdf" and not (nom_pj.lower().endswith(".pdf") and type_.startswith("application/")):
                        continue
                    octets = partie.get_payload(decode=True) or b""
                    if octets[:4] != b"%PDF":
                        continue
                    nom_ok = nom_pdf_accepte(nom_pj)
                    if not nom_ok and not du_bon:
                        continue
                    if nom_ok and not du_bon:
                        rapport["autres"][adr or "?"] = rapport["autres"].get(adr or "?", 0) + 1
                    h = hashlib.md5(octets).hexdigest()
                    if h in connus or h in vus:
                        rapport["deja"] += 1 if h in connus and h not in vus else 0
                        vus.add(h)
                        continue
                    vus.add(h)
                    propre = re.sub(r'[\\/:*?"<>|\r\n]', "_", nom_pj).strip() or f"commande-{uid}.pdf"
                    pieces.append((cle, propre, octets, nom, nom_ok))
                    info_d["trouves"] += 1
                    if infos is not None:
                        infos[cle] = infos_message(brut)
        return pieces, rapport
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def est_bulletin(octets):
    """Le PDF est-il un bulletin de commande lisible (au moins un jour) ?"""
    fd, chemin = tempfile.mkstemp(suffix=".pdf")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(octets)
        return bool(lire_bulletin(chemin)["jours"])
    except Exception:
        return False
    finally:
        try:
            os.remove(chemin)
        except OSError:
            pass


# Boîtes mail proposées (regles.json, communes au PC et à Android) : nom, serveur IMAP, port, domaines, aide
FOURNISSEURS_MAIL = REGLES.get("fournisseurs_mail", [])
MAIL_NON_PRIS = REGLES.get("mail_non_pris_en_charge", {"domaines": [], "message": ""})
MAIL_JOURS_RECHERCHE, MAIL_MAX_RECHERCHE = 365, 500   # « Trouver les expéditeurs » : 500 derniers messages d'un an


def _domaine(adresse):
    return (adresse or "").strip().lower().rsplit("@", 1)[-1] if "@" in (adresse or "") else ""


def fournisseur_pour_adresse(adresse):
    """Fournisseur reconnu d'après le domaine de l'adresse (ex. …@orange.fr → Orange), sinon None."""
    d = _domaine(adresse)
    return next((f for f in FOURNISSEURS_MAIL if d and d in f.get("domaines", [])), None)


def fournisseur_pour_serveur(serveur):
    s = (serveur or "").strip().lower()
    return next((f for f in FOURNISSEURS_MAIL if f["serveur"] and f["serveur"] == s),
                next((f for f in FOURNISSEURS_MAIL if f["id"] == "autre"), None))


def mail_non_pris_en_charge(adresse):
    """Message d'explication si la boîte ne peut pas être relevée (Outlook, Hotmail, Proton…), sinon ""."""
    return MAIL_NON_PRIS.get("message", "") if _domaine(adresse) in MAIL_NON_PRIS.get("domaines", []) else ""


def _chaines_imap(texte):
    """Chaînes entre guillemets d'une réponse IMAP (BODYSTRUCTURE), décodées : mots encodés (=?utf-8?…?=)
    et paramètres RFC 2231 (utf-8''Bulletin%20de%20commande.pdf)."""
    from email.header import decode_header, make_header
    from urllib.parse import unquote
    sortie = []
    for s in re.findall(r'"((?:[^"\\]|\\.)*)"', texte):
        s = s.replace('\\"', '"').replace("\\\\", "\\")
        if "=?" in s:
            try:
                s = str(make_header(decode_header(s)))
            except Exception:
                pass
        m = re.match(r"^([\w-]+)'[\w-]*'(.*)$", s)
        if m:
            try:
                s = unquote(m.group(2), encoding=m.group(1) or "utf-8", errors="replace")
            except LookupError:
                s = unquote(m.group(2))
        sortie.append(s)
    return sortie


def _bodystructure_commande(texte):
    """Le message porte (d'après sa structure, sans le télécharger) un PDF nommé « bulletin de commande »/« contrairement »."""
    return "pdf" in texte.lower() and any(nom_pdf_accepte(s) for s in _chaines_imap(texte))


def _reponses_fetch(data):
    """Regroupe la réponse d'imaplib à un FETCH en un texte par message (littéraux inclus)."""
    blocs = []
    for x in data or []:
        if isinstance(x, tuple):
            texte = x[0].decode("utf-8", "replace") + x[1].decode("utf-8", "replace")
        elif isinstance(x, bytes):
            texte = x.decode("utf-8", "replace")
        else:
            continue
        if re.match(r"^\d+ \(", texte) or not blocs:
            blocs.append(texte)
        else:
            blocs[-1] += texte
    return blocs


def chercher_expediteurs(adresse, mot_de_passe, serveur=MAIL_SERVEUR, port=MAIL_PORT, ssl=True,
                         jours=MAIL_JOURS_RECHERCHE, maxi=MAIL_MAX_RECHERCHE):
    """Expéditeurs des messages récents qui portent un bulletin de commande (lecture seule, rien n'est téléchargé
    sauf la structure et l'en-tête From) : [{adresse, nom, nb, dernier}] du plus fréquent au moins fréquent."""
    import imaplib
    from email.utils import parseaddr, parsedate_to_datetime
    from email.header import decode_header, make_header
    try:
        imap = imaplib.IMAP4_SSL(serveur, port, timeout=30) if ssl else imaplib.IMAP4(serveur, port, timeout=30)
    except (OSError, imaplib.IMAP4.error) as ex:
        raise OSError(f"serveur {serveur} injoignable ({ex})")
    try:
        try:
            imap.login(adresse, mot_de_passe)
        except imaplib.IMAP4.error:
            raise OSError("connexion refusée : adresse ou mot de passe incorrect")
        if imap.select("INBOX", readonly=True)[0] != "OK":
            raise OSError("boîte de réception introuvable")
        depuis = dt.date.today() - dt.timedelta(days=jours)
        depuis = f"{depuis.day}-{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][depuis.month - 1]}-{depuis.year}"
        typ, data = imap.uid("SEARCH", None, f"SINCE {depuis}")
        if typ != "OK":
            raise OSError("recherche refusée par le serveur")
        uids = sorted(int(x) for x in (data[0] or b"").split())[-maxi:]
        retenus = []
        for i in range(0, len(uids), 100):
            lot = ",".join(map(str, uids[i:i + 100]))
            typ, data = imap.uid("FETCH", lot, "(UID BODYSTRUCTURE)")
            if typ != "OK":
                continue
            for bloc in _reponses_fetch(data):
                m = re.search(r"\bUID (\d+)", bloc)
                if m and _bodystructure_commande(bloc):
                    retenus.append(int(m.group(1)))
        trouves = {}
        for i in range(0, len(retenus), 100):
            lot = ",".join(map(str, retenus[i:i + 100]))
            typ, data = imap.uid("FETCH", lot, "(UID BODY.PEEK[HEADER.FIELDS (FROM DATE)])")
            if typ != "OK":
                continue
            for x in data or []:
                if not isinstance(x, tuple):
                    continue
                entetes = x[1].decode("utf-8", "replace")
                de = re.search(r"^From:(.*(?:\r?\n[ \t].*)*)", entetes, re.I | re.M)
                if not de:
                    continue
                try:
                    de_txt = str(make_header(decode_header(de.group(1).replace("\r\n", "").replace("\n", "").strip())))
                except Exception:
                    de_txt = de.group(1).strip()
                nom, adr = parseaddr(de_txt)
                adr = adr.strip().lower()
                if not adr or "@" not in adr:
                    continue
                date = None
                d = re.search(r"^Date:(.*)$", entetes, re.I | re.M)
                if d:
                    try:
                        date = parsedate_to_datetime(d.group(1).strip()).date()
                    except (TypeError, ValueError):
                        date = None
                t = trouves.setdefault(adr, {"adresse": adr, "nom": nom.strip(), "nb": 0, "dernier": None})
                t["nb"] += 1
                if nom.strip() and not t["nom"]:
                    t["nom"] = nom.strip()
                if date and (t["dernier"] is None or date > t["dernier"]):
                    t["dernier"] = date
        return sorted(trouves.values(), key=lambda t: (-t["nb"], t["adresse"]))
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def ranger_pieces_mail(pieces, dossier=None, infos=None, recus=None):
    """Dépose les PDF reçus dans le dossier « commande » (sauf s'il y est déjà) ; renvoie les chemins créés.
    infos {uid: infos_message} et recus (dict) : recus[md5 du PDF] = expéditeur, Message-ID, sujet, nom, date."""
    import hashlib
    dossier = dossier or dossier_commandes()
    connus = set()
    for f in _tous_les_pdf(dossier):
        try:
            with open(f, "rb") as fh:
                connus.add(hashlib.md5(fh.read()).hexdigest())
        except OSError:
            pass
    crees = []
    for _uid, nom, octets in pieces:
        h = hashlib.md5(octets).hexdigest()
        if h in connus:
            continue
        connus.add(h)
        base, ext = os.path.splitext(nom if nom.lower().endswith(".pdf") else nom + ".pdf")
        chemin, k = os.path.join(dossier, base + ext), 2
        while os.path.exists(chemin):
            chemin, k = os.path.join(dossier, f"{base} ({k}){ext}"), k + 1
        with open(chemin, "wb") as fh:
            fh.write(octets)
        crees.append(chemin)
        if recus is not None:
            recus[h] = dict((infos or {}).get(_uid, {}), nom=os.path.basename(chemin),
                            recu=dt.datetime.now().isoformat(timespec="minutes"))
    return crees


# ---------------------------------------------------------------------------
#  Confirmation de réception d'une commande (message à l'expéditeur)
# ---------------------------------------------------------------------------
CONF_DEFAUT = REGLES.get("confirmation", {
    "sujet": "Bien reçu : {type} du {debut} au {fin}",
    "corps": "Bonjour,\n\nJe vous confirme la bonne réception de la {type} du {debut} au {fin} (édition du {edition}).\n\nCordialement,\n{agent}"})
R_ADRESSE = re.compile(r"^[^@\s<>\"]+@[^@\s<>\"]+\.[^@\s<>\"]+$")


def nom_agent(agent):
    """« AGENT EXEMPLE » → « Agent Exemple »."""
    return re.sub(r"(^|[\s-])(\w)", lambda m: m.group(1) + m.group(2).upper(), (agent or "").lower())


def remplir_modele(modele, c):
    """Remplace {type} {debut} {fin} {edition} {agent} {fichier} (c : contrairement, debut, fin, edition, agent, fichier)."""
    ed = c.get("edition")
    val = {"type": "commande « contrairement »" if c.get("contrairement") else "commande",
           "debut": c["debut"].strftime("%d/%m/%Y") if c.get("debut") else "",
           "fin": c["fin"].strftime("%d/%m/%Y") if c.get("fin") else "",
           "edition": ed.strftime("%d/%m/%Y à %Hh%M") if ed else "",
           "agent": nom_agent(c.get("agent", "")), "fichier": c.get("fichier", "")}
    t = re.sub(r"\{(type|debut|fin|edition|agent|fichier)\}", lambda m: val[m.group(1)], modele or "")
    return t.replace(" (édition du )", "").replace(" du  au ", " ")


def envoyer_confirmation(serveur, port, adresse, mot_de_passe, a, sujet, corps, en_reponse_a="", contexte=None, piece=None,
                         accuse=False, message_id=None):
    """Envoie la confirmation (SMTP authentifié, toujours chiffré : port 465 = SSL, sinon STARTTLS obligatoire).
    accuse : demande un accusé de réception — de lecture (Disposition-Notification-To, la messagerie du destinataire
    propose de le renvoyer) et de remise (DSN, si le serveur d'envoi le permet). Renvoie True si la remise a pu être
    demandée au serveur. Lève OSError avec un message clair."""
    import smtplib
    import ssl as ssl_
    from email.message import EmailMessage
    from email.utils import formatdate, make_msgid
    if not (serveur or "").strip():
        raise OSError("serveur d'envoi (SMTP) non indiqué")
    if not R_ADRESSE.match((a or "").strip()):
        raise OSError("adresse du destinataire incorrecte")
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = adresse, a.strip(), sujet or ""
    m["Date"] = formatdate(localtime=True)
    m["Message-ID"] = message_id or make_msgid(domain=adresse.rsplit("@", 1)[-1] if "@" in adresse else None)
    if re.match(r"^<[^<>\s]+>$", (en_reponse_a or "").strip()):
        m["In-Reply-To"] = m["References"] = en_reponse_a.strip()
    if accuse:                                  # accusé de lecture : réponse attendue à l'adresse d'envoi
        m["Disposition-Notification-To"] = adresse
        m["Return-Receipt-To"] = adresse
    m.set_content(corps or "", charset="utf-8")
    if piece:                                   # (nom, octets) : PDF joint (ex. formulaire DII rempli)
        m.add_attachment(piece[1], maintype="application", subtype="pdf", filename=piece[0])
    ctx = contexte or ssl_.create_default_context()
    try:
        if int(port) == 465:
            smtp = smtplib.SMTP_SSL(serveur.strip(), int(port), timeout=30, context=ctx)
        else:
            smtp = smtplib.SMTP(serveur.strip(), int(port), timeout=30)
            smtp.ehlo()
            if not smtp.has_extn("starttls"):
                smtp.quit()
                raise OSError("le serveur n'accepte pas de connexion chiffrée sur ce port (essayez 465)")
            smtp.starttls(context=ctx)
            smtp.ehlo()
    except OSError as ex:
        if "chiffrée" in str(ex):
            raise
        raise OSError(f"serveur d'envoi {serveur} injoignable ({ex})")
    try:
        try:
            smtp.login(adresse, mot_de_passe)
        except smtplib.SMTPAuthenticationError:
            raise OSError("envoi refusé : adresse ou mot de passe incorrect (ou mot de passe d'application nécessaire)")
        except smtplib.SMTPException as ex:
            raise OSError(f"authentification impossible ({ex})")
        dsn = bool(accuse and smtp.has_extn("dsn"))   # accusé de remise : avis du serveur quand le mail est livré
        try:
            if dsn:
                envid = "".join(ch if 33 <= ord(ch) <= 126 and ch not in "+=" else f"+{ord(ch):02X}" for ch in m["Message-ID"])
                smtp.send_message(m, mail_options=["RET=HDRS", f"ENVID={envid}"], rcpt_options=["NOTIFY=SUCCESS,FAILURE"])
            else:
                smtp.send_message(m)
        except smtplib.SMTPRecipientsRefused:
            raise OSError("destinataire refusé par le serveur")
        except smtplib.SMTPException as ex:
            raise OSError(f"envoi refusé par le serveur ({ex})")
    finally:
        try:
            smtp.quit()
        except Exception:
            pass
    return dsn


# ---- suivi des DII envoyées : accusés de remise / de lecture et réponses retrouvés dans la boîte de réception.
# Chaque envoi direct est gardé (préférence « dii_envois ») avec son Message-ID ; la boîte est fouillée (lecture
# seule) pendant 30 jours pour les messages qui citent ce Message-ID. Même logique que AccusesDII.java (Android).
DII_SUIVI_JOURS = 30
_MOIS_IMAP = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def classer_retour(brut, message_id):
    """Nature d'un message reçu qui cite message_id : "remise", "echec", "retard", "lecture", "reponse" ou ""."""
    if isinstance(brut, bytes):
        brut = brut.decode("utf-8", "replace")
    coupe = re.split(r"\r?\n\r?\n", brut, maxsplit=1)
    entete = re.sub(r"\r?\n[ \t]+", " ", coupe[0])
    mid = (message_id or "").strip().lower()
    propre = re.search(r"(?im)^message-id:\s*(\S+)", entete)
    if propre and propre.group(1).strip().lower() == mid:
        return ""                              # le message envoyé lui-même (copie reçue)
    bas = brut.lower()
    sujet = (re.search(r"(?im)^subject:\s*(.*)$", entete) or [None, ""])[1].strip().lower()
    if "disposition-notification" in bas:
        d = re.search(r"(?im)^disposition:\s*[^;\r\n]*;\s*([a-z-]+)", brut)
        return "lecture" if not d or d.group(1).lower() == "displayed" else ""
    if "delivery-status" in bas:
        actions = [a.lower() for a in re.findall(r"(?im)^action:\s*([a-z]+)", brut)]
        if "failed" in actions:
            return "echec"
        if any(a in ("delivered", "relayed", "expanded") for a in actions):
            return "remise"
        if "delayed" in actions:
            return "retard"
        return ""
    if re.match(r"^(lu|read|lecture)\s*:", sujet):              # accusés « maison » (Exchange, Outlook…)
        return "lecture"
    if re.match(r"^(remis|delivered|distribu[ée])\s*:", sujet):
        return "remise"
    refs = " ".join(m.group(1) for m in re.finditer(r"(?im)^(?:in-reply-to|references):\s*(.*)$", entete)).lower()
    if mid and mid in refs:
        return "reponse"
    return ""


# « Cadre réservé à l'établissement », partie 1 (avis de réception de la DII de participation) : champs à trouver remplis
DII_ETAB1 = [("Text12", "n° de la DII"), ("Nom et prénom du représentant du lEmployeur", "représentant de l'employeur"),
             ("Fonction", "fonction"), ("Service", "service"), ("Text29", "nom de l'agent"), ("Text30", "date de réception"),
             ("Text31", "heure de réception"), ("Group1", "mode de réception (remise directe, téléphone, mail)"),
             ("Text25", "lieu (« A … »)"), ("Text26", "date (« le … »)")]


# partie 2 du cadre établissement (avis de réception de la renonciation / de la reprise) : exigée si l'agent a rempli sa partie 2
DII_ETAB2 = [("Group280", "renonciation ou reprise (partie 2)"),
             ("Nom et prénom du représentant du lEmployeur_2", "représentant de l'employeur (partie 2)"),
             ("Fonction_2", "fonction (partie 2)"), ("Service_2", "service (partie 2)"), ("Text33", "nom de l'agent (partie 2)"),
             ("Text34", "date de réception (partie 2)"), ("Text35", "heure de réception (partie 2)"),
             ("Group2", "mode de réception (partie 2)"), ("Text37", "lieu (partie 2)"), ("Text38", "date (partie 2)")]


def _date_champ(t):
    """« 03/11/26 » ou « 03/11/2026 » → date, sinon None."""
    m = re.search(r"(\d{1,2})\s*/\s*(\d{1,2})\s*/\s*(\d{2,4})", t or "")
    if not m:
        return None
    a = int(m.group(3))
    try:
        return dt.date(a + 2000 if a < 100 else a, int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def avis_etablissement_dii(octets):
    """PDF reçu → None si ce n'est pas un formulaire DII avec le « Cadre réservé à l'établissement » commencé ; sinon
    {complet, manque [..], jour (date de grève de la partie 1 de l'agent, ou None), nom (agent), partie2, lisible}.
    Complet : partie 1 du cadre établissement remplie, et sa partie 2 aussi si l'agent a rempli la sienne.
    Formulaire aplati ou scanné (plus de champs) : complet False, lisible False."""
    import io
    from pypdf import PdfReader
    try:
        r = PdfReader(io.BytesIO(octets))
        champs = r.get_fields() or {}
    except Exception:
        return None
    val = lambda nom: str((champs.get(nom) or {}).get("/V") or "").strip()
    rempli = lambda nom: val(nom) not in ("", "/Off", "Off")
    if DII_CHAMPS["nom1"] not in champs or "Group1" not in champs:
        try:
            texte = (r.pages[0].extract_text() or "").upper()
        except Exception:
            texte = ""
        if "DII" in texte and "RESERV" in texte.replace("É", "E"):
            return {"complet": False, "lisible": False, "jour": None, "nom": "", "partie2": False,
                    "manque": ["cadre illisible automatiquement (formulaire imprimé, scanné ou aplati) : à vérifier vous-même"]}
        return None
    manque1 = [lib for nom, lib in DII_ETAB1 if not rempli(nom)]
    partie2 = rempli(DII_CHAMPS["nom2"]) or rempli(DII_CHAMPS["choix"])
    manque2 = [lib for nom, lib in DII_ETAB2 if not rempli(nom)] if partie2 else []
    if len(manque1) >= len(DII_ETAB1) - 1 and (not partie2 or len(manque2) >= len(DII_ETAB2)):
        return None                            # cadre établissement vide (n° de DII seul) : pas un avis
    return {"complet": not manque1 and not manque2, "manque": manque1 + manque2, "lisible": True,
            "jour": _date_champ(val(DII_CHAMPS["gDu"])), "nom": val(DII_CHAMPS["nom1"]) or val(DII_CHAMPS["nom2"]),
            "partie2": partie2}


def relever_avis_dii(expediteurs, deja, adresse, mot_de_passe, serveur=None, port=None, ssl=True, jours=60):
    """Messages des expéditeurs des avis DII (service DII de l'établissement) des « jours » derniers jours, pas encore
    vus (deja : {"v": UIDVALIDITY, "uids": [..]}, complété) : [(quand, nom du PDF, octets, avis)] pour chaque formulaire
    DII joint (avis : avis_etablissement_dii). Lecture seule. Lève OSError (message clair)."""
    import imaplib
    import email
    from email import policy
    from email.utils import parsedate_to_datetime
    exps = [e.strip() for e in expediteurs if e and "@" in e]
    if not exps:
        return []
    serveur, port = serveur or MAIL_SERVEUR, int(port or MAIL_PORT)
    try:
        imap = imaplib.IMAP4_SSL(serveur, port, timeout=30) if ssl else imaplib.IMAP4(serveur, port, timeout=30)
    except (OSError, imaplib.IMAP4.error) as ex:
        raise OSError(f"serveur {serveur} injoignable ({ex})")
    res = []
    try:
        try:
            imap.login(adresse, mot_de_passe)
        except imaplib.IMAP4.error:
            raise OSError("connexion refusée : adresse ou mot de passe incorrect")
        if imap.select("INBOX", readonly=True)[0] != "OK":
            raise OSError("boîte de réception introuvable")
        validite = int((imap.response("UIDVALIDITY")[1] or [b"0"])[0] or 0)
        if deja.get("v") != validite:
            deja.clear()
            deja.update({"v": validite, "uids": []})
        vus = set(deja.get("uids") or [])
        d = dt.date.today() - dt.timedelta(days=jours)
        depuis = f"{d.day}-{_MOIS_IMAP[d.month - 1]}-{d.year}"
        uids = []
        for e in exps:
            typ, data = imap.uid("SEARCH", None, f'SINCE {depuis} FROM "{e.replace(chr(34), "")}"')
            if typ == "OK":
                uids += [x.decode() for x in (data[0] or b"").split() if x.decode() not in uids]
        for uid in sorted(uids, key=int):
            if uid in vus:
                continue
            typ, msg = imap.uid("FETCH", uid, "(BODY.PEEK[])")
            brut = next((x[1] for x in msg or [] if isinstance(x, tuple)), b"")
            if not brut:
                continue
            vus.add(uid)
            mm = email.message_from_bytes(brut, policy=policy.default)
            try:
                quand = parsedate_to_datetime(str(mm.get("Date"))).astimezone().replace(tzinfo=None)
            except (TypeError, ValueError):
                quand = dt.datetime.now()
            for part in mm.walk():
                nom = part.get_filename() or ""
                if part.get_content_type() != "application/pdf" and not nom.lower().endswith(".pdf"):
                    continue
                octets = part.get_payload(decode=True) or b""
                avis = avis_etablissement_dii(octets)
                if avis is not None:
                    res.append((quand, nom, octets, avis))
        deja["uids"] = sorted(vus, key=int)[-500:]
    finally:
        try:
            imap.logout()
        except Exception:
            pass
    return res


def verifier_accuses_dii(envois, adresse, mot_de_passe, serveur=None, port=None, ssl=True):
    """Fouille la boîte pour chaque envoi récent ; complète les envois (dates « jj/mm/aaaa hh:mm » de remise, lecture,
    réponse, échec, retard, avis de l'établissement) et renvoie la liste des nouveautés [(envoi, nature)].
    Les avis de l'établissement (formulaire renvoyé) sont relevés à part : relever_avis_dii. Lève OSError."""
    import imaplib
    from email.utils import parsedate_to_datetime
    serveur, port = serveur or MAIL_SERVEUR, int(port or MAIL_PORT)
    maintenant = dt.datetime.now()
    a_voir = [e for e in envois if e.get("id") and
              (maintenant - dt.datetime.fromisoformat(e.get("le", maintenant.isoformat()))).days <= DII_SUIVI_JOURS]
    if not a_voir:
        return []
    try:
        imap = imaplib.IMAP4_SSL(serveur, port, timeout=30) if ssl else imaplib.IMAP4(serveur, port, timeout=30)
    except (OSError, imaplib.IMAP4.error) as ex:
        raise OSError(f"serveur {serveur} injoignable ({ex})")
    nouveaux = []
    try:
        try:
            imap.login(adresse, mot_de_passe)
        except imaplib.IMAP4.error:
            raise OSError("connexion refusée : adresse ou mot de passe incorrect")
        if imap.select("INBOX", readonly=True)[0] != "OK":
            raise OSError("boîte de réception introuvable")
        for e in a_voir:
            d = dt.datetime.fromisoformat(e["le"]).date() - dt.timedelta(days=1)
            depuis = f"{d.day}-{_MOIS_IMAP[d.month - 1]}-{d.year}"
            cle = e["id"].strip("<>").replace('"', "")
            typ, data = imap.uid("SEARCH", None, f'SINCE {depuis} TEXT "{cle}"')
            uids = (data[0] or b"").split() if typ == "OK" else []
            for uid in sorted(uids, key=int)[-25:]:
                typ, msg = imap.uid("FETCH", uid, "(BODY.PEEK[])")
                brut = next((x[1] for x in msg or [] if isinstance(x, tuple)), b"")
                if not brut:
                    continue
                quand = maintenant
                m = re.search(rb"(?im)^date:\s*(.+)$", brut.split(b"\r\n\r\n", 1)[0])
                if m:
                    try:
                        quand = parsedate_to_datetime(m.group(1).decode("ascii", "replace").strip()).astimezone().replace(tzinfo=None)
                    except (TypeError, ValueError):
                        pass
                nature = classer_retour(brut, e["id"])
                if nature and not e.get(nature):
                    e[nature] = quand.strftime("%d/%m/%Y %H:%M")
                    nouveaux.append((e, nature))
    finally:
        try:
            imap.logout()
        except Exception:
            pass
    return nouveaux


DII_NATURES = {"remise": "remise au destinataire", "lecture": "lue par le destinataire", "reponse": "réponse reçue",
               "echec": "ÉCHEC de remise (non distribuée)", "retard": "remise retardée",
               "avis": "AVIS DE RÉCEPTION de l'établissement reçu (cadre partie 1 rempli)",
               "avis_incomplet": "réponse de l'établissement reçue, cadre partie 1 INCOMPLET"}


def resume_suivi_dii(e):
    """« Envoyée le … à … — remise le … · lue le … » pour un envoi gardé."""
    le = dt.datetime.fromisoformat(e["le"]).strftime("%d/%m/%Y %H:%M") if e.get("le") else ""
    court = {"remise": "remise", "lecture": "lue", "reponse": "réponse", "echec": "ÉCHEC de remise", "retard": "retard",
             "avis": "AVIS DE RÉCEPTION de l'établissement"}
    etats = [f"{court[k]} le {e[k]}" for k in ("remise", "lecture", "reponse", "echec", "retard", "avis") if e.get(k)]
    if e.get("avis_incomplet") and not e.get("avis"):
        etats.append(f"réponse de l'établissement le {e['avis_incomplet'].get('le', '')} : cadre partie 1 incomplet "
                     f"(manque : {', '.join(e['avis_incomplet'].get('manque') or [])})")
    if e.get("greve_au_retour") and not e.get("avis"):
        etats.append("grève mise au planning à la réception de l'avis de l'établissement")
    if not etats:
        etats = ["en attente d'accusé" if e.get("accuse") else "sans accusé demandé"]
    return f"DII envoyée le {le} à {e.get('a', '')} — " + " · ".join(etats)


# ---- formulaire DII (déclaration individuelle d'intention) : le PDF vierge est choisi par l'utilisateur et gardé dans
# son dossier de données (jamais publié avec le programme). Mêmes champs que l'application Android.
DII_CHAMPS = {
    "etab": "Text1", "pDu": "Text2", "pDuH": "Text3", "pDuM": "Text4", "pAu": "Text5", "pAuH": "Text6", "pAuM": "Text7",
    "nom1": "NOM DE LAGENT", "prenom1": "PRENOM", "cp1": "CP", "entite": "ETABLISSEMENT ENTITE",
    "gDu": "Text8", "gH": "Text9", "gM": "Text10", "lieu1": "Text11", "date1": "Text13,5", "sign1": "Signature11_es_:signer:signature",
    "nom2": "NOM DE LAGENT_2", "prenom2": "PRENOM_2", "cp2": "CP_2", "num": "Text12", "choix": "Group281",
    "rDu": "Text16", "rH": "Text17", "rM": "Text18", "lieu2": "Text19", "date2": "Text21", "sign2": "Signature22_es_:signer:signature",
}
DII_RENONCER, DII_REPRENDRE = "/Choix3", "/Choix7"


def chemin_modele_dii():
    return os.path.join(dossier_donnees(), "formulaire-dii.pdf")


def garder_modele_dii(chemin):
    """Vérifie que le PDF est bien le formulaire DII (champs attendus) et le garde dans le dossier de données."""
    import shutil
    from pypdf import PdfReader
    champs = PdfReader(chemin).get_fields() or {}
    manquants = [DII_CHAMPS[k] for k in ("nom1", "gDu", "nom2", "choix") if DII_CHAMPS[k] not in champs]
    if manquants:
        raise OSError("ce PDF n'est pas le formulaire DII attendu (champs à remplir introuvables)")
    shutil.copyfile(chemin, chemin_modele_dii())


def adresse_modele_dii(modele=None):
    """Adresse mail écrite dans l'en-tête du formulaire vierge (en haut à gauche) : destinataire proposé. "" si aucune."""
    try:
        from pypdf import PdfReader
        texte = PdfReader(modele or chemin_modele_dii()).pages[0].extract_text() or ""
    except Exception:
        return ""
    m = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[a-z]{2,}", texte)
    return m.group(0).rstrip(".") if m else ""


def horaires_service(services, jour):
    """(début, fin, date de fin) de la journée de travail d'après la commande (« HH:MM ») : début du premier horaire
    AUTO et fin du dernier horaire AUTO ; sans AUTO, prise (PS) et fin (FS) de service ; sinon première et dernière
    heure des plages. Fin le lendemain pour une nuit. Rien : ("", "", jour)."""
    hh = lambda h, m: f"{int(h):02d}:{m}"
    for sv in services or []:
        h = sv.get("horaires", "") or ""
        autos = re.findall(r"\bAUTO\s+(\d{1,2}):(\d{2})\s*[–-]?\s*(\d{1,2}):(\d{2})", h)
        ps, fs = re.search(r"\bPS\s+(\d{1,2}):(\d{2})", h), list(re.finditer(r"\bFS\s+(\d{1,2}):(\d{2})", h))
        if autos:
            debut, fin = hh(*autos[0][:2]), hh(*autos[-1][2:])
        elif ps:
            debut, fin = hh(*ps.groups()), (hh(*fs[-1].groups()) if fs else "")
        else:
            t = re.findall(r"(\d{1,2}):(\d{2})", h)
            if not t:
                continue
            debut, fin = hh(*t[0]), (hh(*t[-1]) if len(t) > 1 else "")
        return debut, fin, (jour + dt.timedelta(days=1) if fin and fin <= debut else jour)
    return "", "", jour

def remplir_dii(v, signature=None, modele=None):
    """Remplit le « Cadre réservé à l'agent » (parties 1 et/ou 2) ; v : dict (dates dt.date, heures « HH:MM »).
    signature : image (PNG/JPEG) posée dans le cadre « Signature » de chaque partie remplie. Renvoie les octets du PDF."""
    import io
    from pypdf import PdfReader, PdfWriter, Transformation
    r = PdfReader(modele or chemin_modele_dii())
    w = PdfWriter(clone_from=r)
    court = lambda d: d.strftime("%d/%m/%y") if d else ""
    val = {}

    def hm(h, ch, cm):
        a, _, b = (h or "").partition(":")
        val[DII_CHAMPS[ch]], val[DII_CHAMPS[cm]] = a, b
    val[DII_CHAMPS["etab"]] = v.get("etab", "")
    val[DII_CHAMPS["pDu"]] = court(v.get("pDu"))
    hm(v.get("pDuH"), "pDuH", "pDuM")
    val[DII_CHAMPS["pAu"]] = court(v.get("pAu"))
    hm(v.get("pAuH"), "pAuH", "pAuM")
    if v.get("p1"):
        val.update({DII_CHAMPS["nom1"]: v.get("nom", ""), DII_CHAMPS["prenom1"]: v.get("prenom", ""), DII_CHAMPS["cp1"]: v.get("cp", ""),
                    DII_CHAMPS["entite"]: v.get("entite", ""), DII_CHAMPS["gDu"]: court(v.get("gDu")), DII_CHAMPS["lieu1"]: v.get("lieu", ""),
                    DII_CHAMPS["date1"]: v["date"].strftime("%d/%m/%Y") if v.get("date") else ""})
        hm(v.get("gH"), "gH", "gM")
    if v.get("p2"):
        val.update({DII_CHAMPS["nom2"]: v.get("nom", ""), DII_CHAMPS["prenom2"]: v.get("prenom", ""), DII_CHAMPS["cp2"]: v.get("cp", ""),
                    DII_CHAMPS["num"]: v.get("num", ""), DII_CHAMPS["lieu2"]: v.get("lieu", ""), DII_CHAMPS["date2"]: court(v.get("date")),
                    DII_CHAMPS["choix"]: DII_REPRENDRE if v.get("choix") == "reprendre" else DII_RENONCER})
        if v.get("choix") == "reprendre":
            val[DII_CHAMPS["rDu"]] = court(v.get("rDu"))
            hm(v.get("rH"), "rH", "rM")
    page = w.pages[0]
    w.update_page_form_field_values(page, val, auto_regenerate=False)   # apparence écrite pour chaque champ texte
    af = w._root_object.get("/AcroForm")
    if af is not None:                         # pas de régénération par le lecteur : les cases gardent leur dessin d'origine
        from pypdf.generic import BooleanObject, NameObject
        af.get_object()[NameObject("/NeedAppearances")] = BooleanObject(False)
    if signature:
        from PIL import Image
        img = Image.open(signature).convert("RGBA")
        from PIL import ImageChops
        boite = ImageChops.invert(Image.alpha_composite(Image.new("RGBA", img.size, "white"), img).convert("L")).getbbox()
        if boite:                              # rognée au trait (+ marge) : la signature remplit mieux le cadre
            m = 6
            img = img.crop((max(0, boite[0] - m), max(0, boite[1] - m), min(img.width, boite[2] + m), min(img.height, boite[3] + m)))
        fond = Image.new("RGB", img.size, (255, 255, 255))
        fond.paste(img, mask=img.split()[3])
        tampon = io.BytesIO()
        fond.save(tampon, "PDF", resolution=72)
        calque = PdfReader(io.BytesIO(tampon.getvalue())).pages[0]
        lw, lh = float(calque.mediabox.width), float(calque.mediabox.height)
        for cle, oui in (("sign1", v.get("p1")), ("sign2", v.get("p2"))):
            if not oui:
                continue
            rect = None
            for a in page.get("/Annots", []):
                a = a.get_object()
                if a.get("/T") == DII_CHAMPS[cle]:
                    rect = [float(x) for x in a["/Rect"]]
            if not rect:
                continue
            x0, y0, x1, y1 = rect
            k = min((x1 - x0 - 4) / lw, (y1 - y0 + 12) / lh)     # un peu plus haut que le cadre : signature lisible
            page.merge_transformed_page(calque, Transformation().scale(k, k).translate(x0 + 2, y0 + (y1 - y0 - lh * k) / 2))
    out = io.BytesIO()
    w.write(out)
    return out.getvalue()


def mailto(a, sujet, corps):
    """Lien « mailto: » : la messagerie du PC s'ouvre avec le message prêt (version sans envoi direct)."""
    from urllib.parse import quote
    return f"mailto:{(a or '').strip()}?subject={quote(sujet or '')}&body={quote(corps or '')}"


def chemin_par_empreinte(emp, dossier=None):
    """Fichier du dossier « commande » dont l'empreinte md5 est emp (ou None)."""
    for f in _tous_les_pdf(dossier or dossier_commandes()):
        try:
            if _empreinte(f) == emp:
                return f
        except OSError:
            pass
    return None


def synchroniser_dossier(planning, dossier=None, changements=None):
    """Ajoute au planning les bulletins du dossier « commande » pas encore lus.
    Renvoie (nb bulletins lus, jours mis à jour, jours ignorés, erreurs)."""
    dossier = dossier or dossier_commandes()
    if getattr(planning, "version_lecture", 0) != VERSION_LECTURE:
        planning.importes = {}                 # lecture améliorée : on relit tout
        planning.version_lecture = VERSION_LECTURE
    nouveaux, erreurs = [], []
    for f in sorted(_tous_les_pdf(dossier)):
        try:
            emp = _empreinte(f)
        except OSError:
            continue
        if emp in planning.importes:
            continue
        rel = os.path.relpath(f, dossier)
        try:
            info = lire_bulletin(f)
        except Exception as ex:
            planning.importes[emp] = "ignoré : " + rel
            if R_DEJA_NOMME.match(os.path.basename(f)) or R_DEJA_NOMME_C.match(os.path.basename(f)):
                erreurs.append(f"{rel} : {ex}")
            continue
        planning.importes[emp] = rel
        if info["jours"]:
            nouveaux.append(info)
    nouveaux.sort(key=lambda i: i["edition"] or dt.datetime.min)
    maj = ign = 0
    for info in nouveaux:
        a, b = planning.integrer(info, changements)
        maj, ign = maj + a, ign + b
    return len(nouveaux), maj, ign, erreurs


# ---------------------------------------------------------------------------
#  Polices (recherche multi-OS)
# ---------------------------------------------------------------------------
_CACHE = {}


def _dossiers_polices():
    d = list(dict.fromkeys([os.path.join(dossier_programme(), "polices"), os.path.join(APP_DIR, "polices")]))
    if sys.platform.startswith("win"):
        d.append(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"))
        d.append(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"))
    elif sys.platform == "darwin":
        d += ["/System/Library/Fonts", "/System/Library/Fonts/Supplemental",
              "/Library/Fonts", os.path.expanduser("~/Library/Fonts")]
    else:
        d += ["/usr/share/fonts", "/usr/local/share/fonts",
              os.path.expanduser("~/.fonts"), os.path.expanduser("~/.local/share/fonts")]
    return [x for x in d if x and os.path.isdir(x)]


def _index_polices():
    if "_index" not in _CACHE:
        idx = {}
        for dossier in _dossiers_polices():
            for racine, _, fichiers in os.walk(dossier):
                for f in fichiers:
                    if f.lower().endswith((".ttf", ".otf", ".ttc")):
                        idx.setdefault(f.lower(), os.path.join(racine, f))
        _CACHE["_index"] = idx
    return _CACHE["_index"]


# Par ordre de préférence. Pour imposer une police, déposez titre.ttf,
# texte.ttf, sans.ttf et/ou sans_gras.ttf dans le dossier « polices ».
_POLICES = {
    "titre": ["titre.ttf", "titre.otf", "cormorantgaramond-regular.ttf", "playfairdisplay-regular.ttf",
              "didot.ttc", "georgia.ttf", "times new roman.ttf", "times.ttc",
              "liberationserif-regular.ttf", "dejavuserif.ttf", "notoserif-regular.ttf"],
    "texte": ["texte.ttf", "texte.otf", "cormorantgaramond-regular.ttf", "georgia.ttf",
              "times new roman.ttf", "times.ttc", "liberationserif-regular.ttf",
              "dejavuserif.ttf", "notoserif-regular.ttf"],
    "sans": ["sans.ttf", "segoeui.ttf", "arial.ttf", "helvetica.ttc", "liberationsans-regular.ttf",
             "dejavusans.ttf", "notosans-regular.ttf"],
    "sans_gras": ["sans_gras.ttf", "segoeuib.ttf", "arialbd.ttf", "arial bold.ttf",
                  "liberationsans-bold.ttf", "dejavusans-bold.ttf", "notosans-bold.ttf"],
}


def police(role, taille):
    taille = max(6, int(taille))
    cle = (role, taille)
    if cle not in _CACHE:
        idx, f = _index_polices(), None
        for n in _POLICES[role]:
            if n in idx:
                try:
                    f = ImageFont.truetype(idx[n], taille)
                    break
                except OSError:
                    pass
        if f is None:
            try:
                f = ImageFont.load_default(size=taille)
            except TypeError:
                f = ImageFont.load_default()
        _CACHE[cle] = f
    return _CACHE[cle]


# ---------------------------------------------------------------------------
#  Rendu du planning
# ---------------------------------------------------------------------------
def _couper(draw, texte, fnt, largeur):
    lignes, cour = [], ""
    for m in texte.split():
        essai = (cour + " " + m).strip()
        if draw.textlength(essai, font=fnt) <= largeur:
            cour = essai
            continue
        if cour:
            lignes.append(cour)
        while draw.textlength(m, font=fnt) > largeur and len(m) > 1:
            k = len(m)
            while k > 1 and draw.textlength(m[:k] + "-", font=fnt) > largeur:
                k -= 1
            lignes.append(m[:k] + "-")
            m = m[k:]
        cour = m
    if cour:
        lignes.append(cour)
    return lignes


# ---------------------------------------------------------------------------
#  Nuits : « DN » le lendemain de la dernière nuit
# ---------------------------------------------------------------------------
CODE_DN = "DN"
_R_PS = re.compile(r"\bPS\s+(\d{1,2}):(\d{2})")
_R_FS = re.compile(r"\bFS\s+(\d{1,2}):(\d{2})")
_R_PLAGE = re.compile(r"(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})")


def est_nuit(sv):
    """Service de nuit = la fin de service (FS) tombe après minuit (FS < PS)."""
    h = sv.get("horaires", "")
    ps, fs = _R_PS.search(h), _R_FS.search(h)
    if ps and fs:
        debut = int(ps.group(1)) * 60 + int(ps.group(2))
        fin = int(fs.group(1)) * 60 + int(fs.group(2))
    else:                                   # ancien format « 22:25 – 04:45 »
        m = _R_PLAGE.search(h)
        if not m or "PS" in h or "FS" in h:
            return False
        debut = int(m.group(1)) * 60 + int(m.group(2))
        fin = int(m.group(3)) * 60 + int(m.group(4))
    return fin < debut


def pour_affichage(jours):
    """Jours tels qu'affichés dans le planning : DN ajoutés, et « NU » masqué dès
    qu'un autre code figure le même jour (le NU reste visible dans la liste de
    droite et dans le détail du jour)."""
    res = avec_dn(jours)
    for d, v in list(res.items()):
        autres = [sv for sv in v if sv["code"] and sv["code"].upper() != "NU" and sv["source"] != "auto"]
        if autres and any(sv["code"].upper() == "NU" for sv in v):
            res[d] = [sv for sv in v if sv["code"].upper() != "NU"]
    return res


def avec_dn(jours):
    """Copie des jours où « DN » est ajouté le lendemain de chaque dernière nuit."""
    nuits = {d for d, v in jours.items() if any(est_nuit(sv) for sv in v)}
    res = dict(jours)
    for d in nuits:
        lendemain = d + dt.timedelta(days=1)
        if lendemain in nuits:
            continue                        # la série de nuits continue
        existants = res.get(lendemain, [])
        if not any(sv["code"] == CODE_DN for sv in existants):
            res[lendemain] = list(existants) + [service(CODE_DN, source="auto")]
    return res


def filigrane(img, boite, texte="GRÈVE", couleur=(200, 0, 0), opacite=90):
    """Écrit un filigrane en diagonale, semi-transparent, dans la boîte (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = (int(v) for v in boite)
    w, h = x1 - x0, y1 - y0
    if w < 10 or h < 10:
        return
    import math
    angle = math.degrees(math.atan2(h, w))
    diag = math.hypot(w, h)
    taille = h * 0.5
    while taille > 6:                        # le texte occupe ~80 % de la diagonale
        f = police("sans_gras", taille)
        if ImageDraw.Draw(img).textlength(texte, font=f) <= diag * 0.8:
            break
        taille *= 0.94
    f = police("sans_gras", taille)
    bb = f.getbbox(texte)
    calque = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(calque).text((10 - bb[0], 10 - bb[1]), texte, font=f, fill=couleur + (opacite,))
    calque = calque.rotate(angle, expand=True, resample=Image.BICUBIC)
    px, py = x0 + (w - calque.width) // 2, y0 + (h - calque.height) // 2
    img.paste(calque, (px, py), calque)


def lignes_horaires(horaires):
    """Lignes horaires d'une case ; PS et FS réunis sur la même ligne :
    [« AUTO 12:38 – 13:28 », « PS 13:28  FS 22:35 », « AUTO 22:35 – 23:25 »]."""
    plages = [h.strip() for h in horaires.split("/") if h.strip()]
    res, ps_attente = [], None
    for h in plages:
        if h.startswith("PS "):
            res.append(h)
            ps_attente = len(res) - 1
        elif h.startswith("FS ") and ps_attente is not None:
            res[ps_attente] += "     " + h         # FS rejoint la ligne du PS (espace élargi)
            ps_attente = None
        else:
            res.append(h)
    return res


# ---------------------------------------------------------------------------
#  Thèmes du planning (écran et PDF)
# ---------------------------------------------------------------------------
_THEME_BASE = _tuples(REGLES["themes"]["base"])            # voir regles.json
THEMES_PLANNING = _tuples(REGLES["themes"]["liste"])
THEME_DEFAUT = "Classique"
_theme_courant = {"ecran": THEME_DEFAUT, "pdf": THEME_DEFAUT}


def palette_theme(nom=None):
    return {**_THEME_BASE, **THEMES_PLANNING.get(nom or THEME_DEFAUT, {})}


def regler_themes(ecran, pdf):
    """Thème utilisé à l'écran et thème utilisé pour le PDF / l'impression / les images."""
    _theme_courant["ecran"] = ecran if ecran in THEMES_PLANNING else THEME_DEFAUT
    _theme_courant["pdf"] = pdf if pdf in THEMES_PLANNING else THEME_DEFAUT


def theme_pdf():
    return _theme_courant["pdf"]


def charger_themes():
    """Applique les thèmes mémorisés dans les préférences."""
    prefs = lire_prefs()
    t = prefs.get("theme_planning", THEME_DEFAUT)
    regler_themes(t, t if prefs.get("theme_planning_pdf", True) else THEME_DEFAUT)


def _luminance(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def dessiner_planning(annee, mois, jours, largeur=1600, hauteur=1130, agent="", greves=(), theme=None, modifies=()):
    """Dessine le planning. Renvoie (image PIL, {date: (x0, y0, x1, y1)}).
    greves : dates à marquer du filigrane « GRÈVE ». theme : nom dans THEMES_PLANNING
    (par défaut le thème réglé pour le PDF). modifies : dates changées par un « Contrairement »
    (numéro du jour en violet)."""
    modifies = set(modifies or ())
    codes_a_jour()
    jours = pour_affichage(jours)
    P = palette_theme(theme or _theme_courant["pdf"])
    W, H = int(largeur), int(hauteur)
    img = Image.new("RGB", (W, H), P["fond"])
    d = ImageDraw.Draw(img)

    GRIS_TITRE, TRAIT, GRILLE = P["titre"], P["trait"], P["grille"]
    WEEKEND, WEEKEND_ENTETE = P["weekend"], P["weekend_entete"]
    CHIFFRE, CHIFFRE_WE = P["chiffre"], P["chiffre_we"]
    fond_sombre = _luminance(P["fond"]) < 140

    u = min(W, H * 1.6)
    x0, x1 = int(u * 0.03), W - int(u * 0.03)
    y_trait = int(u * 0.078)                 # trait sous le titre (titre réduit, en haut)
    h_entete = int(u * 0.028)
    y_grille, y_fin = y_trait + h_entete, H - int(u * 0.022)
    col = (x1 - x0) / 7
    semaines = calendar.Calendar(0).monthdatescalendar(annee, mois)
    NB_LIGNES = 6                      # toujours 6 lignes : cases de même taille tous les mois
    lig = (y_fin - y_grille) / NB_LIGNES
    fin_trait = max(1, int(u * 0.0008))
    ep = max(1, int(u * 0.0015))

    if P["entete"]:                             # bandeau des jours de la semaine
        d.rectangle([x0, y_trait, x1, y_grille], fill=P["entete"])
    for c in (5, 6):
        d.rectangle([x0 + c * col, y_trait, x0 + (c + 1) * col, y_grille], fill=WEEKEND_ENTETE)
        d.rectangle([x0 + c * col, y_grille, x0 + (c + 1) * col, y_fin], fill=WEEKEND)
    if P["hors_mois"]:                          # cases des mois voisins
        for r, sem in enumerate(semaines):
            for c, jour in enumerate(sem):
                if jour.month != mois:
                    d.rectangle([x0 + c * col, y_grille + r * lig, x0 + (c + 1) * col,
                                 y_grille + (r + 1) * lig], fill=P["hors_mois"])
    # cases colorées selon le code (ex. S-VAL en bleu pastel)
    for r, sem in enumerate(semaines):
        for c, jour in enumerate(sem):
            if jour.month != mois:
                continue
            fond = next((infos_code(sv["code"])["fond"] for sv in jours.get(jour, [])
                         if infos_code(sv["code"]) and infos_code(sv["code"])["fond"]), None)
            if not fond and c < 5 and nom_ferie(jour):
                fond = WEEKEND                         # jour férié : teinte des week-ends
            if fond:
                d.rectangle([x0 + c * col, y_grille + r * lig, x0 + (c + 1) * col, y_grille + (r + 1) * lig],
                            fill=fond)
    for r in range(1, NB_LIGNES):
        y = y_grille + r * lig
        d.line([(x0, y), (x1, y)], fill=GRILLE, width=fin_trait)
    for c in range(1, 7):
        x = x0 + c * col
        d.line([(x, y_grille), (x, y_fin)], fill=GRILLE, width=fin_trait)
    for y in (y_trait, y_grille, y_fin):
        d.line([(x0, y), (x1, y)], fill=TRAIT, width=ep)

    f_jour = police("texte", u * 0.0135)
    for c, nom in enumerate(JOURS):
        d.text((x0 + c * col + col / 2, y_trait + h_entete / 2), nom, font=f_jour,
               fill=P["entete_txt_we"] if c >= 5 else P["entete_txt"], anchor="mm")

    # titre : mois en entier suivi de l'année (ex. « Septembre 2026 »), en haut à gauche
    f_titre = police("titre", u * 0.06)
    y_titre = y_trait - u * 0.011
    nom_mois = MOIS_LONG[mois - 1].capitalize()
    d.text((x0, y_titre), nom_mois, font=f_titre, fill=GRIS_TITRE, anchor="ls")
    d.text((x0 + d.textlength(nom_mois + " ", font=f_titre), y_titre), str(annee),
           font=f_titre, fill=P["annee"], anchor="ls")
    if agent:                      # nom de l'agent, à droite
        d.text((x1, y_titre), agent, font=police("texte", u * 0.015), fill=P["txt_doux"], anchor="rs")

    f_num = police("texte", u * 0.02)
    f_code = police("sans_gras", u * 0.0165)     # code spécial à côté du chiffre
    asc_num = f_num.getmetrics()[0]
    pad = u * 0.007
    cases = {}
    for r, sem in enumerate(semaines):
        for c, jour in enumerate(sem):
            if jour.month != mois:
                continue
            cx0, cy0 = x0 + c * col, y_grille + r * lig
            cx1, cy1 = cx0 + col, cy0 + lig
            cases[jour] = (cx0, cy0, cx1, cy1)
            # fond foncé (ex. « noir » dans codes.txt) -> texte en blanc
            fond_j = next((infos_code(sv["code"])["fond"] for sv in jours.get(jour, [])
                           if infos_code(sv["code"]) and infos_code(sv["code"])["fond"]), None)
            # couleurs du texte selon le fond réel de la case (thème ou couleur du code)
            ferie = nom_ferie(jour)
            we = c >= 5 or bool(ferie)
            fond_case = fond_j or (WEEKEND if we else P["fond"])
            sombre = _luminance(fond_case) < 140
            if sombre == fond_sombre and not fond_j:          # couleurs du thème
                TXT, TXT_DOUX, TXT_REPOS = P["txt"], P["txt_doux"], P["txt_repos"]
                c_gros, c_num = P["gros"], (CHIFFRE_WE if we else CHIFFRE)
            elif sombre:                                       # case foncée : texte clair
                TXT, TXT_DOUX, TXT_REPOS = (255, 255, 255), (225, 225, 225), (210, 210, 210)
                c_gros = c_num = (255, 255, 255)
            else:                                              # case claire (ex. pastel du code)
                clair = palette_theme("Classique") if fond_sombre else P
                TXT, TXT_DOUX, TXT_REPOS = clair["txt"], clair["txt_doux"], clair["txt_repos"]
                c_gros = clair["gros"]
                c_num = clair["chiffre_we"] if we else clair["chiffre"]
            base = cy0 + pad + asc_num               # ligne de base du chiffre
            if jour in modifies:                     # modifié par un « Contrairement » : numéro en violet
                c_num_jour = VIOLET_MODIFIE["sombre" if sombre else "clair"]
            else:
                c_num_jour = c_num
            d.text((cx0 + pad, base), str(jour.day), font=f_num, fill=c_num_jour, anchor="ls")
            larg_ferie = 0
            if ferie:                                # nom du jour férié, en haut à droite
                f_fer = police("texte", u * 0.0095)
                d.text((cx0 + col - pad, base), ferie, font=f_fer, fill=TXT_DOUX if fond_j else c_num, anchor="rs")
                larg_ferie = d.textlength(ferie, font=f_fer) + u * 0.006

            # code spécial (S-VAL, M-VAL…) juste après le chiffre de la date
            # le 1er code du jour s'affiche à côté du chiffre (qu'il soit dans codes.txt ou non),
            # sauf les codes « gros » (RP…) écrits au centre de la case
            special = next((sv for sv in jours.get(jour, [])
                            if sv["code"] and not (infos_code(sv["code"]) or {}).get("gros")), None)
            if special:
                xc = cx0 + pad + d.textlength(str(jour.day), font=f_num) + u * 0.009
                nom, larg_nom = nom_affiche(special), cx0 + col - pad - xc - larg_ferie
                # 1 ligne si le nom tient assez gros, sinon 2 lignes (ex. « GRAISSAGE / MONTCLAIR »)
                # intitulé repris de la case Date ([date]) : police plus petite
                par_date = "[date]" in (infos_code(special["code"]) or {}).get("nom", "").lower()
                t_max = u * (0.0105 if par_date else 0.0165)
                t_min_1l = u * (0.0085 if par_date else 0.0125)
                t = t_max
                while d.textlength(nom, font=police("sans_gras", t)) > larg_nom and t > t_min_1l:
                    t *= 0.95
                lignes_nom = [nom]
                if d.textlength(nom, font=police("sans_gras", t)) > larg_nom and " " in nom:
                    mots = nom.split()
                    coupes = [(" ".join(mots[:k]), " ".join(mots[k:])) for k in range(1, len(mots))]
                    lignes_nom = min(coupes, key=lambda c: max(len(c[0]), len(c[1])))
                    t = u * (0.0105 if par_date else 0.0145)
                while max(d.textlength(l, font=police("sans_gras", t)) for l in lignes_nom) > larg_nom \
                        and t > u * 0.007:
                    t *= 0.93
                fc = police("sans_gras", t)
                h_nom = fc.getbbox("Hg")[3] + t * 0.15
                for k, l in enumerate(lignes_nom):
                    d.text((xc, base + k * h_nom), l, font=fc, fill=TXT, anchor="ls")
                decalage = (len(lignes_nom) - 1) * h_nom
            else:
                decalage = 0

            services = jours.get(jour, [])
            if not services:
                continue
            larg = col - 2 * pad
            y0 = cy0 + pad + asc_num + u * 0.010 + decalage      # juste sous le chiffre
            gros = next((sv for sv in services
                         if infos_code(sv["code"]) and infos_code(sv["code"])["gros"]), None)
            haut_dispo = cy1 - pad - y0

            # Contenu de la case : les horaires (le libellé n'est pas affiché),
            # le code s'il n'est pas déjà à côté du chiffre, et les notes ajoutées à la main.
            def composer(taille):
                fg, fn = police("sans_gras", taille), police("sans", taille * 0.9)
                fh = police("sans_gras", taille)
                lignes = []                          # (texte, police, couleur)
                for sv in services:
                    if sv is gros:
                        continue
                    repos = code_affiche(sv["code"]).upper() in CODES_REPOS
                    coul = TXT_REPOS if repos else TXT
                    plages = lignes_horaires(sv["horaires"])
                    code = "" if sv is special else nom_affiche(sv)
                    if code:
                        lignes += [(l, fg, coul) for l in _couper(d, code, fg, larg)]
                    lignes += [(h, fh, coul) for h in plages]   # jamais coupés
                    if sv["source"] == "manuel" and sv["libelle"]:
                        lignes += [(l, fn, TXT_DOUX) for l in _couper(d, sv["libelle"], fn, larg)]
                bb = fg.getbbox("Hg")
                return lignes, (bb[3] - bb[1]) + taille * 0.32      # interligne

            # on réduit la taille jusqu'à ce que tout tienne dans la case
            taille = u * 0.0145
            while True:
                lignes, h_l = composer(taille)
                tient = (len(lignes) * h_l <= haut_dispo and
                         all(d.textlength(t, font=f) <= larg for t, f, _ in lignes))
                if tient or taille <= u * 0.006:
                    break
                taille *= 0.96                                     # réglage fin
            y = y0
            for t, f, coul in lignes:
                if y + h_l > cy1 - pad * 0.3:     # ne jamais déborder sur la case voisine
                    break
                d.text((cx0 + pad, y - f.getbbox("Hg")[1]), t, font=f, fill=coul, anchor="lt")
                y += h_l

            # code en très gros, centré dans la place restante (ex. « RP »)
            if gros:
                texte = nom_affiche(gros)
                if gros["horaires"]:
                    texte += "\n" + gros["horaires"].replace(" / ", "\n")
                h_reste = cy1 - pad - y
                taille = u * 0.05
                while True:
                    f = police("sans_gras", taille)
                    lg = []
                    for par in texte.split("\n"):
                        lg += _couper(d, par, f, larg)
                    h_lg = f.getbbox("Hg")[3] + taille * 0.2
                    if (len(lg) * h_lg <= h_reste and all(d.textlength(l, font=f) <= larg for l in lg)) \
                            or taille <= u * 0.008:
                        break
                    taille *= 0.92
                yy = y + (h_reste - len(lg) * h_lg) / 2
                for l in lg:
                    d.text((cx0 + col / 2, yy), l, font=f, fill=c_gros, anchor="mt")
                    yy += h_lg

    # filigrane « GRÈVE » par-dessus les cases concernées
    for jour in greves or ():
        if jour in cases:
            x_0, y_0, x_1, y_1 = cases[jour]
            filigrane(img, (x_0 + 2, y_0 + 2, x_1 - 2, y_1 - 2))
    return img, cases


A4 = (3508, 2480)        # A4 paysage, 300 dpi


def exporter_image(chemin, annee, mois, jours, agent="", greves=(), modifies=()):
    """Un seul mois en PNG / JPG."""
    img, _ = dessiner_planning(annee, mois, jours, *A4, agent, greves, modifies=modifies)
    if os.path.splitext(chemin)[1].lower() in (".jpg", ".jpeg"):
        img.save(chemin, "JPEG", quality=95, dpi=(300, 300))
    else:
        img.save(chemin, "PNG", dpi=(300, 300))


def nom_image_mois(annee, mois):
    """« Planning octobre 2026.jpg » (même nom que l'export JPEG du téléphone)."""
    return f"Planning {MOIS_LONG[mois - 1]} {annee}.jpg"


def exporter_jpeg(chemin, planning, liste_mois):
    """Images JPEG des mois choisis (A4 paysage, 300 dpi, thème du PDF).
    Un mois : un fichier .jpg ; plusieurs : un ZIP « Planning <mois> <année>.jpg »… (même forme que le téléphone).
    Renvoie le nombre d'images."""
    import zipfile
    liste_mois = sorted(set(liste_mois))
    if not liste_mois:
        return 0

    def jpeg(a, m):
        img, _ = dessiner_planning(a, m, planning.jours, *A4, planning.agent, planning.greves,
                                   modifies=planning.modifies)
        b = io.BytesIO()
        img.save(b, "JPEG", quality=92, dpi=(300, 300))
        return b.getvalue()

    dossier = os.path.dirname(os.path.abspath(chemin))
    fd, tmp = tempfile.mkstemp(suffix=".tmp", dir=dossier)
    try:
        with os.fdopen(fd, "wb") as f:
            if len(liste_mois) == 1 and not chemin.lower().endswith(".zip"):
                f.write(jpeg(*liste_mois[0]))
            else:
                with zipfile.ZipFile(f, "w", zipfile.ZIP_STORED) as z:     # JPEG déjà compressés
                    for a, m in liste_mois:
                        z.writestr(nom_image_mois(a, m), jpeg(a, m))
        os.replace(tmp, chemin)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    return len(liste_mois)


def mois_du_planning(planning, en_plus=None):
    ms = {(d.year, d.month) for d in planning.jours}
    if en_plus:
        ms.add(en_plus)
    return sorted(ms)


# ---------------------------------------------------------------------------
#  Jours fériés (France métropolitaine)
# ---------------------------------------------------------------------------
def paques(annee):
    """Dimanche de Pâques (algorithme de Meeus / Butcher)."""
    a, b, c = annee % 19, annee // 100, annee % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mois = (h + l - 7 * m + 114) // 31
    jour = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(annee, mois, jour)


_FERIES = {}


def jours_feries(annee):
    """{date: nom} des jours fériés de l'année."""
    if annee not in _FERIES:
        p = paques(annee)
        _FERIES[annee] = {
            dt.date(annee, 1, 1): "Jour de l'an", p + dt.timedelta(days=1): "Lundi de Pâques",
            dt.date(annee, 5, 1): "Fête du Travail", dt.date(annee, 5, 8): "Victoire 1945",
            p + dt.timedelta(days=39): "Ascension", p + dt.timedelta(days=50): "Lundi de Pentecôte",
            dt.date(annee, 7, 14): "Fête nationale", dt.date(annee, 8, 15): "Assomption",
            dt.date(annee, 11, 1): "Toussaint", dt.date(annee, 11, 11): "Armistice 1918",
            dt.date(annee, 12, 25): "Noël"}
    return _FERIES[annee]


def nom_ferie(d):
    return jours_feries(d.year).get(d)


# ---------------------------------------------------------------------------
#  Récapitulatif du mois : heures de service, nuits, dimanches et fériés travaillés, repos
# ---------------------------------------------------------------------------
def duree_service(sv):
    """Durée PS -> FS en minutes (nuit : FS le lendemain), None sans PS/FS."""
    h = sv.get("horaires", "")
    ps, fs = _R_PS.search(h), _R_FS.search(h)
    if not (ps and fs):
        return None
    debut = int(ps.group(1)) * 60 + int(ps.group(2))
    fin = int(fs.group(1)) * 60 + int(fs.group(2))
    return (fin - debut) % 1440


def recap_mois(jours, annee, mois, greves=()):
    """{travailles, minutes, nuits, dimanches, feries, repos} pour un mois
    (les jours de grève ne comptent pas comme travaillés)."""
    r = {"travailles": 0, "minutes": 0, "nuits": 0, "dimanches": 0, "feries": 0, "repos": 0}
    for d, services in jours.items():
        if d.year != annee or d.month != mois:
            continue
        if any(code_affiche(sv["code"]).upper() in CODES_REPOS for sv in services if sv.get("code")):
            r["repos"] += 1
        if d in greves:
            continue
        durees = [x for x in (duree_service(sv) for sv in services) if x is not None]
        if not durees:
            continue
        r["travailles"] += 1
        r["minutes"] += sum(durees)
        if any(est_nuit(sv) for sv in services):
            r["nuits"] += 1
        if d.weekday() == 6:
            r["dimanches"] += 1
        if nom_ferie(d):
            r["feries"] += 1
    return r


def heures_txt(minutes):
    return f"{minutes // 60} h {minutes % 60:02d}"


# ---------------------------------------------------------------------------
#  Impôts : jours travaillés de l'année (même calcul que recapAnnee du mobile)
# ---------------------------------------------------------------------------
def service_compte(sv, choix=None):
    """Service compté comme travaillé : code forcé par « choix » ({CODE: True/False}), sinon prise et fin de service
    (PS / FS) et code qui n'est pas un repos."""
    c = str(sv["code"]).upper() if sv.get("code") else ""
    if c and choix and c in choix:
        return bool(choix[c])
    return duree_service(sv) is not None and not (c and code_affiche(sv["code"]).upper() in CODES_REPOS)


def recap_annee(jours, annee, greves=(), choix=None, jusqu_au=None):
    """Jours travaillés de l'année (hors grève ; un jour compte une fois ; une nuit le jour de sa prise de service),
    par mois, avec grève, repos, jours sans commande, dimanches, fériés, nuits, et le détail par code."""
    fin = jusqu_au if jusqu_au and jusqu_au.year == annee else dt.date(annee, 12, 31)
    mois = [{"travailles": 0, "greve": 0, "repos": 0, "sansCommande": 0, "descentes": 0, "dimanches": 0, "feries": 0, "nuits": 0}
            for _ in range(12)]
    codes, dates, dn = {}, [], avec_dn(jours)
    d = dt.date(annee, 1, 1)
    while d <= fin:
        m, services = mois[d.month - 1], jours.get(d) or []
        if not services:
            m["descentes" if dn.get(d) else "sansCommande"] += 1     # lendemain de la dernière nuit : couvert
        else:
            if any(code_affiche(sv["code"]).upper() in CODES_REPOS for sv in services if sv.get("code")):
                m["repos"] += 1
            if d in greves:
                m["greve"] += 1
            compte = False
            for sv in services:
                ok = service_compte(sv, choix)
                if sv.get("code"):
                    c = str(sv["code"]).upper()
                    x = codes.setdefault(c, {"code": c, "nom": nom_affiche(sv), "jours": 0, "compte": ok,
                                             "avecHoraires": duree_service(sv) is not None, "force": bool(choix and c in choix)})
                    if d not in greves:
                        x["jours"] += 1
                compte = compte or ok
            if compte and d not in greves:
                m["travailles"] += 1
                dates.append(d)
                if d.weekday() == 6:
                    m["dimanches"] += 1
                if nom_ferie(d):
                    m["feries"] += 1
                if any(est_nuit(sv) for sv in services):
                    m["nuits"] += 1
        d += dt.timedelta(days=1)
    tot = lambda k: sum(x[k] for x in mois)
    return {"annee": annee, "fin": fin, "mois": mois, "dates": dates, "travailles": tot("travailles"), "greve": tot("greve"),
            "repos": tot("repos"), "sansCommande": tot("sansCommande"), "descentes": tot("descentes"), "dimanches": tot("dimanches"), "feries": tot("feries"),
            "nuits": tot("nuits"), "codes": sorted(codes.values(), key=lambda x: (-x["jours"], x["code"]))}


# ---------------------------------------------------------------------------
#  Impôts : kilomètres domicile – travail (même calcul que recapKm du mobile)
#  reg = {"gare": nom, "aller": km domicile → gare d'attache, "jour": {"AAAA-MM-JJ": km saisi}} ;
#  chaque jour travaillé vaut 2 × aller (aller-retour), « jour » remplace la valeur d'un jour.
# ---------------------------------------------------------------------------
def km_nombre(v):
    try:
        n = float(str("" if v is None else v).replace(",", ".").strip())
    except ValueError:
        return None
    return n if n >= 0 and n == n and n != float("inf") else None


def _arrondi_km(n):
    return math.floor(n * 10 + 0.5) / 10


def recap_km(jours, r, choix=None, reg=None):
    forces = (reg or {}).get("jour") or {}
    aller = km_nombre((reg or {}).get("aller"))
    par_jour = None if aller is None else _arrondi_km(2 * aller)
    mois, detail = [0.0] * 12, []
    for d in r["dates"]:
        k = d.isoformat()
        force = k in forces and km_nombre(forces[k]) is not None
        km = _arrondi_km(km_nombre(forces[k])) if force else par_jour
        if km is not None:
            mois[d.month - 1] += km
        detail.append({"date": d, "km": km, "force": force,
                       "services": [sv for sv in (jours.get(d) or []) if service_compte(sv, choix)]})
    return {"aller": aller, "parJour": par_jour, "total": _arrondi_km(sum(mois)), "mois": [_arrondi_km(x) for x in mois],
            "detail": detail, "forces": sum(1 for x in detail if x["force"]), "sansKm": sum(1 for x in detail if x["km"] is None)}


def fmt_km(n):
    r = _arrondi_km(n)
    e = int(r)
    d = int(round(abs(r - e) * 10))
    return f"{e:,}".replace(",", "\u202f") + (f",{d}" if d else "")


# ---------------------------------------------------------------------------
#  Impôts : distance domicile → gare d'attache calculée en ligne (Géoplateforme de l'IGN, service public, sans clé)
#  géocodage : data.geopf.fr/geocodage/search (adresse : index address ; gare : index poi) ;
#  itinéraire : data.geopf.fr/navigation/itineraire (voiture, chemin le plus court, en km). Même logique que le téléphone.
# ---------------------------------------------------------------------------
GEOPF = "https://data.geopf.fr"


def _lire_json_geo(adresse):
    try:
        with _ouvrir_url(adresse, delai=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except _Absent:
        raise OSError("lieu introuvable")
    except OSError as ex:
        raise OSError(str(ex).replace("GitHub", "le service de cartographie (IGN)"))
    except ValueError:
        raise OSError("réponse illisible du service de cartographie (IGN)")


def _q(texte):
    import urllib.parse
    return urllib.parse.quote(texte.strip())


def choisir_gare(features):
    """Parmi les lieux trouvés, la gare : catégorie ou nom contenant « gare », sinon le premier."""
    for f in features:
        p = f.get("properties") or {}
        cats = p.get("category") or []
        cats = cats if isinstance(cats, list) else [cats]
        if any("gare" in norm_txt(c).lower() for c in cats) or norm_txt(p.get("toponym") or "").startswith("GARE"):
            return f
    return features[0] if features else None


def libelle_lieu(f):
    p = f.get("properties") or {}
    if p.get("label"):
        return p["label"]
    ville = p.get("city") or []
    ville = ville[0] if isinstance(ville, list) and ville else (ville if isinstance(ville, str) else "")
    nom = p.get("toponym") or (p.get("name")[0] if isinstance(p.get("name"), list) and p.get("name") else "")
    return f"{nom} ({ville})" if ville and norm_txt(ville) not in norm_txt(nom) else nom


def dept_lieu(f):
    """Département d'un résultat de géocodage (code postal), "" si inconnu."""
    p = (f or {}).get("properties") or {}
    cp = p.get("postcode") or ""
    cp = str(cp[0] if isinstance(cp, list) and cp else (cp if isinstance(cp, str) else ""))
    return (cp[:3] if cp.startswith("97") else cp[:2]) if re.fullmatch(r"\d{5}", cp) else ""


def ville_lieu(f):
    p = (f or {}).get("properties") or {}
    v = p.get("city") or ""
    return str(v[0] if isinstance(v, list) and v else (v if isinstance(v, str) else ""))


def calculer_distance(domicile, gare, lire=None):
    """Distance routière domicile → gare d'attache (un trajet, chemin le plus court).
    Renvoie {km, minutes, depart, arrivee} (libellés des lieux trouvés, à vérifier). Lève OSError."""
    lire = lire or _lire_json_geo
    if not domicile.strip() or not gare.strip():
        raise OSError("indiquez votre domicile et votre gare d'attache")
    d = (lire(f"{GEOPF}/geocodage/search?q={_q(domicile)}&index=address&limit=1").get("features") or [])
    if not d:
        raise OSError(f"domicile « {domicile} » introuvable")
    qg = gare if "gare" in gare.lower() else "gare " + gare
    g = choisir_gare(lire(f"{GEOPF}/geocodage/search?q={_q(qg)}&index=poi&limit=10").get("features") or [])
    if not g:
        raise OSError(f"gare « {gare} » introuvable")
    a, b = d[0]["geometry"]["coordinates"], g["geometry"]["coordinates"]
    it = lire(f"{GEOPF}/navigation/itineraire?resource=bdtopo-osrm&start={a[0]},{a[1]}&end={b[0]},{b[1]}"
              "&profile=car&optimization=shortest&distanceUnit=kilometer&timeUnit=minute&getSteps=false")
    km = it.get("distance")
    if not isinstance(km, (int, float)):
        raise OSError("itinéraire impossible à calculer")
    return {"km": math.floor(km * 10 + 0.5) / 10, "minutes": int(math.floor((it.get("duration") or 0) + 0.5)),
            "depart": libelle_lieu(d[0]), "arrivee": libelle_lieu(g), "deptDepart": dept_lieu(d[0]), "deptArrivee": dept_lieu(g),
            "villeDepart": ville_lieu(d[0]), "villeArrivee": ville_lieu(g)}


# ---------------------------------------------------------------------------
#  Impôts : frais réels ou abattement de 10 % ? (même calcul que simulerFraisReels du mobile)
#  Paramètres officiels : regles.json « fiscal ».
# ---------------------------------------------------------------------------
FISC = REGLES.get("fiscal")


def _euros(x):
    return int(math.floor(x + 0.5))


def km_retenus(k, plafonner=True):
    """km de recap_km, chaque jour limité à 2 × distance_max_aller si demandé."""
    maxi = 2 * FISC["distance_max_aller"] if FISC and plafonner else float("inf")
    return round(sum(min(x["km"], maxi) for x in k["detail"] if x["km"] is not None) * 10) / 10


def bareme_km(km, cv, electrique=False):
    if not FISC or not km or km <= 0:
        return 0
    try:
        cv = int(math.floor(float(cv) + 0.5))
    except (TypeError, ValueError):
        cv = 5
    lignes = FISC["bareme_km"][str(min(7, max(3, cv)))]
    t = next(x for x in lignes if x[0] is None or km <= x[0])
    return _euros((km * t[1] + t[2]) * ((1 + FISC["majoration_electrique"]) if electrique else 1))


def impot_bareme(revenu, parts=1):
    """Impôt brut (barème progressif × parts), sans décote ni réductions : (impôt, taux marginal)."""
    try:
        p = max(1.0, float(parts or 1))
    except (TypeError, ValueError):
        p = 1.0
    q, imp, bas, tmi = max(0, revenu) / p, 0.0, 0.0, 0
    for plafond, taux in FISC["bareme_ir"]:
        haut = float("inf") if plafond is None else plafond
        if q > bas:
            imp += (min(q, haut) - bas) * taux
            tmi = taux
        bas = haut
    return _euros(imp * p), tmi


def simuler_frais_reels(o):
    """o = {salaire, allocations, km, cv, electrique, nbRepas, prixRepas, autres, parts} → comparaison abattement / frais réels."""
    def n(v):
        try:
            return max(0.0, float(str("" if v is None else v).replace(",", ".")))
        except ValueError:
            return 0.0
    a = FISC["abattement"]
    salaire, allocations = n(o.get("salaire")), n(o.get("allocations"))
    abattement = _euros(min(salaire, min(a["maximum"], max(a["minimum"], salaire * a["taux"])))) if salaire else 0
    frais_km = bareme_km(n(o.get("km")), o.get("cv"), bool(o.get("electrique")))
    frais_repas = _euros(n(o.get("nbRepas")) * max(0.0, n(o.get("prixRepas")) - FISC["repas_domicile"]))
    autres = _euros(n(o.get("autres")))
    frais = frais_km + frais_repas + autres
    imp_f, imp_r = max(0, _euros(salaire) - abattement), max(0, _euros(salaire + allocations) - frais)
    (i_f, tmi), (i_r, _t) = impot_bareme(imp_f, o.get("parts")), impot_bareme(imp_r, o.get("parts"))
    return {"revenus": FISC["revenus"], "salaire": _euros(salaire), "allocations": _euros(allocations), "abattement": abattement,
            "fraisKm": frais_km, "fraisRepas": frais_repas, "autres": autres, "frais": frais, "imposableForfait": imp_f,
            "imposableReel": imp_r, "impotForfait": i_f, "impotReel": i_r, "tmi": tmi, "gain": i_f - i_r,
            "seuil": abattement + _euros(allocations), "avantageux": imp_r < imp_f}


# ---------------------------------------------------------------------------
#  Impôts : contenu du rapport PDF pour le comptable (même contenu que rapportImpots du mobile)
# ---------------------------------------------------------------------------
def nb_pdf(n):
    r = math.floor(n * 10 + 0.5) / 10 if n >= 0 else -math.floor(-n * 10 + 0.5) / 10
    e = int(r)
    d = int(round(abs(r - e) * 10))
    return f"{e:,}".replace(",", " ") + (f",{d}" if d else "")


def eur_pdf(n):
    return nb_pdf(n) + " €"


def eur2_pdf(n):
    e, d = f"{abs(n):.2f}".split(".")
    return ("-" if n < 0 else "") + f"{int(e):,}".replace(",", " ") + "," + d + " €"


def _virgule(v):
    return str(v).replace(".", ",")


def _nombre(v, defaut=0.0):
    try:
        return float(str(v if v is not None else "").replace(",", "."))
    except ValueError:
        return defaut


# ---------------------------------------------------------------------------
#  Relevé de déplacements (mêmes règles que deplacementsMois / donneesReleve / pageReleve du mobile)
# ---------------------------------------------------------------------------
RELEVE = REGLES.get("releve_deplacements") or {"ids": {}, "libelles": {}}
FICHIER_SCRIPT_RELEVE = "releve_deplacements.js"
JOURS_COURTS_PC = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]


def script_releve():
    """Script du favori (releve_deplacements.js, intégré à l'exe comme regles.json)."""
    for d in (getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__))):
        if d and os.path.exists(os.path.join(d, FICHIER_SCRIPT_RELEVE)):
            with open(os.path.join(d, FICHIER_SCRIPT_RELEVE), encoding="utf-8") as f:
                return f.read()
    raise OSError(f"{FICHIER_SCRIPT_RELEVE} introuvable à côté du programme")


def cle_lieu_dep(sv):
    return norm_txt(sv.get("intitule")) or str(sv.get("code") or "").upper()


def _hm2(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def _fr_date(d):
    return f"{d[8:10]}/{d[5:7]}/{d[0:4]}"


def _minutes_ps(sv):
    m = re.search(r"\bPS\s+(\d{1,2}):(\d{2})", sv.get("horaires") or "")
    return int(m.group(1)) * 60 + int(m.group(2))


def segments_service(sv):
    """Segments des horaires d'une commande : « AUTO 14:10 – 15:00 / PS 15:00 / FS 22:35 / AUTO 22:35 – 23:25 »."""
    res = []
    for p in str(sv.get("horaires") or "").split("/"):
        m = re.match(r"^\s*([A-ZÉÈ]+)\s+(\d{1,2}):(\d{2})(?:\s*[–-]\s*(\d{1,2}):(\d{2}))?\s*$", p)
        if m:
            res.append({"t": m.group(1), "a": int(m.group(2)) * 60 + int(m.group(3)),
                        "b": None if m.group(4) is None else int(m.group(4)) * 60 + int(m.group(5))})
    return res


def chrono_service(sv, ps):
    segs = segments_service(sv)
    pts = []
    for i, x in enumerate(segs):
        pts.append([i, "A", x["a"]])
        if x["b"] is not None:
            pts.append([i, "B", x["b"]])
    i_ps = next((i for i, q in enumerate(pts) if segs[q[0]]["t"] == "PS"), -1)
    if i_ps < 0:
        return None
    ab = [None] * len(pts)
    ab[i_ps] = ps
    for i in range(i_ps + 1, len(pts)):
        v = pts[i][2] + (ab[i - 1] // 1440) * 1440
        while v < ab[i - 1]:
            v += 1440
        ab[i] = v
    for i in range(i_ps - 1, -1, -1):
        v = pts[i][2] + (ab[i + 1] // 1440) * 1440
        while v > ab[i + 1]:
            v -= 1440
        ab[i] = v
    for i, q in enumerate(pts):
        segs[q[0]][q[1]] = ab[i]
    return segs


def ville_libelle(lib):
    for motif in RELEVE.get("lieu_libelle") or []:
        der = None
        for m in re.finditer(motif, str(lib or "")):
            der = m.group(1)
        if der:
            return re.sub(r"[,.;:]+$", "", der)
    return ""


def deplacements_mois(jours, annee, mois, reg=None, greves=None, choix=None):
    reg = reg or {}
    lieux, forces, gr = reg.get("lieux") or {}, reg.get("jours") or {}, {str(g) for g in (greves or [])}
    tr = RELEVE.get("trajets_commande") or {}
    res = []
    for jd in sorted(k for k in jours if k.year == annee and k.month == mois):
        d = jd.isoformat()
        if d in gr:
            continue
        svs = [sv for sv in (jours.get(jd) or []) if service_compte(sv, choix) and duree_service(sv) is not None]
        if not svs:
            continue
        debut, fin, prec, ps_dernier = None, 0, 0, 0
        for sv in svs:
            ps = _minutes_ps(sv)
            while debut is not None and ps < prec:
                ps += 1440
            if debut is None:
                debut = ps
            prec = ps_dernier = ps
            fin = max(fin, ps + duree_service(sv))
        sv = svs[0]
        k = cle_lieu_dep(sv)
        L = lieux.get(k) or {}
        mn = _nombre_reg(L.get("min"))
        s1, sn = chrono_service(sv, debut) or [], chrono_service(svs[-1], ps_dernier) or []
        i_ps = next((i for i, x in enumerate(s1) if x["t"] == "PS"), -1)
        i_fs = next((i for i, x in enumerate(sn) if x["t"] == "FS"), -1)
        aller = [x for x in s1[:max(i_ps, 0)] if x["t"] in tr and x["b"] is not None]
        retour = [x for x in ([] if i_fs < 0 else sn[i_fs + 1:]) if x["t"] in tr and x["b"] is not None]

        def mode(l):
            x = next((y for y in l if tr.get(y["t"])), None)
            return tr[x["t"]] if x else ""
        trajet = bool(aller or retour)
        defaut = _titre(ville_libelle(sv.get("libelle"))) or _titre(sv.get("intitule")) or nom_affiche(sv)
        dep = L.get("dep")
        res.append({"date": d, "debut": debut, "fin": fin,
                    "departAller": aller[0]["A"] if aller else debut - mn, "arriveeAller": aller[-1]["B"] if aller else debut,
                    "departRetour": retour[0]["A"] if retour else fin, "arriveeRetour": retour[-1]["B"] if retour else fin + mn,
                    "modeAller": mode(aller), "modeRetour": mode(retour), "trajet": trajet,
                    "code": nom_affiche(sv), "intitule": str(sv.get("intitule") or "").strip(), "libelle": str(sv.get("libelle") or "").strip(),
                    "cle": k, "ville": L.get("ville") or defaut, "villeDefaut": not L.get("ville"), "dept": str(L.get("dept") or ""),
                    "km": _nombre_reg(L.get("km")), "min": mn,
                    "coche": bool(forces[d]) if d in forces else (dep if isinstance(dep, bool) else trajet)})
    return res


def _nombre_reg(v):
    try:
        x = float(v or 0)
    except (TypeError, ValueError):
        return 0
    return int(x) if x == int(x) else x


def lignes_periode_deplacements(jours, annee, mois, reg=None, greves=None, choix=None):
    """Jours des 12 mois jusqu'au mois donné (lieux des paramètres, comme lignesPeriodeDep du téléphone)."""
    res = []
    for i in range(11, -1, -1):
        k = annee * 12 + mois - 1 - i
        res += deplacements_mois(jours, k // 12, k % 12 + 1, reg, greves, choix)
    return res


def resume_param_deplacements(reg, jours, annee, mois, greves=None, choix=None):
    """Résumé des paramètres (même texte que #dep-param-res du téléphone)."""
    r = RELEVE
    lieux = lieux_deplacements(lignes_periode_deplacements(jours, annee, mois, reg, greves, choix))
    a_faire = sum(1 for x in lieux if not x["dept"] or not x["km"])

    def nom(liste, v):
        return next((x[1] for x in liste or [] if x[0] == v), v)
    mode = str(reg.get("mode") or "5")
    t = (f"{reg['domicile']}{' (' + reg['dept'] + ')' if reg.get('dept') else ''}" if reg.get("domicile") else "Domicile à indiquer")
    t += f" · {nom(r.get('modes'), mode)}" + (f" {nom(r.get('puissances'), str(reg.get('cv') or '1')).replace('Automobile - ', '')}" if mode == "5" else "")
    t += f" · {nom(r.get('motifs'), str(reg.get('motif') or 'TENUE_DE_POSTE'))} · {len(lieux)} lieu{'x' if len(lieux) > 1 else ''}"
    return t + (f", {a_faire} à compléter" if a_faire else "")


def lieux_deplacements(lignes):
    vus = {}
    for l in lignes:
        x = vus.setdefault(l["cle"], {"cle": l["cle"], "nom": l["intitule"] or l["code"], "libelle": l["libelle"], "ville": l["ville"],
                                      "villeDefaut": l["villeDefaut"], "dept": l["dept"], "km": l["km"], "min": l["min"], "jours": 0, "coches": 0,
                                      "trajets": 0})
        x["jours"] += 1
        if l["coche"]:
            x["coches"] += 1
        if l["trajet"]:
            x["trajets"] += 1
    return sorted(vus.values(), key=lambda a: (-a["jours"], a["nom"]))


def donnees_releve(lignes, reg=None):
    reg = reg or {}
    mode, cv, motif = str(reg.get("mode") or "5"), str(reg.get("cv") or "1"), str(reg.get("motif") or "TENUE_DE_POSTE")
    dom, ddom = str(reg.get("domicile") or "").strip(), str(reg.get("dept") or "").strip()
    res, manques = [], []
    if not dom:
        manques.append("ville de domicile")
    if not ddom:
        manques.append("département du domicile")

    def moment(d, m):
        j = dt.date.fromisoformat(d) + dt.timedelta(days=m // 1440)
        return [_fr_date(j.isoformat()), _hm2(m % 1440)]
    for l in [x for x in lignes if x["coche"]]:
        da, aa = moment(l["date"], l["departAller"]), moment(l["date"], l["arriveeAller"])
        dr, ar = moment(l["date"], l["departRetour"]), moment(l["date"], l["arriveeRetour"])
        ma, mr = l["modeAller"] or mode, l["modeRetour"] or mode
        auto = ma == "5" or mr == "5"
        v = {"lieuDepart": dom, "deptDepart": ddom, "dateDepartAller": da[0], "heureDepartAller": da[1], "dateArriveeAller": aa[0],
             "heureArriveeAller": aa[1], "modeAller": ma, "lieu": l["ville"], "dept": l["dept"], "motif": motif,
             "precision": "" if reg.get("precision") == "vide" else (l["intitule"] or l["code"]),
             "dateDepartRetour": dr[0], "heureDepartRetour": dr[1], "dateArriveeRetour": ar[0], "heureArriveeRetour": ar[1],
             "lieuArrivee": dom, "deptArrivee": ddom, "modeRetour": mr}
        if auto:
            v["km"] = str(int(math.floor(l["km"] * 2 + 0.5)))
            v["cv"] = cv
        x = ["finDeMois"] if ar[0][3:] != _fr_date(l["date"])[3:] else []
        pb = []
        if not l["dept"]:
            pb.append("département de " + l["ville"])
        if auto and not l["km"]:
            pb.append("km de " + l["ville"])
        for q in pb:
            if q not in manques:
                manques.append(q)
        res.append({"d": da[0], "r": f"{_fr_date(l['date'])} · {_hm2(l['debut'] % 1440)}–{_hm2(l['fin'] % 1440)} · {l['ville']}"
                    + (f" · {v['km']} km A/R" if auto else ""), "v": v, "x": x, "o": ["justifNon", "installNon"]})
    return {"lignes": res, "manques": manques}


def _ech_html(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")


def _script_compact(t):
    return "\n".join(x.strip() for x in str(t).split("\n") if x.strip())


def page_releve(don, annee, mois, script, version=""):
    """Page HTML du mois : favori « Relevé <mois> » (script + données) et récapitulatif. Même texte que pageReleve (app mobile)."""
    lib = f"{MOIS_LONG[mois - 1]} {annee}"
    donnees = {"mois": lib, "ids": RELEVE.get("ids"), "noms": RELEVE.get("libelles"), "l": don["lignes"]}
    fav = "javascript:" + urllib.parse.quote("(" + _script_compact(script) + ")(" + json.dumps(donnees, ensure_ascii=False, separators=(",", ":")) + ")",
                                             safe="-_.!~*'()")
    e = _ech_html
    lignes = "\n".join(f"<tr><td>{i + 1}</td><td>{e(l['v']['dateDepartAller'])} {e(l['v']['heureDepartAller'])}</td><td>{e(l['v']['lieu'])}</td>"
                       f"<td>{e(l['v']['heureArriveeAller'])}–{e(l['v']['heureDepartRetour'])}</td><td>{e(l['v']['dateArriveeRetour'])} "
                       f"{e(l['v']['heureArriveeRetour'])}</td><td>{e(l['v'].get('km', ''))}</td></tr>" for i, l in enumerate(don["lignes"]))
    n = len(don["lignes"])
    alerte = (f'<p class="alerte"><b>À compléter dans l\'application avant d\'utiliser le favori :</b> {e(", ".join(don["manques"]))}.</p>'
              if don["manques"] else "")
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Relevé de déplacements — {e(lib)}</title>
<style>
body{{font:16px/1.5 Arial,sans-serif;max-width:820px;margin:28px auto;padding:0 18px;color:#17202c}}
h1{{color:#1c4f8f;font-size:24px;margin-bottom:4px}} h2{{font-size:18px;color:#1c4f8f;margin-top:26px}}
.fav{{display:inline-block;background:#1c4f8f;color:#fff;padding:12px 22px;border-radius:8px;text-decoration:none;font-weight:bold;font-size:17px;cursor:grab}}
.note{{background:#eef3fa;border-left:4px solid #1c4f8f;padding:10px 14px;border-radius:4px}}
.alerte{{background:#fdecea;border-left:4px solid #b3261e;padding:10px 14px;border-radius:4px}}
table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border-bottom:1px solid #dde3ea;padding:6px 8px;text-align:left}} th{{background:#e8eff8}}
textarea{{width:100%;height:80px;font:11px monospace}} ol li{{margin:5px 0}} .discret{{color:#5b6573;font-size:13px}}
</style></head><body>
<h1>Relevé de déplacements — {e(lib)}</h1>
<p class="discret">Préparé par Planning Commandes {e(version or "")} à partir des commandes : {n} déplacement{"s" if n > 1 else ""}.</p>
{alerte}
<h2>1. Mettre le favori dans la barre de favoris</h2>
<p><a class="fav" href="{e(fav)}">Relevé {e(lib)}</a></p>
<ol><li>Affichez la barre de favoris (<b>Ctrl + Maj + B</b>).</li><li><b>Glissez</b> le bouton bleu dans la barre de favoris (remplacez celui du mois précédent).</li></ol>
<p class="note">Si le glisser-déposer ne marche pas : clic droit sur la barre de favoris › <b>Ajouter un favori</b>, nommez-le « Relevé {e(lib)} » et collez dans l'adresse tout le texte ci-dessous.</p>
<textarea readonly onclick="this.select()">{e(fav)}</textarea>
<h2>2. Remplir le relevé sur le site</h2>
<ol><li>Sur le site des relevés, ouvrez (ou créez) le relevé de <b>{e(lib)}</b>.</li>
<li>Cliquez sur le favori : il ouvre « Nouveau déplacement » et remplit la fiche du premier déplacement pas encore saisi.</li>
<li>Vérifiez la fiche, puis <b>Enregistrer</b> (bouton de la fenêtre du favori). Recliquez sur le favori pour le suivant. Les déplacements déjà présents dans la liste sont sautés.</li>
<li>Option : cochez « Enregistrer tout seul » pour que les fiches suivantes s'enregistrent après 3 secondes.</li>
<li>À la fin, <b>l'envoi reste à faire par vous</b> : cochez « Je confirme l'exactitude… » puis « Envoyer pour validation ». Le favori ne le fait jamais.</li></ol>
<h2>Déplacements préparés</h2>
<table><tr><th>N°</th><th>Départ</th><th>Lieu</th><th>Service</th><th>Retour</th><th>Km A/R</th></tr>
{lignes}
</table>
</body></html>
"""


# ---------------------------------------------------------------------------
#  Fiche de paie (même lecture que lireFichePaie du mobile) — rien de personnel n'est gardé
# ---------------------------------------------------------------------------
FICHE_PAIE = REGLES.get("fiche_paie") or {}
R_MONTANT = re.compile(r"^-?\d[\d.]*,\d{2}$")
R_PERIODE_PAIE = re.compile(r"PERIODE DU \d\d/\d\d/\d{2,4} AU \d\d/(\d\d)/(\d{2,4})")
MOIS_NOMS_NORM = ["JANVIER", "FEVRIER", "MARS", "AVRIL", "MAI", "JUIN", "JUILLET", "AOUT", "SEPTEMBRE", "OCTOBRE", "NOVEMBRE", "DECEMBRE"]


def montant_paie(t):
    return round(float(t.replace(".", "").replace(",", ".")), 2)


def lire_fiche_paie(pages):
    """pages : [[mots pdfplumber {text, x0, x1, top, bottom}], …] → {annee, mois, cumul, mensuel, allocations, autres} ou {erreur}."""
    lignes = []
    for mots in pages:
        lignes += _lignes(mots)
    if not lignes:
        return {"erreur": "sans_texte"}
    textes = [norm_txt(" ".join(w["text"] for w in l)) for l in lignes]
    tout = "\n".join(textes)
    if not all(norm_txt(m) in tout for m in FICHE_PAIE.get("reconnaitre", ["BULLETIN DE PAIE"])):
        return {"erreur": "pas_fiche"}
    annee = mois = None
    m = R_PERIODE_PAIE.search(tout)
    if m:
        mois, annee = int(m.group(1)), int(m.group(2))
    else:
        m = re.search(r"MOIS DE (" + "|".join(MOIS_NOMS_NORM) + r") (\d{4})", tout)
        if m:
            mois, annee = MOIS_NOMS_NORM.index(m.group(1)) + 1, int(m.group(2))
    if not annee:
        return {"erreur": "sans_periode"}
    if annee < 100:
        annee += 2000
    # totaux : colonnes d'après l'en-tête (BRUT, NET IMPOSABLE, PRELEVEMENT A LA SOURCE, NET A PAYER)
    cols = []
    for l, t in zip(lignes, textes):
        if "BRUT" in t and "IMPOSABLE" in t and not R_MONTANT.match(l[-1]["text"]):
            mots = {norm_txt(w["text"]): w for w in l}

            def centre(*noms):
                ws = [mots[n] for n in noms if n in mots]
                return (min(w["x0"] for w in ws) + max(w["x1"] for w in ws)) / 2 if ws else None
            for cle, c in (("brut", centre("BRUT")), ("netImposable", centre("IMPOSABLE")), ("pas", centre("PRELEVEMENT", "SOURCE")),
                           ("netPayer", centre("PAYER"))):
                if c is not None:
                    cols.append((cle, c))
            break

    def totaux(debut):
        for l, t in zip(lignes, textes):
            if t.startswith(debut):
                vals = [w for w in l if R_MONTANT.match(w["text"])]
                res = {}
                for i, w in enumerate(vals):
                    if cols:
                        c = (w["x0"] + w["x1"]) / 2
                        cle = min(cols, key=lambda kc: abs(kc[1] - c))[0]
                    else:
                        cle = ["brut", "netImposable", "pas", "netPayer"][i] if i < 4 else None
                    if cle and cle not in res:
                        res[cle] = montant_paie(w["text"])
                return res
        return {}
    cumul, mensuel = totaux("CUMUL ANNUEL"), totaux("MENSUEL")
    # éléments non imposables (après « Montant Net Social », avant « Net à payer avant impôt »)
    debut = None
    for marque in FICHE_PAIE.get("debut_non_imposable", []):
        debut = next((i for i, t in enumerate(textes) if t.startswith(norm_txt(marque))), None)
        if debut is not None:
            break
    fins = [norm_txt(f) for f in FICHE_PAIE.get("fin_non_imposable", [])]
    x_type = x_gains = None
    for l in lignes:
        for w in l:
            if w["text"] == "TYPE" and x_type is None:
                x_type = w["x0"] - 2
            if w["text"] == "GAINS" and x_gains is None:
                x_gains = (w["x0"] + w["x1"]) / 2
    allocations, autres = [], []
    motifs = [norm_txt(a) for a in FICHE_PAIE.get("allocations_frais", [])]
    if debut is not None:
        for l, t in zip(lignes[debut + 1:], textes[debut + 1:]):
            if any(t.startswith(f) for f in fins):
                break
            vals = [w for w in l if R_MONTANT.match(w["text"])]
            if not vals:
                continue
            lib = [w["text"] for w in l if (w["x1"] <= x_type if x_type is not None else True) and not R_MONTANT.match(w["text"])]
            if x_type is None:
                lib = []
                for w in l:
                    if R_MONTANT.match(w["text"]) or re.match(r"^\d\d/\d\d/\d\d", w["text"]):
                        break
                    lib.append(w["text"])
            libelle = " ".join(lib).strip()
            if not libelle:
                continue
            v = min(vals, key=lambda w: abs((w["x0"] + w["x1"]) / 2 - x_gains)) if x_gains is not None else vals[-1]
            montant = montant_paie(v["text"])
            ln = norm_txt(libelle)
            (allocations if any(mo in ln for mo in motifs) else autres).append([libelle, montant])
    return {"annee": annee, "mois": mois, "cumul": cumul, "mensuel": mensuel, "allocations": allocations, "autres": autres}


def lire_fiche_paie_pdf(chemin):
    import pdfplumber
    with pdfplumber.open(chemin) as pdf:
        return lire_fiche_paie([p.extract_words(keep_blank_chars=False) for p in pdf.pages])


def fiche_paie_a_garder(f):
    """Ce qui est enregistré : uniquement des montants (jamais nom, matricule, adresse)."""
    return {"annee": f["annee"], "mois": f["mois"], "cumul": f["cumul"], "mensuel": f["mensuel"], "allocations": f["allocations"]}


def resume_paies(paies, annee):
    """paies : {"AAAA-MM": fiche gardée} → salaire (cumul net imposable de la dernière fiche) et allocations de l'année, ou None."""
    liste = sorted((p for p in (paies or {}).values() if p.get("annee") == annee), key=lambda p: p["mois"])
    if not liste:
        return None
    dernier = liste[-1]
    alloc = round(sum(a[1] for p in liste for a in p.get("allocations") or []), 2)
    libs = []
    for p in liste:
        for a in p.get("allocations") or []:
            if a[0] not in libs:
                libs.append(a[0])
    return {"annee": annee, "n": len(liste), "dernier": dernier["mois"], "complet": dernier["mois"] == 12,
            "salaire": (dernier.get("cumul") or {}).get("netImposable"), "allocations": alloc, "libelles": libs,
            "lignes": [[p["mois"], (p.get("mensuel") or {}).get("netImposable"), (p.get("cumul") or {}).get("netImposable"),
                        round(sum(a[1] for a in p.get("allocations") or []), 2)] for p in liste]}


def rapport_impots(jours, r, k, o):
    """Blocs du rapport : {t: titre|meta|encadre|section|kv|tableau|texte, …}. o : voir rapportImpots (modele.js)."""
    noms = o.get("noms") or {}

    def nom_s(sv):
        return noms.get(str(sv.get("code") or "").upper()) or nom_affiche(sv)
    km, sim, x, fin = o.get("km") or {}, o.get("sim") or {}, o.get("x"), r["fin"]
    annee = o["annee"]
    complete = fin >= dt.date(annee, 12, 31)
    cv = int(_nombre(sim.get("cv"), 5) or 5)
    cv_txt = {3: "3 CV et moins", 7: "7 CV et plus"}.get(cv, f"{cv} CV")
    B = [{"t": "titre", "texte": f"Frais professionnels — revenus {annee}"}]
    meta = [f"Agent : {o['agent']}" if o.get("agent") else "",
            f"Période : du 01/01/{annee} au {fin:%d/%m/%Y}" + ("" if complete else " (année en cours)"),
            f"Édité le {o['edition']:%d/%m/%Y} avec Planning Commandes {o.get('version') or ''}".strip()]
    B.append({"t": "meta", "lignes": [m for m in meta if m]})
    n = r["travailles"]
    enc = [f"{n} jour{'s' if n > 1 else ''} travaillé{'s' if n > 1 else ''}"]
    if k["parJour"] is not None or k["forces"]:
        enc.append(f"{nb_pdf(o['kmRetenus'])} km domicile – travail retenus")
    if x:
        enc.append(f"Frais réels : {eur_pdf(x['frais'])} — plus avantageux que l'abattement de 10 % ({eur_pdf(x['abattement'])})" if x["avantageux"]
                   else f"Frais réels : {eur_pdf(x['frais'])} — l'abattement de 10 % ({eur_pdf(x['abattement'])}) reste plus avantageux")
    sc = r["sansCommande"]
    if sc:
        enc.append(f"Attention : {sc} jour{'s' if sc > 1 else ''} sans commande dans la période")
    B.append({"t": "encadre", "lignes": enc, "alerte": bool(sc)})
    B.append({"t": "section", "texte": "1. Frais réels"})
    if x:
        nb_r, prix = _nombre(o.get("nbRepas")), _nombre(sim.get("prixRepas"))
        B.append({"t": "kv", "lignes": [
            [f"Trajets domicile – travail : {nb_pdf(o['kmRetenus'])} km, barème {cv_txt}" + (" électrique (+20 %)" if sim.get("electrique") else ""),
             eur_pdf(x["fraisKm"])],
            [("Repas : " + nb_pdf(nb_r) + " × (" + _virgule("%.2f" % prix) + " € − " + _virgule("%.2f" % FISC["repas_domicile"]) + " €)")
             if prix else "Repas : non déclarés",
             eur_pdf(x["fraisRepas"])],
            ["Autres frais justifiés (péages, parking…)", eur_pdf(x["autres"])],
            ["Total des frais réels (case « frais réels »)", eur_pdf(x["frais"]), "gras"],
            ["Allocations exonérées à ajouter au salaire", eur_pdf(x["allocations"])]]})
        B.append({"t": "section", "texte": "2. Comparaison avec l'abattement de 10 % (estimation)"})
        p_ = _nombre(sim.get("parts") or 1, 1) or 1
        parts = _virgule(int(p_) if p_ == int(p_) else p_)
        B.append({"t": "kv", "lignes": [
            ["Salaire net imposable de l'année", eur_pdf(x["salaire"])],
            ["Abattement automatique de 10 %", eur_pdf(x["abattement"])],
            ["Revenu imposable avec l'abattement de 10 %", eur_pdf(x["imposableForfait"])],
            ["Revenu imposable aux frais réels (salaire + allocations − frais)", eur_pdf(x["imposableReel"])],
            [f"Impôt estimé avec l'abattement ({parts} part{'s' if p_ > 1 else ''})", eur_pdf(x["impotForfait"])],
            ["Impôt estimé aux frais réels", eur_pdf(x["impotReel"])],
            ["Économie estimée aux frais réels" if x["gain"] >= 0 else "Surcoût estimé aux frais réels", eur_pdf(abs(x["gain"])), "gras"]]})
        fp = o.get("paies")
        if fp:
            B.append({"t": "tableau", "colonnes": [["Fiche de paie", 0.31, "g"], ["Net imposable du mois", 0.23, "d"], ["Cumul net imposable", 0.23, "d"],
                                                    ["Allocations", 0.23, "d"]],
                      "lignes": [[f"{MOIS_LONG[l[0] - 1].capitalize()} {fp['annee']}", "—" if l[1] is None else eur2_pdf(l[1]),
                                  "—" if l[2] is None else eur2_pdf(l[2]), eur2_pdf(l[3]) if l[3] else ""] for l in fp["lignes"]]})
            t = (f"Salaire net imposable : cumul annuel de la fiche de paie de {MOIS_LONG[fp['dernier'] - 1]} {fp['annee']}"
                 + ("" if fp["complet"] else " (l'année n'est pas terminée sur cette fiche)") + ".")
            if fp["libelles"]:
                t += f" Allocations exonérées relevées ({fp['n']} fiche{'s' if fp['n'] > 1 else ''} sur 12) : {', '.join(fp['libelles'])}."
            if fp["salaire"] is not None and abs(x["salaire"] - fp["salaire"]) > 0.5:
                t += f" Attention : le salaire utilisé ({eur2_pdf(x['salaire'])}) diffère du cumul de la fiche ({eur2_pdf(fp['salaire'])})."
            B.append({"t": "texte", "texte": t})
    else:
        B.append({"t": "texte", "texte": "Simulation non renseignée (salaire net imposable manquant dans l'application) : seuls les jours et les "
                                         "kilomètres sont donnés ci-dessous."})
        if k["parJour"] is not None or k["forces"]:
            B.append({"t": "kv", "lignes": [[f"Frais kilométriques au barème {cv_txt}", eur_pdf(bareme_km(o["kmRetenus"], cv, bool(sim.get("electrique"))))]]})
    B.append({"t": "section", "texte": f"{3 if x else 2}. Trajets domicile – travail"})
    kv = []
    if km.get("domicile"):
        kv.append(["Domicile", km["domicile"]])
    if km.get("gare"):
        kv.append(["Gare d'attache", km["gare"]])
    if k["parJour"] is not None:
        kv.append(["Distance domicile – gare d'attache (un trajet)", nb_pdf(k["aller"]) + " km"])
        kv.append(["Aller-retour par jour travaillé", nb_pdf(k["parJour"]) + " km"])
    else:
        kv.append(["Distance domicile – gare d'attache", "non renseignée"])
    kv.append(["Jours travaillés", str(n)])
    if k["forces"]:
        kv.append(["Jours aux kilomètres saisis à la main (marqués *)", str(k["forces"])])
    kv.append([f"Limite de {FISC['distance_max_aller']} km par trajet aller appliquée", "oui" if o.get("plafonner") else "non"])
    kv.append(["Kilomètres retenus pour l'année", nb_pdf(o["kmRetenus"]) + " km", "gras"])
    B.append({"t": "kv", "lignes": kv})
    B.append({"t": "section", "texte": f"{4 if x else 3}. Jours travaillés par mois"})
    lm = [[MOIS_LONG[i].capitalize(), str(m["travailles"]), nb_pdf(k["mois"][i]) if k["mois"][i] else "", str(m["greve"]) if m["greve"] else "",
           str(m["descentes"]) if m["descentes"] else "", str(m["repos"]), str(m["sansCommande"]) if m["sansCommande"] else ""]
          for i, m in enumerate(r["mois"])]
    lm.append(["Total", str(n), nb_pdf(k["total"]), str(r["greve"]), str(r["descentes"]), str(r["repos"]), str(sc), "gras"])
    B.append({"t": "tableau", "colonnes": [["Mois", 0.22, "g"], ["Jours", 0.12, "d"], ["Km", 0.14, "d"], ["Grève", 0.1, "d"],
                                            ["Desc. nuit", 0.14, "d"], ["Repos", 0.12, "d"], ["Sans cde", 0.16, "d"]], "lignes": lm})
    B.append({"t": "section", "texte": f"{5 if x else 4}. Détail des jours travaillés"})
    B.append({"t": "tableau", "colonnes": [["Date", 0.14, "g"], ["Jour", 0.07, "g"], ["Service", 0.25, "g"], ["Horaires", 0.17, "g"],
                                            ["Intitulé", 0.25, "g"], ["Km A/R", 0.12, "d"]],
              "lignes": [[f"{d['date']:%d/%m/%Y}", JOURS[d["date"].weekday()].capitalize()[:3], " + ".join(nom_s(sv) for sv in d["services"]),
                          " + ".join(h for h in (horaire_court(sv) for sv in d["services"]) if h),
                          " + ".join(sv.get("intitule") or "" for sv in d["services"] if sv.get("intitule")),
                          "—" if d["km"] is None else nb_pdf(d["km"]) + (" *" if d["force"] else "")] for d in k["detail"]]})
    B.append({"t": "section", "texte": "Méthode et remarques"})
    codes = ", ".join(f"{c['code']}" + (f" ({noms[c['code']]})" if noms.get(c["code"]) else "") + f" : {c['jours']} j"
                      for c in r["codes"] if c["compte"])
    for t in ["Jour travaillé : jour avec un service comportant une prise et une fin de service (PS / FS) selon les commandes SNCF, hors "
              "repos, congés et grève ; un jour compte une seule fois ; une nuit compte le jour de sa prise de service, la descente de nuit "
              "n'est pas un jour de plus.",
              f"Codes de service comptés : {codes}." if codes else "",
              f"Kilomètres : distance domicile – gare d'attache × 2 par jour travaillé"
              + (f", limitée à {FISC['distance_max_aller']} km par trajet aller" if o.get("plafonner") else "")
              + " ; jours marqués * : kilomètres saisis à la main.",
              f"Barèmes utilisés : barème kilométrique et barème de l'impôt des revenus {FISC['revenus']} (derniers publiés). À vérifier "
              "avec ceux de l'année déclarée.",
              "Impôt estimé sans décote, réductions ni crédits d'impôt : simple comparaison, le calcul officiel fait foi." if x else "",
              "Justificatifs à conserver 3 ans : commandes SNCF, fiches de paie, tickets de repas, péages et stationnement."]:
        if t:
            B.append({"t": "texte", "texte": t})
    return B


# Rapport PDF : mise en page commune avec le téléphone (app.js : mettreEnPage, pdfRapport) — A4, marges 48 pt, Helvetica.
_R_WINANSI = re.compile("[^\x20-\x7E\xA0-\xFF€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ]")
COULEURS_PDF = {"accent": (0.11, 0.31, 0.56), "accentFond": (0.91, 0.94, 0.98), "alerte": (0.70, 0.15, 0.12), "alerteFond": (0.99, 0.93, 0.92),
                "noir": (0.09, 0.13, 0.18), "fonce": (0.22, 0.26, 0.32), "gris": (0.38, 0.42, 0.48), "trait": (0.85, 0.87, 0.90),
                "zebre": (0.965, 0.972, 0.982)}


def pdf_txt(t):
    t = re.sub("[\u202f\u00a0\u2009]", " ", str(t or "")).replace("\u2192", "->").replace("\u2212", "-")
    return _R_WINANSI.sub("?", t)


def mettre_en_page(B, largeur):
    """Blocs → pages d'opérations {o: texte|rect|ligne, …} (y depuis le haut). Même algorithme que mettreEnPage (app.js)."""
    W, H, M = 595.28, 841.89, 48
    LG, BAS = W - 2 * M, H - 56
    pages, etat = [[]], {"y": 56}

    def op(o):
        pages[-1].append(o)

    def place(h):
        if etat["y"] + h > BAS:
            pages.append([])
            etat["y"] = 56
            return True
        return False

    def couper(t, g, taille, maxi):
        l, c = [], ""
        for m in pdf_txt(t).split(" "):
            e = c + " " + m if c else m
            if largeur(e, g, taille) <= maxi or not c:
                c = e
            else:
                l.append(c)
                c = m
        if c:
            l.append(c)
        return l

    def tronquer(t, g, taille, maxi):
        t = pdf_txt(t)
        if largeur(t, g, taille) <= maxi:
            return t
        while len(t) > 1 and largeur(t + "…", g, taille) > maxi:
            t = t[:-1]
        return t + "…"
    for b in B:
        y = etat["y"]
        if b["t"] == "titre":
            op({"o": "texte", "x": M, "y": y, "t": pdf_txt(b["texte"]), "g": 1, "s": 18, "c": "accent"})
            etat["y"] += 28
        elif b["t"] == "meta":
            for l in b["lignes"]:
                op({"o": "texte", "x": M, "y": etat["y"], "t": pdf_txt(l), "g": 0, "s": 9.5, "c": "gris"})
                etat["y"] += 13
            etat["y"] += 10
        elif b["t"] == "encadre":
            lignes = [{"l": couper(l, i == 0, 13 if i == 0 else 10.5, LG - 24), "g": i == 0, "s": 13 if i == 0 else 10.5}
                      for i, l in enumerate(b["lignes"])]
            h = 20 + sum(len(x["l"]) * (x["s"] + 4.5) for x in lignes)
            place(h)
            y = etat["y"]
            op({"o": "rect", "x": M, "y": y, "w": LG, "h": h, "fond": "alerteFond" if b.get("alerte") else "accentFond",
                "bord": "alerte" if b.get("alerte") else "accent"})
            yy = y + 10
            for x in lignes:
                for l in x["l"]:
                    op({"o": "texte", "x": M + 12, "y": yy, "t": l, "g": 1 if x["g"] else 0, "s": x["s"], "c": "noir" if x["g"] else "fonce"})
                    yy += x["s"] + 4.5
            etat["y"] += h + 14
        elif b["t"] == "section":
            place(16 + 18 + 30)
            etat["y"] += 10
            y = etat["y"]
            op({"o": "texte", "x": M, "y": y, "t": pdf_txt(b["texte"]), "g": 1, "s": 12.5, "c": "accent"})
            op({"o": "ligne", "x": M, "y": y + 17, "w": LG, "c": "accent"})
            etat["y"] += 25
        elif b["t"] == "kv":
            for r in b["lignes"]:
                g = 1 if len(r) > 2 and r[2] == "gras" else 0
                val = pdf_txt(r[1])
                wv = largeur(val, g, 10)
                lab = couper(r[0], g, 10, LG - wv - 24)
                h = 6 + len(lab) * 13
                place(h)
                y = etat["y"]
                for i, l in enumerate(lab):
                    op({"o": "texte", "x": M + 4, "y": y + 3 + i * 13, "t": l, "g": g, "s": 10, "c": "noir"})
                op({"o": "texte", "x": M + LG - 4 - wv, "y": y + 3, "t": val, "g": g, "s": 10, "c": "noir"})
                op({"o": "ligne", "x": M, "y": y + h, "w": LG, "c": "trait"})
                etat["y"] += h
            etat["y"] += 6
        elif b["t"] == "tableau":
            cols = [{"t": t, "w": f * LG, "a": a} for t, f, a in b["colonnes"]]
            HL, HE = 13, 16

            def entete():
                y = etat["y"]
                op({"o": "rect", "x": M, "y": y, "w": LG, "h": HE, "fond": "accentFond"})
                x = M
                for c in cols:
                    t = tronquer(c["t"], 1, 8.5, c["w"] - 6)
                    w = largeur(t, 1, 8.5)
                    op({"o": "texte", "x": x + c["w"] - 3 - w if c["a"] == "d" else x + 3, "y": y + 4, "t": t, "g": 1, "s": 8.5, "c": "noir"})
                    x += c["w"]
                etat["y"] += HE
            place(HE + HL)
            entete()
            for i, r in enumerate(b["lignes"]):
                if place(HL):
                    entete()
                y = etat["y"]
                g = 1 if len(r) > len(cols) and r[len(cols)] == "gras" else 0
                if g:
                    op({"o": "ligne", "x": M, "y": y, "w": LG, "c": "fonce"})
                elif i % 2:
                    op({"o": "rect", "x": M, "y": y, "w": LG, "h": HL, "fond": "zebre"})
                x = M
                for j, c in enumerate(cols):
                    t = tronquer(r[j], g, 8.5, c["w"] - 6)
                    w = largeur(t, g, 8.5)
                    op({"o": "texte", "x": x + c["w"] - 3 - w if c["a"] == "d" else x + 3, "y": y + 3, "t": t, "g": g, "s": 8.5, "c": "noir"})
                    x += c["w"]
                etat["y"] += HL
            etat["y"] += 10
        elif b["t"] == "texte":
            for l in couper(b["texte"], 0, 9.5, LG):
                place(13)
                op({"o": "texte", "x": M, "y": etat["y"], "t": l, "g": 0, "s": 9.5, "c": "fonce"})
                etat["y"] += 13
            etat["y"] += 5
    return pages


def dessiner_rapport(B, pied, chemin):
    """Écrit le rapport PDF (reportlab, polices standard Helvetica)."""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase.pdfmetrics import stringWidth
    except ImportError:
        raise OSError("le module « reportlab » manque : installez-le avec « pip install reportlab »")

    def largeur(t, g, s):
        return stringWidth(t, "Helvetica-Bold" if g else "Helvetica", s)
    pages = mettre_en_page(B, largeur)
    H = 841.89
    cv = canvas.Canvas(chemin, pagesize=(595.28, H))
    cv.setTitle(pdf_txt(B[0]["texte"] if B else ""))
    cv.setCreator("Planning Commandes")
    for i, ops in enumerate(pages):
        for o in ops:
            if o["o"] == "texte":
                cv.setFillColorRGB(*COULEURS_PDF[o["c"]])
                cv.setFont("Helvetica-Bold" if o["g"] else "Helvetica", o["s"])
                cv.drawString(o["x"], H - o["y"] - o["s"] * 0.8, o["t"])
            elif o["o"] == "rect":
                cv.setFillColorRGB(*COULEURS_PDF[o["fond"]])
                if o.get("bord"):
                    cv.setStrokeColorRGB(*COULEURS_PDF[o["bord"]])
                    cv.setLineWidth(0.8)
                cv.rect(o["x"], H - o["y"] - o["h"], o["w"], o["h"], stroke=1 if o.get("bord") else 0, fill=1)
            elif o["o"] == "ligne":
                cv.setStrokeColorRGB(*COULEURS_PDF[o["c"]])
                cv.setLineWidth(0.6)
                cv.line(o["x"], H - o["y"], o["x"] + o["w"], H - o["y"])
        num = f"Page {i + 1} / {len(pages)}"
        cv.setFillColorRGB(*COULEURS_PDF["gris"])
        cv.setFont("Helvetica", 8)
        cv.drawString(48, 30, pdf_txt(pied))
        cv.drawString(595.28 - 48 - largeur(num, 0, 8), 30, num)
        cv.showPage()
    cv.save()


# ---------------------------------------------------------------------------
#  Statistiques par lieu (même calcul que statsLieux du mobile)
#  reg = {"codes": {CODE: {"mode": "code" | "intitule", "lieu": "…", "lieux": {INTITULÉ NORMALISÉ: "…"}}}}
# ---------------------------------------------------------------------------
NON_CLASSE = "Non classé"


def norm_txt(s):
    import unicodedata
    t = "".join(ch for ch in unicodedata.normalize("NFD", str(s or "")) if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", t.upper()).strip()


def _titre(s):
    return re.sub(r"(^|[\s\-'’(])(\S)", lambda m: m.group(1) + m.group(2).upper(), str(s or "").strip().lower())


def stats_lieux(jours, r, choix=None, reg=None):
    """Jours travaillés par lieu (un jour compte une fois par lieu) et par mois ; le lieu vient du code du service, ou
    de son intitulé pour un code « selon l'intitulé » (renforts). r : résultat de recap_annee."""
    reg_codes = (reg or {}).get("codes") or {}
    total, intitules, cles, par_lieu = len(r["dates"]), {}, {}, {}

    def services(d):
        return [sv for sv in (jours.get(d) or []) if sv.get("code") and service_compte(sv, choix)]
    for d in r["dates"]:
        for sv in services(d):
            it = norm_txt(sv.get("intitule"))
            if it:
                intitules.setdefault(str(sv["code"]).upper(), set()).add(it)

    def mode_de(c):
        return (reg_codes.get(c) or {}).get("mode") or ("intitule" if len(intitules.get(c, ())) >= 2 else "code")
    for d in r["dates"]:
        vus = set()
        for sv in services(d):
            c = str(sv["code"]).upper()
            mode, rc = mode_de(c), reg_codes.get(c) or {}
            it = norm_txt(sv.get("intitule")) if mode == "intitule" else None
            if mode == "intitule":
                choisi = (rc.get("lieux") or {}).get(it)
                defaut, lieu = not choisi, choisi or (_titre(it) if it else NON_CLASSE)
            else:
                defaut, lieu = not rc.get("lieu"), rc.get("lieu") or NON_CLASSE
            k = c + "|" + ("" if it is None else it)
            x = cles.setdefault(k, {"code": c, "nom": nom_affiche(sv), "intitule": it,
                                    "texte": "" if it is None else (sv.get("intitule") or "").strip(),
                                    "mode": mode, "lieu": lieu, "defaut": defaut, "jours": 0})
            x["jours"] += 1
            n = norm_txt(lieu)
            if n in vus:
                continue
            vus.add(n)
            p = par_lieu.setdefault(n, {"nom": lieu, "jours": 0, "mois": [0] * 12})
            p["jours"] += 1
            p["mois"][d.month - 1] += 1
    lieux = [dict(p, pct=(math.floor(p["jours"] * 1000 / total + 0.5) / 10 if total else 0)) for p in par_lieu.values()]
    lieux.sort(key=lambda p: (p["nom"] == NON_CLASSE, -p["jours"], p["nom"]))
    codes = {}
    for x in cles.values():
        codes.setdefault(x["code"], {"code": x["code"], "nom": x["nom"], "mode": x["mode"], "jours": 0, "cles": []})["cles"].append(x)
    for c in codes.values():
        c["jours"] = sum(x["jours"] for x in c["cles"])
        c["cles"].sort(key=lambda x: (-x["jours"], str(x["intitule"]) if x["intitule"] is not None else "null"))
    return {"total": total, "lieux": lieux, "codes": sorted(codes.values(), key=lambda c: (-c["jours"], c["code"])),
            "nonClasses": (par_lieu.get(norm_txt(NON_CLASSE)) or {"jours": 0})["jours"]}


# ---------------------------------------------------------------------------
#  Changements entre deux commandes
# ---------------------------------------------------------------------------
_R_PLAGES = re.compile(r"(\d{1,2}:\d{2})\s*[–-]\s*(\d{1,2}:\d{2})")


def horaire_court(sv):
    """« 13:28–22:35 » (PS–FS, sinon du début de la 1re plage à la fin de la dernière)."""
    h = sv.get("horaires", "")
    ps, fs = _R_PS.search(h), _R_FS.search(h)
    if ps and fs:
        return f"{ps.group(1)}:{ps.group(2)}–{fs.group(1)}:{fs.group(2)}"
    plages = _R_PLAGES.findall(h)
    return f"{plages[0][0]}–{plages[-1][1]}" if plages else ""


def resume_services(services):
    """Résumé d'une journée venant des bulletins : « S-VAL 13:28–22:35 + K 12:00–13:00 »."""
    codes_a_jour()                          # noms affichés à jour (codes.txt)
    parts = []
    for sv in services:
        if sv.get("source") in ("manuel", "auto") or not sv.get("code"):
            continue
        h = horaire_court(sv)
        parts.append(nom_affiche(sv) + (" " + h if h else ""))
    return " + ".join(parts)


def texte_changement(d, avant, apres):
    return f"{JOURS[d.weekday()][:3].capitalize()} {d.strftime('%d/%m/%Y')} : {avant or '(rien)'} → {apres or '(rien)'}"


# ---------------------------------------------------------------------------
#  Export vers un agenda (.ics : Google Agenda, Outlook, agenda du téléphone)
# ---------------------------------------------------------------------------
_VTIMEZONE_PARIS = [
    "BEGIN:VTIMEZONE", "TZID:Europe/Paris",
    "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST",
    "DTSTART:19700329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT",
    "BEGIN:STANDARD", "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET",
    "DTSTART:19701025T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD",
    "END:VTIMEZONE"]


def _ics_texte(t):
    return t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _ics_plier(ligne):
    """Coupe les lignes à 75 octets (norme iCalendar), sans couper un caractère."""
    res, cour, taille, limite = [], "", 0, 75
    for ch in ligne:
        n = len(ch.encode("utf-8"))
        if taille + n > limite:
            res.append(cour)
            cour, taille, limite = " ", 1, 75
        cour += ch
        taille += n
    res.append(cour)
    return res


def texte_ics(jours, greves=(), depuis=None, horodatage=None):
    """Calendrier iCalendar des services (un événement par service ; journée entière sans horaires)."""
    codes_a_jour()
    stamp = horodatage or dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Planning PDF//Planning Commandes//FR",
         "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:Planning", "X-WR-TIMEZONE:Europe/Paris"]
    L += _VTIMEZONE_PARIS
    aff = pour_affichage(jours)
    for d in sorted(aff):
        if depuis and d < depuis:
            continue
        for k, sv in enumerate(aff[d]):
            if not sv.get("code") and not sv.get("libelle"):
                continue
            nom = nom_affiche(sv) if sv.get("code") else sv["libelle"]
            if d in greves:
                nom += " (grève)"
            h = sv.get("horaires", "")
            ps, fs = _R_PS.search(h), _R_FS.search(h)
            plages = _R_PLAGES.findall(h)
            if ps and fs:
                debut, fin = f"{int(ps.group(1)):02d}{ps.group(2)}", f"{int(fs.group(1)):02d}{fs.group(2)}"
            elif plages:
                debut, fin = (plages[0][0].zfill(5).replace(":", ""), plages[-1][1].zfill(5).replace(":", ""))
            else:
                debut = fin = None
            L += ["BEGIN:VEVENT", f"UID:{d.strftime('%Y%m%d')}-{k}-{re.sub(r'[^A-Za-z0-9]', '', sv.get('code') or 'note')}@planning-commandes",
                  f"DTSTAMP:{stamp}"]
            if debut:
                jour_fin = d + dt.timedelta(days=1) if fin <= debut else d
                L += [f"DTSTART;TZID=Europe/Paris:{d.strftime('%Y%m%d')}T{debut}00",
                      f"DTEND;TZID=Europe/Paris:{jour_fin.strftime('%Y%m%d')}T{fin}00"]
            else:
                L += [f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
                      f"DTEND;VALUE=DATE:{(d + dt.timedelta(days=1)).strftime('%Y%m%d')}"]
            desc = lignes_horaires(h)
            if sv.get("libelle"):
                desc.append(sv["libelle"])
            L += [f"SUMMARY:{_ics_texte(nom)}", "TRANSP:OPAQUE" if debut else "TRANSP:TRANSPARENT"]
            if desc:
                L.append("DESCRIPTION:" + _ics_texte("\n".join(x.replace("     ", "  ") for x in desc)))
            L.append("END:VEVENT")
    L.append("END:VCALENDAR")
    return "\r\n".join(x for l in L for x in _ics_plier(l)) + "\r\n"


def _pdf_des_mois(planning, liste_mois):
    """PdfWriter contenant une page A4 paysage par mois. Les pages sont dessinées
    une par une (une seule image en mémoire à la fois, même avec des années de planning)."""
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    for a, m in sorted(liste_mois):
        img, _ = dessiner_planning(a, m, planning.jours, *A4, planning.agent, planning.greves,
                                   modifies=planning.modifies)
        tampon = io.BytesIO()
        img.save(tampon, "PDF", resolution=300.0)
        del img
        tampon.seek(0)
        writer.append(PdfReader(tampon))
    writer.add_metadata({"/Title": "Planning", "/Author": planning.agent or "", "/Creator": "Planning PDF"})
    return writer


def pdf_impression(planning, liste_mois, chemin=None):
    """PDF A4 paysage des mois choisis (une page par mois), pour l'impression."""
    chemin = chemin or os.path.join(tempfile.gettempdir(), "PlanningPDF_impression.pdf")
    writer = _pdf_des_mois(planning, liste_mois)
    with open(chemin, "wb") as f:
        writer.write(f)
    return chemin


def imprimer_fichier(chemin):
    """Envoie un PDF à l'imprimante par défaut. Renvoie True si l'envoi a pu être lancé."""
    import subprocess
    try:
        if sys.platform.startswith("win"):
            os.startfile(chemin, "print")      # via le lecteur PDF par défaut
        else:
            subprocess.run(["lp", chemin], check=True, capture_output=True)
        return True
    except Exception:
        return False


def exporter_pdf(chemin, planning, en_plus=None):
    """
    PDF avec une page par mois contenant des informations. Les données du
    planning sont jointes au PDF : en le rouvrant avec « Ouvrir… », on
    retrouve le planning et on peut continuer à le compléter.
    """
    writer = _pdf_des_mois(planning, mois_du_planning(planning, en_plus))
    writer.add_attachment(NOM_PIECE_JOINTE, json.dumps(planning.vers_dict(), ensure_ascii=False).encode("utf-8"))

    # écriture dans un fichier temporaire puis remplacement : le PDF existant
    # n'est jamais abîmé si quelque chose se passe mal
    dossier = os.path.dirname(os.path.abspath(chemin))
    fd, tmp = tempfile.mkstemp(suffix=".pdf", dir=dossier)
    try:
        with os.fdopen(fd, "wb") as f:
            writer.write(f)
        os.replace(tmp, chemin)
    except PermissionError:
        os.remove(tmp)
        raise PermissionError(f"Le fichier « {os.path.basename(chemin)} » est ouvert dans un autre "
                              "programme. Fermez-le puis réessayez.")
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def lire_planning_exporte(chemin):
    """Si le PDF est un planning exporté par ce programme, renvoie son Planning, sinon None."""
    try:
        from pypdf import PdfReader
        pj = PdfReader(chemin).attachments.get(NOM_PIECE_JOINTE)
    except Exception:
        return None
    if not pj:
        return None
    return Planning.depuis_dict(json.loads(pj[0].decode("utf-8")))


# ---------------------------------------------------------------------------
#  Fusion de plusieurs bulletins
# ---------------------------------------------------------------------------
class Planning:
    def __init__(self):
        self.jours = {}          # date -> [service]
        self.edition = {}        # date -> datetime du bulletin qui a fourni la date
        self.agent = ""
        self.sortie = ""         # PDF de sortie mis à jour automatiquement
        self.importes = {}       # empreinte md5 -> fichier déjà lu dans le dossier « commande »
        self.version_lecture = VERSION_LECTURE
        self.greves = set()      # jours de grève (filigrane « GRÈVE »)
        # bulletins « Contrairement » (même format que le téléphone) :
        self.modifies = {}       # date -> {avant, apres, fichier, empreinte, edition} : numéro du jour en violet
        self.alertes = []        # avis « Contrairement reçu », affichés (fond jaune, texte rouge) jusqu'à « Valider »
        # confirmation de réception (clé : empreinte md5 du bulletin, comme « importes »)
        self.recus_mail = {}     # md5 -> {expediteur, message_id, sujet, nom, recu} : bulletins reçus par mail
        self.confirmations = {}  # md5 -> {le, a, via} : confirmation envoyée (via « direct » ou « messagerie »)

    def alertes_actives(self):
        return [a for a in self.alertes if not a.get("vu")]

    def valider_alerte(self, cle):
        for a in self.alertes:
            if a.get("cle") == cle:
                a["vu"] = True
                return True
        return False

    def _ranger_alertes(self):
        self.alertes.sort(key=lambda a: a.get("recu") or "")
        while len(self.alertes) > MAX_ALERTES:
            i = next((k for k, a in enumerate(self.alertes) if a.get("vu")), None)
            if i is None:
                break
            del self.alertes[i]

    def integrer(self, info, changements=None):
        """Le bulletin le plus récent remplace les jours qu'il couvre.
        Renvoie (jours mis à jour, jours ignorés car bulletin plus ancien).
        changements : liste complétée par (date, avant, après) pour chaque jour déjà
        connu dont le contenu change."""
        ed = info["edition"] or dt.datetime.min
        ed_txt = info["edition"].isoformat(timespec="seconds") if info["edition"] else None
        fichier = os.path.basename(info.get("fichier", "") or "")
        contr = est_contrairement(fichier)
        modifs, ajouts = [], []
        maj, ignores = 0, 0
        for date, services in sorted(info["jours"].items()):
            if date in self.edition and self.edition[date] > ed:
                ignores += 1
                continue
            avant, apres = resume_services(self.jours.get(date, [])), resume_services(services)
            if changements is not None:
                if avant and avant != apres:
                    changements.append((date, avant, apres))
            if contr:
                if not avant and apres:            # jour sans commande initiale : ajouté, pas « modifié »
                    ajouts.append([date.isoformat(), apres])
                elif avant != apres:
                    modifs.append([date.isoformat(), avant, apres])
                    self.modifies[date] = {"avant": avant, "apres": apres, "fichier": fichier,
                                           "empreinte": info.get("empreinte", ""), "edition": ed_txt}
            else:
                self.modifies.pop(date, None)      # nouvelle commande ordinaire : elle devient la référence
            manuels = [s for s in self.jours.get(date, []) if s["source"] == "manuel"]
            for sv in services:
                sv["fichier"] = info.get("fichier", "")
                sv["empreinte"] = info.get("empreinte", "")
            self.jours[date] = services + manuels
            self.edition[date] = ed
            maj += 1
        if info["agent"]:
            self.agent = info["agent"]
        if contr and (maj or ignores):
            # même bulletin = même édition et même période, quel que soit le nom du fichier (copie renommée,
            # pièce jointe du mail, autre appareil) : un seul avis
            debut, fin = info.get("debut"), info.get("fin")
            cle = "|".join([ed_txt or "", debut.isoformat() if debut else "", fin.isoformat() if fin else ""])
            if ed_txt is None:
                cle += "|" + fichier
            if not any(a.get("cle") == cle for a in self.alertes):
                self.alertes.append({
                    "cle": cle, "fichier": fichier, "edition": ed_txt,
                    "debut": debut.isoformat() if debut else None, "fin": fin.isoformat() if fin else None,
                    "recu": dt.datetime.now().isoformat(timespec="minutes"),
                    "changements": modifs, "ajouts": ajouts, "ignores": ignores, "vu": False})
                self._ranger_alertes()
        return maj, ignores

    def supprimer(self, date, i):
        del self.jours[date][i]
        if not self.jours[date]:
            del self.jours[date]
            self.edition.pop(date, None)

    def fusionner(self, autre):
        """Ajoute un autre planning (ex. PDF de sortie rouvert) ; le plus récent gagne."""
        n = 0
        for date, services in autre.jours.items():
            ed_a = autre.edition.get(date, dt.datetime.min)
            if date in self.jours and self.edition.get(date, dt.datetime.min) > ed_a:
                continue
            existants = [s for s in self.jours.get(date, []) if s["source"] == "manuel"]
            self.jours[date] = services + [s for s in existants if s not in services]
            self.edition[date] = ed_a
            m_a = getattr(autre, "modifies", {}).get(date)
            if m_a:
                self.modifies[date] = dict(m_a)
            else:
                self.modifies.pop(date, None)
            n += 1
        if autre.agent and not self.agent:
            self.agent = autre.agent
        self.greves |= getattr(autre, "greves", set())
        for a in getattr(autre, "alertes", []):        # avis réunis ; « validé » d'un côté = validé partout
            ici = next((x for x in self.alertes if x.get("cle") == a.get("cle")), None)
            if ici:
                ici["vu"] = bool(ici.get("vu") or a.get("vu"))
            else:
                self.alertes.append(json.loads(json.dumps(a)))
        self._ranger_alertes()
        return n

    # ---- sauvegarde ----------------------------------------------------
    def vers_dict(self):
        return {
            "version": 1,
            "agent": self.agent,
            "sortie": getattr(self, "sortie", ""),
            "importes": getattr(self, "importes", {}),
            "version_lecture": getattr(self, "version_lecture", 0),
            "greves": sorted(d.isoformat() for d in getattr(self, "greves", ())),
            "jours": {d.isoformat(): v for d, v in sorted(self.jours.items())},
            "edition": {d.isoformat(): (e.isoformat() if e > dt.datetime.min else None)
                        for d, e in self.edition.items()},
            "modifies": {d.isoformat(): m for d, m in sorted(getattr(self, "modifies", {}).items())},
            "alertes": list(getattr(self, "alertes", [])),
            "recus_mail": dict(getattr(self, "recus_mail", {})),
            "confirmations": dict(getattr(self, "confirmations", {})),
        }

    @classmethod
    def depuis_dict(cls, data):
        p = cls()
        p.agent = data.get("agent", "")
        p.sortie = data.get("sortie", "")
        p.importes = dict(data.get("importes", {}))
        p.version_lecture = data.get("version_lecture", 0)
        p.greves = {dt.date.fromisoformat(d) for d in data.get("greves", [])}
        for d, v in data.get("jours", {}).items():
            p.jours[dt.date.fromisoformat(d)] = [
                dict(service(s.get("code", ""), s.get("horaires", ""), s.get("libelle", ""),
                             s.get("source", "manuel"), s.get("intitule", "")),
                     fichier=s.get("fichier", ""), empreinte=s.get("empreinte", "")) for s in v]
        for d, e in data.get("edition", {}).items():
            p.edition[dt.date.fromisoformat(d)] = dt.datetime.fromisoformat(e) if e else dt.datetime.min
        for d, m in (data.get("modifies") or {}).items():
            try:
                p.modifies[dt.date.fromisoformat(d)] = dict(m)
            except (ValueError, TypeError):
                pass
        p.alertes = [dict(a) for a in (data.get("alertes") or []) if isinstance(a, dict) and a.get("cle")]
        p.recus_mail = {k: dict(v) for k, v in (data.get("recus_mail") or {}).items() if isinstance(v, dict)}
        p.confirmations = {k: dict(v) for k, v in (data.get("confirmations") or {}).items() if isinstance(v, dict)}
        return p

    def sauver(self, chemin):
        tmp = chemin + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.vers_dict(), f, ensure_ascii=False, indent=1)
        os.replace(tmp, chemin)

    @classmethod
    def charger(cls, chemin):
        with open(chemin, encoding="utf-8") as f:
            return cls.depuis_dict(json.load(f))


# ---------------------------------------------------------------------------
#  Interface graphique (Tkinter)
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
#  Sauvegardes du planning (restaurables)
# ---------------------------------------------------------------------------
NB_SAUVEGARDES_MAX = 40


def dossier_sauvegardes():
    try:
        base = dossier_donnees()
    except OSError:
        base = APP_DIR
    d = os.path.join(base, "sauvegardes")
    os.makedirs(d, exist_ok=True)
    return d


def creer_sauvegarde(planning, motif="manuelle"):
    """Enregistre une copie complète du planning. Renvoie le chemin du fichier."""
    maintenant = dt.datetime.now()
    nom = maintenant.strftime("planning_%Y-%m-%d_%Hh%M-%S.json")
    chemin = os.path.join(dossier_sauvegardes(), nom)
    data = {"sauvegarde": {"date": maintenant.isoformat(timespec="seconds"), "motif": motif,
                           "jours": len(planning.jours)},
            "planning": planning.vers_dict()}
    try:
        with open(chemin_codes(), encoding="utf-8-sig") as f:
            data["codes_txt"] = f.read()             # copie de codes.txt, pour information
    except (OSError, UnicodeDecodeError):
        pass
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    # on ne garde que les plus récentes
    tous = sorted(f for f in os.listdir(dossier_sauvegardes()) if f.startswith("planning_") and f.endswith(".json"))
    for f in tous[:-NB_SAUVEGARDES_MAX]:
        try:
            os.remove(os.path.join(dossier_sauvegardes(), f))
        except OSError:
            pass
    return chemin


def lister_sauvegardes():
    """[(chemin, date, motif, nb jours)] du plus récent au plus ancien."""
    res = []
    d = dossier_sauvegardes()
    for f in sorted(os.listdir(d), reverse=True):
        if not (f.startswith("planning_") and f.endswith(".json")):
            continue
        chemin = os.path.join(d, f)
        try:
            with open(chemin, encoding="utf-8") as fh:
                info = json.load(fh).get("sauvegarde", {})
            date = dt.datetime.fromisoformat(info.get("date"))
        except Exception:
            continue
        res.append((chemin, date, info.get("motif", ""), info.get("jours", 0)))
    return res


def lire_sauvegarde(chemin):
    with open(chemin, encoding="utf-8") as f:
        return Planning.depuis_dict(json.load(f)["planning"])


def lancer_interface():
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog, ttk
    from PIL import ImageTk

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Planning PDF")
            self.geometry("1400x820")
            self.minsize(900, 560)
            auj = dt.date.today()
            self.annee, self.mois = auj.year, auj.month
            self.cases, self._photo, self._apres = {}, None, None
            try:
                self.dernier_dossier = dossier_commandes()
            except OSError:
                self.dernier_dossier = os.path.expanduser("~")
            self.modifie = False          # modifs pas encore reportées dans le PDF de sortie
            self._occupe = False          # évite deux actualisations en même temps

            # planning mémorisé lors de la dernière utilisation
            try:
                self.fichier_etat = os.path.join(dossier_donnees(), FICHIER_ETAT)
            except OSError:
                self.fichier_etat = os.path.join(APP_DIR, FICHIER_ETAT)
            self.pl = Planning()
            if os.path.exists(self.fichier_etat):
                try:
                    self.pl = Planning.charger(self.fichier_etat)
                except Exception:
                    pass
            if self.pl.jours:
                dmax = max(self.pl.jours)
                self.annee, self.mois = dmax.year, dmax.month
            if self.pl.sortie:
                self.dernier_dossier = os.path.dirname(self.pl.sortie)

            self.appliquer_theme()
            self.appliquer_icone()
            self.creer_menus()

            # ---- bandeau du mois : navigation + actions rapides
            bandeau = ttk.Frame(self, padding=(12, 10, 12, 4))
            bandeau.pack(fill="x")
            nav = ttk.Frame(bandeau)
            nav.pack(side="left")
            ttk.Button(nav, text="◀", width=3, command=lambda: self.decaler(-1)).pack(side="left")
            ttk.Button(nav, text="▶", width=3, command=lambda: self.decaler(1)).pack(side="left", padx=(4, 0))
            self.lbl_mois = ttk.Label(nav, font=(self.police_ui, 20, "bold"), width=16, anchor="w")
            self.lbl_mois.pack(side="left", padx=(14, 8))
            ttk.Button(nav, text="Aujourd'hui", command=self.mois_courant).pack(side="left")

            actions = ttk.Frame(bandeau)
            actions.pack(side="right")
            for texte, cmd, style in (("＋  Ajouter une commande", self.ouvrir, "Accent.TButton"),
                                      ("⎙  Imprimer", self.choisir_impression, None),
                                      ("⟳  Mettre à jour le PDF", self.maj_sortie, None)):
                b = ttk.Button(actions, text=texte, command=cmd)
                if style and self.theme_moderne:
                    b.configure(style=style)
                b.pack(side="left", padx=(6, 0))
                if cmd == self.maj_sortie:
                    self.btn_maj = b

            # ---- résumé du mois en pastilles
            self.resume = tk.Frame(self, padx=12, pady=4)
            self.resume.pack(fill="x")
            # ---- avis « Contrairement reçu » (fond jaune, texte rouge), jusqu'à « Valider »
            self.zone_alertes = tk.Frame(self, padx=12)

            # ---- barre d'état (placée avant le planning pour rester visible)
            self.statut = ttk.Label(self, anchor="w", padding=(12, 5), text=(
                "Ouvrez un bulletin (Ctrl+O) ou déposez-le dans le dossier « commande ». "
                "Clic sur un jour : détail ; clic droit : grève, note."))
            self.statut.pack(fill="x", side="bottom")
            ttk.Separator(self, orient="horizontal").pack(fill="x", side="bottom")

            corps = self.corps = ttk.PanedWindow(self, orient="horizontal")
            corps.pack(fill="both", expand=True)
            self.canvas = tk.Canvas(corps, bg=self.fond_canvas, highlightthickness=0)
            corps.add(self.canvas, weight=4)

            droite = self.panneau_infos = ttk.Frame(corps, padding=(6, 0, 6, 6))
            corps.add(droite, weight=1)
            ttk.Label(droite, text="Informations extraites (double-clic pour modifier)").pack(anchor="w")
            self.arbre = ttk.Treeview(droite, columns=("date", "code", "horaires", "libelle"),
                                      show="headings")
            for c, t, w in (("date", "Date", 80), ("code", "Code", 70),
                            ("horaires", "Horaires", 100), ("libelle", "Libellé", 200)):
                self.arbre.heading(c, text=t)
                self.arbre.column(c, width=w, stretch=(c == "libelle"))
            sb = ttk.Scrollbar(droite, orient="vertical", command=self.arbre.yview)
            self.arbre.configure(yscrollcommand=sb.set)
            self.arbre.pack(side="left", fill="both", expand=True)
            sb.pack(side="right", fill="y")
            self.arbre.bind("<<TreeviewSelect>>", self.aller_selection)
            self.arbre.bind("<Delete>", lambda e: self.supprimer())
            self.arbre.bind("<Double-1>", self.modifier)

            self.canvas.bind("<Configure>", lambda e: self.planifier_rendu())
            self.canvas.bind("<Button-1>", self.clic_case)
            self.canvas.bind("<Button-3>", self.menu_case)          # clic droit
            # planning interactif : survol, info-bulle, molette
            self.canvas.bind("<Motion>", self.survol)
            self.canvas.bind("<Leave>", lambda e: self.fin_survol())
            self.bind("<MouseWheel>", self.molette)
            self.canvas.bind("<Button-4>", lambda e: self.decaler(-1))     # molette Linux
            self.canvas.bind("<Button-5>", lambda e: self.decaler(1))
            self._survol, self._bulle, self._bulle_minuteur = None, None, None
            if sys.platform == "darwin":
                self.canvas.bind("<Button-2>", self.menu_case)
            self.protocol("WM_DELETE_WINDOW", self.quitter)
            self.bind("<FocusIn>", self.verifier_codes)     # codes.txt modifié pendant ce temps ?
            self._verifier_dossier_programme()                         # exe lancé hors de son dossier habituel ?
            codes_a_jour()
            self.after(300, lambda: self.actualiser(silencieux=True))   # range + lit le dossier « commande »
            self._maj_prete = False                                     # nouvelle version téléchargée ?
            self.after(4000, lambda: self.verifier_maj(manuel=False))    # nouvelle version de l'exe ? (1 fois/jour)
            self._mail_en_cours = False
            self.after(6000, self._minuteur_mail)                       # commandes reçues par mail (toutes les heures)
            if MAIL_DISPONIBLE:
                self.after(15 * 60 * 1000, self._suivi_dii_periodique)  # accusés des DII juste envoyées
            self.tout_rafraichir(sauver=False)
            self.afficher_sortie()
            self.appliquer_panneau()                  # cadre « Informations extraites » masqué par défaut

        # ---- affichage ---------------------------------------------------
        def planifier_rendu(self):
            if self._apres:
                self.after_cancel(self._apres)
            self._apres = self.after(60, self.rendre)

        def rendre(self):
            self._apres = None
            cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
            if cw < 50 or ch < 50:
                return
            ratio = 3508 / 2480
            w = min(cw - 20, (ch - 20) * ratio)
            h = w / ratio
            img, cases = dessiner_planning(self.annee, self.mois, self.pl.jours, w, h, self.pl.agent,
                                           self.pl.greves, theme=_theme_courant["ecran"], modifies=self.pl.modifies)
            ox, oy = (cw - w) / 2, (ch - h) / 2
            self.cases = {k: (a + ox, b + oy, c + ox, e + oy) for k, (a, b, c, e) in cases.items()}
            self._photo = ImageTk.PhotoImage(img)
            self.canvas.delete("all")
            self.canvas.create_image(ox, oy, image=self._photo, anchor="nw")
            self._survol = None
            auj = dt.date.today()
            if auj in self.cases:                   # aujourd'hui encadré (à l'écran seulement)
                a, b, c, d_ = self.cases[auj]
                self.canvas.create_rectangle(a + 2, b + 2, c - 2, d_ - 2, outline=self.accent, width=3,
                                             tags="aujourdhui")
            self.lbl_mois.config(text=f"{MOIS_LONG[self.mois - 1].capitalize()} {self.annee}")
            self.maj_resume()

        def _verifier_dossier_programme(self):
            """Exe lancé hors du dossier PlanningPDF (ex. téléchargé dans « Téléchargements ») : sans codes.txt à côté,
            les noms affichés seraient les codes bruts (VAL002…). On propose d'indiquer le dossier habituel (une fois)."""
            if not getattr(sys, "frozen", False) or dossier_programme() != APP_DIR:
                return
            if not _codes_par_defaut(os.path.join(APP_DIR, FICHIER_CODES)) or lire_prefs().get("dossier_programme_refus") == APP_DIR:
                return
            if not messagebox.askyesno("Dossier du programme", (
                    f"Ce programme est lancé depuis :\n{APP_DIR}\n\n"
                    "Vos codes (codes.txt) et votre dossier « commande » ne sont pas à côté. "
                    "S'il a été téléchargé à part (dans « Téléchargements » par exemple), indiquez votre dossier "
                    "PlanningPDF habituel : il sera utilisé à chaque lancement.\n\n"
                    "Le mieux reste de placer l'exe dans ce dossier.\n\nIndiquer le dossier maintenant ?")):
                ecrire_pref("dossier_programme_refus", APP_DIR)
                return
            while True:
                d = filedialog.askdirectory(title="Votre dossier PlanningPDF (celui qui contient codes.txt)")
                if not d:
                    return
                if os.path.isfile(os.path.join(d, FICHIER_CODES)):
                    changer_dossier_programme(os.path.normpath(d))
                    return
                if not messagebox.askretrycancel("Dossier du programme", f"Pas de codes.txt dans :\n{d}"):
                    return

        def tout_rafraichir(self, sauver=True):
            if sauver:
                self.modifie = True
                try:
                    self.pl.sauver(self.fichier_etat)
                except OSError:
                    pass
            self.rendre_alertes()
            self.arbre.delete(*self.arbre.get_children())
            for date in sorted(self.pl.jours):
                for i, s in enumerate(self.pl.jours[date]):
                    self.arbre.insert("", "end", iid=f"{date.isoformat()}|{i}", values=(
                        date.strftime("%d/%m/%Y"), nom_affiche(s), s["horaires"], s["libelle"]))
            self.planifier_rendu()

        def rendre_alertes(self):
            """Avis des bulletins « Contrairement » non validés, au-dessus du planning."""
            z = self.zone_alertes
            for w in z.winfo_children():
                w.destroy()
            actives = list(reversed(self.pl.alertes_actives()))
            if not actives:
                z.pack_forget()
                return
            z.pack(fill="x", pady=(2, 4), before=self.resume)
            for a in actives:
                bloc = tk.Frame(z, bg=AVIS_FOND, highlightbackground=AVIS_TEXTE, highlightcolor=AVIS_TEXTE,
                                highlightthickness=2, padx=10, pady=6)
                bloc.pack(fill="x", pady=(0, 4))
                per = ""
                if a.get("debut"):
                    d1, d2 = (dt.date.fromisoformat(a["debut"]).strftime("%d/%m/%Y"),
                              dt.date.fromisoformat(a.get("fin") or a["debut"]).strftime("%d/%m/%Y"))
                    per = f" du {d1}" if d1 == d2 else f" du {d1} au {d2}"
                ed = ""
                if a.get("edition"):
                    e = dt.datetime.fromisoformat(a["edition"])
                    ed = f"  (édité le {e:%d/%m/%Y} à {e:%Hh%M})"
                texte = tk.Frame(bloc, bg=AVIS_FOND)
                texte.pack(side="left", fill="x", expand=True)
                tk.Label(texte, text=f"⚠  Contrairement reçu{per}", bg=AVIS_FOND, fg=AVIS_TEXTE,
                         font=(self.police_ui, 12, "bold"), anchor="w").pack(anchor="w")
                tk.Label(texte, text=f"{a.get('fichier', '')}{ed}", bg=AVIS_FOND, fg=AVIS_TEXTE,
                         font=(self.police_ui, 9), anchor="w").pack(anchor="w")
                chg = a.get("changements") or []
                ajouts = a.get("ajouts") or []
                if not chg and not ajouts:
                    tk.Label(texte, bg=AVIS_FOND, fg=AVIS_TEXTE, anchor="w", font=(self.police_ui, 10),
                             text=("Aucun jour changé : un bulletin plus récent était déjà chargé." if a.get("ignores")
                                   else "Aucun jour changé par rapport au planning.")).pack(anchor="w")
                for d_txt, av, ap in chg:
                    d = dt.date.fromisoformat(d_txt)
                    lien = tk.Label(texte, bg=AVIS_FOND, fg=AVIS_TEXTE, anchor="w", cursor="hand2",
                                    font=(self.police_ui, 10, "underline"),
                                    text=f"{JOURS[d.weekday()].capitalize()} {d:%d/%m/%Y} : {av or 'rien'}  →  {ap or 'rien'}")
                    lien.pack(anchor="w")
                    lien.bind("<Button-1>", lambda e, d=d: self.aller_au_mois(d))
                if ajouts:
                    n = len(ajouts)
                    tk.Label(texte, bg=AVIS_FOND, fg=AVIS_TEXTE, anchor="w", justify="left", wraplength=900,
                             font=(self.police_ui, 10), text=(
                                 f"{n} jour{'s' if n > 1 else ''} ajouté{'s' if n > 1 else ''} (pas de commande avant) : "
                                 + " · ".join(f"{dt.date.fromisoformat(d):%d/%m} {ap}" for d, ap in ajouts))).pack(anchor="w")
                tk.Button(bloc, text="Valider", bg=AVIS_TEXTE, fg="white", activebackground="#a31f1f",
                          activeforeground="white", relief="flat", padx=14, pady=4, font=(self.police_ui, 10, "bold"),
                          command=lambda c=a["cle"]: self.valider_alerte(c)).pack(side="right", padx=(10, 0))

        def valider_alerte(self, cle):
            if self.pl.valider_alerte(cle):
                try:
                    self.pl.sauver(self.fichier_etat)
                except OSError:
                    pass
                self.rendre_alertes()
                self.statut.config(text="Avis « Contrairement » validé.")

        def aller_au_mois(self, d):
            self.annee, self.mois = d.year, d.month
            self.planifier_rendu()

        def decaler(self, n):
            m = self.mois - 1 + n
            self.annee, self.mois = self.annee + m // 12, m % 12 + 1
            self.planifier_rendu()

        def _selection(self):
            out = []
            for iid in self.arbre.selection():
                ds, i = iid.split("|")
                out.append((dt.date.fromisoformat(ds), int(i)))
            return out

        def aller_selection(self, _e=None):
            sel = self._selection()
            if sel and (sel[0][0].year, sel[0][0].month) != (self.annee, self.mois):
                self.annee, self.mois = sel[0][0].year, sel[0][0].month
                self.planifier_rendu()

        # ---- actions -----------------------------------------------------
        def ouvrir(self):
            chemins = filedialog.askopenfilenames(
                title="Choisir un ou plusieurs bulletins PDF", initialdir=dossier_commandes(),
                filetypes=[("Documents PDF", "*.pdf *.PDF"), ("Tous les fichiers", "*.*")])
            if not chemins:
                return
            self.dernier_dossier = os.path.dirname(chemins[0])
            self.config(cursor="watch")
            self.update_idletasks()
            infos, erreurs, copies = [], [], []
            plannings = []
            for c in chemins:
                ancien = lire_planning_exporte(c)
                if ancien is not None:              # PDF de sortie déjà généré
                    plannings.append((c, ancien))
                    continue
                try:
                    info = lire_bulletin(c)
                    if not info["jours"]:
                        raise ValueError("aucun jour trouvé dans le tableau")
                    infos.append(info)
                    try:
                        self.pl.importes[_empreinte(c)] = os.path.basename(c)   # déjà lu
                    except OSError:
                        pass
                    try:                              # copie + renommage dans « commande »
                        n = ajouter_au_dossier(c)
                        if n:
                            copies.append(n)
                    except Exception as ex:
                        erreurs.append(f"• {os.path.basename(c)} : lu, mais pas copié dans « commande » ({ex})")
                except Exception as ex:
                    erreurs.append(f"• {os.path.basename(c)} : {ex}")
            self.config(cursor="")
            # du plus ancien au plus récent : le plus récent a le dernier mot
            infos.sort(key=lambda i: i["edition"] or dt.datetime.min)
            maj = ign = 0
            for c, ancien in plannings:
                maj += self.pl.fusionner(ancien)
                self.pl.sortie = c                 # c'est ce PDF qui sera complété
            changements = []
            for info in infos:
                a, b = self.pl.integrer(info, changements)
                maj, ign = maj + a, ign + b
            if infos:
                cpt = Counter((d.year, d.month) for i in infos for d in i["jours"])
                self.annee, self.mois = cpt.most_common(1)[0][0]
            elif plannings and self.pl.jours:
                dmax = max(self.pl.jours)
                self.annee, self.mois = dmax.year, dmax.month
            if infos or plannings:
                self.tout_rafraichir()
            msg = f"{len(infos)} bulletin(s) lu(s), {maj} jour(s) mis à jour."
            if plannings:
                self.afficher_sortie()
                msg = (f"Planning rechargé depuis {os.path.basename(self.pl.sortie)} "
                       f"({len(self.pl.jours)} jours). Les prochains bulletins y seront ajoutés.")
                if infos:
                    msg += f" {len(infos)} bulletin(s) lu(s)."
            if ign:
                msg += f" {ign} jour(s) ignoré(s) : un bulletin plus récent était déjà chargé."
            if copies:
                msg += f" {len(copies)} copié(s) dans « commande »."
            self.statut.config(text=msg)
            if erreurs:
                messagebox.showwarning("Fichiers non lus", "\n".join(erreurs))
            if changements:
                self.montrer_changements(changements)
            # le PDF de sortie déjà généré est complété automatiquement
            if infos and self.pl.sortie:
                self.maj_sortie(msg_avant=msg + " ")

        def nouveau(self):
            """Zone de danger : effacer le planning (avec sauvegarde automatique)."""
            fen = tk.Toplevel(self)
            fen.title("Zone de danger")
            fen.transient(self)
            fen.resizable(False, False)
            fen.configure(bg="#fdecea")
            cadre = tk.Frame(fen, bg="#fdecea", padx=18, pady=14)
            cadre.pack(fill="both", expand=True)
            tk.Label(cadre, text="⚠  ZONE DE DANGER", font=("", 15, "bold"), fg="#b00020",
                     bg="#fdecea").pack(anchor="w")
            tk.Label(cadre, bg="#fdecea", justify="left", wraplength=460, font=("", 10), text=(
                "« Nouveau » va EFFACER tout le planning :\n"
                "   • toutes les notes ajoutées à la main ;\n"
                "   • toutes les corrections faites dans la liste ;\n"
                "   • le lien avec votre PDF de sortie.\n\n"
                "Le planning sera ensuite reconstruit à partir des bulletins du dossier « commande ».\n"
                "Ne sont PAS touchés : le dossier « commande », codes.txt et le PDF déjà créé.\n\n"
                "Une sauvegarde est créée automatiquement juste avant : en cas d'erreur, "
                "restaurez-la avec le bouton « Sauvegardes… ».")).pack(anchor="w", pady=(8, 10))
            tk.Label(cadre, text="Pour confirmer, tapez EFFACER :", bg="#fdecea",
                     font=("", 10, "bold")).pack(anchor="w")
            saisie = tk.StringVar()
            champ = ttk.Entry(cadre, textvariable=saisie, width=20)
            champ.pack(anchor="w", pady=(2, 10))
            boutons = tk.Frame(cadre, bg="#fdecea")
            boutons.pack(fill="x")

            def effacer():
                if saisie.get().strip().upper() != "EFFACER":
                    return
                try:
                    sauvegarde = creer_sauvegarde(self.pl, "avant « Nouveau »")
                except Exception as ex:
                    messagebox.showerror("Zone de danger", "La sauvegarde a échoué, rien n'a été effacé.\n"
                                                           f"{ex}", parent=fen)
                    return
                fen.destroy()
                self.pl = Planning()
                self.tout_rafraichir()
                self.modifie = False
                self.afficher_sortie()
                self.actualiser()
                self.statut.config(text="Planning reconstruit à partir du dossier « commande ». Sauvegarde "
                                        f"de l'ancien planning : {os.path.basename(sauvegarde)} "
                                        "(bouton « Sauvegardes… » pour la restaurer).")

            bouton_effacer = tk.Button(boutons, text="Effacer le planning", fg="white", bg="#b00020",
                                       activebackground="#8a0019", activeforeground="white",
                                       disabledforeground="#f3b5bf", state="disabled", command=effacer)
            bouton_effacer.pack(side="left")
            ttk.Button(boutons, text="Annuler", command=fen.destroy).pack(side="right")
            saisie.trace_add("write", lambda *a: bouton_effacer.config(
                state="normal" if saisie.get().strip().upper() == "EFFACER" else "disabled"))
            champ.bind("<Return>", lambda e: effacer())
            fen.bind("<Escape>", lambda e: fen.destroy())
            champ.focus_set()
            fen.grab_set()

        def fenetre_sauvegardes(self):
            """Liste des sauvegardes : créer, restaurer, ouvrir le dossier."""
            fen = tk.Toplevel(self)
            fen.title("Sauvegardes du planning")
            fen.transient(self)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text="Sauvegardes du planning", font=("", 12, "bold")).pack(anchor="w")
            ttk.Label(cadre, foreground="#666", text="Une sauvegarde est faite automatiquement avant "
                      "« Nouveau » et avant chaque restauration.").pack(anchor="w", pady=(0, 6))
            arbre = ttk.Treeview(cadre, columns=("date", "motif", "jours"), show="headings", height=10)
            for c, t, w in (("date", "Date", 150), ("motif", "Motif", 220), ("jours", "Jours", 60)):
                arbre.heading(c, text=t)
                arbre.column(c, width=w, anchor="center" if c == "jours" else "w")
            arbre.pack(fill="both", expand=True)
            chemins = {}

            def remplir():
                arbre.delete(*arbre.get_children())
                chemins.clear()
                for k, (ch, date, motif, nb) in enumerate(lister_sauvegardes()):
                    iid = f"s{k}"
                    chemins[iid] = ch
                    arbre.insert("", "end", iid=iid, values=(date.strftime("%d/%m/%Y %H:%M:%S"), motif, nb))

            def creer():
                try:
                    creer_sauvegarde(self.pl, "manuelle")
                except Exception as ex:
                    messagebox.showerror("Sauvegardes", str(ex), parent=fen)
                    return
                remplir()
                self.statut.config(text="Sauvegarde du planning créée.")

            def restaurer():
                sel = arbre.selection()
                if not sel:
                    messagebox.showinfo("Sauvegardes", "Sélectionnez une sauvegarde dans la liste.", parent=fen)
                    return
                ch = chemins[sel[0]]
                if not messagebox.askyesno("Restaurer", "Remplacer le planning actuel par cette sauvegarde ?\n"
                                           "(Le planning actuel sera d'abord sauvegardé.)", parent=fen):
                    return
                try:
                    nouveau = lire_sauvegarde(ch)
                    creer_sauvegarde(self.pl, "avant restauration")
                except Exception as ex:
                    messagebox.showerror("Sauvegardes", f"Restauration impossible :\n{ex}", parent=fen)
                    return
                self.pl = nouveau
                if self.pl.jours:
                    dmax = max(self.pl.jours)
                    self.annee, self.mois = dmax.year, dmax.month
                self.tout_rafraichir()
                self.afficher_sortie()
                fen.destroy()
                self.statut.config(text=f"Sauvegarde restaurée ({len(self.pl.jours)} jours). "
                                        "Cliquez sur « Mettre à jour le PDF » si besoin.")

            boutons = ttk.Frame(cadre, padding=(0, 8, 0, 0))
            boutons.pack(fill="x")
            ttk.Button(boutons, text="Créer une sauvegarde", command=creer).pack(side="left")
            ttk.Button(boutons, text="Restaurer", command=restaurer).pack(side="left", padx=4)
            ttk.Button(boutons, text="Ouvrir le dossier",
                       command=lambda: self.ouvrir_fichier(dossier_sauvegardes())).pack(side="left")
            ttk.Button(boutons, text="Fermer", command=fen.destroy).pack(side="right")
            arbre.bind("<Double-1>", lambda e: restaurer())
            fen.bind("<Escape>", lambda e: fen.destroy())
            remplir()
            fen.grab_set()

        def _ajouter_a(self, date):
            t = simpledialog.askstring("Ajouter une note", f"Note pour le {date.strftime('%d/%m/%Y')} :",
                                       parent=self)
            if t and t.strip():
                self.pl.jours.setdefault(date, []).append(service(libelle=t.strip()))
                self.tout_rafraichir()

        def ajouter(self):
            s = simpledialog.askstring("Ajouter une note", "Date (JJ/MM/AAAA) :", parent=self,
                                       initialvalue=f"01/{self.mois:02d}/{self.annee}")
            if not s:
                return
            try:
                date = dt.datetime.strptime(s.strip(), "%d/%m/%Y").date()
            except ValueError:
                messagebox.showerror("Date invalide", "Format attendu : JJ/MM/AAAA")
                return
            self.annee, self.mois = date.year, date.month
            self._ajouter_a(date)
            self.planifier_rendu()

        def modifier(self, _e=None):
            sel = self._selection()
            if not sel:
                if _e is None:                   # appelé depuis le menu
                    messagebox.showinfo("Modifier", "Sélectionnez d'abord une ligne dans la liste "
                                        "(menu Affichage > Informations extraites).")
                return
            date, i = sel[0]
            s = self.pl.jours[date][i]
            for champ, nom in (("code", "Code"), ("horaires", "Horaires"), ("libelle", "Libellé")):
                v = simpledialog.askstring("Modifier", f"{nom} ({date.strftime('%d/%m/%Y')}) :",
                                           parent=self, initialvalue=s[champ])
                if v is None:
                    break
                s[champ] = v.strip()
            if not any(s[k] for k in ("code", "horaires", "libelle")):
                self.pl.supprimer(date, i)
            self.tout_rafraichir()

        def supprimer(self):
            sel = self._selection()
            if not sel:
                messagebox.showinfo("Supprimer", "Sélectionnez d'abord une ligne dans la liste "
                                    "(menu Affichage > Informations extraites).")
                return
            for date, i in sorted(sel, key=lambda x: -x[1]):
                self.pl.supprimer(date, i)
            self.tout_rafraichir()

        def clic_case(self, e):
            self.masquer_bulle()
            for date, (a, b, c, d_) in self.cases.items():
                if a <= e.x <= c and b <= e.y <= d_:
                    self.detail_jour(date)
                    return

        def ouvrir_fichier(self, chemin):
            import subprocess
            try:
                if sys.platform.startswith("win"):
                    os.startfile(chemin)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", chemin])
                else:
                    subprocess.Popen(["xdg-open", chemin])
            except Exception as ex:
                messagebox.showerror("Ouvrir le PDF", f"Impossible d'ouvrir le fichier :\n{ex}")

        def case_sous(self, e):
            for date, (a, b, c, d_) in self.cases.items():
                if a <= e.x <= c and b <= e.y <= d_:
                    return date
            return None

        def menu_case(self, e):
            """Clic droit sur une case : grève, note, détail."""
            self.masquer_bulle()
            date = self.case_sous(e)
            if date is None:
                return
            m = tk.Menu(self, tearoff=False)
            titre = f"{JOURS[date.weekday()].capitalize()} {date.day} {MOIS_LONG[date.month - 1]}"
            m.add_command(label=titre, state="disabled")
            m.add_separator()
            if date in self.pl.greves:
                m.add_command(label="Retirer le jour de grève", command=lambda: self.basculer_greve(date))
            else:
                m.add_command(label="Ajouter un jour de grève", command=lambda: self.basculer_greve(date))
            m.add_command(label="Ajouter une note…", command=lambda: self._ajouter_a(date))
            m.add_command(label="Détail du jour…", command=lambda: self.detail_jour(date))
            m.add_command(label="Déclaration de grève (DII)…", command=lambda: self.fenetre_dii(date))
            try:
                m.tk_popup(e.x_root, e.y_root)
            finally:
                m.grab_release()

        def basculer_greve(self, date):
            if date in self.pl.greves:
                self.pl.greves.discard(date)
                msg = f"Jour de grève retiré : {date.strftime('%d/%m/%Y')}."
            else:
                self.pl.greves.add(date)
                msg = f"Jour de grève ajouté : {date.strftime('%d/%m/%Y')}."
            self.tout_rafraichir()
            self.statut.config(text=msg + " Cliquez sur « Mettre à jour le PDF » pour le reporter dans le PDF.")

        def detail_jour(self, date):
            """Fenêtre : ce qui est prévu ce jour-là et de quel bulletin PDF cela vient."""
            fen = tk.Toplevel(self)
            fen.title(f"{JOURS[date.weekday()].capitalize()} {date.day} {MOIS_LONG[date.month - 1]} {date.year}")
            fen.transient(self)
            fen.resizable(False, False)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text=fen.title(), font=("", 13, "bold")).pack(anchor="w", pady=(0, 8))
            if date in self.pl.greves:
                ttk.Label(cadre, text="⚑ Jour de grève", foreground="#c00000",
                          font=("", 11, "bold")).pack(anchor="w", pady=(0, 6))
            if nom_ferie(date):
                ttk.Label(cadre, text=f"Jour férié : {nom_ferie(date)}", foreground="#b0463f",
                          font=("", 11, "bold")).pack(anchor="w", pady=(0, 6))

            services = avec_dn(self.pl.jours).get(date, [])
            if not services:
                ttk.Label(cadre, text="Aucune information pour ce jour.").pack(anchor="w")
            deja = set()
            for sv in services:
                bloc = ttk.Frame(cadre, padding=(0, 4))
                bloc.pack(fill="x", anchor="w")
                titre = nom_affiche(sv) if sv["code"] else "Note"
                if sv["code"] and nom_affiche(sv) != sv["code"]:
                    titre += f"   (code {sv['code']})"
                ttk.Label(bloc, text=titre, font=("", 11, "bold")).pack(anchor="w")
                for h in [x.strip() for x in sv.get("horaires", "").split("/") if x.strip()]:
                    ttk.Label(bloc, text="    " + h).pack(anchor="w")
                if sv.get("libelle"):
                    ttk.Label(bloc, text=sv["libelle"], wraplength=460, foreground="#555").pack(anchor="w")
                if sv["source"] == "manuel":
                    ttk.Label(bloc, text="Note ajoutée à la main.", foreground="#777").pack(anchor="w")
                    continue
                if sv["source"] == "auto":
                    ttk.Label(bloc, text="Calculé automatiquement (lendemain de la dernière nuit).",
                              foreground="#777").pack(anchor="w")
                    continue
                chemin = trouver_bulletin(sv)
                if chemin:
                    ttk.Label(bloc, text="Lu dans : " + os.path.basename(chemin),
                              foreground="#1a5fb4").pack(anchor="w", pady=(4, 0))
                    if chemin not in deja:
                        ttk.Button(bloc, text="Ouvrir le PDF",
                                   command=lambda c=chemin: self.ouvrir_fichier(c)).pack(anchor="w", pady=(2, 0))
                        deja.add(chemin)
                else:
                    ttk.Label(bloc, text="Bulletin d'origine introuvable (déplacé ou supprimé ?).",
                              foreground="#a33").pack(anchor="w", pady=(4, 0))
                ttk.Separator(cadre).pack(fill="x", pady=4)

            envois = [e for e in (lire_prefs().get("dii_envois") or []) if e.get("jour") == date.isoformat()]
            for e in envois:                            # suivi des DII envoyées pour ce jour (accusés reçus)
                ok = e.get("lecture") or e.get("remise") or e.get("reponse")
                ttk.Label(cadre, text=("✔ " if ok and not e.get("echec") else "✉ ") + resume_suivi_dii(e), wraplength=460,
                          foreground="#c00000" if e.get("echec") or (e.get("avis_incomplet") and not e.get("avis"))
                          else "#1b7a3a" if ok else "#555").pack(anchor="w", pady=(4, 0))
                self._boutons_avis_dii(cadre, e, fen.destroy)
            self._lignes_avis_dii(cadre, date, fen.destroy)       # avis de l'établissement (formulaire renvoyé)
            if (envois or date in self.pl.greves or any(x.get("jour") == date.isoformat() for x in lire_prefs().get("dii_avis") or [])) \
                    and lire_prefs().get("mail_adresse"):
                ttk.Button(cadre, text="Vérifier les avis DII et accusés de réception",
                           command=lambda: (fen.destroy(), self.verifier_accuses_dii(manuel=True))).pack(anchor="w", pady=(4, 0))

            boutons = ttk.Frame(cadre, padding=(0, 10, 0, 0))
            boutons.pack(fill="x")
            ttk.Button(boutons, text="Ajouter une note",
                       command=lambda: (fen.destroy(), self._ajouter_a(date))).pack(side="left")
            ttk.Button(boutons, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())
            fen.grab_set()

        def choisir_theme_planning(self, nom):
            """Change le thème du planning (écran, et PDF si la case est cochée)."""
            pdf_aussi = bool(self.var_theme_pdf.get())
            ancien_pdf = theme_pdf()
            ecrire_pref("theme_planning", nom)
            ecrire_pref("theme_planning_pdf", pdf_aussi)
            regler_themes(nom, nom if pdf_aussi else THEME_DEFAUT)
            try:
                self.var_theme_pl.set(nom)
            except Exception:
                pass
            self.planifier_rendu()
            msg = f"Thème du planning : {nom}."
            if theme_pdf() != ancien_pdf:
                msg += " Cliquez sur « Mettre à jour le PDF » pour l'appliquer au PDF."
            self.statut.config(text=msg)

        def fenetre_themes(self):
            """Aperçu de tous les thèmes sur le mois affiché ; un clic applique le thème."""
            fen = tk.Toplevel(self)
            fen.title("Thèmes du planning")
            fen.transient(self)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text=f"Aperçu sur {MOIS_LONG[self.mois - 1]} {self.annee} — cliquez sur un thème",
                      font=("", 12, "bold")).pack(anchor="w", pady=(0, 10))
            grille = ttk.Frame(cadre)
            grille.pack()
            fen._images = []                           # garde les vignettes en mémoire
            boutons = {}

            def marquer():
                for n, b in boutons.items():
                    b.configure(text=("✓ " if n == _theme_courant["ecran"] else "") + n)

            def choisir(n):
                self.choisir_theme_planning(n)
                marquer()

            for k, nom in enumerate(THEMES_PLANNING):
                img, _ = dessiner_planning(self.annee, self.mois, self.pl.jours, 320, 226, self.pl.agent,
                                           self.pl.greves, theme=nom, modifies=self.pl.modifies)
                photo = ImageTk.PhotoImage(img)
                fen._images.append(photo)
                b = ttk.Button(grille, image=photo, compound="top", command=lambda n=nom: choisir(n))
                b.grid(row=k // 4, column=k % 4, padx=5, pady=5)
                boutons[nom] = b
            marquer()
            bas = ttk.Frame(cadre)
            bas.pack(fill="x", pady=(10, 0))
            ttk.Checkbutton(bas, text="Utiliser aussi pour le PDF et l'impression", variable=self.var_theme_pdf,
                            command=lambda: choisir(_theme_courant["ecran"])).pack(side="left")
            ttk.Button(bas, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def montrer_changements(self, changements):
            """Liste des jours modifiés par une nouvelle commande."""
            fen = tk.Toplevel(self)
            fen.title("Changements dans les commandes")
            fen.transient(self)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            n = len(changements)
            ttk.Label(cadre, text=f"{n} jour{'s' if n > 1 else ''} modifié{'s' if n > 1 else ''} par la nouvelle commande",
                      font=("", 12, "bold")).pack(anchor="w", pady=(0, 8))
            zone = ttk.Frame(cadre)
            zone.pack(fill="both", expand=True)
            txt = tk.Text(zone, width=90, height=min(18, n + 1), wrap="word", font=(self.police_ui, 10),
                          relief="flat", padx=8, pady=6)
            barre = ttk.Scrollbar(zone, command=txt.yview)
            txt.configure(yscrollcommand=barre.set)
            barre.pack(side="right", fill="y")
            txt.pack(side="left", fill="both", expand=True)
            for d, avant, apres in sorted(changements):
                txt.insert("end", texte_changement(d, avant, apres) + "\n")
            txt.configure(state="disabled")
            boutons = ttk.Frame(cadre)
            boutons.pack(fill="x", pady=(10, 0))
            premier = min(d for d, _, _ in changements)

            def aller():
                self.annee, self.mois = premier.year, premier.month
                self.rendre()
                fen.destroy()

            ttk.Button(boutons, text="Voir le planning", command=aller).pack(side="left")
            ttk.Button(boutons, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def exporter_bulletins_zip(self):
            """Archive ZIP du dossier « commande » (bulletins rangés par année / mois), pour sauvegarde ou envoi."""
            chemin = filedialog.asksaveasfilename(parent=self, title="Exporter les bulletins en ZIP",
                                                  defaultextension=".zip",
                                                  initialfile=f"Bulletins de commande {dt.date.today().isoformat()}.zip",
                                                  filetypes=[("Archive ZIP", "*.zip")])
            if not chemin:
                return
            try:
                n = zip_bulletins(chemin)
            except OSError as ex:
                messagebox.showerror("Exporter les bulletins", f"ZIP non enregistré :\n{ex}")
                return
            self.statut.config(text=f"{n} bulletin(s) enregistré(s) dans {os.path.basename(chemin)}.")
            if not n:
                messagebox.showinfo("Exporter les bulletins", "Le dossier « commande » ne contient aucun bulletin PDF.")

        def sauvegarder_bulletins(self, manuel=False, fini=None):
            """Copie le dossier « commande » vers le dossier de sauvegarde (en arrière-plan : un NAS peut être lent)."""
            import threading
            dest = lire_prefs().get("copie_bulletins_dossier", "")
            if not dest:
                if manuel:
                    self.fenetre_sauvegarde_bulletins()
                return

            def travail():
                try:
                    n, total, err = copier_bulletins(dest)
                    texte = (f"Sauvegarde des bulletins : {n} copié(s) vers {dest} ({total} en tout)." if n else
                             f"Sauvegarde des bulletins : tout est déjà dans {dest} ({total}).")
                    if err:
                        texte += f" {len(err)} problème(s) : " + " ; ".join(err[:3])
                    echec = bool(err)
                except OSError as ex:
                    texte, echec = f"Sauvegarde des bulletins impossible : {ex}", True
                ecrire_pref("copie_bulletins_etat", dt.datetime.now().strftime("%d/%m %H:%M") + " — " + texte)

                def apres():
                    try:
                        self.statut.config(text=texte)
                        if manuel and echec:
                            messagebox.showwarning("Sauvegarde des bulletins", texte)
                        if fini:
                            fini(texte, echec)
                    except tk.TclError:
                        pass
                self.after(0, apres)
            threading.Thread(target=travail, daemon=True).start()

        def fenetre_sauvegarde_bulletins(self):
            """Réglage de la sauvegarde du dossier « commande » vers un NAS, un dossier kDrive, un disque…"""
            pr = lire_prefs()
            fen = tk.Toplevel(self)
            fen.title("Sauvegarde des bulletins")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            ttk.Label(c, text="Sauvegarde des bulletins", font=("", 12, "bold")).grid(row=0, column=0, columnspan=3, sticky="w")
            ttk.Label(c, foreground="#555", wraplength=520, justify="left", text=(
                "Copie tout le dossier « commande » (sous-dossiers année et mois compris) vers un autre support. "
                "Seuls les bulletins nouveaux ou modifiés sont copiés ; rien n'est effacé à la destination.\n"
                "• NAS Synology ou QNAP : son dossier partagé par le réseau, par exemple \\\\DiskStation\\Planning "
                "ou un lecteur réseau (Z:\\) ;\n• kDrive : le dossier kDrive synchronisé sur ce PC (application kDrive) ;\n"
                "• ou une clé USB, un disque externe.")).grid(row=1, column=0, columnspan=3, sticky="w", pady=(2, 10))
            ttk.Label(c, text="Dossier de sauvegarde :").grid(row=2, column=0, sticky="w")
            v_dest = tk.StringVar(value=pr.get("copie_bulletins_dossier", ""))
            ttk.Entry(c, textvariable=v_dest, width=52).grid(row=2, column=1, sticky="we", padx=6)

            def parcourir():
                d = filedialog.askdirectory(parent=fen, title="Dossier de sauvegarde des bulletins", initialdir=v_dest.get() or None)
                if d:
                    v_dest.set(os.path.normpath(d))
            ttk.Button(c, text="Parcourir…", command=parcourir).grid(row=2, column=2, sticky="w")
            v_auto = tk.BooleanVar(value=bool(pr.get("copie_bulletins_auto")))
            ttk.Checkbutton(c, text="Sauvegarder automatiquement après chaque nouveau bulletin rangé",
                            variable=v_auto).grid(row=3, column=0, columnspan=3, sticky="w", pady=(8, 0))
            etat = ttk.Label(c, foreground="#555", wraplength=520, justify="left", text=pr.get("copie_bulletins_etat", ""))
            etat.grid(row=4, column=0, columnspan=3, sticky="w", pady=(8, 0))

            def enregistrer():
                d = v_dest.get().strip().strip('"')
                if d and not os.path.isdir(d):
                    messagebox.showwarning("Sauvegarde des bulletins", f"Dossier introuvable :\n{d}\n\n"
                                           "Vérifiez que le NAS est allumé et le dossier partagé accessible (ouvrez-le dans "
                                           "l'Explorateur), ou choisissez-le avec « Parcourir… ».", parent=fen)
                    return False
                ecrire_pref("copie_bulletins_dossier", d)
                ecrire_pref("copie_bulletins_auto", bool(v_auto.get()) and bool(d))
                return True

            def maintenant():
                if not enregistrer():
                    return
                if not v_dest.get().strip():
                    messagebox.showwarning("Sauvegarde des bulletins", "Choisissez d'abord le dossier de sauvegarde.", parent=fen)
                    return
                b_go.state(["disabled"])
                etat.config(text="Copie en cours…", foreground="#555")

                def fini(texte, echec):
                    try:
                        b_go.state(["!disabled"])
                        etat.config(text=texte, foreground="#b00020" if echec else "#1b7a3a")
                    except tk.TclError:
                        pass
                self.sauvegarder_bulletins(manuel=False, fini=fini)

            def fermer():
                if enregistrer():
                    self.statut.config(text="Réglages de la sauvegarde des bulletins enregistrés.")
                    fen.destroy()
            b = ttk.Frame(c, padding=(0, 12, 0, 0))
            b.grid(row=5, column=0, columnspan=3, sticky="we")
            b_go = ttk.Button(b, text="Sauvegarder maintenant", command=maintenant)
            b_go.pack(side="left")
            ttk.Button(b, text="Enregistrer", command=fermer).pack(side="left", padx=6)
            ttk.Button(b, text="Annuler", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def fenetre_dii(self, jour=None):
            """Formulaire DII : remplit le « Cadre réservé à l'agent » (parties 1 et 2) et l'envoie au destinataire choisi."""
            import threading
            if not os.path.exists(chemin_modele_dii()):
                if not messagebox.askokcancel("Déclaration de grève (DII)", (
                        "Choisissez d'abord le formulaire DII vierge (PDF à remplir, tel que reçu de votre établissement).\n\n"
                        "Il est gardé dans le dossier de données du programme et sert ensuite à chaque déclaration."), parent=self):
                    return
                ch = filedialog.askopenfilename(parent=self, title="Formulaire DII vierge", filetypes=[("PDF", "*.pdf")])
                if not ch:
                    return
                try:
                    garder_modele_dii(ch)
                except Exception as ex:
                    messagebox.showerror("Déclaration de grève (DII)", f"Formulaire refusé : {ex}", parent=self)
                    return
            jour = jour or dt.date.today()
            S = dict(lire_prefs().get("dii") or {})
            agent = (self.pl.agent or "").split()
            ps, fs_, fin = horaires_service(self.pl.jours.get(jour, []), jour)
            fen = tk.Toplevel(self)
            fen.title("Déclaration de grève (DII)")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            vs = {}

            def ligne(r, lib, cle, val, largeur=30, col=0):
                ttk.Label(c, text=lib).grid(row=r, column=col, sticky="w", pady=2, padx=(0 if col == 0 else 12, 4))
                vs[cle] = tk.StringVar(value=val)
                ttk.Entry(c, textvariable=vs[cle], width=largeur).grid(row=r, column=col + 1, sticky="w", pady=2)
            fd = lambda d: d.strftime("%d/%m/%Y") if d else ""
            sd = lambda x: fd(dt.date.fromisoformat(x)) if x else ""
            # horaires de la journée (commande), visibles pendant la saisie
            cadre_h = ttk.LabelFrame(c, text=f" Commande du {JOURS[jour.weekday()]} {fd(jour)} ", padding=8)
            cadre_h.grid(row=0, column=4, rowspan=13, sticky="nw", padx=(16, 0))
            lignes_jour = []
            for sv in avec_dn(self.pl.jours).get(jour, []):
                if sv.get("code"):
                    lignes_jour.append((nom_affiche(sv), True))
                lignes_jour += [("  " + x.replace("     ", "   "), False) for x in lignes_horaires(sv.get("horaires", ""))]
            if not lignes_jour:
                lignes_jour = [("Aucun horaire pour ce jour.", False)]
            for t, gras in lignes_jour:
                ttk.Label(cadre_h, text=t, font=("", 10, "bold") if gras else ("", 10)).pack(anchor="w")
            if ps and fs_:
                ttk.Label(cadre_h, text=f"Journée : de {ps.replace(':', 'h')} à {fs_.replace(':', 'h')}"
                          + (" (lendemain)" if fin != jour else ""), foreground="#1a5fb4").pack(anchor="w", pady=(6, 0))
            ttk.Label(c, text="Agent", font=("", 10, "bold")).grid(row=0, column=0, sticky="w")
            ligne(1, "Nom :", "nom", S.get("nom") or (agent[0] if agent else ""))
            ligne(1, "Prénom :", "prenom", S.get("prenom") or (" ".join(agent[1:]).capitalize() if len(agent) > 1 else ""), col=2)
            ligne(2, "CP :", "cp", S.get("cp", ""))
            ligne(2, "Établissement / entité :", "entite", S.get("entite", ""), col=2)
            ttk.Label(c, text="Préavis", font=("", 10, "bold")).grid(row=3, column=0, sticky="w", pady=(8, 0))
            ligne(4, "Mouvement social, établissement :", "etab", S.get("etab", ""), 30)
            ligne(5, "Du (jj/mm/aaaa) :", "pDu", sd(S.get("pDu")), 12)
            ligne(5, "à (hh:mm) :", "pDuH", S.get("pDuH", ""), 8, col=2)
            ligne(6, "Au (jj/mm/aaaa) :", "pAu", sd(S.get("pAu")), 12)
            ligne(6, "à (hh:mm) :", "pAuH", S.get("pAuH", ""), 8, col=2)
            v_p1, v_p2 = tk.BooleanVar(value=True), tk.BooleanVar(value=False)
            ttk.Checkbutton(c, text="Partie 1 : intention de participer à la grève", variable=v_p1).grid(row=7, column=0, columnspan=2, sticky="w", pady=(8, 0))

            def sur_service():          # grève sur toute la journée : début du 1er AUTO en partie 1, fin du dernier AUTO en partie 2
                v_p1.set(True)
                v_p2.set(True)
                v_choix.set("reprendre")
                vs["gDu"].set(fd(jour))
                vs["gH"].set(ps)
                vs["rDu"].set(fd(fin))
                vs["rH"].set(fs_)
                etat.config(foreground="#555", text=f"Grève du {fd(jour)} à {ps.replace(':', 'h')}, reprise le {fd(fin)} à "
                                                    f"{fs_.replace(':', 'h')} (parties 1 et 2 cochées, heures modifiables).")
            if ps and fs_:
                ttk.Button(c, text=f"Grève sur la journée prévue : de {ps.replace(':', 'h')} à {fs_.replace(':', 'h')}",
                           command=sur_service).grid(row=7, column=2, columnspan=2, sticky="w", pady=(8, 0))
            else:
                ttk.Label(c, text="Pas d'horaire sur la commande de ce jour : heures à la main.", foreground="#555").grid(
                    row=7, column=2, columnspan=2, sticky="w", pady=(8, 0))
            ligne(8, "Grève à compter du :", "gDu", fd(jour), 12)
            ligne(8, "à (hh:mm) :", "gH", ps, 8, col=2)
            ttk.Checkbutton(c, text="Partie 2 : renoncer ou reprendre le travail", variable=v_p2).grid(row=9, column=0, columnspan=4, sticky="w", pady=(8, 0))
            ligne(10, "Suite à la DII n° :", "num", S.get("num", ""), 8)
            v_choix = tk.StringVar(value="renoncer")
            fr = ttk.Frame(c)
            fr.grid(row=11, column=0, columnspan=4, sticky="w")
            ttk.Radiobutton(fr, text="Renoncer à participer à la grève", value="renoncer", variable=v_choix).pack(side="left")
            ttk.Radiobutton(fr, text="Reprendre le travail", value="reprendre", variable=v_choix).pack(side="left", padx=12)
            ligne(12, "Reprise à compter du :", "rDu", fd(fin if fs_ else jour), 12)
            ligne(12, "à (hh:mm) :", "rH", fs_ or ps, 8, col=2)
            ligne(13, "Fait à :", "lieu", S.get("lieu", ""))
            ligne(13, "le :", "date", fd(dt.date.today()), 12, col=2)
            ttk.Label(c, text="Signature (image) :").grid(row=14, column=0, sticky="w", pady=(8, 2))
            v_sig = tk.StringVar(value=S.get("signature", "") if os.path.exists(S.get("signature", "") or "") else "")
            fs = ttk.Frame(c)
            fs.grid(row=14, column=1, columnspan=3, sticky="w", pady=(8, 2))
            l_sig = ttk.Label(fs, text=os.path.basename(v_sig.get()) or "aucune (signer à la main)", foreground="#555")
            l_sig.pack(side="left")

            def choisir_sig():
                f = filedialog.askopenfilename(parent=fen, title="Image de la signature", filetypes=[("Image", "*.png *.jpg *.jpeg")])
                if f:
                    v_sig.set(f)
                    l_sig.config(text=os.path.basename(f))

            def sans_sig():
                v_sig.set("")
                l_sig.config(text="aucune (signer à la main)")
            def dessiner_sig():         # signature à la souris (ou au stylet) dans un grand cadre, gardée en PNG
                from PIL import Image, ImageDraw
                d = tk.Toplevel(fen)
                d.title("Signature")
                d.transient(fen)
                L, H = 720, 280
                cv = tk.Canvas(d, width=L, height=H, bg="white", highlightthickness=1, highlightbackground="#999", cursor="pencil")
                cv.pack(padx=10, pady=10)
                im = Image.new("RGBA", (L, H), (255, 255, 255, 0))
                dr = ImageDraw.Draw(im)
                der = [None]

                def bas(e):
                    der[0] = (e.x, e.y)

                def bouge(e):
                    if der[0]:
                        cv.create_line(*der[0], e.x, e.y, width=3, fill="#0b1f4a", capstyle="round", smooth=True)
                        dr.line([der[0], (e.x, e.y)], fill=(11, 31, 74, 255), width=4)
                        dr.ellipse([e.x - 2, e.y - 2, e.x + 2, e.y + 2], fill=(11, 31, 74, 255))
                        der[0] = (e.x, e.y)

                def effacer():
                    cv.delete("all")
                    dr.rectangle([0, 0, L, H], fill=(255, 255, 255, 0))

                def valider():
                    if not im.getbbox():
                        d.destroy()
                        return
                    ch = os.path.join(dossier_donnees(), "signature-dii.png")
                    im.save(ch)
                    v_sig.set(ch)
                    l_sig.config(text="signature dessinée")
                    d.destroy()
                cv.bind("<ButtonPress-1>", bas)
                cv.bind("<B1-Motion>", bouge)
                cv.bind("<ButtonRelease-1>", lambda e: der.__setitem__(0, None))
                b = ttk.Frame(d, padding=(10, 0, 10, 10))
                b.pack(fill="x")
                ttk.Button(b, text="Effacer", command=effacer).pack(side="left")
                ttk.Button(b, text="Valider", command=valider).pack(side="right")
                d.grab_set()
            ttk.Button(fs, text="Dessiner…", command=dessiner_sig).pack(side="left", padx=6)
            ttk.Button(fs, text="Choisir…", command=choisir_sig).pack(side="left", padx=(0, 6))
            ttk.Button(fs, text="Aucune", command=sans_sig).pack(side="left")
            ttk.Label(c, text="Envoi", font=("", 10, "bold")).grid(row=15, column=0, sticky="w", pady=(8, 0))
            a_modele = adresse_modele_dii()
            ligne(16, "À :", "a", S.get("a", "") or a_modele, 44)
            if a_modele:
                ttk.Button(c, text="Adresse du formulaire", command=lambda: vs["a"].set(a_modele)).grid(row=16, column=2, sticky="w", padx=(12, 0))
            vs["objet"] = tk.StringVar()
            ttk.Label(c, text="Objet :").grid(row=17, column=0, sticky="w")
            ttk.Entry(c, textvariable=vs["objet"], width=70).grid(row=17, column=1, columnspan=3, sticky="we", pady=2)
            ttk.Label(c, text="Message :").grid(row=18, column=0, sticky="nw")
            txt = tk.Text(c, width=70, height=5, wrap="word", font=(self.police_ui, 10))
            txt.grid(row=18, column=1, columnspan=3, sticky="we", pady=2)
            nom_complet = lambda: f"{vs['nom'].get().strip().upper()} {vs['prenom'].get().strip()}".strip()
            vs["objet"].set(f"Déclaration individuelle d'intention – {nom_complet()} – grève du {fd(jour)}")
            txt.insert("1.0", S.get("corps") or f"Bonjour,\n\nVeuillez trouver ci-joint ma déclaration individuelle d'intention.\n\nCordialement,\n{vs['prenom'].get()} {vs['nom'].get()}")
            v_greve = tk.BooleanVar(value=jour not in self.pl.greves)    # filigrane GRÈVE seulement à l'avis de l'établissement
            if self._envoi_direct():
                ttk.Checkbutton(c, text="Filigrane GRÈVE à la réception de l'avis de l'établissement (cadre partie 1 rempli)",
                                variable=v_greve).grid(row=19, column=0, columnspan=2, sticky="w", pady=(6, 0))
            else:
                ttk.Label(c, text="Filigrane GRÈVE : à mettre vous-même (clic droit sur le jour) à la réception de l'avis.",
                          foreground="#555", wraplength=330).grid(row=19, column=0, columnspan=2, sticky="w", pady=(6, 0))
            v_accuse = tk.BooleanVar(value=S.get("accuse", True))
            ttk.Checkbutton(c, text="Demander un accusé de réception", variable=v_accuse).grid(
                row=19, column=2, columnspan=2, sticky="w", pady=(6, 0))
            etat = ttk.Label(c, foreground="#555", wraplength=620, justify="left")
            etat.grid(row=21, column=0, columnspan=4, sticky="w", pady=(6, 0))

            def date_de(cle):
                t = vs[cle].get().strip()
                if not t:
                    return None
                try:
                    return dt.datetime.strptime(t, "%d/%m/%Y").date()
                except ValueError:
                    try:
                        return dt.datetime.strptime(t, "%d/%m/%y").date()
                    except ValueError:
                        raise ValueError(f"date incorrecte : {t} (jj/mm/aaaa)")

            def heure_de(cle):
                t = vs[cle].get().strip().replace("h", ":")
                if t and not re.match(r"^\d{1,2}:\d{2}$", t):
                    raise ValueError(f"heure incorrecte : {t} (hh:mm)")
                return t

            def preparer():
                v = {"nom": vs["nom"].get().strip().upper(), "prenom": vs["prenom"].get().strip(), "cp": vs["cp"].get().strip(),
                     "entite": vs["entite"].get().strip(), "etab": vs["etab"].get().strip(), "pDu": date_de("pDu"), "pDuH": heure_de("pDuH"),
                     "pAu": date_de("pAu"), "pAuH": heure_de("pAuH"), "p1": v_p1.get(), "gDu": date_de("gDu"), "gH": heure_de("gH"),
                     "p2": v_p2.get(), "num": vs["num"].get().strip(), "choix": v_choix.get(), "rDu": date_de("rDu"), "rH": heure_de("rH"),
                     "lieu": vs["lieu"].get().strip(), "date": date_de("date")}
                if not v["p1"] and not v["p2"]:
                    raise ValueError("cochez la partie 1, la partie 2, ou les deux")
                if not v["nom"]:
                    raise ValueError("indiquez le nom")
                if v["p1"] and not v["gDu"]:
                    raise ValueError("indiquez la date de participation à la grève")
                octets = remplir_dii(v, v_sig.get() or None)
                nom = re.sub(r'[\\/:*?"<>|]', "_", f"DII {v['nom']} {v['prenom']} {(v['gDu'] if v['p1'] and v['gDu'] else v['date'] or dt.date.today()).isoformat()}.pdf")
                ecrire_pref("dii", {"nom": v["nom"], "prenom": v["prenom"], "cp": v["cp"], "entite": v["entite"], "etab": v["etab"],
                                    "pDu": v["pDu"].isoformat() if v["pDu"] else "", "pDuH": v["pDuH"],
                                    "pAu": v["pAu"].isoformat() if v["pAu"] else "", "pAuH": v["pAuH"], "lieu": v["lieu"],
                                    "num": v["num"], "a": vs["a"].get().strip(), "corps": txt.get("1.0", "end-1c"), "signature": v_sig.get(),
                                    "accuse": v_accuse.get()})
                return octets, nom

            def enregistrer_pdf():
                try:
                    octets, nom = preparer()
                except Exception as ex:
                    etat.config(text=f"Impossible : {ex}.", foreground="#b00020")
                    return None
                ch = filedialog.asksaveasfilename(parent=fen, title="Enregistrer le formulaire rempli", initialfile=nom,
                                                  defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
                if not ch:
                    return None
                with open(ch, "wb") as f:
                    f.write(octets)
                etat.config(text=f"PDF enregistré : {ch}", foreground="#1b7a3a")
                return ch

            def envoyer():
                a = vs["a"].get().strip()
                if not R_ADRESSE.match(a):
                    etat.config(text="Indiquez l'adresse mail du destinataire.", foreground="#b00020")
                    return
                try:
                    octets, nom = preparer()
                except Exception as ex:
                    etat.config(text=f"Impossible : {ex}.", foreground="#b00020")
                    return
                sujet, corps = vs["objet"].get(), txt.get("1.0", "end-1c")
                try:                                    # jour déclaré : rangement et suivi
                    jour_dii = date_de("gDu") if v_p1.get() and vs["gDu"].get().strip() else jour
                except ValueError:
                    jour_dii = jour
                qui = f"{vs['nom'].get().strip().upper()} {vs['prenom'].get().strip()}".strip()

                def archiver_envoi():                   # rangée avec les commandes : commande\AAAA\MM - Mois\
                    try:
                        ch_ = archiver_dii(octets, jour_dii, f"envoyée - {qui}" if qui else "envoyée")
                    except OSError:
                        return ""
                    return ch_
                if not self._envoi_direct():
                    ch = archiver_envoi()
                    if ch and lire_prefs().get("copie_bulletins_auto"):
                        self.sauvegarder_bulletins()
                    if not ch:
                        d = os.path.join(dossier_donnees(), "DII")
                        os.makedirs(d, exist_ok=True)
                        ch = os.path.join(d, nom)
                        with open(ch, "wb") as f:
                            f.write(octets)
                    import webbrowser
                    webbrowser.open(mailto(a, sujet, corps))
                    self.ouvrir_fichier(os.path.dirname(ch))
                    etat.config(foreground="#555", text=f"Votre messagerie s'ouvre : joignez-y le fichier « {os.path.basename(ch)} » (dossier ouvert à côté, rangé avec les commandes)."
                                + (" Accusé de réception : cochez-le dans les options du message (Outlook : Options › Demander un accusé de lecture)."
                                   if v_accuse.get() else ""))
                    return
                b_env.state(["disabled"])
                etat.config(text=f"Envoi à {a}…", foreground="#555")
                p = lire_prefs()

                def travail():
                    accuse, dsn = v_accuse.get(), False
                    from email.utils import make_msgid
                    exp = p.get("mail_adresse") or ""
                    mid = make_msgid(domain=exp.rsplit("@", 1)[-1] if "@" in exp else None)
                    try:
                        dsn = envoyer_confirmation(p.get("mail_smtp"), int(p.get("mail_port_smtp") or 465), exp,
                                                   deproteger(p.get("mail_mdp", "")), a, sujet, corps, piece=(nom, octets),
                                                   accuse=accuse, message_id=mid)
                        err = None
                        archiver_envoi()                # le PDF envoyé, rangé avec les commandes
                        envois = (lire_prefs().get("dii_envois") or [])[-89:]   # gardé pour le suivi des accusés
                        envois.append({"id": mid, "a": a, "sujet": sujet, "nom": nom, "jour": jour_dii.isoformat(),
                                       "le": dt.datetime.now().isoformat(timespec="seconds"), "accuse": accuse, "remise_demandee": dsn,
                                       "greve_au_retour": bool(v_greve.get() and v_p1.get())})
                        ecrire_pref("dii_envois", envois)
                    except OSError as ex:
                        err = str(ex)
                    except Exception as ex:
                        err = f"{type(ex).__name__} : {ex}"

                    def fini():
                        try:
                            b_env.state(["!disabled"])
                            if err:
                                etat.config(text=f"Formulaire non envoyé : {err}.", foreground="#b00020")
                            else:
                                quand = dt.datetime.now().strftime("%d/%m/%Y à %H:%M")
                                info = ""
                                if accuse:
                                    info = (" Accusé de réception demandé : avis de remise par votre serveur et accusé de lecture"
                                            " si le destinataire l'accepte." if dsn else
                                            " Accusé de lecture demandé (si le destinataire l'accepte) ;"
                                            " votre serveur d'envoi ne propose pas l'avis de remise.")
                                    info += ("\n\nLe programme les cherche dans votre boîte à chaque relevé (et toutes les 15 min"
                                             " pendant la première heure) : il vous prévient à leur arrivée, et le détail du jour"
                                             " les affiche.")
                                if v_greve.get() and v_p1.get():
                                    info += ("\n\nLe filigrane GRÈVE sera mis quand l'établissement renverra le formulaire avec"
                                             " la partie 1 de son cadre remplie.")
                                    self._suivi_dii_rapide = 4
                                self.statut.config(text=f"Formulaire DII envoyé à {a} le {quand} (rangé avec les commandes).")
                                if lire_prefs().get("copie_bulletins_auto"):
                                    self.sauvegarder_bulletins()
                                messagebox.showinfo("Déclaration de grève (DII)", f"Formulaire envoyé à {a} le {quand}.{info}", parent=self)
                                fen.destroy()
                        except tk.TclError:
                            pass
                    self.after(0, fini)
                threading.Thread(target=travail, daemon=True).start()

            def changer_modele():
                ch = filedialog.askopenfilename(parent=fen, title="Formulaire DII vierge", filetypes=[("PDF", "*.pdf")])
                if ch:
                    try:
                        garder_modele_dii(ch)
                        etat.config(text="Nouveau formulaire vierge enregistré.", foreground="#1b7a3a")
                    except Exception as ex:
                        etat.config(text=f"Formulaire refusé : {ex}", foreground="#b00020")
            b = ttk.Frame(c, padding=(0, 10, 0, 0))
            b.grid(row=20, column=0, columnspan=4, sticky="we")
            b_env = ttk.Button(b, text="Envoyer" if self._envoi_direct() else "Ouvrir dans la messagerie", command=envoyer)
            b_env.pack(side="left")
            ttk.Button(b, text="Enregistrer le PDF…", command=enregistrer_pdf).pack(side="left", padx=6)
            ttk.Button(b, text="Changer de formulaire…", command=changer_modele).pack(side="left")
            ttk.Button(b, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def exporter_agenda(self):
            """Fichier .ics pour Outlook, Google Agenda ou l'agenda du téléphone."""
            fen = tk.Toplevel(self)
            fen.title("Exporter vers l'agenda")
            fen.transient(self)
            fen.resizable(False, False)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text="Un rendez-vous par service (de la prise à la fin de service) ;\n"
                      "les repos et codes sans horaires sont mis sur la journée entière.",
                      justify="left").pack(anchor="w", pady=(0, 8))
            portee = tk.StringVar(value="futur")
            ttk.Radiobutton(cadre, text="À partir d'aujourd'hui", value="futur", variable=portee).pack(anchor="w")
            ttk.Radiobutton(cadre, text="Tout le planning", value="tout", variable=portee).pack(anchor="w")

            def enregistrer():
                chemin = filedialog.asksaveasfilename(parent=fen, title="Enregistrer le calendrier",
                                                      defaultextension=".ics", initialfile="Planning.ics",
                                                      filetypes=[("Calendrier (iCalendar)", "*.ics")])
                if not chemin:
                    return
                depuis = dt.date.today() if portee.get() == "futur" else None
                try:
                    with open(chemin, "w", encoding="utf-8", newline="") as f:
                        f.write(texte_ics(self.pl.jours, self.pl.greves, depuis))
                except OSError as ex:
                    messagebox.showerror("Agenda", f"Enregistrement impossible :\n{ex}", parent=fen)
                    return
                fen.destroy()
                messagebox.showinfo("Agenda", "Calendrier enregistré :\n" + chemin + "\n\n"
                                    "Outlook : ouvrez le fichier. Google Agenda : Paramètres > Importer et exporter. "
                                    "Téléphone : envoyez-vous le fichier et ouvrez-le.")

            b = ttk.Frame(cadre)
            b.pack(fill="x", pady=(12, 0))
            ttk.Button(b, text="Enregistrer…", command=enregistrer).pack(side="left")
            ttk.Button(b, text="Annuler", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def envoyer_telephone(self):
            """Copie du planning + codes + thème, à reprendre dans l'application mobile."""
            chemin = filedialog.asksaveasfilename(title="Envoyer vers le téléphone", defaultextension=".json",
                                                  initialfile="planning pour le téléphone.json",
                                                  filetypes=[("Copie du planning", "*.json")])
            if not chemin:
                return
            data = self.pl.vers_dict()
            try:
                with open(chemin_codes(), encoding="utf-8-sig") as f:
                    codes = f.read()
            except (OSError, UnicodeDecodeError):
                codes = ""
            data["mobile"] = {"codesTxt": codes, "theme": _theme_courant["pdf"]}
            try:
                with open(chemin, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=1)
            except OSError as ex:
                messagebox.showerror("Envoyer vers le téléphone", str(ex))
                return
            messagebox.showinfo("Envoyer vers le téléphone",
                                "Fichier enregistré :\n" + chemin + "\n\nCopiez-le sur le téléphone (mail, câble, "
                                "Drive…), puis dans l'application : Réglages > Reprendre une copie.")

        def reprendre_telephone(self):
            """Ajoute au planning une copie venant du téléphone (.json ou PDF créé par l'appli)."""
            chemin = filedialog.askopenfilename(title="Reprendre une copie du téléphone",
                                                filetypes=[("Copie du planning", "*.json *.pdf"),
                                                           ("Tous les fichiers", "*.*")])
            if not chemin:
                return
            try:
                if chemin.lower().endswith(".pdf"):
                    autre = lire_planning_exporte(chemin)
                    if autre is None:
                        raise ValueError("ce PDF ne contient pas de planning.")
                else:
                    with open(chemin, encoding="utf-8") as f:
                        autre = Planning.depuis_dict(json.load(f))
            except Exception as ex:
                messagebox.showerror("Reprendre une copie", f"Fichier non reconnu :\n{ex}")
                return
            creer_sauvegarde(self.pl, "avant copie du téléphone")
            n = self.pl.fusionner(autre)
            self.tout_rafraichir()
            messagebox.showinfo("Reprendre une copie", f"{n} jour(s) repris du téléphone (le plus récent l'emporte).\n"
                                "Les codes et distances du PC ne sont pas modifiés.")

        def _cases_mois(self, cadre):
            """Liste défilante de cases à cocher, un mois par case (le mois affiché coché), + Tout / années / Aucun.
            Renvoie {(année, mois): BooleanVar}."""
            mois = sorted({(d.year, d.month) for d in self.pl.jours} | {(self.annee, self.mois)}, reverse=True)
            zone = ttk.Frame(cadre)
            zone.pack(fill="both", expand=True)
            toile = tk.Canvas(zone, width=260, height=min(320, 26 * len(mois) + 4), highlightthickness=0)
            barre_def = ttk.Scrollbar(zone, orient="vertical", command=toile.yview)
            interieur = ttk.Frame(toile)
            interieur.bind("<Configure>", lambda e: toile.configure(scrollregion=toile.bbox("all")))
            toile.create_window((0, 0), window=interieur, anchor="nw")
            toile.configure(yscrollcommand=barre_def.set)
            toile.pack(side="left", fill="both", expand=True)
            if len(mois) > 12:
                barre_def.pack(side="right", fill="y")
            choix = {}
            for a, m in mois:
                v = tk.BooleanVar(value=(a, m) == (self.annee, self.mois))
                choix[(a, m)] = v
                ttk.Checkbutton(interieur, text=f"{MOIS_LONG[m - 1].capitalize()} {a}", variable=v).pack(anchor="w")

            rapide = ttk.Frame(cadre, padding=(0, 6))
            rapide.pack(fill="x")
            ttk.Button(rapide, text="Tout", width=8,
                       command=lambda: [v.set(True) for v in choix.values()]).pack(side="left")
            annees = sorted({a for a, _ in mois})
            if len(annees) > 1:
                for an in annees:
                    ttk.Button(rapide, text=str(an), width=6,
                               command=lambda an=an: [v.set(k[0] == an) for k, v in choix.items()]).pack(side="left", padx=(4, 0))
            ttk.Button(rapide, text="Aucun", width=8,
                       command=lambda: [v.set(False) for v in choix.values()]).pack(side="left", padx=4)
            return choix

        def exporter_images(self):
            """Fenêtre : choisir les mois à exporter en images JPEG (un .jpg, ou un ZIP pour plusieurs mois)."""
            fen = tk.Toplevel(self)
            fen.title("Exporter en images JPEG")
            fen.transient(self)
            fen.resizable(False, False)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text="Mois à exporter en images :", font=("", 12, "bold")).pack(anchor="w")
            ttk.Label(cadre, foreground="#666", wraplength=300, justify="left",
                      text="Une image JPEG par mois (A4 paysage, 300 dpi, thème du PDF). "
                           "Plusieurs mois : les images sont réunies dans un ZIP.").pack(anchor="w", pady=(0, 6))
            choix = self._cases_mois(cadre)

            def lancer():
                selection = sorted(k for k, v in choix.items() if v.get())
                if not selection:
                    messagebox.showinfo("Exporter en images", "Cochez au moins un mois.", parent=fen)
                    return
                if len(selection) == 1:
                    a, m = selection[0]
                    nom, ext, types = nom_image_mois(a, m), ".jpg", [("Image JPEG", "*.jpg")]
                else:
                    (a1, m1), (a2, m2) = selection[0], selection[-1]
                    nom = f"Planning {a1}-{m1:02d} au {a2}-{m2:02d} (images).zip"
                    ext, types = ".zip", [("Archive ZIP (images JPEG)", "*.zip")]
                chemin = filedialog.asksaveasfilename(parent=fen, title="Exporter en images JPEG",
                                                      initialdir=self.dernier_dossier, initialfile=nom,
                                                      defaultextension=ext, filetypes=types)
                if not chemin:
                    return
                self.dernier_dossier = os.path.dirname(chemin)
                self.config(cursor="watch")
                fen.config(cursor="watch")
                self.update_idletasks()
                try:
                    n = exporter_jpeg(chemin, self.pl, selection)
                except Exception as ex:
                    messagebox.showerror("Exporter en images", f"Export impossible :\n{ex}", parent=fen)
                    return
                finally:
                    self.config(cursor="")
                    fen.config(cursor="")
                fen.destroy()
                self.statut.config(text=f"{n} image(s) JPEG exportée(s) : {chemin}")

            boutons = ttk.Frame(cadre, padding=(0, 8, 0, 0))
            boutons.pack(fill="x")
            ttk.Button(boutons, text="Enregistrer…", command=lancer).pack(side="left")
            ttk.Button(boutons, text="Annuler", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())
            fen.grab_set()

        def choisir_impression(self):
            """Fenêtre : choisir les mois à imprimer."""
            fen = tk.Toplevel(self)
            fen.title("Imprimer le planning")
            fen.transient(self)
            fen.resizable(False, False)
            cadre = ttk.Frame(fen, padding=14)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text="Mois à imprimer :", font=("", 12, "bold")).pack(anchor="w", pady=(0, 6))

            choix = self._cases_mois(cadre)

            def lancer(apercu):
                selection = [k for k, v in choix.items() if v.get()]
                if not selection:
                    messagebox.showinfo("Imprimer", "Cochez au moins un mois.", parent=fen)
                    return
                self.config(cursor="watch")
                fen.config(cursor="watch")
                self.update_idletasks()
                try:
                    chemin = pdf_impression(self.pl, selection)
                except Exception as ex:
                    messagebox.showerror("Imprimer", f"Impossible de préparer l'impression :\n{ex}", parent=fen)
                    return
                finally:
                    self.config(cursor="")
                    fen.config(cursor="")
                fen.destroy()
                if apercu:
                    self.ouvrir_fichier(chemin)
                    self.statut.config(text=f"Aperçu de {len(selection)} mois ouvert : imprimez avec Ctrl+P.")
                elif imprimer_fichier(chemin):
                    self.statut.config(text=f"{len(selection)} mois envoyé(s) à l'imprimante par défaut.")
                else:
                    # pas de lecteur PDF capable d'imprimer directement : on ouvre le PDF
                    self.ouvrir_fichier(chemin)
                    messagebox.showinfo("Imprimer", "L'impression directe n'est pas possible avec votre lecteur PDF.\n"
                                                    "Le planning est ouvert : imprimez-le avec Ctrl+P.")

            boutons = ttk.Frame(cadre, padding=(0, 8, 0, 0))
            boutons.pack(fill="x")
            ttk.Button(boutons, text="Imprimer", command=lambda: lancer(False)).pack(side="left")
            ttk.Button(boutons, text="Aperçu", command=lambda: lancer(True)).pack(side="left", padx=4)
            ttk.Button(boutons, text="Annuler", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())
            fen.grab_set()

        def afficher_sortie(self):
            etat = "normal" if self.pl.sortie else "disabled"
            try:
                self.menu_fichier.entryconfig(self._idx_maj_pdf, state=etat)
                self.btn_maj.state(["!disabled"] if self.pl.sortie else ["disabled"])
            except Exception:
                pass
            self.title(f"Planning PDF — {os.path.basename(self.pl.sortie)}" if self.pl.sortie
                       else "Planning PDF")

        # ---- menus ---------------------------------------------------------
        def creer_menus(self):
            barre = tk.Menu(self)
            ctrl = "Cmd" if sys.platform == "darwin" else "Ctrl"
            mod = "Command" if sys.platform == "darwin" else "Control"

            fichier = tk.Menu(barre, tearoff=False)
            fichier.add_command(label="Ajouter une commande…", accelerator=f"{ctrl}+O", command=self.ouvrir)
            fichier.add_command(label="Dossier commande", accelerator=f"{ctrl}+D", command=self.dossier_commande)
            fichier.add_command(label="Exporter les bulletins en ZIP…", command=self.exporter_bulletins_zip)
            fichier.add_command(label="Commandes manquantes…", command=self.fenetre_manquantes)
            fichier.add_command(label="Sauvegarder les bulletins (NAS, kDrive…)…", command=self.fenetre_sauvegarde_bulletins)
            fichier.add_command(label="Déclaration de grève (DII)…", command=lambda: self.fenetre_dii(None))
            fichier.add_command(label="Suivi des DII (avis de l'établissement)…", command=self.fenetre_suivi_dii)
            if MAIL_DISPONIBLE:                                         # version « mail » seulement
                fichier.add_command(label="Commandes par mail…", command=self.fenetre_mail)
                # confirmation de réception : seulement pour les commandes reçues par mail
                fichier.add_command(label="Confirmer la réception d'une commande…", command=self.fenetre_confirmations)
                fichier.add_command(label="Messages de confirmation…", command=self.fenetre_message_confirmation)
            fichier.add_separator()
            fichier.add_command(label="Exporter…", accelerator=f"{ctrl}+E", command=self.exporter)
            fichier.add_command(label="Exporter en images JPEG…", command=self.exporter_images)
            fichier.add_command(label="Exporter vers l'agenda (.ics)…", command=self.exporter_agenda)
            fichier.add_separator()
            fichier.add_command(label="Envoyer vers le téléphone (.json)…", command=self.envoyer_telephone)
            fichier.add_command(label="Reprendre une copie du téléphone…", command=self.reprendre_telephone)
            fichier.add_command(label="Mettre à jour le PDF", accelerator=f"{ctrl}+S", command=self.maj_sortie)
            self._idx_maj_pdf = fichier.index("end")
            fichier.add_command(label="Imprimer…", accelerator=f"{ctrl}+P", command=self.choisir_impression)
            fichier.add_separator()
            fichier.add_command(label="Sauvegardes…", command=self.fenetre_sauvegardes)
            fichier.add_command(label="Nouveau planning (zone de danger)…", command=self.nouveau)
            fichier.add_separator()
            fichier.add_command(label="Quitter", accelerator=f"{ctrl}+Q", command=self.quitter)
            barre.add_cascade(label="Fichier", menu=fichier)
            self.menu_fichier = fichier

            edition = tk.Menu(barre, tearoff=False)
            edition.add_command(label="Ajouter une note…", accelerator=f"{ctrl}+N", command=self.ajouter)
            edition.add_command(label="Modifier la ligne sélectionnée…", command=self.modifier)
            edition.add_command(label="Supprimer la ligne sélectionnée", accelerator="Suppr", command=self.supprimer)
            edition.add_separator()
            edition.add_command(label="Codes et couleurs…", accelerator=f"{ctrl}+K", command=self.editeur_codes)
            edition.add_command(label="Éditer codes.txt en texte…", command=self.ouvrir_codes)
            barre.add_cascade(label="Édition", menu=edition)

            affichage = tk.Menu(barre, tearoff=False)
            affichage.add_command(label="Mois précédent", accelerator="Page préc.", command=lambda: self.decaler(-1))
            affichage.add_command(label="Mois suivant", accelerator="Page suiv.", command=lambda: self.decaler(1))
            affichage.add_command(label="Mois en cours", accelerator="Début", command=self.mois_courant)
            affichage.add_separator()
            affichage.add_command(label="Basculer thème clair / sombre", command=self.basculer_theme)
            themes = tk.Menu(affichage, tearoff=False)
            self.var_theme_pl = tk.StringVar(value=_theme_courant["ecran"])
            for nom in THEMES_PLANNING:
                themes.add_radiobutton(label=nom, value=nom, variable=self.var_theme_pl,
                                       command=lambda n=nom: self.choisir_theme_planning(n))
            themes.add_separator()
            self.var_theme_pdf = tk.BooleanVar(value=bool(lire_prefs().get("theme_planning_pdf", True)))
            themes.add_checkbutton(label="Utiliser aussi pour le PDF et l'impression",
                                   variable=self.var_theme_pdf,
                                   command=lambda: self.choisir_theme_planning(_theme_courant["ecran"]))
            themes.add_command(label="Aperçu des thèmes…", command=self.fenetre_themes)
            affichage.add_cascade(label="Thème du planning", menu=themes)
            self.var_infos = tk.BooleanVar(value=bool(lire_prefs().get("infos_extraites", False)))
            affichage.add_checkbutton(label="Informations extraites", accelerator=f"{ctrl}+L",
                                      variable=self.var_infos, command=self.appliquer_panneau)
            barre.add_cascade(label="Affichage", menu=affichage)

            stats = tk.Menu(barre, tearoff=False)
            stats.add_command(label="Lieux travaillés…", command=self.fenetre_stats)
            barre.add_cascade(label="Statistiques", menu=stats)
            depl = tk.Menu(barre, tearoff=False)
            depl.add_command(label="Relevé du mois…", command=self.fenetre_deplacements)
            depl.add_command(label="Paramètres du relevé…", command=self.fenetre_param_deplacements)
            barre.add_cascade(label="Déplacements", menu=depl)
            impots = tk.Menu(barre, tearoff=False)
            impots.add_command(label="Jours travaillés et kilomètres…", command=self.fenetre_impots)
            barre.add_cascade(label="Impôts", menu=impots)

            aide = tk.Menu(barre, tearoff=False)
            aide.add_command(label="Aide au paramétrage…", command=self.fenetre_aide_parametrage)
            aide.add_command(label="Lisez-moi",
                             command=lambda: self.ouvrir_fichier(os.path.join(APP_DIR, "LISEZMOI.txt")))
            aide.add_command(label="Notice des codes",
                             command=lambda: self.ouvrir_fichier(os.path.join(APP_DIR, "NOTICE_CODES.txt")))
            aide.add_command(label="Rechercher une mise à jour…", command=lambda: self.verifier_maj(manuel=True))
            aide.add_separator()
            aide.add_command(label="À propos", command=lambda: messagebox.showinfo(
                "À propos", f"Planning PDF {version_appli()}"
                + (f" (fabrication {version_build()[0]})" if version_build()[0] else "")
                + ("\nVersion mail : commandes récupérées dans la boîte mail." if MAIL_DISPONIBLE else "\nVersion manuelle (sans mail).")
                + "\n\nTransforme les bulletins de commande (PDF) en planning mensuel."
                + "\nHistorique des versions : CHANGELOG.md (dépôt GitHub)."))
            barre.add_cascade(label="Aide", menu=aide)
            self.config(menu=barre)

            # raccourcis clavier
            for touche, action in (("o", self.ouvrir), ("d", self.dossier_commande), ("e", self.exporter),
                                   ("s", self.maj_sortie), ("p", self.choisir_impression),
                                   ("q", self.quitter), ("n", self.ajouter), ("k", self.editeur_codes)):
                self.bind(f"<{mod}-{touche}>", lambda e, a=action: a())
            self.bind(f"<{mod}-l>", lambda e: (self.var_infos.set(not self.var_infos.get()),
                                                self.appliquer_panneau()))
            self.bind("<Prior>", lambda e: self.decaler(-1))
            self.bind("<Next>", lambda e: self.decaler(1))
            self.bind("<Home>", lambda e: self.mois_courant())

        # ---- apparence ---------------------------------------------------
        def appliquer_icone(self):
            """Icône du programme sur toutes les fenêtres (à la place de la plume de Tk)."""
            try:
                self._icones = [tk.PhotoImage(data=ICONE_64), tk.PhotoImage(data=ICONE_32)]
                self.iconphoto(True, *self._icones)
            except Exception:
                pass

        def appliquer_theme(self):
            """Thème Windows 11 (Sun Valley) si disponible ; clair ou sombre (choix mémorisé)."""
            charger_themes()                         # thème du planning (écran / PDF)
            self.police_ui = "Segoe UI" if sys.platform.startswith("win") else "Helvetica"
            try:
                import tkinter.font as tkfont
                for nom in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
                    tkfont.nametofont(nom).configure(family=self.police_ui, size=10)
            except Exception:
                pass
            self.sombre = bool(lire_prefs().get("theme_sombre", False))
            self.theme_moderne = False
            try:
                import sv_ttk
                sv_ttk.set_theme("dark" if self.sombre else "light")
                self.theme_moderne = True
            except Exception:
                pass                                 # thème absent : apparence Windows classique
            self.fond_canvas = "#202020" if (self.sombre and self.theme_moderne) else "#eceff3"
            self.accent = "#0a64d6"
            self.couleur_texte = "#f2f2f2" if (self.sombre and self.theme_moderne) else "#1f1f1f"

        def basculer_theme(self):
            ecrire_pref("theme_sombre", not self.sombre)
            if not self.theme_moderne:
                messagebox.showinfo("Thème", "Le thème moderne n'est pas installé : refaites l'exe avec "
                                    "« Creer l'exe (Windows).bat ».")
                return
            try:
                import sv_ttk
                self.sombre = not self.sombre
                sv_ttk.set_theme("dark" if self.sombre else "light")
            except Exception:
                return
            self.fond_canvas = "#202020" if self.sombre else "#eceff3"
            self.couleur_texte = "#f2f2f2" if self.sombre else "#1f1f1f"
            self.canvas.configure(bg=self.fond_canvas)
            self.resume.configure(bg=self.fond_resume())
            self.planifier_rendu()

        def fond_resume(self):
            try:
                return ttk.Style().lookup("TFrame", "background") or self.cget("bg")
            except Exception:
                return "#f3f3f3"

        def maj_resume(self):
            """Pastilles : nombre de jours par code sur le mois affiché, grèves."""
            for w in self.resume.winfo_children():
                w.destroy()
            fond = self.fond_resume()
            self.resume.configure(bg=fond)
            jours = pour_affichage(self.pl.jours)
            compte, couleurs = Counter(), {}
            for d, services in jours.items():
                if (d.year, d.month) != (self.annee, self.mois) or not services:
                    continue
                sv = next((x for x in services if x.get("code")), None)
                if not sv:
                    continue
                nom = nom_affiche(sv)
                compte[nom] += 1
                info = infos_code(sv["code"])
                if info and info["fond"]:
                    couleurs[nom] = info["fond"]
            if not compte:
                tk.Label(self.resume, text="Aucune information pour ce mois.", bg=fond,
                         fg="#888888", font=(self.police_ui, 10)).pack(side="left")
                return
            tk.Label(self.resume, text="Ce mois :", bg=fond, fg=self.couleur_texte,
                     font=(self.police_ui, 10, "bold")).pack(side="left", padx=(0, 6))
            for nom, n in compte.most_common(10):
                rvb = couleurs.get(nom, (225, 228, 233))
                sombre = (0.299 * rvb[0] + 0.587 * rvb[1] + 0.114 * rvb[2]) < 140
                tk.Label(self.resume, text=f" {nom}  {n} ", bg="#%02x%02x%02x" % tuple(rvb),
                         fg="white" if sombre else "#1f1f1f", font=(self.police_ui, 9, "bold"),
                         padx=6, pady=2).pack(side="left", padx=2)
            nb_greve = sum(1 for d in self.pl.greves if (d.year, d.month) == (self.annee, self.mois))
            if nb_greve:
                tk.Label(self.resume, text=f" GRÈVE  {nb_greve} ", bg="#c00000", fg="white",
                         font=(self.police_ui, 9, "bold"), padx=6, pady=2).pack(side="left", padx=(8, 2))
            r = recap_mois(self.pl.jours, self.annee, self.mois, self.pl.greves)
            if r["travailles"]:
                morceaux = [f"{heures_txt(r['minutes'])} de service", f"{r['nuits']} nuit{'s' if r['nuits'] > 1 else ''}",
                            f"{r['dimanches']} dim.", f"{r['feries']} férié{'s' if r['feries'] > 1 else ''}",
                            f"{r['repos']} repos"]
                tk.Label(self.resume, text="   ·   ".join(morceaux) + "      ", bg=fond, fg=self.couleur_texte,
                         font=(self.police_ui, 10)).pack(side="right")

        # ---- planning interactif ------------------------------------------
        def survol(self, e):
            date = self.case_sous(e)
            if date == self._survol:
                return
            self._survol = date
            self.canvas.delete("survol")
            self.masquer_bulle()
            if date is None:
                self.canvas.configure(cursor="")
                return
            self.canvas.configure(cursor="hand2")
            a, b, c, d_ = self.cases[date]
            self.canvas.create_rectangle(a + 1, b + 1, c - 1, d_ - 1, outline="#f0a000", width=3, tags="survol")
            self._bulle_minuteur = self.after(600, lambda: self.afficher_bulle(date, e.x_root, e.y_root))

        def molette(self, e):
            """Molette au-dessus du planning : mois précédent / suivant."""
            try:
                sous = self.winfo_containing(e.x_root, e.y_root)
            except Exception:
                sous = None
            if sous is self.canvas:
                self.masquer_bulle()
                self.decaler(-1 if e.delta > 0 else 1)

        def fin_survol(self):
            self._survol = None
            self.canvas.delete("survol")
            self.canvas.configure(cursor="")
            self.masquer_bulle()

        def afficher_bulle(self, date, x, y):
            self._bulle_minuteur = None
            if date != self._survol:
                return
            lignes = [f"{JOURS[date.weekday()].capitalize()} {date.day} {MOIS_LONG[date.month - 1]} {date.year}"]
            if date in self.pl.greves:
                lignes.append("⚑ Jour de grève")
            for sv in avec_dn(self.pl.jours).get(date, []):
                titre = nom_affiche(sv) if sv.get("code") else "Note"
                lignes.append("• " + titre + (f"  ({sv['code']})" if sv.get("code") and titre != sv["code"] else ""))
                lignes += ["     " + h for h in lignes_horaires(sv.get("horaires", ""))]
                if sv.get("source") == "manuel" and sv.get("libelle"):
                    lignes.append("     " + sv["libelle"])
            if len(lignes) == 1:
                lignes.append("Aucune information")
            lignes.append("Clic : détail   ·   clic droit : grève, note")
            self._bulle = tk.Toplevel(self)
            self._bulle.wm_overrideredirect(True)
            self._bulle.wm_geometry(f"+{x + 16}+{y + 16}")
            tk.Label(self._bulle, text="\n".join(lignes), justify="left", bg="#fffbe6", fg="#1f1f1f",
                     relief="solid", bd=1, padx=8, pady=6, font=(self.police_ui, 9)).pack()

        def masquer_bulle(self):
            if self._bulle_minuteur:
                self.after_cancel(self._bulle_minuteur)
                self._bulle_minuteur = None
            if self._bulle is not None:
                try:
                    self._bulle.destroy()
                except Exception:
                    pass
                self._bulle = None

        def appliquer_panneau(self):
            """Affiche ou masque le cadre « Informations extraites » (choix mémorisé)."""
            visible = bool(self.var_infos.get())
            deja = str(self.panneau_infos) in [str(p_) for p_ in self.corps.panes()]
            if visible and not deja:
                self.corps.add(self.panneau_infos, weight=1)
            elif not visible and deja:
                self.corps.forget(self.panneau_infos)
            ecrire_pref("infos_extraites", visible)
            self.planifier_rendu()

        def mois_courant(self):
            auj = dt.date.today()
            self.annee, self.mois = auj.year, auj.month
            self.planifier_rendu()

        def _ecrire_pdf(self, chemin):
            self.config(cursor="watch")
            self.update_idletasks()
            try:
                exporter_pdf(chemin, self.pl, en_plus=(self.annee, self.mois) if not self.pl.jours else None)
                return True
            except Exception as ex:
                messagebox.showerror("Erreur", f"Impossible d'écrire le PDF :\n{ex}")
                return False
            finally:
                self.config(cursor="")

        def maj_sortie(self, msg_avant=""):
            """Réécrit le PDF de sortie avec tout le planning (une page par mois)."""
            if not self.pl.sortie:
                return
            if not os.path.isdir(os.path.dirname(self.pl.sortie) or "."):
                messagebox.showwarning("PDF introuvable", "Le dossier du PDF de sortie n'existe plus.\n"
                                       "Utilisez « Exporter… » pour choisir un nouvel emplacement.")
                return
            if self._ecrire_pdf(self.pl.sortie):
                self.modifie = False
                nb = len(mois_du_planning(self.pl))
                self.statut.config(text=f"{msg_avant}PDF mis à jour ({nb} mois) : {self.pl.sortie}")

        def exporter(self):
            chemin = filedialog.asksaveasfilename(
                title="Exporter le planning", initialdir=self.dernier_dossier,
                initialfile=(os.path.basename(self.pl.sortie) if self.pl.sortie else "planning"),
                defaultextension=".pdf",
                filetypes=[("PDF (tous les mois, mis à jour automatiquement)", "*.pdf"),
                           ("Image PNG (mois affiché)", "*.png"), ("Image JPEG (mois affiché)", "*.jpg")])
            if not chemin:
                return
            self.dernier_dossier = os.path.dirname(chemin)
            if chemin.lower().endswith(".pdf"):
                if self._ecrire_pdf(chemin):
                    self.pl.sortie = chemin
                    self.modifie = False
                    try:
                        self.pl.sauver(self.fichier_etat)
                    except OSError:
                        pass
                    self.afficher_sortie()
                    self.statut.config(text=f"PDF créé : {chemin} — il sera complété automatiquement "
                                            "à chaque nouveau bulletin ouvert.")
                return
            try:
                exporter_image(chemin, self.annee, self.mois, self.pl.jours, self.pl.agent, self.pl.greves,
                               self.pl.modifies)
            except Exception as ex:
                messagebox.showerror("Erreur", f"Export impossible :\n{ex}")
                return
            self.statut.config(text=f"Image exportée : {chemin}")

        def editeur_codes(self):
            """Éditeur graphique de codes.txt."""
            from tkinter import colorchooser
            lignes = [list(x) for x in lire_codes_fichier()]     # [code, nom, fond, gros]
            codes_bulletins = sorted({sv["code"] for v in self.pl.jours.values() for sv in v
                                      if sv.get("code") and sv.get("source") == "pdf"})

            fen = tk.Toplevel(self)
            fen.title("Codes du planning")
            fen.transient(self)
            cadre = ttk.Frame(fen, padding=12)
            cadre.pack(fill="both", expand=True)
            ttk.Label(cadre, text="Codes du planning", font=("", 12, "bold")).pack(anchor="w")
            ttk.Label(cadre, foreground="#666", text="Double-clic sur une ligne pour la modifier. "
                      "Les changements s'appliquent après « Enregistrer ».").pack(anchor="w", pady=(0, 6))

            zone = ttk.Frame(cadre)
            zone.pack(fill="both", expand=True)
            arbre = ttk.Treeview(zone, columns=("code", "nom", "couleur", "gros"), show="headings", height=16)
            for c, t, w in (("code", "Code du bulletin", 130), ("nom", "Nom affiché", 200),
                            ("couleur", "Couleur", 110), ("gros", "Gros", 60)):
                arbre.heading(c, text=t)
                arbre.column(c, width=w, anchor="center" if c == "gros" else "w")
            sb = ttk.Scrollbar(zone, orient="vertical", command=arbre.yview)
            arbre.configure(yscrollcommand=sb.set)
            arbre.pack(side="left", fill="both", expand=True)
            sb.pack(side="right", fill="y")
            etat = {"modifie": False}

            def hexa(fond):
                return "#%02x%02x%02x" % tuple(fond) if fond else ""

            def remplir(selection=None):
                arbre.delete(*arbre.get_children())
                for k, (code, nom, fond, gros) in enumerate(lignes):
                    tag = f"t{k}"
                    arbre.insert("", "end", iid=str(k), tags=(tag,),
                                 values=(code, nom, (nom_couleur(fond) or "—")
                                         + (" (fixe)" if fond_bloque(code) else ""), "oui" if gros else ""))
                    if fond:
                        sombre = (0.299 * fond[0] + 0.587 * fond[1] + 0.114 * fond[2]) < 140
                        arbre.tag_configure(tag, background=hexa(fond),
                                            foreground="white" if sombre else "black")
                if selection is not None and 0 <= selection < len(lignes):
                    arbre.selection_set(str(selection))
                    arbre.see(str(selection))

            def fiche(k=None):
                """Fenêtre d'édition d'une ligne (k = index, None = nouvelle ligne)."""
                code, nom, fond, gros = lignes[k] if k is not None else ["", "", None, False]
                f2 = tk.Toplevel(fen)
                f2.title("Modifier le code" if k is not None else "Ajouter un code")
                f2.transient(fen)
                f2.resizable(False, False)
                c2 = ttk.Frame(f2, padding=14)
                c2.pack(fill="both", expand=True)
                v_code, v_nom = tk.StringVar(value=code), tk.StringVar(value=nom)
                v_coul, v_gros = tk.StringVar(value=nom_couleur(fond)), tk.BooleanVar(value=gros)
                choix_fond = {"rvb": fond}

                ttk.Label(c2, text="Code du bulletin (colonne « Utilisation ») :").grid(row=0, column=0, sticky="w")
                ttk.Combobox(c2, textvariable=v_code, values=codes_bulletins, width=28).grid(
                    row=1, column=0, columnspan=3, sticky="w", pady=(0, 8))
                ttk.Label(c2, text="Nom affiché dans le planning :").grid(row=2, column=0, sticky="w")
                ttk.Entry(c2, textvariable=v_nom, width=31).grid(row=3, column=0, columnspan=3, sticky="w")
                ttk.Label(c2, foreground="#666", justify="left", text=(
                    "[date] = intitulé écrit sous la date dans le bulletin,\n"
                    "ex. « [date] travaux ». Vide = même nom que le code.")).grid(
                    row=4, column=0, columnspan=3, sticky="w", pady=(0, 8))
                ttk.Label(c2, text="Couleur de fond (cliquez sur une pastille) :").grid(
                    row=5, column=0, columnspan=3, sticky="w")
                bloc_coul = ttk.Frame(c2)
                bloc_coul.grid(row=6, column=0, columnspan=3, sticky="w", pady=(2, 0))
                grille = tk.Frame(bloc_coul, bg="#bbbbbb", bd=0)
                grille.pack(side="left")
                pastilles = {}

                def choisir(rvb):
                    if fond_bloque(v_code.get()):            # couleur imposée : pas de choix
                        return
                    v_coul.set("" if rvb is None else "#%02X%02X%02X" % tuple(rvb))

                for r_, rangee in enumerate(palette_couleurs()):
                    for c_, rvb in enumerate(rangee):
                        p_ = tk.Frame(grille, width=22, height=22, bg=hexa(rvb), cursor="hand2",
                                      highlightthickness=2, highlightbackground="#bbbbbb")
                        p_.grid(row=r_, column=c_, padx=1, pady=1)
                        p_.bind("<Button-1>", lambda e, x=rvb: choisir(x))
                        pastilles[tuple(rvb)] = p_

                cote = ttk.Frame(bloc_coul, padding=(10, 0, 0, 0))
                cote.pack(side="left", fill="y")
                apercu = tk.Label(cote, text="Aperçu", width=16, height=3, relief="solid", bd=1)
                apercu.pack(anchor="w")
                valeur = ttk.Label(cote, foreground="#555")
                valeur.pack(anchor="w", pady=(4, 6))

                def autre_couleur():
                    rvb, _ = colorchooser.askcolor(color=hexa(choix_fond["rvb"]) if choix_fond["rvb"]
                                                   not in (None, "erreur") else "#ffffff",
                                                   parent=f2, title="Choisir une couleur")
                    if rvb:
                        choisir(tuple(int(x) for x in rvb))

                b_aucune = ttk.Button(cote, text="Aucune", command=lambda: choisir(None))
                b_aucune.pack(anchor="w", fill="x")
                b_autre = ttk.Button(cote, text="Autre…", command=autre_couleur)
                b_autre.pack(anchor="w", fill="x", pady=(4, 0))
                note_fixe = ttk.Label(c2, foreground="#8a5a00", text=(
                    "Couleur fixe : les repos, congés et fêtes (C, AH, RP, RPP, F, F0…F9…)\n"
                    "sont toujours en orange."))

                def verrou(*_):
                    """Code à couleur imposée : orange, palette et boutons désactivés."""
                    bloque = fond_bloque(v_code.get())
                    if bloque and v_coul.get() != nom_couleur(FOND_BLOQUE):
                        v_coul.set(nom_couleur(FOND_BLOQUE))
                    for b_ in (b_aucune, b_autre):
                        b_.state(["disabled"] if bloque else ["!disabled"])
                    for p_ in pastilles.values():
                        p_.config(cursor="arrow" if bloque else "hand2")
                    if bloque:
                        note_fixe.grid(row=7, column=0, columnspan=3, sticky="w", pady=(6, 0))
                    else:
                        note_fixe.grid_remove()

                ttk.Checkbutton(c2, text="Écrire en très gros au centre de la case (comme RP)",
                                variable=v_gros).grid(row=8, column=0, columnspan=3, sticky="w", pady=(10, 0))

                def maj_apercu(*_):
                    t = v_coul.get().strip()
                    try:
                        rvb = None if t in ("", "(aucune)") else _couleur(t)
                    except ValueError:
                        apercu.config(text="couleur ?", bg="white", fg="#b00020")
                        choix_fond["rvb"] = "erreur"
                        return
                    choix_fond["rvb"] = rvb
                    for cle, p_ in pastilles.items():          # pastille choisie entourée
                        p_.config(highlightbackground="#000000" if rvb and cle == tuple(rvb) else "#bbbbbb")
                    valeur.config(text=(nom_couleur(rvb) or "aucune couleur") if rvb else "aucune couleur")
                    sombre = rvb and (0.299 * rvb[0] + 0.587 * rvb[1] + 0.114 * rvb[2]) < 140
                    apercu.config(text=(v_nom.get() or v_code.get() or "Aperçu")[:18],
                                  bg=hexa(rvb) or "white", fg="white" if sombre else "black",
                                  font=("", 11 if v_gros.get() else 9, "bold"))

                for v in (v_coul, v_nom, v_code, v_gros):
                    v.trace_add("write", maj_apercu)
                v_code.trace_add("write", verrou)
                verrou()
                maj_apercu()

                def valider():
                    c = v_code.get().strip().upper()
                    if not c or ";" in c:
                        messagebox.showwarning("Code", "Indiquez un code (sans « ; »).", parent=f2)
                        return
                    if choix_fond["rvb"] == "erreur":
                        messagebox.showwarning("Couleur", "Couleur non reconnue.", parent=f2)
                        return
                    if any(l[0] == c for j, l in enumerate(lignes) if j != k):
                        messagebox.showwarning("Code", f"Le code {c} existe déjà dans la liste.", parent=f2)
                        return
                    n = v_nom.get().strip().replace(";", ",") or c
                    ligne = [c, n, FOND_BLOQUE if fond_bloque(c) else choix_fond["rvb"], v_gros.get()]
                    if k is None:
                        lignes.append(ligne)
                        pos = len(lignes) - 1
                    else:
                        lignes[k] = ligne
                        pos = k
                    etat["modifie"] = True
                    f2.destroy()
                    remplir(pos)

                b2 = ttk.Frame(c2, padding=(0, 12, 0, 0))
                b2.grid(row=9, column=0, columnspan=3, sticky="we")
                ttk.Button(b2, text="OK", command=valider).pack(side="left")
                ttk.Button(b2, text="Annuler", command=f2.destroy).pack(side="right")
                f2.bind("<Return>", lambda e: valider())
                f2.bind("<Escape>", lambda e: f2.destroy())
                f2.grab_set()

            def selection_index():
                sel = arbre.selection()
                return int(sel[0]) if sel else None

            def modifier_sel(_e=None):
                k = selection_index()
                if k is not None:
                    fiche(k)

            def supprimer_sel():
                k = selection_index()
                if k is None:
                    return
                if messagebox.askyesno("Supprimer", f"Supprimer le code {lignes[k][0]} ?", parent=fen):
                    del lignes[k]
                    etat["modifie"] = True
                    remplir(min(k, len(lignes) - 1))

            def enregistrer():
                try:
                    ecrire_codes_fichier(lignes)
                except OSError as ex:
                    messagebox.showerror("Codes", f"Enregistrement impossible :\n{ex}", parent=fen)
                    return
                etat["modifie"] = False
                fen.destroy()
                self.verifier_codes()            # relit codes.txt et redessine le planning
                self.statut.config(text="Codes enregistrés. Cliquez sur « Mettre à jour le PDF » pour "
                                        "les reporter dans le PDF de sortie.")

            def fermer():
                if etat["modifie"] and not messagebox.askyesno(
                        "Codes", "Fermer sans enregistrer les modifications ?", parent=fen):
                    return
                fen.destroy()

            def texte():
                if etat["modifie"]:
                    messagebox.showinfo("Codes", "Enregistrez d'abord vos modifications.", parent=fen)
                    return
                fen.destroy()
                self.ouvrir_codes()

            boutons = ttk.Frame(cadre, padding=(0, 8, 0, 0))
            boutons.pack(fill="x")
            ttk.Button(boutons, text="Ajouter…", command=lambda: fiche(None)).pack(side="left")
            ttk.Button(boutons, text="Modifier…", command=modifier_sel).pack(side="left", padx=4)
            ttk.Button(boutons, text="Supprimer", command=supprimer_sel).pack(side="left")
            ttk.Button(boutons, text="Éditer en texte…", command=texte).pack(side="left", padx=(16, 0))
            ttk.Button(boutons, text="Enregistrer", command=enregistrer).pack(side="right")
            ttk.Button(boutons, text="Fermer", command=fermer).pack(side="right", padx=4)
            arbre.bind("<Double-1>", modifier_sel)
            arbre.bind("<Delete>", lambda e: supprimer_sel())
            fen.protocol("WM_DELETE_WINDOW", fermer)
            fen.bind("<Escape>", lambda e: fermer())
            remplir()
            fen.grab_set()

        def ouvrir_codes(self):
            """Ouvre codes.txt dans l'éditeur de texte du système."""
            codes_a_jour()                       # crée le fichier s'il n'existe pas
            chemin = chemin_codes()
            try:
                if sys.platform.startswith("win"):
                    # éditeur de texte par défaut ; le Bloc-notes seulement en dernier recours
                    ouvert = False
                    for essai in (lambda: os.startfile(chemin, "edit"), lambda: os.startfile(chemin),
                                  lambda: __import__("subprocess").Popen(["notepad.exe", chemin])):
                        try:
                            essai()
                            ouvert = True
                            break
                        except OSError:
                            continue
                    if not ouvert:
                        raise OSError("aucun éditeur de texte trouvé")
                elif sys.platform == "darwin":
                    import subprocess
                    subprocess.Popen(["open", "-t", chemin])
                else:
                    import subprocess
                    subprocess.Popen(["xdg-open", chemin])
            except Exception as ex:
                messagebox.showerror("Codes", f"Impossible d'ouvrir {chemin} :\n{ex}")
                return
            self.statut.config(text="Modifiez codes.txt puis enregistrez : le planning se mettra "
                                    "à jour en revenant dans cette fenêtre.")

        def ranger(self, silencieux=False):
            """Renomme les bulletins du dossier « commande » d'après leur période."""
            try:
                renommes, inconnus, erreurs = ranger_commandes()
            except Exception as ex:
                if not silencieux:
                    messagebox.showerror("Dossier commande", str(ex))
                return
            if renommes and lire_prefs().get("copie_bulletins_auto"):
                self.after(1500, self.sauvegarder_bulletins)        # copie automatique vers le NAS / kDrive
            if renommes:
                self.statut.config(text=f"Dossier commande : {len(renommes)} bulletin(s) rangé(s) — "
                                        + ", ".join(os.path.basename(n) for _, n in renommes[:3])
                                        + ("…" if len(renommes) > 3 else ""))
            elif not silencieux:
                self.statut.config(text="Dossier commande : tout est déjà rangé.")
            bloques = [e for e in erreurs if "OUVERT" in e]
            if bloques:                              # toujours signalé, même en silencieux
                self.statut.config(text=f"⚠ {len(bloques)} bulletin(s) non rangé(s) car ouvert(s) dans un autre "
                                        "programme : fermez-le(s) puis cliquez sur « Dossier commande ».")
            if (inconnus or erreurs) and not silencieux:
                msg = []
                if inconnus:
                    msg.append("Non reconnus comme bulletins (laissés tels quels) :\n  • "
                               + "\n  • ".join(inconnus))
                if erreurs:
                    msg.append("Problèmes :\n  • " + "\n  • ".join(erreurs))
                messagebox.showwarning("Dossier commande", "\n\n".join(msg))

        def actualiser(self, silencieux=False):
            """Range le dossier « commande » puis ajoute au planning les bulletins pas encore lus."""
            if self._occupe:
                return
            self._occupe = True
            try:
                self.ranger(silencieux=silencieux)
                self.config(cursor="watch")
                self.update_idletasks()
                changements = []
                n, maj, ign, erreurs = synchroniser_dossier(self.pl, changements=changements)
                self.config(cursor="")
                if n:
                    self.tout_rafraichir()
                    msg = f"Dossier commande : {n} nouveau(x) bulletin(s) ajouté(s) au planning, {maj} jour(s) mis à jour."
                    if ign:
                        msg += f" {ign} jour(s) ignoré(s) (un bulletin plus récent existe)."
                    self.statut.config(text=msg)
                    if changements:
                        self.montrer_changements(changements)
                    if self.pl.sortie:
                        self.maj_sortie(msg_avant=msg + " ")
                else:
                    try:
                        self.pl.sauver(self.fichier_etat)     # mémorise les fichiers déjà vus
                    except OSError:
                        pass
                if erreurs and not silencieux:
                    messagebox.showwarning("Dossier commande", "Bulletins illisibles :\n  • " + "\n  • ".join(erreurs))
            except Exception as ex:
                self.config(cursor="")
                if not silencieux:
                    messagebox.showerror("Dossier commande", str(ex))
            finally:
                self._occupe = False

        def dossier_commande(self):
            """Range et lit les bulletins, puis ouvre le dossier dans l'explorateur."""
            self.actualiser()
            d = dossier_commandes()
            try:
                import subprocess
                if sys.platform.startswith("win"):
                    os.startfile(d)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", d])
                else:
                    subprocess.Popen(["xdg-open", d])
            except Exception as ex:
                messagebox.showerror("Dossier commande", f"Impossible d'ouvrir {d} :\n{ex}")

        def verifier_codes(self, _e=None):
            if _e is not None and _e.widget is self:
                self.actualiser(silencieux=True)    # nouvelles commandes déposées dans le dossier ?
            avant = _codes_etat["mtime"]
            codes_a_jour()
            if _codes_etat["mtime"] != avant:
                self.tout_rafraichir(sauver=False)
                self.modifie = True              # le PDF de sortie devra être mis à jour
                if _codes_etat["erreurs"]:
                    messagebox.showwarning("codes.txt", "Lignes ignorées dans codes.txt :\n\n"
                                           + "\n".join(_codes_etat["erreurs"]))
                else:
                    self.statut.config(text="Codes mis à jour. Cliquez sur « Mettre à jour le PDF » "
                                            "pour les reporter dans le PDF de sortie.")

        # ---- commandes manquantes ----------------------------------------------------
        def fenetre_manquantes(self, annee=None, apres=None):
            """Périodes sans commande (12 derniers mois au plus, jusqu'au dernier jour connu ; ou l'année donnée, du
            1er janvier au 31 décembre ou à aujourd'hui) et recherche approfondie dans la boîte mail (tous les dossiers,
            depuis 60 jours avant le premier trou, sans tenir compte du relevé). apres() : rappelé après un ajout."""
            import threading
            fen = tk.Toplevel(self)
            fen.title(f"Planning {annee} complet ?" if annee else "Commandes manquantes")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            l_periode = ttk.Label(c, foreground="#555", wraplength=600, justify="left")
            l_periode.pack(anchor="w")
            l_resume = ttk.Label(c, font=("", 12, "bold"), wraplength=600, justify="left")
            l_resume.pack(anchor="w", pady=(4, 6))
            arbre = ttk.Treeview(c, columns=("du", "au", "n"), show="headings", height=8)
            for col, titre, larg in (("du", "Du", 160), ("au", "Au", 160), ("n", "Jours", 70)):
                arbre.heading(col, text=titre)
                arbre.column(col, width=larg, anchor="e" if col == "n" else "w")
            arbre.pack(anchor="w")
            arbre.bind("<Double-1>", lambda e: aller())
            ttk.Label(c, foreground="#555", text="Double-cliquez une période pour l'afficher au planning.").pack(anchor="w", pady=(2, 0))
            etat = {}

            def calculer():
                if annee:
                    b = bornes_annee(annee)
                else:
                    b = bornes_verification(self.pl.jours)
                etat["bornes"] = b
                etat["periodes"] = periodes_sans_commande(self.pl.jours, *b) if b else []
                arbre.delete(*arbre.get_children())
                if not b:
                    l_periode.config(text="Aucune commande au planning." if not annee else f"L'année {annee} n'a pas commencé.")
                    l_resume.config(text="", foreground="")
                    return
                l_periode.config(text=(f"Année {annee} : du {b[0]:%d/%m/%Y} au {b[1]:%d/%m/%Y}"
                                       + (" (aujourd'hui)." if b[1] < dt.date(annee, 12, 31) else ".")) if annee else
                                 f"Période vérifiée : du {b[0]:%d/%m/%Y} au {b[1]:%d/%m/%Y} (dernier jour connu ; "
                                 "12 derniers mois au plus).")
                p = etat["periodes"]
                n = sum(x[2] for x in p)
                l_resume.config(foreground="#c00000" if p else "#1b7a3a", text=(
                    f"{len(p)} période{'s' if len(p) > 1 else ''} sans commande ({n} jour{'s' if n > 1 else ''})" if p
                    else (f"Planning {annee} complet : chaque jour a une commande." if annee
                          else "Aucun jour sans commande dans cette période.")))
                for i, (du, au, k) in enumerate(p):
                    arbre.insert("", "end", iid=str(i), values=(f"{JOURS[du.weekday()][:3]}. {du:%d/%m/%Y}",
                                                              f"{JOURS[au.weekday()][:3]}. {au:%d/%m/%Y}", k))

            def aller():
                sel = arbre.selection()
                if sel:
                    self.aller_au_mois(etat["periodes"][int(sel[0])][0])

            calculer()
            if MAIL_DISPONIBLE:
                fm = ttk.LabelFrame(c, text=" Chercher dans la boîte mail ", padding=8)
                fm.pack(fill="x", pady=(10, 0))
                l_expl = ttk.Label(fm, wraplength=580, justify="left")
                l_expl.pack(anchor="w")
                bouton = ttk.Button(fm, text="Chercher les commandes manquantes")
                bouton.pack(anchor="w", pady=(6, 0))
                l_avance = ttk.Label(fm, foreground="#555")
                l_avance.pack(anchor="w", pady=(4, 0))
                texte = tk.Text(fm, height=12, width=78, wrap="word", relief="flat", background=fen.cget("background"),
                                font="TkDefaultFont")
                texte.pack(fill="x")
                texte.config(state="disabled")

                def expliquer():
                    d = depuis_recherche(etat["periodes"], etat["bornes"])
                    l_expl.config(text=f"Fouille tous les dossiers de la boîte (réception, archives, indésirables, corbeille… sauf "
                                       f"envoyés et brouillons) depuis le {d:%d/%m/%Y}, sans tenir compte du dernier relevé. Les "
                                       "bulletins trouvés et pas encore connus sont ajoutés au planning. Rien n'est modifié dans la boîte.")
                expliquer()

                def ecrire(t):
                    texte.config(state="normal")
                    texte.delete("1.0", "end")
                    texte.insert("1.0", t)
                    texte.config(state="disabled")

                def lancer():
                    pr = lire_prefs()
                    adresse, protege = pr.get("mail_adresse", ""), pr.get("mail_mdp", "")
                    exp = [e for e in pr.get("mail_expediteurs", []) if e]
                    if not adresse or not protege or not exp:
                        messagebox.showinfo("Commandes manquantes", "Réglez d'abord la boîte mail : Fichier › Commandes par mail… "
                                                                    "(adresse, mot de passe, expéditeurs).", parent=fen)
                        return
                    bouton.config(state="disabled")
                    ecrire("")
                    depuis = depuis_recherche(etat["periodes"], etat["bornes"])
                    avant = list(etat["periodes"])

                    def avance(t):
                        self.after(0, lambda: l_avance.config(text=t) if l_avance.winfo_exists() else None)

                    def travail():
                        import hashlib
                        res, erreur = None, None
                        try:
                            connus = set()
                            for f in _tous_les_pdf(dossier_commandes()):
                                try:
                                    with open(f, "rb") as fh:
                                        connus.add(hashlib.md5(fh.read()).hexdigest())
                                except OSError:
                                    pass
                            infos = {}
                            pieces, rapport = rechercher_commandes(
                                adresse, deproteger(protege), exp, depuis, connus,
                                pr.get("mail_serveur") or MAIL_SERVEUR, int(pr.get("mail_port") or MAIL_PORT), infos=infos, avance=avance)
                            avance("Vérification des PDF trouvés…")
                            bons, ecartes, par = [], 0, {}
                            for cle, nom, octets, dossier, nom_ok in pieces:
                                if nom_ok or est_bulletin(octets):
                                    bons.append((cle, nom, octets))
                                    par[dossier] = par.get(dossier, 0) + 1
                                else:
                                    ecartes += 1
                            recus = {}
                            crees = ranger_pieces_mail(bons, infos=infos, recus=recus)
                            res = (crees, rapport, ecartes, recus, par)
                        except OSError as ex:
                            erreur = str(ex)
                        except Exception as ex:
                            erreur = f"{type(ex).__name__} : {ex}"
                        self.after(0, lambda: fini(res, erreur))

                    def fini(res, erreur):
                        if not fen.winfo_exists():
                            return
                        bouton.config(state="normal")
                        l_avance.config(text="")
                        if erreur:
                            ecrire(f"Recherche impossible : {erreur}")
                            return
                        crees, rapport, ecartes, recus, par = res
                        if recus:
                            self.pl.recus_mail.update(recus)
                        if crees:
                            self.actualiser()
                            if apres:
                                apres()
                        calculer()
                        expliquer()
                        l = [f"Boîte fouillée : {len(rapport['dossiers'])} dossier(s), {rapport['examines']} message(s) depuis le "
                             f"{depuis:%d/%m/%Y}" + (" (les plus anciens au-delà de la limite ne sont pas lus)" if rapport["limite"] else "") + "."]
                        par = [f"« {d} » : {n}" for d, n in par.items()]
                        l.append(f"{len(crees)} nouveau(x) bulletin(s) trouvé(s) et ajouté(s) au planning" + (f" ({', '.join(par)})" if par and crees else "") + ".")
                        if rapport["deja"]:
                            l.append(f"{rapport['deja']} bulletin(s) de la boîte déjà connus.")
                        if ecartes:
                            l.append(f"{ecartes} PDF des expéditeurs écarté(s) : ce ne sont pas des bulletins de commande.")
                        if rapport["autres"]:
                            l.append("Bulletins envoyés par d'autres adresses que vos expéditeurs : "
                                     + ", ".join(f"{a} ({n})" for a, n in sorted(rapport["autres"].items(), key=lambda x: -x[1]))
                                     + ". Ajoutez-les aux expéditeurs (Fichier › Commandes par mail…) pour les recevoir automatiquement.")
                        p = etat["periodes"]
                        if p:
                            l.append(f"Encore {len(p)} période(s) sans commande : aucun bulletin dans la boîte pour ces jours. "
                                     "Demandez-les, ou ajoutez les PDF à la main.")
                        elif avant:
                            l.append("Toutes les périodes sans commande sont maintenant couvertes.")
                        ecrire("\n".join(l))
                        if recus:
                            self.fenetre_confirmations(list(recus))

                    threading.Thread(target=travail, daemon=True).start()

                bouton.config(command=lancer)
            b = ttk.Frame(c, padding=(0, 10, 0, 0))
            b.pack(fill="x")
            ttk.Button(b, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        # ---- commandes reçues par mail ---------------------------------------------
        def _minuteur_mail(self):
            if not MAIL_DISPONIBLE:                     # version manuelle : jamais de relevé
                return
            if lire_prefs().get("mail_actif"):
                self.relever_mail_maintenant(manuel=False)       # les accusés des DII sont cherchés à la suite
            elif self._dii_a_suivre() or self._expediteurs_avis_dii():
                self.verifier_accuses_dii()         # accusés et avis DII de l'établissement
            self.after(MAIL_INTERVALLE_MS, self._minuteur_mail)

        def relever_mail_maintenant(self, manuel=True, fini=None):
            """Relève la boîte (dans un fil à part) ; les PDF trouvés vont dans « commande » puis au planning."""
            import threading
            if self._mail_en_cours:
                return
            pr = lire_prefs()
            adresse, protege = pr.get("mail_adresse", ""), pr.get("mail_mdp", "")
            exp = [e for e in pr.get("mail_expediteurs", []) if e]
            if not adresse or not protege or not exp:
                if manuel:
                    messagebox.showinfo("Commandes par mail", "Indiquez d'abord l'adresse, le mot de passe et les expéditeurs.")
                return
            self._mail_en_cours = True
            if manuel:
                self.statut.config(text="Relevé de la boîte mail…")

            def travail():
                crees, erreur = [], None
                recus = {}
                try:
                    infos = {}
                    pieces, validite, dernier = relever_mail(
                        adresse, deproteger(protege), exp, pr.get("mail_uidvalidite", 0), pr.get("mail_dernier_uid", 0),
                        pr.get("mail_serveur") or MAIL_SERVEUR, int(pr.get("mail_port") or MAIL_PORT), infos=infos)
                    crees = ranger_pieces_mail(pieces, infos=infos, recus=recus)
                    ecrire_pref("mail_uidvalidite", validite)
                    ecrire_pref("mail_dernier_uid", dernier)
                except OSError as ex:
                    erreur = str(ex)
                except Exception as ex:                                     # réponse inattendue du serveur
                    erreur = f"{type(ex).__name__} : {ex}"
                self.after(0, lambda: self._resultat_mail(manuel, crees, erreur, fini, recus))

            threading.Thread(target=travail, daemon=True).start()

        def _resultat_mail(self, manuel, crees, erreur, fini, recus=None):
            self._mail_en_cours = False
            if recus:
                self.pl.recus_mail.update(recus)
            heure = dt.datetime.now().strftime("%d/%m %H:%M")
            if erreur:
                etat = f"Relevé le {heure} : échec ({erreur})"
            else:
                n = len(crees)
                etat = f"Relevé le {heure} : " + ("aucune nouvelle commande" if not n else
                                                  f"{n} nouvelle{'s' if n > 1 else ''} commande{'s' if n > 1 else ''}")
            ecrire_pref("mail_etat", etat)
            if not erreur and (self._dii_a_suivre() or self._expediteurs_avis_dii()):
                self.after(2000, self.verifier_accuses_dii)       # accusés des DII envoyées, avec le relevé
            if crees:
                self.actualiser()                       # range les PDF et les ajoute au planning
                self.statut.config(text=f"{len(crees)} commande(s) reçue(s) par mail et ajoutée(s) au planning.")
                if recus:                               # proposer tout de suite la confirmation de réception
                    self.fenetre_confirmations(list(recus))
            elif manuel:
                self.statut.config(text=etat)
                if erreur:
                    messagebox.showwarning("Commandes par mail", etat)
            if fini:
                fini(etat, bool(erreur))

        # ---- confirmation de réception -------------------------------------------
        def _conf_reglee(self, i=0):
            """Message de confirmation n° i+1 (un par expéditeur des commandes). Sans réglage : le message 1, puis celui d'origine."""
            pr = lire_prefs()
            base = {"sujet": pr.get("conf_sujet") or CONF_DEFAUT["sujet"], "corps": pr.get("conf_corps") or CONF_DEFAUT["corps"]}
            l = pr.get("conf_messages") or []
            if l and isinstance(l[0], dict):
                base = {"sujet": l[0].get("sujet") or base["sujet"], "corps": l[0].get("corps") or base["corps"]}
            m = l[i] if 0 <= i < len(l) and isinstance(l[i], dict) else {}
            return {"sujet": m.get("sujet") or base["sujet"], "corps": m.get("corps") or base["corps"]}

        def _index_expediteur(self, adresse):
            """Rang (0, 1, 2) de l'expéditeur dans les réglages du mail ; 0 s'il n'y est pas."""
            a = (adresse or "").strip().lower()
            l = [e.strip().lower() for e in (lire_prefs().get("mail_expediteurs") or [])]
            return l.index(a) if a and a in l[:NB_EXPEDITEURS] else 0

        def _noms_messages(self):
            """« Message 1 — adresse de l'expéditeur 1 », …"""
            exp = list(lire_prefs().get("mail_expediteurs") or []) + [""] * NB_EXPEDITEURS
            return [f"Message {i + 1} — " + (exp[i] or f"expéditeur {i + 1}") for i in range(NB_EXPEDITEURS)]

        # ---- suivi des DII envoyées (accusés de réception) ------------------------
        def _dii_a_suivre(self):
            pr = lire_prefs()
            maintenant = dt.datetime.now()
            return [e for e in (pr.get("dii_envois") or []) if e.get("id") and e.get("le")
                    and (maintenant - dt.datetime.fromisoformat(e["le"])).days <= DII_SUIVI_JOURS]

        def _expediteurs_avis_dii(self):
            """Expéditeurs des avis de l'établissement : réglage « Avis DII attendus de » (sinon l'adresse écrite dans
            l'en-tête du formulaire vierge), plus les destinataires des DII envoyées ces 30 derniers jours."""
            pr = lire_prefs()
            l = [x.strip() for x in re.split(r"[,;\s]+", pr.get("dii_avis_de") or "") if "@" in x]
            if not l:
                a = adresse_modele_dii() if os.path.exists(chemin_modele_dii()) else ""
                if a:
                    l.append(a)
            for e in self._dii_a_suivre():
                if e.get("a") and e["a"].lower() not in [x.lower() for x in l]:
                    l.append(e["a"])
            return l

        def verifier_accuses_dii(self, manuel=False, fini=None):
            """Cherche dans la boîte (fil à part) les accusés des DII envoyées et les avis de l'établissement (formulaire
            DII renvoyé par le service DII, cadre établissement rempli) ; prévient de chaque nouveauté. Avis complet :
            filigrane GRÈVE posé sur le jour de grève lu dans le formulaire."""
            import threading
            if getattr(self, "_accuses_en_cours", False):
                return
            pr = lire_prefs()
            exps = self._expediteurs_avis_dii()
            if not (pr.get("mail_adresse") and pr.get("mail_mdp")) or not (self._dii_a_suivre() or exps):
                if manuel:
                    messagebox.showinfo("Avis DII", "Réglez d'abord la boîte mail (Fichier › Commandes par mail…) et "
                                        "l'adresse du service DII (Fichier › Suivi des DII…).", parent=self)
                return
            self._accuses_en_cours = True
            if manuel:
                self.statut.config(text="Recherche des accusés et des avis DII dans la boîte mail…")
            agent = ((self.pl.agent or "").split() or [""])[0].upper()

            def travail():
                nouveaux, avis_nouveaux, err = [], [], None
                mdp = deproteger(pr.get("mail_mdp", ""))
                srv, port = pr.get("mail_serveur") or MAIL_SERVEUR, int(pr.get("mail_port") or MAIL_PORT)
                try:
                    envois = list(lire_prefs().get("dii_envois") or [])
                    if self._dii_a_suivre():
                        nouveaux = verifier_accuses_dii(envois, pr.get("mail_adresse"), mdp, srv, port)
                    deja = dict(lire_prefs().get("dii_avis_vus") or {})
                    recus = relever_avis_dii(exps, deja, pr.get("mail_adresse"), mdp, srv, port)
                    ecrire_pref("dii_avis_vus", deja)
                    liste = list(lire_prefs().get("dii_avis") or [])
                    for quand, nom, octets, a in recus:
                        jour = a["jour"] or quand.date()
                        autre = bool(agent and a.get("nom") and a["nom"].strip().upper().split()[0] != agent)
                        try:                                # rangé avec les commandes (sauf avis d'un autre agent)
                            fichier = "" if autre else archiver_dii(octets, jour, "avis de l'établissement" + ("" if a["complet"] else " (incomplet)"))
                        except OSError:
                            fichier = ""
                        x = {"jour": jour.isoformat() if a["jour"] else "", "recu": quand.strftime("%d/%m/%Y %H:%M"),
                             "complet": a["complet"], "manque": a["manque"], "fichier": fichier, "agent": a.get("nom", ""),
                             "autre_agent": autre, "partie2": a.get("partie2", False)}
                        liste.append(x)
                        avis_nouveaux.append(x)
                        for e in envois:                    # suivi de la DII envoyée pour ce jour
                            if x["jour"] and e.get("jour") == x["jour"] and not autre:
                                if a["complet"]:
                                    e["avis"], e["avis_fichier"] = x["recu"], fichier
                                    e.pop("avis_incomplet", None)
                                elif not e.get("avis"):
                                    e["avis_incomplet"] = {"le": x["recu"], "manque": a["manque"], "fichier": fichier}
                    if recus:
                        ecrire_pref("dii_avis", liste[-200:])
                    if nouveaux or recus:
                        ecrire_pref("dii_envois", envois)
                except OSError as ex:
                    err = str(ex)
                except Exception as ex:
                    err = f"{type(ex).__name__} : {ex}"

                def fin():
                    self._accuses_en_cours = False
                    lignes = []
                    for x in avis_nouveaux:                 # avis complet : filigrane GRÈVE sur le jour de grève du formulaire
                        j = dt.date.fromisoformat(x["jour"]).strftime("%d/%m/%Y") if x["jour"] else "date de grève non lue"
                        if x["autre_agent"]:
                            lignes.append(f"• Avis DII reçu le {x['recu']} pour un autre agent ({x['agent']}) : ignoré pour le planning.")
                        elif x["complet"] and x["jour"]:
                            jd = dt.date.fromisoformat(x["jour"])
                            if jd not in self.pl.greves:
                                self.basculer_greve(jd)
                            lignes.append(f"• DII du {j} ACCEPTÉE : avis de réception de l'établissement reçu le {x['recu']}"
                                          " (cadre établissement rempli) — filigrane GRÈVE mis au planning.")
                        else:
                            lignes.append(f"• Avis DII du {j} reçu le {x['recu']} : cadre établissement INCOMPLET"
                                          f" (manque : {', '.join(x['manque'])}). Grève NON posée : vérifiez le PDF"
                                          " (Fichier › Suivi des DII…).")
                    if avis_nouveaux and lire_prefs().get("copie_bulletins_auto"):
                        self.sauvegarder_bulletins()       # avis rangé avec les commandes : sauvegarde NAS / kDrive
                    for e, n in nouveaux:
                        j = dt.date.fromisoformat(e["jour"]).strftime("%d/%m/%Y") if e.get("jour") else ""
                        lignes.append(f"• DII du {j} ({e.get('a', '')}) : {DII_NATURES[n]} le {e[n]}")
                    if lignes:
                        self.statut.config(text=lignes[0].lstrip("• "))
                        alerte = any(n == "echec" for _, n in nouveaux) or any(not x["complet"] for x in avis_nouveaux)
                        (messagebox.showwarning if alerte else messagebox.showinfo)("Avis DII", "\n".join(lignes), parent=self)
                    elif manuel:
                        self.statut.config(text=f"Avis DII : échec ({err})." if err else "Pas de nouvel avis ni accusé pour l'instant.")
                    if fini:
                        fini()
                self.after(0, fin)
            threading.Thread(target=travail, daemon=True).start()

        def _lignes_avis_dii(self, parent, jour=None, apres=None, largeur=460):
            """Avis de l'établissement reçus (tous, ou ceux du jour) : état, Ouvrir le PDF, Avis vérifié : mettre la grève."""
            avis = [x for x in (lire_prefs().get("dii_avis") or []) if jour is None or x.get("jour") == jour.isoformat()]
            for x in reversed(avis[-15:]):
                j = dt.date.fromisoformat(x["jour"]).strftime("%d/%m/%Y") if x.get("jour") else "date non lue"
                if x.get("autre_agent"):
                    t, coul = f"Avis DII reçu le {x['recu']} pour un autre agent ({x.get('agent', '')})", "#777"
                elif x.get("complet") or x.get("valide"):
                    t, coul = (f"✔ DII du {j} acceptée : avis de l'établissement reçu le {x['recu']}"
                               + (" (vérifié par vous)" if x.get("valide") and not x.get("complet") else "")), "#1b7a3a"
                else:
                    t, coul = (f"Avis DII du {j} reçu le {x['recu']} : cadre établissement INCOMPLET"
                               f" (manque : {', '.join(x.get('manque') or [])})"), "#c00000"
                ttk.Label(parent, text=t, wraplength=largeur, foreground=coul).pack(anchor="w", pady=(4, 0))
                fr = ttk.Frame(parent)
                fr.pack(anchor="w")
                if x.get("fichier") and os.path.exists(x["fichier"]):
                    ttk.Button(fr, text="Ouvrir le PDF reçu", command=lambda f=x["fichier"]: self.ouvrir_fichier(f)).pack(side="left")
                if not (x.get("complet") or x.get("valide") or x.get("autre_agent")) and x.get("jour"):
                    def valider(x=x):
                        l = lire_prefs().get("dii_avis") or []
                        for y in l:
                            if y.get("recu") == x["recu"] and y.get("fichier") == x.get("fichier"):
                                y["valide"] = True
                        ecrire_pref("dii_avis", l)
                        jd = dt.date.fromisoformat(x["jour"])
                        if jd not in self.pl.greves:
                            self.basculer_greve(jd)
                        if apres:
                            apres()
                    ttk.Button(fr, text="Avis vérifié : mettre la grève", command=valider).pack(side="left", padx=6)

        # ---- impôts : jours travaillés de l'année ----------------------------------
        def _annee_impots(self):
            a = lire_prefs().get("impots_annee")
            if a:
                return int(a)
            t = dt.date.today()
            return t.year - 1 if t.month <= 5 else t.year      # jusqu'en mai : l'année à déclarer

        def fenetre_impots(self):
            """Jours travaillés de l'année (base des frais réels) : total, par mois, codes comptés (modifiables),
            copie du résumé et export des jours (CSV)."""
            fen = tk.Toplevel(self)
            fen.title("Impôts : jours et kilomètres")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            v_annee = tk.IntVar(value=self._annee_impots())
            h = ttk.Frame(c)
            h.pack(fill="x")
            ttk.Button(h, text="<", width=3, command=lambda: changer(-1)).pack(side="left")
            l_annee = ttk.Label(h, font=("", 13, "bold"), width=8, anchor="center")
            l_annee.pack(side="left", padx=6)
            ttk.Button(h, text=">", width=3, command=lambda: changer(1)).pack(side="left")
            # résumé en haut, puis 4 onglets (même découpage que les étapes du téléphone)
            l_total = ttk.Label(c, font=("", 20, "bold"))
            l_total.pack(anchor="w", pady=(10, 0))
            l_res_complet = ttk.Label(c)
            l_res_complet.pack(anchor="w")
            l_res_km = ttk.Label(c)
            l_res_km.pack(anchor="w")
            l_res_sim = ttk.Label(c)
            l_res_sim.pack(anchor="w")
            nb = ttk.Notebook(c)
            nb.pack(fill="both", expand=True, pady=(10, 0))
            t_jours, t_km, t_sim, t_outils = (ttk.Frame(nb, padding=10) for _ in range(4))
            for t_, titre_ in ((t_jours, "1. Jours travaillés"), (t_km, "2. Kilomètres"), (t_sim, "3. Frais réels ou 10 % ?"),
                               (t_outils, "4. Vérifier et exporter")):
                nb.add(t_, text=f" {titre_} ")
            l_sous = ttk.Label(t_jours, foreground="#555")
            l_sous.pack(anchor="w")
            l_couv = ttk.Label(t_jours, wraplength=760)
            l_couv.pack(anchor="w", pady=(4, 8))
            corps = ttk.Frame(t_jours)
            corps.pack(fill="both", expand=True)
            arbre = ttk.Treeview(corps, columns=("m", "t", "k", "g", "r", "s"), show="headings", height=13)
            for col, titre, larg in (("m", "Mois", 100), ("t", "Travaillés", 80), ("k", "Km", 70), ("g", "Grève", 55), ("r", "Repos", 55),
                                     ("s", "Sans commande", 110)):
                arbre.heading(col, text=titre)
                arbre.column(col, width=larg, anchor="w" if col == "m" else "e")
            arbre.grid(row=0, column=0, sticky="nw")
            fc = ttk.LabelFrame(corps, text=" Codes comptés ", padding=8)
            fc.grid(row=0, column=1, sticky="nw", padx=(14, 0))
            ttk.Label(fc, wraplength=340, foreground="#555", justify="left", text=(
                "Par défaut, un jour compte s'il a un service avec prise et fin de service (PS / FS), hors repos et hors "
                "grève. Cochez ou décochez un code pour le compter ou non. Un jour ne compte qu'une fois. « Renommer » change "
                "le nom affiché dans Impôts seulement (pas au planning).")).pack(anchor="w")
            fcl = ttk.Frame(fc)                        # liste des codes : défilante (beaucoup de codes)
            fcl.pack(fill="both", expand=True, pady=(6, 0))
            can = tk.Canvas(fcl, height=300, width=380, highlightthickness=0, background=fen.cget("background"))
            scl = ttk.Scrollbar(fcl, orient="vertical", command=can.yview)
            can.configure(yscrollcommand=scl.set)
            can.pack(side="left", fill="both", expand=True)
            scl.pack(side="left", fill="y")
            liste = ttk.Frame(can)
            can.create_window((0, 0), window=liste, anchor="nw")
            liste.bind("<Configure>", lambda e: can.configure(scrollregion=can.bbox("all"), width=liste.winfo_reqwidth()))
            def molette(e):
                if can.winfo_exists():
                    can.yview_scroll(-1 if (getattr(e, "delta", 0) > 0 or e.num == 4) else 1, "units")

            def avec_molette(_e):
                for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                    can.bind_all(ev, molette)

            def sans_molette(_e):
                for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                    can.unbind_all(ev)
            fcl.bind("<Enter>", avec_molette)
            fcl.bind("<Leave>", sans_molette)
            etat = {}
            l_verif = ttk.Label(t_outils, wraplength=700, justify="left")
            # ---- kilomètres domicile – travail
            fdom = ttk.Frame(t_km)
            fdom.pack(fill="x")
            ttk.Label(fdom, text="Domicile (adresse ou commune) :").pack(side="left")
            v_dom_km = tk.StringVar()
            e_dom_km = ttk.Entry(fdom, textvariable=v_dom_km, width=44)
            e_dom_km.pack(side="left", padx=(6, 0))
            fk = ttk.Frame(t_km)
            fk.pack(fill="both", expand=True, pady=(4, 0))
            ttk.Label(fk, text="Gare d'attache :").grid(row=0, column=0, sticky="w")
            v_gare = tk.StringVar()
            e_gare = ttk.Entry(fk, textvariable=v_gare, width=24)
            e_gare.grid(row=0, column=1, sticky="w", padx=(6, 0))
            ttk.Label(fk, text="Km domicile – gare d'attache (un trajet) :").grid(row=1, column=0, sticky="w", pady=(4, 0))
            v_aller = tk.StringVar()
            e_aller = ttk.Entry(fk, textvariable=v_aller, width=10)
            e_aller.grid(row=1, column=1, sticky="w", padx=(6, 0), pady=(4, 0))
            l_regle = ttk.Label(fk, foreground="#555", wraplength=500, justify="left")
            l_regle.grid(row=2, column=0, columnspan=3, sticky="w", pady=(6, 4))
            l_km = ttk.Label(fk, font=("", 15, "bold"))
            l_km.grid(row=3, column=0, columnspan=3, sticky="w")
            l_km_info = ttk.Label(fk, foreground="#555", wraplength=500)
            l_km_info.grid(row=4, column=0, columnspan=3, sticky="w")
            ttk.Button(fk, text="Détail par jour…", command=lambda: detail_jours()).grid(row=5, column=0, sticky="w", pady=(8, 0))
            ttk.Button(fk, text="Calculer la distance…", command=lambda: calculer_dist()).grid(row=1, column=2, sticky="w", padx=(8, 0), pady=(4, 0))

            def reg_km():
                k = lire_prefs().get("impots_km") or {}
                return {"gare": k.get("gare") or "", "aller": k.get("aller", ""), "jour": dict(k.get("jour") or {}),
                        "domicile": k.get("domicile") or ""}

            def maj_km(f, rendre=True):
                k = reg_km()
                f(k)
                ecrire_pref("impots_km", k)
                if rendre:
                    remplir()

            def valider_gare(_e=None):
                if v_gare.get().strip() != reg_km()["gare"]:
                    maj_km(lambda r: r.__setitem__("gare", v_gare.get().strip()), False)

            def valider_aller(_e=None):
                t = v_aller.get().strip()
                n = "" if t == "" else km_nombre(t)
                if n is None:
                    messagebox.showwarning("Kilomètres", "Indiquez un nombre de km (ex. 23 ou 23,5).", parent=fen)
                    return
                if n != reg_km()["aller"]:
                    maj_km(lambda r: r.__setitem__("aller", n))

            def valider_dom(_e=None):
                if v_dom_km.get().strip() != reg_km()["domicile"]:
                    maj_km(lambda r: r.__setitem__("domicile", v_dom_km.get().strip()), False)

            e_dom_km.bind("<FocusOut>", valider_dom)
            e_dom_km.bind("<Return>", valider_dom)
            e_gare.bind("<FocusOut>", valider_gare)
            e_gare.bind("<Return>", valider_gare)
            e_aller.bind("<FocusOut>", valider_aller)
            e_aller.bind("<Return>", valider_aller)

            def calculer_dist():
                """Distance domicile → gare d'attache calculée en ligne (IGN), puis reportée dans les km."""
                import threading
                d = tk.Toplevel(fen)
                d.title("Calculer la distance domicile – gare d'attache")
                d.transient(fen)
                g = ttk.Frame(d, padding=12)
                g.pack(fill="both", expand=True)
                k0 = lire_prefs().get("impots_km") or {}
                ttk.Label(g, text="Votre domicile (adresse, ou au moins la commune)").grid(row=0, column=0, sticky="w")
                v_dom = tk.StringVar(value=v_dom_km.get().strip() or k0.get("domicile") or "")
                e_dom = ttk.Entry(g, textvariable=v_dom, width=50)
                e_dom.grid(row=1, column=0, sticky="we", pady=(0, 6))
                ttk.Label(g, text="Gare d'attache (nom de la gare ou de la commune)").grid(row=2, column=0, sticky="w")
                v_gare2 = tk.StringVar(value=k0.get("gare") or v_gare.get())
                ttk.Entry(g, textvariable=v_gare2, width=50).grid(row=3, column=0, sticky="we", pady=(0, 6))
                ttk.Label(g, foreground="#555", wraplength=460, justify="left", text=(
                    "Le trajet routier le plus court est calculé par le service public de cartographie de l'IGN "
                    "(Géoplateforme) : l'adresse lui est envoyée pour ce calcul seulement. Vérifiez les lieux trouvés.")).grid(
                    row=4, column=0, sticky="w")
                l_res = ttk.Label(g, wraplength=460, justify="left", font=("", 10, "bold"))
                l_res.grid(row=5, column=0, sticky="w", pady=(8, 4))
                bb = ttk.Frame(g)
                bb.grid(row=6, column=0, sticky="we")
                b_calc = ttk.Button(bb, text="Calculer")
                b_calc.pack(side="left")
                b_util = ttk.Button(bb, text="Utiliser cette distance", state="disabled")
                b_util.pack(side="left", padx=6)
                ttk.Button(bb, text="Fermer", command=d.destroy).pack(side="right")
                res = {}

                def lancer(_e=None):
                    b_calc.config(state="disabled")
                    b_util.config(state="disabled")
                    l_res.config(text="Calcul en cours…", foreground="#555")
                    dom, gare = v_dom.get(), v_gare2.get()

                    def travail():
                        try:
                            r, err = calculer_distance(dom, gare), None
                        except OSError as ex:
                            r, err = None, str(ex)
                        except Exception as ex:                 # réponse inattendue
                            r, err = None, f"{type(ex).__name__} : {ex}"
                        self.after(0, lambda: fini(r, err))
                    threading.Thread(target=travail, daemon=True).start()

                def fini(r, err):
                    if not d.winfo_exists():
                        return
                    b_calc.config(state="normal")
                    if err:
                        l_res.config(text=f"Calcul impossible : {err}. Vous pouvez aussi saisir les km à la main.", foreground="#c00000")
                        return
                    res.update(r)
                    l_res.config(foreground="#1b7a3a", text=(
                        f"De : {r['depart']}\nÀ : {r['arrivee']}\nTrajet le plus court : {fmt_km(r['km'])} km"
                        + (f" (environ {r['minutes']} min)" if r["minutes"] else "")
                        + f", soit {fmt_km(2 * r['km'])} km aller-retour par jour travaillé."))
                    b_util.config(state="normal", text=f"Utiliser {fmt_km(r['km'])} km")

                def utiliser():
                    if not res:
                        return

                    def f(k):
                        k["aller"] = res["km"]
                        k["gare"] = v_gare2.get().strip()
                        k["domicile"] = v_dom.get().strip()
                    maj_km(f)
                    d.destroy()

                b_calc.config(command=lancer)
                b_util.config(command=utiliser)
                e_dom.focus_set()
                d.bind("<Return>", lancer)
                d.bind("<Escape>", lambda e: d.destroy())

            def detail_jours():
                d = tk.Toplevel(fen)
                d.title(f"Kilomètres par jour {v_annee.get()}")
                d.transient(fen)
                g = ttk.Frame(d, padding=10)
                g.pack(fill="both", expand=True)
                ttk.Label(g, foreground="#555", text="Double-cliquez un jour pour changer ses km ou son intitulé.").pack(anchor="w")
                t = ttk.Treeview(g, columns=("d", "s", "k", "m"), show="headings", height=22)
                for col, titre, larg in (("d", "Date", 110), ("s", "Services", 320), ("k", "Km A/R", 70), ("m", "", 90)):
                    t.heading(col, text=titre)
                    t.column(col, width=larg, anchor="e" if col == "k" else "w")
                sb = ttk.Scrollbar(g, orient="vertical", command=t.yview)
                t.configure(yscrollcommand=sb.set)
                t.pack(side="left", fill="both", expand=True)
                sb.pack(side="left", fill="y")

                def charger():
                    t.delete(*t.get_children())
                    for x in etat["k"]["detail"]:
                        svc = " + ".join(nom_imp(sv) + (f" ({sv['intitule']})" if sv.get("intitule") and sv["intitule"] not in nom_imp(sv) else "")
                                         for sv in x["services"])
                        t.insert("", "end", iid=x["date"].isoformat(), values=(
                            f"{JOURS[x['date'].weekday()][:3].capitalize()} {x['date']:%d/%m}", svc,
                            "—" if x["km"] is None else fmt_km(x["km"]), "à la main" if x["force"] else ""))

                def editer(_e=None):
                    sel = t.selection()
                    if not sel:
                        return
                    k_ = sel[0]
                    x = next(y for y in etat["k"]["detail"] if y["date"].isoformat() == k_)
                    auto = etat["k"]["parJour"]
                    dj = tk.Toplevel(d)
                    dj.title(f"{JOURS[x['date'].weekday()].capitalize()} {x['date']:%d/%m/%Y}")
                    dj.transient(d)
                    dj.grab_set()
                    gj = ttk.Frame(dj, padding=12)
                    gj.pack(fill="both", expand=True)
                    vits = []
                    for i_, sv in enumerate(x["services"]):
                        ttk.Label(gj, text=f"Intitulé de {sv.get('code') or 'ce service'} (texte sous la date) :").grid(row=2 * i_, column=0, sticky="w")
                        vi = tk.StringVar(value=sv.get("intitule") or "")
                        ttk.Entry(gj, textvariable=vi, width=40).grid(row=2 * i_ + 1, column=0, sticky="we", pady=(0, 6))
                        vits.append(vi)
                    base = 2 * len(x["services"])
                    ttk.Label(gj, text="Km aller-retour ce jour-là (vide = calcul automatique"
                                       + (f" : {fmt_km(auto)} km" if auto is not None else "") + ") :").grid(row=base, column=0, sticky="w")
                    vk = tk.StringVar(value=fmt_km(x["km"]).replace("\u202f", "") if x["force"] else "")
                    ek = ttk.Entry(gj, textvariable=vk, width=12)
                    ek.grid(row=base + 1, column=0, sticky="w")
                    ek.focus_set()

                    def ok_jour(_e=None):
                        v = vk.get().strip()
                        n = km_nombre(v) if v else None
                        if v and n is None:
                            messagebox.showwarning("Kilomètres", "Indiquez un nombre de km.", parent=dj)
                            return
                        change = False                  # intitulé corrigé : modifié dans le planning
                        for sv, vi in zip(x["services"], vits):
                            if vi.get().strip() != (sv.get("intitule") or ""):
                                sv["intitule"] = vi.get().strip()
                                change = True
                        dj.destroy()
                        if change:
                            self.tout_rafraichir()
                        if v:
                            maj_km(lambda r: r["jour"].__setitem__(k_, n))
                        else:
                            maj_km(lambda r: r["jour"].pop(k_, None))
                        charger()
                        if t.exists(k_):
                            t.selection_set(k_)
                            t.see(k_)

                    bj = ttk.Frame(gj)
                    bj.grid(row=base + 2, column=0, sticky="e", pady=(10, 0))
                    ttk.Button(bj, text="Enregistrer", command=ok_jour).pack(side="left")
                    ttk.Button(bj, text="Annuler", command=dj.destroy).pack(side="left", padx=6)
                    dj.bind("<Return>", ok_jour)
                    dj.bind("<Escape>", lambda e: dj.destroy())

                t.bind("<Double-1>", editer)
                t.bind("<Return>", editer)
                d.bind("<Escape>", lambda e: d.destroy())
                charger()

            def remplir_km(r):
                reg = reg_km()
                k = recap_km(self.pl.jours, r, choix(), reg)
                etat["k"] = k
                if fen.focus_get() is not e_gare:
                    v_gare.set(reg["gare"])
                if fen.focus_get() is not e_dom_km:
                    v_dom_km.set(reg["domicile"])
                if fen.focus_get() is not e_aller:
                    v_aller.set("" if reg["aller"] in ("", None) else fmt_km(km_nombre(reg["aller"]) or 0).replace("\u202f", ""))
                if k["parJour"] is None:
                    l_regle.config(text="Indiquez la distance entre votre domicile et votre gare d'attache : chaque jour travaillé "
                                        "compte l'aller et le retour.")
                else:
                    l_regle.config(text=f"{fmt_km(k['aller'])} km × 2 (aller-retour) = {fmt_km(k['parJour'])} km par jour travaillé."
                                   + (" Aux impôts, la distance est limitée à 40 km par trajet, sauf justification." if k["aller"] > 40 else ""))
                vide = k["parJour"] is None and not k["forces"]
                l_km.config(text="" if vide else f"{fmt_km(k['total'])} km")
                l_res_km.config(foreground="#555" if vide else "", text="Kilomètres : distance à indiquer (onglet 2)" if vide
                                else f"{fmt_km(k['total'])} km domicile – travail")
                n = r["travailles"]
                l_km_info.config(text="" if vide else f"{n} jour{'s' if n > 1 else ''} travaillé{'s' if n > 1 else ''}"
                                 + (f" × {fmt_km(k['parJour'])} km" if k["parJour"] is not None else "")
                                 + (f" · {k['forces']} jour(s) modifié(s) à la main" if k["forces"] else "")
                                 + (f" · {k['sansKm']} sans km" if k["sansKm"] else ""))
                return k

            def choix():
                return dict(lire_prefs().get("impots_codes") or {})

            def calc():
                return recap_annee(self.pl.jours, v_annee.get(), self.pl.greves, choix(), dt.date.today())

            def remplir():
                r = calc()
                etat["r"] = r
                a = v_annee.get()
                l_annee.config(text=str(a))
                l_total.config(text=f"{r['travailles']} jour{'s' if r['travailles'] > 1 else ''} travaillé{'s' if r['travailles'] > 1 else ''}")
                l_sous.config(text=(f"Du 1er janvier au {r['fin']:%d/%m/%Y}" if r["fin"] < dt.date(a, 12, 31) else f"Année {a} complète")
                              + f" · grève {r['greve']} j · dimanches {r['dimanches']} · fériés {r['feries']} · nuits {r['nuits']}"
                              + (f" · descentes de nuit {r['descentes']}" if r["descentes"] else ""))
                if r["sansCommande"]:
                    l_couv.config(foreground="#c00000", text=f"{r['sansCommande']} jour(s) sans commande dans la période : onglet « 4. Vérifier "
                                                             "et exporter » pour les lister et les chercher dans la boîte mail.")
                    l_res_complet.config(foreground="#c00000", text=f"✕ {r['sansCommande']} jour(s) sans commande (onglet 4)")
                else:
                    l_couv.config(foreground="#1b7a3a", text="Planning complet : tous les jours de la période ont une commande.")
                    l_res_complet.config(foreground="#1b7a3a", text="✔ Planning complet")
                l_verif.config(text=l_couv.cget("text"), foreground=l_couv.cget("foreground"))
                k = remplir_km(r)
                if etat.get("calc_sim"):
                    etat["calc_sim"]()
                if etat.get("rendre_paies"):
                    etat["rendre_paies"]()
                arbre.delete(*arbre.get_children())
                for i, m in enumerate(r["mois"]):
                    arbre.insert("", "end", values=(MOIS_LONG[i].capitalize(), m["travailles"], fmt_km(k["mois"][i]) if k["mois"][i] else "",
                                                    m["greve"] or "", m["repos"], m["sansCommande"] or ""))
                arbre.insert("", "end", values=("Total", r["travailles"], fmt_km(k["total"]), r["greve"], r["repos"], r["sansCommande"]),
                             tags=("total",))
                arbre.tag_configure("total", font=("", 10, "bold"))
                for w in liste.winfo_children():
                    w.destroy()
                if not r["codes"]:
                    ttk.Label(liste, text="Aucun service dans cette année.", foreground="#555").pack(anchor="w")
                for x in r["codes"]:
                    v = tk.BooleanVar(value=x["compte"])
                    det = f"{x['jours']} j · " + ("choisi par vous" if x["force"] else "avec PS / FS" if x["avecHoraires"] else "sans PS / FS")
                    nom_c = noms_impots().get(x["code"]) or x["nom"]
                    nom = x["code"] + (f" · {nom_c}" if nom_c and nom_c.upper() != x["code"] else "")
                    f = ttk.Frame(liste)
                    f.pack(fill="x")
                    ttk.Checkbutton(f, text=f"{nom}  ({det})", variable=v,
                                    command=lambda x=x, v=v: regler(x["code"], v.get())).pack(side="left")
                    ttk.Button(f, text="Renommer", command=lambda x=x: renommer(x)).pack(side="right")
                    if x["force"]:
                        ttk.Button(f, text="Par défaut", command=lambda x=x: regler(x["code"], None)).pack(side="right")

            def noms_impots():
                return dict(lire_prefs().get("impots_noms") or {})

            def nom_imp(sv):
                return noms_impots().get(str(sv.get("code") or "").upper()) or nom_affiche(sv)

            def renommer(x):
                v = simpledialog.askstring("Renommer le code", f"Nom du code {x['code']} dans Impôts (vide = nom d'origine « {x['nom']} ») :\n"
                                           "Le planning et codes.txt ne changent pas.", parent=fen,
                                           initialvalue=noms_impots().get(x["code"], ""))
                if v is None:
                    return
                n = noms_impots()
                if v.strip():
                    n[x["code"]] = v.strip()
                else:
                    n.pop(x["code"], None)
                ecrire_pref("impots_noms", n)
                remplir()

            def regler(code, valeur):
                ch = choix()
                if valeur is None:
                    ch.pop(code, None)
                else:
                    ch[code] = bool(valeur)
                ecrire_pref("impots_codes", ch)
                remplir()

            def changer(n):
                v_annee.set(v_annee.get() + n)
                ecrire_pref("impots_annee", v_annee.get())
                remplir()

            def texte():
                r, a = etat["r"], v_annee.get()
                l = [f"Jours travaillés {a} : {r['travailles']}" + (f" (au {r['fin']:%d/%m/%Y})" if r["fin"] < dt.date(a, 12, 31) else "")]
                l += [f"  {MOIS_LONG[i].capitalize()} : {m['travailles']}" + (f" (grève : {m['greve']})" if m["greve"] else "")
                      for i, m in enumerate(r["mois"])]
                l.append(f"Grève : {r['greve']} j · repos et congés : {r['repos']} j · descentes de nuit : {r['descentes']} j · "
                         f"sans commande : {r['sansCommande']} j")
                l.append(f"Dont dimanches : {r['dimanches']} · fériés : {r['feries']} · nuits : {r['nuits']}")
                l.append("Codes comptés : " + (", ".join(f"{x['code']} ({x['jours']})" for x in r["codes"] if x["compte"]) or "aucun"))
                k, reg = etat["k"], reg_km()
                if k["parJour"] is not None or k["forces"]:
                    l.append(f"Kilomètres domicile – travail {a} : {fmt_km(k['total'])} km")
                    if k["parJour"] is not None:
                        l.append(f"  Domicile → gare d'attache{' (' + reg['gare'] + ')' if reg['gare'] else ''} : {fmt_km(k['aller'])} km, "
                                 f"soit {fmt_km(k['parJour'])} km aller-retour par jour travaillé")
                    l += [f"  {MOIS_LONG[i].capitalize()} : {fmt_km(x)} km" for i, x in enumerate(k["mois"]) if x]
                    if k["forces"]:
                        l.append(f"  Jours aux km modifiés à la main : {k['forces']}")
                return "\n".join(l)

            def copier():
                self.clipboard_clear()
                self.clipboard_append(texte())
                self.statut.config(text="Résumé des jours travaillés copié.")

            def pdf_comptable():
                """Rapport PDF propre pour le comptable : synthèse, frais réels, comparaison, trajets, mois, détail des jours, méthode."""
                a, r, k = v_annee.get(), etat["r"], etat["k"]
                o = dict(lire_prefs().get("impots_sim") or {})
                plafonner = o.get("plafonner") is not False
                kmr = km_retenus(k, plafonner)
                nb = o.get("nbRepas") or r["travailles"]
                x = simuler_frais_reels(dict(o, km=kmr, nbRepas=nb)) if _nombre(str(o.get("salaire") or "").replace(" ", "")) > 0 else None
                ch = filedialog.asksaveasfilename(parent=fen, title="Enregistrer le PDF pour le comptable",
                                                  initialfile=f"Frais professionnels {a}.pdf", defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
                if not ch:
                    return
                B = rapport_impots(self.pl.jours, r, k, {"annee": a, "agent": nom_agent(self.pl.agent), "edition": dt.date.today(),
                                                         "version": version_appli(), "km": reg_km(), "sim": dict(o, cv=o.get("cv") or 5), "x": x,
                                                         "kmRetenus": kmr, "plafonner": plafonner, "nbRepas": nb, "noms": noms_impots(),
                                                         "paies": resume_paies(lire_prefs().get("impots_paies"), a)})
                try:
                    dessiner_rapport(B, f"Planning Commandes — Frais professionnels {a}", ch)
                except OSError as ex:
                    messagebox.showerror("PDF pour le comptable", f"PDF impossible : {ex}", parent=fen)
                    return
                self.statut.config(text=f"PDF pour le comptable enregistré : {ch}")
                if messagebox.askyesno("PDF pour le comptable", "PDF enregistré. L'ouvrir maintenant ?", parent=fen):
                    try:
                        if sys.platform.startswith("win"):
                            os.startfile(ch)
                        else:
                            import subprocess
                            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", ch])
                    except Exception:
                        pass

            def csv_jours():
                a, r = v_annee.get(), etat["r"]
                ch = filedialog.asksaveasfilename(parent=fen, title="Exporter les jours", initialfile=f"Jours travaillés et km {a}.csv",
                                                  defaultextension=".csv", filetypes=[("CSV", "*.csv")])
                if not ch:
                    return
                comptes = set(r["dates"])
                par_date = {x["date"]: x for x in etat["k"]["detail"]}
                lignes = ["Date;Jour;Services;Compté;Km aller-retour;Remarque"]
                d = dt.date(a, 1, 1)
                while d <= r["fin"]:
                    sv = self.pl.jours.get(d) or []
                    txt = " + ".join(nom_imp(x) + (f" {horaire_court(x)}" if horaire_court(x) else "") + (f" ({x['intitule']})" if x.get("intitule") else "")
                                     for x in sv).replace(";", ",")
                    x = par_date.get(d)
                    km = "" if not x or x["km"] is None else fmt_km(x["km"]).replace("\u202f", "")
                    lieu = "à la main" if x and x["force"] else ""
                    lignes.append(f"{d:%d/%m/%Y};{JOURS[d.weekday()].capitalize()};{txt}{' (grève)' if d in self.pl.greves else ''};"
                                  f"{'oui' if d in comptes else 'non'};{km};{lieu}")
                    d += dt.timedelta(days=1)
                with open(ch, "w", encoding="utf-8-sig", newline="") as f:
                    f.write("\r\n".join(lignes))
                self.statut.config(text=f"Jours exportés : {ch}")

            def simulation():
                """Frais réels ou abattement de 10 % ? Mêmes champs et même calcul que la page Impôts du téléphone."""
                hp = ttk.Frame(t_sim)
                hp.pack(fill="x")
                ttk.Label(hp, foreground="#555", wraplength=560, justify="left", text=(
                    "Compare l'abattement automatique de 10 % et la déduction des frais réels, avec les jours travaillés (onglet 1) "
                    "et les kilomètres (onglet 2). Montants de la fiche de paie de décembre (cumuls de l'année).")).pack(anchor="w")
                bp = ttk.Frame(hp)
                bp.pack(anchor="w", pady=(6, 0))
                l_paie = ttk.Label(hp, foreground="#555", wraplength=560, justify="left")
                l_paie.pack(anchor="w", pady=(4, 8))
                g = ttk.Frame(t_sim)
                g.pack(fill="both", expand=True)
                o = dict(lire_prefs().get("impots_sim") or {})
                champs = [("salaire", "Salaire net imposable de l'année (€)"), ("allocations", "Allocations exonérées à ajouter (€)"),
                          ("parts", "Parts du foyer fiscal (1 = seul, 2 = couple…)"), ("prixRepas", "Prix moyen d'un repas au travail (€, vide = aucun)"),
                          ("nbRepas", "Nombre de repas (vide = jours travaillés)"), ("autres", "Autres frais justifiés (€ : péages, parking…)")]
                vars_ = {}
                for i, (cle, texte) in enumerate(champs, start=1):
                    ttk.Label(g, text=texte).grid(row=i, column=0, sticky="w", pady=1)
                    vars_[cle] = tk.StringVar(value=str(o.get(cle) or ""))
                    e = ttk.Entry(g, textvariable=vars_[cle], width=14)
                    e.grid(row=i, column=1, sticky="w", padx=(8, 0), pady=1)
                    e.bind("<FocusOut>", lambda ev: calculer())
                    e.bind("<Return>", lambda ev: calculer())
                n = len(champs) + 1
                ttk.Label(g, text="Puissance de la voiture").grid(row=n, column=0, sticky="w", pady=1)
                noms_cv = ["3 CV et moins", "4 CV", "5 CV", "6 CV", "7 CV et plus"]
                v_cv = tk.StringVar(value=noms_cv[min(4, max(0, int(o.get("cv") or 5) - 3))])
                cb = ttk.Combobox(g, textvariable=v_cv, values=noms_cv, state="readonly", width=14)
                cb.grid(row=n, column=1, sticky="w", padx=(8, 0))
                cb.bind("<<ComboboxSelected>>", lambda ev: calculer())
                v_elec = tk.BooleanVar(value=bool(o.get("electrique")))
                v_plaf = tk.BooleanVar(value=o.get("plafonner") is not False)
                ttk.Checkbutton(g, text="Voiture 100 % électrique (barème + 20 %)", variable=v_elec, command=lambda: calculer()).grid(
                    row=n + 1, column=0, columnspan=2, sticky="w", pady=(4, 0))
                ttk.Checkbutton(g, text="Limiter à 40 km par trajet aller (règle des impôts, sauf justification)", variable=v_plaf,
                                command=lambda: calculer()).grid(row=n + 2, column=0, columnspan=2, sticky="w")
                l_verdict = ttk.Label(g, font=("", 12, "bold"), wraplength=560, justify="left")
                l_verdict.grid(row=n + 3, column=0, columnspan=2, sticky="w", pady=(10, 4))
                t = ttk.Treeview(g, columns=("a", "b"), show="", height=11)
                t.column("a", width=420)
                t.column("b", width=120, anchor="e")
                t.grid(row=n + 4, column=0, columnspan=2, sticky="w")
                l_note = ttk.Label(g, foreground="#555", wraplength=560, justify="left")
                l_note.grid(row=n + 5, column=0, columnspan=2, sticky="w", pady=(8, 0))

                def calculer():
                    o2 = {cle: v.get().strip() for cle, v in vars_.items()}
                    o2.update(cv=noms_cv.index(v_cv.get()) + 3, electrique=v_elec.get(), plafonner=v_plaf.get())
                    ecrire_pref("impots_sim", o2)
                    t.delete(*t.get_children())
                    try:
                        sal = float(o2["salaire"].replace(",", ".").replace(" ", "") or 0)
                    except ValueError:
                        sal = 0
                    if sal <= 0:
                        l_verdict.config(text="Indiquez le salaire net imposable de l'année pour lancer la simulation.", foreground="#555")
                        l_note.config(text="")
                        l_res_sim.config(foreground="#555", text="Frais réels ou 10 % : salaire à indiquer (onglet 3)")
                        return
                    r, k = etat["r"], etat["k"]
                    km = km_retenus(k, o2["plafonner"])
                    nb = o2["nbRepas"] if o2["nbRepas"] else r["travailles"]
                    x = simuler_frais_reels(dict(o2, km=km, nbRepas=nb, salaire=str(sal)))
                    eur = lambda v: fmt_km(v) + " €"
                    if x["avantageux"]:
                        l_verdict.config(foreground="#1b7a3a", text=f"Frais réels plus avantageux : environ {eur(x['gain'])} d'impôt en moins.")
                    elif x["imposableReel"] == x["imposableForfait"]:
                        l_verdict.config(foreground="#555", text="Égalité : les deux reviennent au même.")
                    else:
                        l_verdict.config(foreground="#c00000", text=f"L'abattement de 10 % reste plus avantageux ({eur(-x['gain'])} d'impôt en moins qu'aux frais réels).")
                    l_res_sim.config(foreground=l_verdict.cget("foreground"), text=("✔ " if x["avantageux"] else "") + l_verdict.cget("text"))
                    try:
                        parts = float(str(o2["parts"] or 1).replace(",", "."))
                    except ValueError:
                        parts = 1
                    for a_, b_ in ((f"Abattement automatique de 10 %", eur(x["abattement"])),
                                   (f"Trajets : {fmt_km(km)} km, {v_cv.get()}" + (", électrique" if v_elec.get() else ""), eur(x["fraisKm"])),
                                   (f"Repas : {nb} × (prix − 5,45 €)", eur(x["fraisRepas"])),
                                   ("Autres frais", eur(x["autres"])),
                                   ("Frais réels déductibles", eur(x["frais"])),
                                   ("Allocations exonérées ajoutées au revenu", eur(x["allocations"])),
                                   ("Les frais réels doivent dépasser", eur(x["seuil"])),
                                   ("Revenu imposable avec l'abattement", eur(x["imposableForfait"])),
                                   ("Revenu imposable aux frais réels", eur(x["imposableReel"])),
                                   (f"Impôt estimé avec l'abattement ({fmt_km(parts) if parts == int(parts) else str(parts).replace('.', ',')} part(s))", eur(x["impotForfait"])),
                                   ("Impôt estimé aux frais réels", eur(x["impotReel"]))):
                        t.insert("", "end", values=(a_, b_))
                    l_note.config(text=f"Estimation avec les barèmes officiels des revenus {x['revenus']} (les plus récents), sans décote, "
                                       f"réductions ni crédits d'impôt ; tranche marginale {round(x['tmi'] * 100)} %. Pour déclarer : total des "
                                       "frais réels dans la case des frais réels, allocations ajoutées au salaire ; gardez les justificatifs "
                                       "3 ans. Le simulateur d'impots.gouv.fr fait foi.")
                etat["calc_sim"] = calculer

                def rendre_paies():
                    fp = resume_paies(lire_prefs().get("impots_paies"), v_annee.get())
                    b_oublier.state(["!disabled"] if fp else ["disabled"])
                    if not fp:
                        l_paie.config(text="La fiche de décembre remplit le salaire net imposable (cumul de l'année) et les allocations exonérées. "
                                           "Seuls les montants sont gardés, jamais le nom ni le matricule.")
                        return
                    a = v_annee.get()
                    t_ = (f"Fiche{'s' if fp['n'] > 1 else ''} de paie {a} lue{'s' if fp['n'] > 1 else ''} ("
                          + ", ".join(MOIS_LONG[l[0] - 1] for l in fp["lignes"]) + ") : "
                          + (f"net imposable {eur2_pdf(fp['salaire'])} (cumul à fin {MOIS_LONG[fp['dernier'] - 1]})" if fp["salaire"] is not None
                             else "cumul net imposable introuvable")
                          + f", allocations exonérées {eur2_pdf(fp['allocations'])}"
                          + (f" ({', '.join(fp['libelles']).lower()})" if fp["libelles"] else "") + ".")
                    if not fp["complet"]:
                        t_ += " Ajoutez la fiche de décembre pour le cumul de toute l'année."
                    elif fp["n"] < 12 and fp["libelles"]:
                        t_ += (f" Les allocations ne figurent que sur la fiche de leur mois : ajoutez les autres fiches de l'année "
                               f"({12 - fp['n']} manquante{'s' if 12 - fp['n'] > 1 else ''}) pour le total exact.")
                    l_paie.config(text=t_)

                def lire_paies():
                    chemins = filedialog.askopenfilenames(parent=fen, title="Fiches de paie (PDF)", filetypes=[("PDF", "*.pdf")])
                    if not chemins:
                        return
                    paies = dict(lire_prefs().get("impots_paies") or {})
                    erreurs, lues = [], []
                    textes_err = {"sans_texte": "PDF sans texte (photo ou scan) : indiquez les montants à la main",
                                  "pas_fiche": "ce n'est pas une fiche de paie", "sans_periode": "mois de la fiche introuvable"}
                    for ch in chemins:
                        try:
                            f = lire_fiche_paie_pdf(ch)
                        except Exception as ex:
                            erreurs.append(f"{os.path.basename(ch)} : {ex}")
                            continue
                        if f.get("erreur"):
                            erreurs.append(f"{os.path.basename(ch)} : {textes_err.get(f['erreur'], f['erreur'])}")
                            continue
                        paies[f"{f['annee']}-{f['mois']:02d}"] = fiche_paie_a_garder(f)
                        lues.append(f)
                    ecrire_pref("impots_paies", paies)
                    a = v_annee.get()
                    fp = resume_paies(paies, a)
                    if lues and fp:
                        if fp["salaire"] is not None:
                            vars_["salaire"].set(f"{fp['salaire']:.2f}".replace(".", ","))
                        vars_["allocations"].set(f"{fp['allocations']:.2f}".replace(".", ","))
                        calculer()
                    rendre_paies()
                    autres = sorted({f["annee"] for f in lues if f["annee"] != a})
                    msg = [f"{len(lues)} fiche(s) de paie lue(s)." if lues else "",
                           f"Autre année ({', '.join(map(str, autres))}) : gardée, utilisée quand cette année est choisie." if autres else "",
                           "\n".join(erreurs)]
                    msg = "\n".join(m for m in msg if m)
                    (messagebox.showwarning if erreurs else messagebox.showinfo)("Fiches de paie", msg, parent=fen)

                def oublier_paies():
                    a = v_annee.get()
                    paies = {c: p for c, p in (lire_prefs().get("impots_paies") or {}).items() if p.get("annee") != a}
                    ecrire_pref("impots_paies", paies)
                    rendre_paies()
                ttk.Button(bp, text="Lire une fiche de paie (PDF)…", command=lire_paies).pack(side="left")
                b_oublier = ttk.Button(bp, text="Oublier les fiches de l'année", command=oublier_paies)
                b_oublier.pack(side="left", padx=6)
                etat["rendre_paies"] = rendre_paies
                rendre_paies()

            ttk.Label(t_outils, text="Planning de l'année complet ?", font=("", 10, "bold")).pack(anchor="w")
            l_verif.pack(anchor="w", pady=(2, 4))
            ttk.Button(t_outils, text="Vérifier que l'année est complète…",
                       command=lambda: self.fenetre_manquantes(v_annee.get(), apres=lambda: fen.winfo_exists() and remplir())).pack(anchor="w")
            ttk.Label(t_outils, text="Exporter", font=("", 10, "bold")).pack(anchor="w", pady=(14, 2))
            bo = ttk.Frame(t_outils)
            bo.pack(anchor="w")
            ttk.Button(bo, text="PDF pour le comptable…", command=lambda: pdf_comptable()).pack(side="left", padx=(0, 6))
            ttk.Button(bo, text="Copier le résumé", command=copier).pack(side="left")
            ttk.Button(bo, text="Exporter les jours (CSV)…", command=csv_jours).pack(side="left", padx=6)
            simulation()
            b = ttk.Frame(c, padding=(0, 10, 0, 0))
            b.pack(fill="x")
            ttk.Button(b, text="Fermer", command=fen.destroy).pack(side="right")
            ttk.Label(t_outils, foreground="#555", wraplength=660, justify="left", text=(
                "Base pour les frais réels (trajets domicile – travail) : à vérifier avant la déclaration. Aux impôts, la distance "
                "retenue est limitée à 40 km par trajet aller, sauf circonstances particulières à justifier.")).pack(anchor="w", pady=(6, 0))
            fen.bind("<Escape>", lambda e: fen.destroy())
            remplir()

        # ---- statistiques par lieu ------------------------------------------------
        def fenetre_deplacements(self):
            """Relevé de déplacements du mois : jours cochés (par lieu ou un par un), lieux (ville, département, km, temps de
            trajet), réglages, page HTML avec le favori qui remplit le site. Même calcul que la page du téléphone."""
            fen = tk.Toplevel(self)
            fen.title("Relevé de déplacements")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)

            def reg():
                return dict(lire_prefs().get("deplacements") or {})

            def maj(f):
                o = json.loads(json.dumps(reg()))
                f(o)
                ecrire_pref("deplacements", o)
                remplir()

            def mois_courant():
                m = reg().get("mois") or ""
                if re.fullmatch(r"\d{4}-\d{2}", m):
                    return int(m[:4]), int(m[5:7])
                d = dt.date.today().replace(day=1) - dt.timedelta(days=1)
                return d.year, d.month

            def lignes():
                a, m = mois_courant()
                return deplacements_mois(self.pl.jours, a, m, reg(), self.pl.greves, dict(lire_prefs().get("impots_codes") or {}))
            h = ttk.Frame(c)
            h.pack(fill="x")
            ttk.Button(h, text="<", width=3, command=lambda: changer(-1)).pack(side="left")
            l_mois = ttk.Label(h, font=("", 13, "bold"), width=16, anchor="center")
            l_mois.pack(side="left", padx=6)
            ttk.Button(h, text=">", width=3, command=lambda: changer(1)).pack(side="left")
            l_total = ttk.Label(c, font=("", 16, "bold"))
            l_total.pack(anchor="w", pady=(10, 0))
            l_info = ttk.Label(c, wraplength=900)
            l_info.pack(anchor="w")
            l_etat = ttk.Label(c)
            l_etat.pack(anchor="w", pady=(0, 8))
            corps = ttk.Frame(c)
            corps.pack(fill="both", expand=True)
            gj = ttk.LabelFrame(corps, text=" Jours du mois ", padding=8)
            gj.grid(row=0, column=0, sticky="nsew")
            corps.rowconfigure(0, weight=1)
            ttk.Label(gj, foreground="#555", wraplength=380, justify="left",
                      text="Préremplis d'après la commande (jour avec un trajet AUTO, TC… = coché, heures de la commande). "
                           "Double-cliquez un jour (ou Espace) pour le cocher / décocher.").pack(anchor="w")
            a_jours = ttk.Treeview(gj, columns=("c", "j", "h", "t", "l"), show="headings", height=18, selectmode="browse")
            for col, t, w in (("c", "Décl.", 45), ("j", "Jour", 85), ("h", "Service", 100), ("t", "Trajet (commande)", 150), ("l", "Lieu → ville", 210)):
                a_jours.heading(col, text=t)
                a_jours.column(col, width=w, anchor="center" if col == "c" else "w")
            sj = ttk.Scrollbar(gj, orient="vertical", command=a_jours.yview)
            a_jours.configure(yscrollcommand=sj.set)
            a_jours.pack(side="left", fill="y", pady=(6, 0))
            sj.pack(side="left", fill="y", pady=(6, 0))
            corps.columnconfigure(0, weight=1)
            l_param = ttk.Label(c, foreground="#555", wraplength=900, justify="left")
            bb = ttk.Frame(c)
            bb.pack(fill="x", pady=(10, 0))
            ttk.Button(bb, text="Paramètres du relevé…", command=lambda: self.fenetre_param_deplacements(apres=remplir)).pack(side="left")
            ttk.Button(bb, text="Préparer la page du site (HTML)…", command=lambda: preparer()).pack(side="left", padx=6)
            b_dec = ttk.Button(bb, text="Marquer le mois comme déclaré", command=lambda: declarer())
            b_dec.pack(side="left", padx=6)
            ttk.Button(bb, text="Fermer", command=fen.destroy).pack(side="right")
            l_param.pack(anchor="w", pady=(6, 0))
            ttk.Label(c, foreground="#555", wraplength=900, justify="left", text=(
                "Lieux, domicile, transport et motif : bouton « Paramètres du relevé… ». Ouvrez la page sur le PC où vous allez sur le site des relevés : elle contient le favori qui remplit les fiches une par "
                "une. Il ne valide et n'envoie jamais le relevé.")).pack(anchor="w", pady=(6, 0))
            etat = {"L": [], "lieux": []}

            def hm(m):
                return f"{(m // 60) % 24:02d}:{m % 60:02d}"

            def remplir():
                if not fen.winfo_exists():
                    return
                a, m = mois_courant()
                r = reg()
                L = etat["L"] = lignes()
                l_mois.config(text=f"{MOIS_LONG[m - 1].capitalize()} {a}")
                n = sum(1 for x in L if x["coche"])
                l_total.config(text=f"{n} déplacement{'s' if n > 1 else ''} à déclarer")
                don = donnees_releve(L, r)
                pb = don["manques"] if n else []
                l_info.config(text=f"{len(L)} jour{'s' if len(L) > 1 else ''} travaillé{'s' if len(L) > 1 else ''} dans le mois"
                              + (f" · à compléter : {', '.join(pb)}" if pb else ""), foreground="#c00000" if pb else "")
                dec = (r.get("declares") or {}).get(f"{a}-{m:02d}")
                l_etat.config(text=f"Relevé déclaré le {dt.date.fromisoformat(dec).strftime('%d/%m/%Y')}" if dec else "Pas encore déclaré",
                              foreground="#1b7f3b" if dec else "#555")
                b_dec.config(text="Annuler « déclaré »" if dec else "Marquer le mois comme déclaré")
                sel = a_jours.selection()
                a_jours.delete(*a_jours.get_children())
                for x in L:
                    j = dt.date.fromisoformat(x["date"])
                    a_jours.insert("", "end", iid=x["date"], values=(
                        "oui" if x["coche"] else "", f"{JOURS_COURTS_PC[j.weekday()]} {j:%d/%m}",
                        f"{hm(x['debut'])}–{hm(x['fin'] % 1440)}" + (" (+1)" if x["fin"] >= 1440 else ""),
                        f"{hm(x['departAller'] % 1440)}–{hm(x['arriveeAller'] % 1440)} / {hm(x['departRetour'] % 1440)}–{hm(x['arriveeRetour'] % 1440)}"
                        if x["trajet"] else "aucun",
                        f"{x['code']} → {x['ville']}"))
                if sel and a_jours.exists(sel[0]):
                    a_jours.selection_set(sel[0])
                l_param.config(text="Paramètres : " + resume_param_deplacements(r, self.pl.jours, a, m, self.pl.greves,
                                                                               dict(lire_prefs().get("impots_codes") or {})))

            def changer(n):
                a, m = mois_courant()
                d = dt.date(a, m, 1)
                k = (d.year * 12 + d.month - 1) + n
                maj(lambda o: o.__setitem__("mois", f"{k // 12}-{k % 12 + 1:02d}"))

            def basculer_jour(_e=None):
                s = a_jours.selection()
                if not s:
                    return
                x = next(x for x in etat["L"] if x["date"] == s[0])
                maj(lambda o: o.setdefault("jours", {}).__setitem__(x["date"], not x["coche"]))
            a_jours.bind("<Double-1>", basculer_jour)
            a_jours.bind("<space>", basculer_jour)

            def declarer():
                a, m = mois_courant()
                k = f"{a}-{m:02d}"

                def f(o):
                    dd = o.setdefault("declares", {})
                    if dd.get(k):
                        dd.pop(k)
                    else:
                        dd[k] = dt.date.today().isoformat()
                maj(f)

            def preparer():
                a, m = mois_courant()
                don = donnees_releve(lignes(), reg())
                if not don["lignes"]:
                    messagebox.showinfo("Relevé de déplacements", "Aucun jour coché pour ce mois.", parent=fen)
                    return
                ch = filedialog.asksaveasfilename(parent=fen, title="Enregistrer la page du relevé",
                                                  initialfile=f"Relevé déplacements {MOIS_LONG[m - 1]} {a}.html",
                                                  defaultextension=".html", filetypes=[("Page web", "*.html")])
                if not ch:
                    return
                try:
                    html_ = page_releve(don, a, m, script_releve(), version_appli())
                    with open(ch, "w", encoding="utf-8") as f:
                        f.write(html_)
                except OSError as ex:
                    messagebox.showerror("Relevé de déplacements", f"Page impossible : {ex}", parent=fen)
                    return
                msg = f"Page enregistrée : {len(don['lignes'])} déplacement(s)."
                if don["manques"]:
                    msg += "\n\nÀ compléter d'abord : " + ", ".join(don["manques"]) + "."
                self.statut.config(text=f"Page du relevé enregistrée : {ch}")
                (messagebox.showwarning if don["manques"] else messagebox.showinfo)("Relevé de déplacements", msg, parent=fen)
            remplir()

        def fenetre_param_deplacements(self, apres=None):
            """Paramètres du relevé de déplacements : lieux (commandes des 12 mois jusqu'au mois choisi), domicile,
            transport, motif, précision. Même contenu que l'écran « Paramètres du relevé » du téléphone."""
            if getattr(self, "_fen_param_dep", None) is not None and self._fen_param_dep.winfo_exists():
                self._fen_param_dep.lift()
                return
            fen = tk.Toplevel(self)
            self._fen_param_dep = fen
            fen.title("Paramètres du relevé de déplacements")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)

            def reg():
                return dict(lire_prefs().get("deplacements") or {})

            def maj(f):
                o = json.loads(json.dumps(reg()))
                f(o)
                ecrire_pref("deplacements", o)
                remplir()
                if apres:
                    try:
                        apres()
                    except tk.TclError:
                        pass

            def mois_courant():
                m = reg().get("mois") or ""
                if re.fullmatch(r"\d{4}-\d{2}", m):
                    return int(m[:4]), int(m[5:7])
                d = dt.date.today().replace(day=1) - dt.timedelta(days=1)
                return d.year, d.month

            def lignes():
                a, m = mois_courant()
                return lignes_periode_deplacements(self.pl.jours, a, m, reg(), self.pl.greves, dict(lire_prefs().get("impots_codes") or {}))
            etat = {"L": [], "lieux": []}
            gl = ttk.LabelFrame(c, text=" Lieux (commandes des 12 derniers mois) ", padding=8)
            gl.pack(fill="both", expand=True)
            ttk.Label(gl, foreground="#555", wraplength=480, justify="left", text=(
                "Ville (tirée de la commande), département et distance depuis le domicile (un aller). « Dépl. » : selon la "
                "commande (jours avec trajet), toujours ou jamais. Le temps de trajet ne sert que si la commande n'en donne pas.")).pack(anchor="w")
            a_lieux = ttk.Treeview(gl, columns=("n", "j", "d", "v", "p", "k", "m"), show="headings", height=14, selectmode="browse")
            for col, t, w in (("n", "Lieu (commande)", 150), ("j", "Jours", 45), ("d", "Dépl.", 65), ("v", "Ville", 110), ("p", "Dépt", 45),
                              ("k", "Km", 50), ("m", "Min", 40)):
                a_lieux.heading(col, text=t)
                a_lieux.column(col, width=w, anchor="w" if col in ("n", "v") else "center")
            a_lieux.pack(anchor="w", pady=(6, 4))
            bl = ttk.Frame(gl)
            bl.pack(anchor="w")
            ttk.Button(bl, text="Déplacement : commande / toujours / jamais", command=lambda: basculer_lieu()).pack(side="left")
            ttk.Button(bl, text="Modifier le lieu…", command=lambda: modifier_lieu()).pack(side="left", padx=6)
            b_tout = ttk.Button(bl, text="Calculer tous les lieux", command=lambda: tout_calculer())
            b_tout.pack(side="left")
            gr = ttk.LabelFrame(c, text=" Domicile, transport et fiche du site ", padding=8)
            gr.pack(fill="x", pady=(10, 0))
            R = RELEVE
            v_dom, v_dpt = tk.StringVar(), tk.StringVar()
            v_mode, v_cv, v_motif, v_prec = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()
            ttk.Label(gr, text="Ville de domicile").grid(row=0, column=0, sticky="w")
            e_dom = ttk.Entry(gr, textvariable=v_dom, width=24)
            e_dom.grid(row=0, column=1, sticky="w", padx=4, pady=2)
            ttk.Label(gr, text="Département").grid(row=0, column=2, sticky="w", padx=(8, 0))
            e_dpt = ttk.Entry(gr, textvariable=v_dpt, width=5)
            e_dpt.grid(row=0, column=3, sticky="w", padx=4)
            listes = (("Mode de transport", v_mode, "modes", "mode", "5"), ("Véhicule personnel", v_cv, "puissances", "cv", "1"),
                      ("Motif", v_motif, "motifs", "motif", "TENUE_DE_POSTE"))
            for i, (t, v, cle, _k, _d) in enumerate(listes):
                ttk.Label(gr, text=t).grid(row=1 + i, column=0, sticky="w")
                cb = ttk.Combobox(gr, textvariable=v, state="readonly", width=26, values=[x[1] for x in R.get(cle) or []])
                cb.grid(row=1 + i, column=1, columnspan=3, sticky="w", padx=4, pady=2)
                cb.bind("<<ComboboxSelected>>", lambda _e, cle=cle, k=_k, v=v: maj(lambda o: o.__setitem__(
                    k, next((x[0] for x in R.get(cle) or [] if x[1] == v.get()), ""))))
            ttk.Label(gr, text="Précision").grid(row=4, column=0, sticky="w")
            cbp = ttk.Combobox(gr, textvariable=v_prec, state="readonly", width=26, values=["Intitulé ou code de la commande", "Rien"])
            cbp.grid(row=4, column=1, columnspan=3, sticky="w", padx=4, pady=2)
            cbp.bind("<<ComboboxSelected>>", lambda _e: maj(lambda o: o.__setitem__("precision", "vide" if v_prec.get() == "Rien" else "intitule")))
            for e, k, v in ((e_dom, "domicile", v_dom), (e_dpt, "dept", v_dpt)):
                e.bind("<FocusOut>", lambda _e, k=k, v=v: maj(lambda o: o.__setitem__(k, v.get().strip())) if v.get().strip() != (reg().get(k) or "") else None)
                e.bind("<Return>", lambda _e, k=k, v=v: maj(lambda o: o.__setitem__(k, v.get().strip())))
            ttk.Button(c, text="Fermer", command=fen.destroy).pack(anchor="e", pady=(10, 0))

            def remplir():
                if not fen.winfo_exists():
                    return
                r = reg()
                etat["L"] = lignes()
                sl = a_lieux.selection()
                a_lieux.delete(*a_lieux.get_children())
                etat["lieux"] = lieux_deplacements(etat["L"])
                for x in etat["lieux"]:
                    rl = (r.get("lieux") or {}).get(x["cle"]) or {}
                    dep_ = rl.get("dep")
                    a_lieux.insert("", "end", iid=x["cle"], values=(x["nom"], x["jours"], "oui" if dep_ is True else "non" if dep_ is False else
                                                                     f"cde {x['trajets']}/{x['jours']}", x["ville"],
                                                                     x["dept"], str(x["km"] or "").replace(".", ","), x["min"] or ""))
                if sl and a_lieux.exists(sl[0]):
                    a_lieux.selection_set(sl[0])
                for v, cle, k, d in ((v_mode, "modes", "mode", "5"), (v_cv, "puissances", "cv", "1"), (v_motif, "motifs", "motif", "TENUE_DE_POSTE")):
                    v.set(next((x[1] for x in R.get(cle) or [] if x[0] == str(r.get(k) or d)), ""))
                v_prec.set("Rien" if r.get("precision") == "vide" else "Intitulé ou code de la commande")
                if fen.focus_get() is not e_dom:
                    v_dom.set(r.get("domicile") or "")
                if fen.focus_get() is not e_dpt:
                    v_dpt.set(r.get("dept") or "")

            def basculer_lieu():
                s = a_lieux.selection()
                if not s:
                    messagebox.showinfo("Lieux", "Choisissez d'abord un lieu dans la liste.", parent=fen)
                    return
                k = s[0]

                def f(o):
                    e = o.setdefault("lieux", {}).setdefault(k, {})
                    if "dep" not in e:
                        e["dep"] = True
                    elif e["dep"] is True:
                        e["dep"] = False
                    else:
                        e.pop("dep")
                    for x in etat["L"]:
                        if x["cle"] == k:
                            (o.get("jours") or {}).pop(x["date"], None)
                maj(f)

            def modifier_lieu(_e=None):
                s = a_lieux.selection()
                if not s:
                    messagebox.showinfo("Lieux", "Choisissez d'abord un lieu dans la liste.", parent=fen)
                    return
                k = s[0]
                x = next(x for x in etat["lieux"] if x["cle"] == k)
                rl = (reg().get("lieux") or {}).get(k) or {}
                d = tk.Toplevel(fen)
                d.title("Lieu : " + x["nom"])
                d.transient(fen)
                d.grab_set()
                g = ttk.Frame(d, padding=12)
                g.pack(fill="both", expand=True)
                vv = {c_: tk.StringVar(value=str(rl.get(c_, "")).replace(".", ",")) for c_ in ("ville", "dept", "km", "min")}
                if not rl.get("ville"):
                    vv["ville"].set("")
                for i, (c_, t) in enumerate((("ville", f"Ville à déclarer (vide = « {x['ville']} »)"), ("dept", "Département"),
                                             ("km", "Distance depuis le domicile (km, un aller)"), ("min", "Temps de trajet (minutes, si la commande n'en donne pas)"))):
                    ttk.Label(g, text=t).grid(row=i, column=0, sticky="w", pady=2)
                    ttk.Entry(g, textvariable=vv[c_], width=24).grid(row=i, column=1, sticky="w", padx=6)
                l_res = ttk.Label(g, foreground="#555", wraplength=420, justify="left")
                l_res.grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))
                bt = ttk.Frame(g)
                bt.grid(row=5, column=0, columnspan=2, sticky="we", pady=(10, 0))

                def calculer():
                    dom = (reg().get("domicile") or "").strip()
                    if not dom:
                        l_res.config(text="Indiquez d'abord la ville de domicile (Réglages du relevé).", foreground="#c00000")
                        return
                    b_calc.config(state="disabled")
                    l_res.config(text="Calcul en cours…", foreground="#555")
                    cible = vv["ville"].get().strip() or x["ville"]
                    import threading

                    def travail():
                        try:
                            r_, err = calculer_distance(dom, cible), None
                        except OSError as ex:
                            r_, err = None, str(ex)
                        except Exception as ex:
                            r_, err = None, f"{type(ex).__name__} : {ex}"
                        self.after(0, lambda: fini(r_, err))
                    threading.Thread(target=travail, daemon=True).start()

                def fini(r_, err):
                    if not d.winfo_exists():
                        return
                    b_calc.config(state="normal")
                    if err:
                        l_res.config(text=f"Calcul impossible : {err}. Saisissez les valeurs à la main.", foreground="#c00000")
                        return
                    vv["km"].set(str(r_["km"]).replace(".", ","))
                    vv["min"].set(str(r_["minutes"]))
                    if r_.get("deptArrivee") and not vv["dept"].get().strip():
                        vv["dept"].set(r_["deptArrivee"])
                    if r_.get("villeArrivee") and not vv["ville"].get().strip():
                        vv["ville"].set(r_["villeArrivee"].capitalize())
                    if r_.get("deptDepart") and not (reg().get("dept") or ""):
                        maj(lambda o: o.__setitem__("dept", r_["deptDepart"]))
                    l_res.config(text=f"{r_['depart']} → {r_['arrivee']} : {str(r_['km']).replace('.', ',')} km, {r_['minutes']} min "
                                      "(un aller). Vérifiez les lieux trouvés, puis Enregistrer.", foreground="#1b7f3b")

                def enregistrer():
                    def f(o):
                        e = o.setdefault("lieux", {}).setdefault(k, {})
                        for c_ in ("ville", "dept", "km", "min"):
                            t = vv[c_].get().strip()
                            if c_ in ("km", "min"):
                                t = _nombre(t.replace(",", ".")) if t else ""
                            if t == "" or t is None:
                                e.pop(c_, None)
                            else:
                                e[c_] = t
                    maj(f)
                    d.destroy()
                b_calc = ttk.Button(bt, text="Calculer (IGN)", command=calculer)
                b_calc.pack(side="left")
                ttk.Button(bt, text="Annuler", command=d.destroy).pack(side="right")
                ttk.Button(bt, text="Enregistrer", command=enregistrer).pack(side="right", padx=6)
            a_lieux.bind("<Double-1>", modifier_lieu)

            def tout_calculer():
                dom = (reg().get("domicile") or "").strip()
                if not dom:
                    messagebox.showinfo("Lieux", "Indiquez d'abord la ville de domicile (Réglages du relevé).", parent=fen)
                    return
                lieux = list(etat["lieux"])
                b_tout.config(state="disabled", text="Calcul en cours…")
                import threading

                def travail():
                    res = []
                    for x in lieux:
                        try:
                            res.append((x, calculer_distance(dom, x["ville"]), None))
                        except Exception as ex:
                            res.append((x, None, str(ex)))
                    self.after(0, lambda: fini(res))

                def fini(res):
                    if not fen.winfo_exists():
                        return
                    b_tout.config(state="normal", text="Calculer tous les lieux")

                    def f(o):
                        for x, r_, err in res:
                            if r_:
                                e = o.setdefault("lieux", {}).setdefault(x["cle"], {})
                                e["km"], e["min"] = r_["km"], r_["minutes"]
                                if r_.get("deptArrivee") and not e.get("dept"):
                                    e["dept"] = r_["deptArrivee"]
                                if r_.get("deptDepart") and not o.get("dept"):
                                    o["dept"] = r_["deptDepart"]
                    maj(f)
                    ko = [f"{x['ville']} : {err}" for x, r_, err in res if err]
                    msg = f"{len(res) - len(ko)} lieu(x) calculé(s). Vérifiez les villes et les km."
                    if ko:
                        msg += "\n\nNon trouvés (corrigez la ville avec « Modifier le lieu… ») :\n" + "\n".join(ko)
                    (messagebox.showwarning if ko else messagebox.showinfo)("Lieux", msg, parent=fen)
                threading.Thread(target=travail, daemon=True).start()

            remplir()

        def fenetre_stats(self):
            """Jours travaillés par lieu (code de service, ou intitulé pour les renforts) : total, part en %, détail par
            mois, et le lieu de chaque code (modifiable). Même calcul que la page Statistiques du téléphone."""
            fen = tk.Toplevel(self)
            fen.title("Statistiques par lieu")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            pr0 = lire_prefs()
            v_annee = tk.IntVar(value=int(pr0.get("stats_annee") or pr0.get("impots_annee") or self._annee_impots()))
            h = ttk.Frame(c)
            h.pack(fill="x")
            ttk.Button(h, text="<", width=3, command=lambda: changer(-1)).pack(side="left")
            l_annee = ttk.Label(h, font=("", 13, "bold"), width=8, anchor="center")
            l_annee.pack(side="left", padx=6)
            ttk.Button(h, text=">", width=3, command=lambda: changer(1)).pack(side="left")
            l_total = ttk.Label(c, font=("", 16, "bold"))
            l_total.pack(anchor="w", pady=(10, 0))
            l_info = ttk.Label(c, wraplength=900)
            l_info.pack(anchor="w", pady=(2, 8))
            corps = ttk.Frame(c)
            corps.pack(fill="both", expand=True)
            gauche = ttk.Frame(corps)
            gauche.grid(row=0, column=0, sticky="nw")
            ttk.Label(gauche, text="Par lieu", font=("", 10, "bold")).pack(anchor="w")
            a_lieux = ttk.Treeview(gauche, columns=("l", "j", "p"), show="headings", height=9)
            for col, titre, larg in (("l", "Lieu", 200), ("j", "Jours", 60), ("p", "Part", 70)):
                a_lieux.heading(col, text=titre)
                a_lieux.column(col, width=larg, anchor="w" if col == "l" else "e")
            a_lieux.pack(anchor="w")
            bas = ttk.Frame(corps)
            bas.grid(row=1, column=0, columnspan=2, sticky="we", pady=(10, 0))
            ttk.Label(bas, text="Par mois", font=("", 10, "bold")).pack(anchor="w")
            f_mois = ttk.Frame(bas, width=860, height=330)
            f_mois.pack_propagate(False)
            f_mois.pack(anchor="w")
            a_mois = ttk.Treeview(f_mois, show="headings", height=13)
            sx = ttk.Scrollbar(f_mois, orient="horizontal", command=a_mois.xview)
            a_mois.configure(xscrollcommand=sx.set)
            sx.pack(side="bottom", fill="x")
            a_mois.pack(fill="both", expand=True)
            droite = ttk.LabelFrame(corps, text=" Lieu de chaque code ", padding=8)
            droite.grid(row=0, column=1, sticky="nw", padx=(14, 0))
            ttk.Label(droite, wraplength=380, foreground="#555", justify="left", text=(
                "Chaque code de service est rattaché à un lieu. Pour un renfort (code utilisé à plusieurs endroits), "
                "choisissez « Selon l'intitulé » : chaque intitulé reçoit son lieu. Même nom = même lieu. Double-cliquez une "
                "ligne pour changer le lieu (« ? » = lieu par défaut). Jours travaillés comme dans Impôts.")).pack(anchor="w")
            a_codes = ttk.Treeview(droite, columns=("j", "l"), show="tree headings", height=8)
            a_codes.heading("#0", text="Code / intitulé")
            a_codes.column("#0", width=210)
            a_codes.heading("j", text="Jours")
            a_codes.column("j", width=50, anchor="e")
            a_codes.heading("l", text="Lieu")
            a_codes.column("l", width=150)
            sy = ttk.Scrollbar(droite, orient="vertical", command=a_codes.yview)
            a_codes.configure(yscrollcommand=sy.set)
            a_codes.pack(side="left", fill="y", pady=(6, 0))
            sy.pack(side="left", fill="y", pady=(6, 0))
            bd = ttk.Frame(c)
            bd.pack(fill="x", pady=(8, 0))
            b_mode = ttk.Button(bd, text="Selon l'intitulé / un lieu pour ce code", command=lambda: basculer())
            b_mode.pack(side="right")
            etat = {}

            def reg():
                return {"codes": dict(lire_prefs().get("stats_lieux") or {})}

            def ecrire(codes):
                ecrire_pref("stats_lieux", codes)
                remplir()

            def remplir():
                a = v_annee.get()
                choix = dict(lire_prefs().get("impots_codes") or {})
                r = recap_annee(self.pl.jours, a, self.pl.greves, choix, dt.date.today())
                st = stats_lieux(self.pl.jours, r, choix, reg())
                etat["st"], etat["r"] = st, r
                l_annee.config(text=str(a))
                l_total.config(text=f"{st['total']} jour{'s' if st['total'] > 1 else ''} travaillé{'s' if st['total'] > 1 else ''}")
                lieux = [x for x in st["lieux"] if x["nom"] != NON_CLASSE]
                l_info.config(foreground="#c00000" if st["nonClasses"] else "#555", text=(
                    (f"Du 1er janvier au {r['fin']:%d/%m/%Y}" if r["fin"] < dt.date(a, 12, 31) else f"Année {a} complète")
                    + f" · {len(lieux)} lieu{'x' if len(lieux) > 1 else ''}"
                    + (f" · {st['nonClasses']} jour(s) non classé(s) : rattachez leurs codes à un lieu (à droite)" if st["nonClasses"] else "")))
                a_lieux.delete(*a_lieux.get_children())
                for x in st["lieux"]:
                    a_lieux.insert("", "end", values=(x["nom"], x["jours"], f"{x['pct']:.1f} %".replace(".", ",")))
                cols = ["m"] + [f"l{i}" for i in range(len(st["lieux"]))] + ["t"]
                a_mois.configure(columns=cols)
                a_mois.heading("m", text="Mois")
                a_mois.column("m", width=90, anchor="w", stretch=False)
                for i, x in enumerate(st["lieux"]):
                    a_mois.heading(f"l{i}", text=x["nom"])
                    a_mois.column(f"l{i}", width=max(60, min(140, 8 * len(x["nom"]))), anchor="e", stretch=False)
                a_mois.heading("t", text="Total")
                a_mois.column("t", width=60, anchor="e", stretch=False)
                a_mois.delete(*a_mois.get_children())
                for m in range(12):
                    a_mois.insert("", "end", values=[MOIS_LONG[m].capitalize()] + [x["mois"][m] or "" for x in st["lieux"]]
                                  + [r["mois"][m]["travailles"]])
                a_mois.insert("", "end", values=["Total"] + [x["jours"] for x in st["lieux"]] + [st["total"]], tags=("total",))
                a_mois.tag_configure("total", font=("", 10, "bold"))
                ouverts = {i for i in a_codes.get_children() if a_codes.item(i, "open")}
                sel = a_codes.selection()
                a_codes.delete(*a_codes.get_children())
                etat["lignes"] = {}
                for cd in st["codes"]:
                    nom = cd["code"] + (f" · {cd['nom']}" if cd["nom"] and cd["nom"].upper() != cd["code"] else "")
                    if cd["mode"] == "code":
                        x = cd["cles"][0]
                        a_codes.insert("", "end", iid=cd["code"], text=nom, values=(cd["jours"], x["lieu"] + (" ?" if x["defaut"] else "")))
                        etat["lignes"][cd["code"]] = (cd, None)
                    else:
                        a_codes.insert("", "end", iid=cd["code"], text=nom, values=(cd["jours"], "selon l'intitulé"),
                                       open=cd["code"] in ouverts or not ouverts)
                        etat["lignes"][cd["code"]] = (cd, None)
                        for k, x in enumerate(cd["cles"]):
                            iid = f"{cd['code']}\u0001{k}"
                            a_codes.insert(cd["code"], "end", iid=iid, text=x["texte"] or "(sans intitulé)",
                                           values=(x["jours"], x["lieu"] + (" ?" if x["defaut"] else "")))
                            etat["lignes"][iid] = (cd, x)
                for i in sel:
                    if a_codes.exists(i):
                        a_codes.selection_set(i)
                        a_codes.see(i)

            def editer(_e=None):
                sel = a_codes.selection()
                if not sel or sel[0] not in etat["lignes"]:
                    return
                cd, x = etat["lignes"][sel[0]]
                if cd["mode"] == "intitule" and x is None:
                    a_codes.item(sel[0], open=not a_codes.item(sel[0], "open"))
                    return
                cle = x if x is not None else cd["cles"][0]
                d = tk.Toplevel(fen)
                d.title("Lieu")
                d.transient(fen)
                d.grab_set()
                g = ttk.Frame(d, padding=12)
                g.pack(fill="both", expand=True)
                ttk.Label(g, text=(f"Lieu du code {cd['code']}" if x is None else f"Lieu de « {cle['texte']} » ({cd['code']})")
                          + "\n(vide = par défaut)").pack(anchor="w")
                noms = [l["nom"] for l in etat["st"]["lieux"] if l["nom"] != NON_CLASSE]
                v = tk.StringVar(value="" if cle["defaut"] else cle["lieu"])
                cb = ttk.Combobox(g, textvariable=v, values=noms, width=32)
                cb.pack(fill="x", pady=6)
                cb.focus_set()

                def ok(_e=None):
                    val = v.get().strip()
                    codes = reg()["codes"]
                    e = dict(codes.get(cd["code"]) or {})
                    if x is None:
                        e["mode"] = "code"
                        if val:
                            e["lieu"] = val
                        else:
                            e.pop("lieu", None)
                    else:
                        e["mode"] = "intitule"
                        lx = dict(e.get("lieux") or {})
                        if val:
                            lx[x["intitule"]] = val
                        else:
                            lx.pop(x["intitule"], None)
                        e["lieux"] = lx
                    codes[cd["code"]] = e
                    d.destroy()
                    ecrire(codes)

                bb = ttk.Frame(g)
                bb.pack(anchor="e")
                ttk.Button(bb, text="Enregistrer", command=ok).pack(side="left")
                ttk.Button(bb, text="Annuler", command=d.destroy).pack(side="left", padx=6)
                d.bind("<Return>", ok)
                d.bind("<Escape>", lambda e: d.destroy())

            def basculer():
                sel = a_codes.selection()
                if not sel or sel[0] not in etat["lignes"]:
                    messagebox.showinfo("Statistiques", "Choisissez d'abord un code dans la liste.", parent=fen)
                    return
                cd = etat["lignes"][sel[0]][0]
                codes = reg()["codes"]
                e = dict(codes.get(cd["code"]) or {})
                e["mode"] = "code" if cd["mode"] == "intitule" else "intitule"
                codes[cd["code"]] = e
                ecrire(codes)

            def changer(n):
                v_annee.set(v_annee.get() + n)
                ecrire_pref("stats_annee", v_annee.get())
                remplir()

            def copier():
                st, a, r = etat["st"], v_annee.get(), etat["r"]
                l = [f"Lieux travaillés {a} : {st['total']} jour(s) travaillé(s)" + (f" (au {r['fin']:%d/%m/%Y})" if r["fin"] < dt.date(a, 12, 31) else "")]
                l += [f"  {x['nom']} : {x['jours']} j (" + f"{x['pct']:.1f}".replace(".", ",") + " %)" for x in st["lieux"]]
                self.clipboard_clear()
                self.clipboard_append("\n".join(l))
                self.statut.config(text="Résumé des lieux travaillés copié.")

            a_codes.bind("<Double-1>", editer)
            a_codes.bind("<Return>", editer)
            ttk.Button(bd, text="Copier le résumé", command=copier).pack(side="left")
            ttk.Button(bd, text="Fermer", command=fen.destroy).pack(side="left", padx=6)
            fen.bind("<Escape>", lambda e: fen.destroy())
            remplir()

        def fenetre_aide_parametrage(self):
            """Étapes du paramétrage, avec ce qui est déjà réglé et un bouton vers chaque réglage."""
            fen = tk.Toplevel(self)
            fen.title("Aide au paramétrage")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            haut = ttk.Label(c, wraplength=620, justify="left")
            haut.pack(anchor="w", pady=(0, 8))
            liste = ttk.Frame(c)
            liste.pack(fill="x")

            def etapes():
                pr = lire_prefs()
                l = [("Vos codes et couleurs", os.path.exists(chemin_codes()) or None,
                      "Édition › Codes et couleurs : vos codes de service, leur nom et leur couleur (codes.txt).", self.editeur_codes),
                     ("Ajouter vos commandes", bool(self.pl.importes),
                      "Fichier › Ajouter une commande (ou déposez les PDF dans le dossier « commande ») : lus, rangés par année et par mois.",
                      self.ouvrir)]
                if MAIL_DISPONIBLE:
                    l += [("Boîte mail : relevé des commandes",
                           bool(pr.get("mail_actif") and pr.get("mail_adresse") and pr.get("mail_mdp") and pr.get("mail_expediteurs")),
                           "Fichier › Commandes par mail : boîte, mot de passe (ou mot de passe d'application), expéditeurs des bulletins, "
                           "relevé automatique.", self.fenetre_mail),
                          ("Serveur d'envoi (SMTP)", self._envoi_direct(),
                           "Même fenêtre : serveur et port d'envoi. Confirmations de réception et DII envoyées directement, avec accusé "
                           "de réception et suivi.", self.fenetre_mail),
                          ("Messages de confirmation de réception", None,
                           "Fichier › Messages de confirmation : un message par expéditeur, avec un essai.", self.fenetre_message_confirmation)]
                l.append(("Déclaration de grève : formulaire DII", os.path.exists(chemin_modele_dii()),
                          "Fichier › Déclaration de grève (DII) : choisissez une fois le formulaire vierge reçu de votre établissement, "
                          "puis nom, CP, entité, signature (gardés).", lambda: self.fenetre_dii(None)))
                if MAIL_DISPONIBLE:
                    l.append(("DII acceptée : adresse du service DII", bool(self._expediteurs_avis_dii()),
                              "Fichier › Suivi des DII : adresse du service DII (par défaut celle écrite en haut du formulaire). Formulaire "
                              "renvoyé avec le « Cadre réservé à l'établissement » rempli : grève posée, avis rangé avec les commandes.",
                              self.fenetre_suivi_dii))
                l += [("Sauvegarde des bulletins (NAS, kDrive, clé USB)", True if pr.get("copie_bulletins_dossier") else None,
                       "Fichier › Sauvegarder les bulletins : copie du dossier « commande » (bulletins et DII), à la demande ou "
                       "automatique.", self.fenetre_sauvegarde_bulletins),
                      ("Agenda", None, "Fichier › Exporter vers l'agenda (.ics) : Outlook, Google Agenda, téléphone.", self.exporter_agenda),
                      ("Téléphone", None, "Fichier › Envoyer vers le téléphone (.json) : le même planning dans l'application Android.",
                       self.envoyer_telephone)]
                return l

            def remplir():
                for w in liste.winfo_children():
                    w.destroy()
                l = etapes()
                n = sum(1 for x in l if x[1] is False)
                haut.config(text=("Version mail : les commandes arrivent toutes seules depuis votre boîte. " if MAIL_DISPONIBLE else
                                  "Version manuelle : vous ajoutez les bulletins vous-même. ")
                            + (f"{n} étape{'s' if n > 1 else ''} à faire." if n else "Tout l'essentiel est réglé.")
                            + " Cliquez sur « Régler », puis sur « Actualiser » pour voir l'état à jour.")
                for i, (titre, fait, texte, action) in enumerate(l):
                    etat = "fait" if fait is True else "à faire" if fait is False else "facultatif"
                    coul = "#1b7a3a" if fait is True else "#1a5fb4" if fait is False else "#666"
                    ttk.Label(liste, text=f"{i + 1}. {titre} — {etat}", foreground=coul, font=("", 10, "bold")).grid(
                        row=2 * i, column=0, sticky="w", pady=(8, 0))
                    ttk.Button(liste, text="Régler…", command=action).grid(row=2 * i, column=1, rowspan=2, sticky="e", padx=(12, 0))
                    ttk.Label(liste, text=texte, foreground="#555", wraplength=520, justify="left").grid(row=2 * i + 1, column=0, sticky="w")
            remplir()
            b = ttk.Frame(c, padding=(0, 12, 0, 0))
            b.pack(fill="x")
            ttk.Button(b, text="Actualiser", command=remplir).pack(side="left")
            ttk.Button(b, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def fenetre_suivi_dii(self):
            """Liste des DII envoyées par le programme, avec les accusés de réception retrouvés."""
            fen = tk.Toplevel(self)
            fen.title("Suivi des DII")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            # adresse du service DII qui renvoie le formulaire avec le « Cadre réservé à l'établissement » rempli
            fa = ttk.Frame(c)
            fa.pack(fill="x", pady=(0, 8))
            ttk.Label(fa, text="Avis DII attendus de :").pack(side="left")
            defaut = adresse_modele_dii() if os.path.exists(chemin_modele_dii()) else ""
            v_de = tk.StringVar(value=lire_prefs().get("dii_avis_de") or defaut)
            ttk.Entry(fa, textvariable=v_de, width=44).pack(side="left", padx=6)
            ttk.Button(fa, text="Enregistrer", command=lambda: (ecrire_pref("dii_avis_de", v_de.get().strip()),
                                                              self.statut.config(text="Adresse du service DII enregistrée."))).pack(side="left")
            ttk.Label(c, foreground="#555", wraplength=640, justify="left", text=(
                "Le programme lit les messages de cette adresse (plusieurs : séparées par des virgules ; vide : adresse "
                "écrite en haut du formulaire). Un formulaire DII joint dont le « Cadre réservé à l'établissement » est "
                "rempli (partie 1, et partie 2 si vous l'avez remplie) vaut acceptation : le filigrane GRÈVE est mis sur le "
                "jour de grève du formulaire.")).pack(anchor="w", pady=(0, 8))
            ttk.Label(c, text="Avis de l'établissement reçus", font=("", 10, "bold")).pack(anchor="w")
            liste_avis = ttk.Frame(c)
            liste_avis.pack(fill="x", pady=(0, 8))
            ttk.Label(c, text="DII envoyées par le programme", font=("", 10, "bold")).pack(anchor="w")
            liste = ttk.Frame(c)
            liste.pack(fill="x")

            def remplir():
                for w in liste.winfo_children() + liste_avis.winfo_children():
                    w.destroy()
                if not lire_prefs().get("dii_avis"):
                    ttk.Label(liste_avis, text="Aucun avis reçu pour l'instant.", foreground="#555").pack(anchor="w")
                self._lignes_avis_dii(liste_avis, None, remplir, 640)
                envois = list(reversed(lire_prefs().get("dii_envois") or []))[:15]
                if not envois:
                    ttk.Label(liste, text="Aucune DII envoyée directement par le programme.", foreground="#555").pack(anchor="w")
                for e in envois:
                    ok = e.get("lecture") or e.get("remise") or e.get("reponse")
                    j = dt.date.fromisoformat(e["jour"]).strftime("%d/%m/%Y") if e.get("jour") else ""
                    ttk.Label(liste, text=f"{'✔' if ok and not e.get('echec') else '✉'} Grève du {j} — " + resume_suivi_dii(e),
                              wraplength=640, foreground="#c00000" if e.get("echec") or (e.get("avis_incomplet") and not e.get("avis"))
                              else "#1b7a3a" if ok else "#333").pack(anchor="w", pady=2)
                    self._boutons_avis_dii(liste, e, remplir)
            remplir()
            ttk.Label(c, text="Le programme cherche les accusés dans votre boîte mail pendant 30 jours après l'envoi, à chaque relevé.",
                      foreground="#555", wraplength=640).pack(anchor="w", pady=(10, 0))
            b = ttk.Frame(c, padding=(0, 10, 0, 0))
            b.pack(fill="x")
            ttk.Button(b, text="Vérifier maintenant",
                       command=lambda: (ecrire_pref("dii_avis_de", v_de.get().strip()),
                                        self.verifier_accuses_dii(manuel=True, fini=lambda: fen.winfo_exists() and remplir()))).pack(side="left")
            ttk.Button(b, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def _boutons_avis_dii(self, parent, e, apres=None):
            """Réponse de l'établissement : ouvrir le PDF reçu ; avis incomplet ou illisible : valider soi-même."""
            fichier = e.get("avis_fichier") or (e.get("avis_incomplet") or {}).get("fichier")
            incomplet = e.get("avis_incomplet") and not e.get("avis")
            if not (fichier or incomplet):
                return
            fr = ttk.Frame(parent)
            fr.pack(anchor="w", pady=(0, 4))
            if fichier and os.path.exists(fichier):
                ttk.Button(fr, text="Ouvrir le PDF reçu", command=lambda: self.ouvrir_fichier(fichier)).pack(side="left")

            def valider():
                envois = lire_prefs().get("dii_envois") or []
                for x in envois:
                    if x.get("id") == e.get("id"):
                        x["avis"] = dt.datetime.now().strftime("%d/%m/%Y %H:%M") + " (validé à la main)"
                        x["avis_fichier"] = fichier or ""
                ecrire_pref("dii_envois", envois)
                if e.get("jour") and e.get("greve_au_retour", True):
                    j = dt.date.fromisoformat(e["jour"])
                    if j not in self.pl.greves:
                        self.basculer_greve(j)
                if apres:
                    apres()
            if incomplet:
                ttk.Button(fr, text="Avis vérifié : mettre la grève", command=valider).pack(side="left", padx=6)

        def _suivi_dii_periodique(self):
            """Juste après un envoi : 4 recherches à 15 min d'intervalle ; ensuite à chaque relevé de la boîte."""
            n = getattr(self, "_suivi_dii_rapide", 0)
            if n > 0:
                self._suivi_dii_rapide = n - 1
                self.verifier_accuses_dii()
            self.after(15 * 60 * 1000, self._suivi_dii_periodique)

        def _envoi_direct(self):
            """Envoi par le programme : version « mail », adresse, mot de passe et serveur d'envoi enregistrés."""
            pr = lire_prefs()
            return bool(MAIL_DISPONIBLE and pr.get("mail_adresse") and pr.get("mail_mdp") and pr.get("mail_smtp"))

        def fenetre_message_confirmation(self):
            """Réglage des messages envoyés aux expéditeurs pour confirmer la réception d'une commande : un par expéditeur."""
            msgs = [dict(self._conf_reglee(i)) for i in range(NB_EXPEDITEURS)]
            noms = self._noms_messages()
            fen = tk.Toplevel(self)
            fen.title("Messages de confirmation")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            ttk.Label(c, text="Confirmation de réception", font=("", 12, "bold")).pack(anchor="w")
            ttk.Label(c, foreground="#555", wraplength=480, justify="left", text=(
                "Un message par expéditeur des commandes : celui de l'expéditeur du mail reçu est choisi tout seul par "
                "« Confirmer la réception » (et reste modifiable avant l'envoi). "
                + ("Le programme l'envoie lui-même depuis votre boîte." if self._envoi_direct() else
                   "Votre messagerie s'ouvre avec le message prêt." if not MAIL_DISPONIBLE else
                   "Pour qu'il parte directement, réglez la boîte et son serveur d'envoi (Fichier › Commandes par mail) ; "
                   "en attendant, votre messagerie s'ouvre avec le message prêt.")
                + "\nRemplacés à l'envoi : {type}, {debut}, {fin}, {edition}, {agent}.")).pack(anchor="w", pady=(2, 8))
            v_num = tk.StringVar(value=noms[0])
            cb_num = ttk.Combobox(c, textvariable=v_num, values=noms, state="readonly", width=60)
            cb_num.pack(anchor="w", pady=(0, 8))
            ttk.Label(c, text="Objet :").pack(anchor="w")
            v_sujet = tk.StringVar(value=msgs[0]["sujet"])
            ttk.Entry(c, textvariable=v_sujet, width=70).pack(anchor="w", fill="x")
            ttk.Label(c, text="Message :").pack(anchor="w", pady=(8, 0))
            txt = tk.Text(c, width=70, height=9, wrap="word", font=(self.police_ui, 10))
            txt.insert("1.0", msgs[0]["corps"])
            txt.pack(anchor="w", fill="both", expand=True)
            ttk.Label(c, foreground="#555", text="Seulement pour les commandes reçues par mail : la confirmation part à leur expéditeur.").pack(
                anchor="w", pady=(8, 0))
            courant = [0]

            def garder():                       # message affiché → brouillon (rien n'est écrit avant « Enregistrer »)
                msgs[courant[0]] = {"sujet": v_sujet.get(), "corps": txt.get("1.0", "end-1c")}

            def changer(_e=None):
                garder()
                courant[0] = noms.index(v_num.get()) if v_num.get() in noms else 0
                v_sujet.set(msgs[courant[0]]["sujet"])
                txt.delete("1.0", "end")
                txt.insert("1.0", msgs[courant[0]]["corps"])
            cb_num.bind("<<ComboboxSelected>>", changer)

            def enregistrer():
                garder()
                ecrire_pref("conf_messages", msgs)
                ecrire_pref("conf_sujet", msgs[0]["sujet"])          # versions précédentes : le message 1
                ecrire_pref("conf_corps", msgs[0]["corps"])
                self.statut.config(text="Messages de confirmation enregistrés.")
                fen.destroy()

            def origine():
                v_sujet.set(CONF_DEFAUT["sujet"])
                txt.delete("1.0", "end")
                txt.insert("1.0", CONF_DEFAUT["corps"])
            # essai : le message affiché, rempli avec une commande d'exemple, envoyé (par défaut) à sa propre adresse
            ess = ttk.LabelFrame(c, text="Essai", padding=8)
            ess.pack(fill="x", pady=(10, 0))
            ttk.Label(ess, text="Envoyer l'essai à :").grid(row=0, column=0, sticky="w")
            v_essai = tk.StringVar(value=lire_prefs().get("mail_adresse", ""))
            ttk.Entry(ess, textvariable=v_essai, width=40).grid(row=0, column=1, sticky="w", padx=6)
            b_essai = ttk.Button(ess, text="Envoyer un essai")
            b_essai.grid(row=0, column=2, sticky="w")
            etat_essai = ttk.Label(ess, foreground="#555", wraplength=480, justify="left",
                                   text="Envoie le message affiché, rempli avec une commande d'exemple et marqué « [Essai] ».")
            etat_essai.grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))

            def essai():
                import threading
                a = v_essai.get().strip()
                if not R_ADRESSE.match(a):
                    etat_essai.config(text="Indiquez l'adresse qui recevra l'essai.", foreground="#b00020")
                    return
                auj = dt.date.today()
                c_info = {"contrairement": False, "debut": auj + dt.timedelta(days=3), "fin": auj + dt.timedelta(days=9),
                          "edition": dt.datetime.now(), "agent": self.pl.agent, "fichier": "Bulletin de commande (essai).pdf"}
                sujet = "[Essai] " + remplir_modele(v_sujet.get(), c_info)
                corps = remplir_modele(txt.get("1.0", "end-1c"), c_info)
                p = lire_prefs()
                if not self._envoi_direct():
                    manque = [n for n, k in (("l'adresse de la boîte", "mail_adresse"), ("son mot de passe", "mail_mdp"),
                                             ("le serveur d'envoi (SMTP)", "mail_smtp")) if not p.get(k)]
                    etat_essai.config(foreground="#b00020", text=(
                        ("Envoi direct impossible : il manque " + ", ".join(manque) + " (Fichier › Commandes par mail). "
                         if manque and MAIL_DISPONIBLE else "") + "La messagerie s'ouvre avec l'essai."))
                    import webbrowser
                    webbrowser.open(mailto(a, sujet, corps))
                    return
                b_essai.state(["disabled"])
                srv, port = p.get("mail_smtp"), int(p.get("mail_port_smtp") or 465)
                etat_essai.config(text=f"Envoi de l'essai à {a}…", foreground="#555")

                def travail():
                    try:
                        envoyer_confirmation(srv, port, p.get("mail_adresse"), deproteger(p.get("mail_mdp", "")), a, sujet, corps)
                        err = None
                    except OSError as ex:
                        err = str(ex)
                    except Exception as ex:
                        err = f"{type(ex).__name__} : {ex}"

                    def fini():
                        try:
                            b_essai.state(["!disabled"])
                            if err:
                                etat_essai.config(text=f"Essai non envoyé : {err}. Serveur d'envoi : {srv}, port {port}.", foreground="#b00020")
                            else:
                                etat_essai.config(text=f"Essai envoyé à {a} depuis {p.get('mail_adresse')} ({srv}, port {port}). "
                                                       "Vérifiez sa réception.", foreground="#1b7a3a")
                        except tk.TclError:
                            pass
                    self.after(0, fini)
                threading.Thread(target=travail, daemon=True).start()
            b_essai.config(command=essai)

            b = ttk.Frame(c, padding=(0, 10, 0, 0))
            b.pack(fill="x")
            ttk.Button(b, text="Enregistrer", command=enregistrer).pack(side="left")
            ttk.Button(b, text="Message d'origine", command=origine).pack(side="left", padx=6)
            ttk.Button(b, text="Annuler", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())

        def _commandes_connues(self):
            """[(md5, chemin)] des bulletins du dossier « commande » lus au planning, du plus récent au plus ancien."""
            l = []
            for f in _tous_les_pdf(dossier_commandes()):
                try:
                    emp = _empreinte(f)
                except OSError:
                    continue
                rel = self.pl.importes.get(emp, "")
                # seulement les commandes reçues par mail (pas celles ajoutées à la main)
                if emp in self.pl.importes and not str(rel).startswith("ignoré") and emp in self.pl.recus_mail:
                    l.append((emp, f))
            l.sort(key=lambda x: os.path.getmtime(x[1]), reverse=True)
            return l

        def fenetre_confirmations(self, empreintes=None):
            """Commandes (les plus récentes, ou celles qui viennent d'arriver) avec « Confirmer la réception »."""
            connues = self._commandes_connues()
            if empreintes:
                connues = [x for x in connues if x[0] in set(empreintes)]
            connues = connues[:20]
            if not connues:
                if not empreintes:
                    messagebox.showinfo("Confirmer la réception", "Aucune commande reçue par mail pour l'instant.\n"
                                        "(La confirmation ne concerne que les commandes reçues par mail.)")
                return
            fen = tk.Toplevel(self)
            fen.title("Confirmer la réception")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            ttk.Label(c, text=("Commande reçue par mail" if empreintes and len(connues) == 1 else
                               "Commandes reçues par mail" if empreintes else "Confirmer la réception d'une commande"),
                      font=("", 12, "bold")).pack(anchor="w")
            ttk.Label(c, foreground="#555", wraplength=520, justify="left", text=(
                "« Confirmer… » prépare le message à l'expéditeur (Fichier › Messages de confirmation…) : "
                "vous pouvez le relire avant l'envoi.")).pack(anchor="w", pady=(2, 8))
            liste = ttk.Frame(c)
            liste.pack(fill="both", expand=True)

            def remplir():
                for w in liste.winfo_children():
                    w.destroy()
                for i, (emp, chemin) in enumerate(connues):
                    recu = self.pl.recus_mail.get(emp, {})
                    conf = self.pl.confirmations.get(emp)
                    ttk.Label(liste, text=os.path.basename(chemin)).grid(row=i, column=0, sticky="w", pady=2)
                    if conf:
                        le = dt.datetime.fromisoformat(conf["le"])
                        etat = (("Confirmation préparée dans la messagerie" if conf.get("via") == "messagerie" else "Réception confirmée")
                                + f" à {conf.get('a', '')} le {le:%d/%m/%Y} ({le:%H:%M})")
                        ttk.Label(liste, text="✓ " + etat, foreground="#1e7a3c").grid(row=i, column=1, sticky="w", padx=10)
                    else:
                        ttk.Label(liste, foreground="#555", text=(f"reçue de {recu['expediteur']}" if recu.get("expediteur")
                                                                  else "reçue par mail")).grid(row=i, column=1, sticky="w", padx=10)
                    ttk.Button(liste, text="Confirmer…" if not conf else "Renvoyer…",
                               command=lambda e=emp, ch=chemin: self.dialogue_confirmation(e, ch, apres=remplir)).grid(
                        row=i, column=2, sticky="e", pady=2)
            remplir()
            ttk.Button(c, text="Fermer", command=fen.destroy).pack(anchor="e", pady=(10, 0))
            fen.bind("<Escape>", lambda e: fen.destroy())

        def dialogue_confirmation(self, emp, chemin, apres=None):
            """Message de confirmation prérempli (modifiable), puis envoi direct ou messagerie."""
            import threading
            try:
                info = lire_bulletin(chemin)
            except Exception:
                info = {"debut": None, "fin": None, "edition": None, "agent": ""}
            recu = self.pl.recus_mail.get(emp, {})
            num = self._index_expediteur(recu.get("expediteur", ""))      # message de cet expéditeur
            conf = self._conf_reglee(num)
            c_info = {"contrairement": est_contrairement(os.path.basename(chemin)), "debut": info.get("debut"), "fin": info.get("fin"),
                      "edition": info.get("edition"), "agent": info.get("agent") or self.pl.agent, "fichier": os.path.basename(chemin)}
            pr = lire_prefs()
            connues = []
            for a in [recu.get("expediteur", "")] + list(pr.get("mail_expediteurs") or []) \
                    + [r.get("expediteur", "") for r in self.pl.recus_mail.values()]:
                a = (a or "").strip().lower()
                if R_ADRESSE.match(a) and a not in connues:
                    connues.append(a)
            direct = self._envoi_direct()
            fen = tk.Toplevel(self)
            fen.title("Confirmer la réception")
            fen.transient(self)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            ttk.Label(c, foreground="#555", wraplength=520, justify="left", text=(
                f"Envoyé directement depuis {pr.get('mail_adresse')}" + (", en réponse au mail reçu." if recu.get("message_id") else ".")
                if direct else "Votre messagerie va s'ouvrir avec ce message : il restera à l'envoyer.")).grid(
                row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
            ttk.Label(c, text="À :").grid(row=1, column=0, sticky="w")
            v_a = tk.StringVar(value=connues[0] if connues else "")
            ttk.Combobox(c, textvariable=v_a, values=connues, width=50).grid(row=1, column=1, sticky="we", pady=2)
            ttk.Label(c, text="Objet :").grid(row=2, column=0, sticky="w")
            v_s = tk.StringVar(value=remplir_modele(conf["sujet"], c_info))
            ttk.Entry(c, textvariable=v_s, width=60).grid(row=2, column=1, sticky="we", pady=2)
            ttk.Label(c, text="Message :").grid(row=3, column=0, sticky="nw", pady=(4, 0))
            txt = tk.Text(c, width=60, height=9, wrap="word", font=(self.police_ui, 10))
            txt.insert("1.0", remplir_modele(conf["corps"], c_info))
            txt.grid(row=3, column=1, sticky="nsew", pady=(4, 0))
            # message choisi d'après l'expéditeur ; un autre des trois peut le remplacer
            noms = self._noms_messages()
            ttk.Label(c, text="Modèle :").grid(row=4, column=0, sticky="w", pady=(6, 0))
            v_mod = tk.StringVar(value=noms[num])
            cb_mod = ttk.Combobox(c, textvariable=v_mod, values=noms, state="readonly", width=50)
            cb_mod.grid(row=4, column=1, sticky="w", pady=(6, 0))

            def autre_modele(_e=None):
                m = self._conf_reglee(noms.index(v_mod.get()) if v_mod.get() in noms else 0)
                v_s.set(remplir_modele(m["sujet"], c_info))
                txt.delete("1.0", "end")
                txt.insert("1.0", remplir_modele(m["corps"], c_info))
            cb_mod.bind("<<ComboboxSelected>>", autre_modele)
            etat = ttk.Label(c, foreground="#555", wraplength=520)
            etat.grid(row=6, column=0, columnspan=2, sticky="w", pady=(6, 0))

            def marquer(a, via):
                self.pl.confirmations[emp] = {"le": dt.datetime.now().isoformat(timespec="minutes"), "a": a, "via": via}
                try:
                    self.pl.sauver(self.fichier_etat)
                except OSError:
                    pass
                if apres:
                    try:
                        apres()
                    except tk.TclError:
                        pass

            def envoyer():
                a = v_a.get().strip()
                if not R_ADRESSE.match(a):
                    etat.config(text="Indiquez l'adresse mail du destinataire.", foreground="#b00020")
                    return
                sujet, corps = v_s.get(), txt.get("1.0", "end-1c")
                if not direct:
                    import webbrowser
                    webbrowser.open(mailto(a, sujet, corps))
                    marquer(a, "messagerie")
                    self.statut.config(text="Message de confirmation prêt dans votre messagerie : envoyez-le.")
                    fen.destroy()
                    return
                b_env.state(["disabled"])
                etat.config(text="Envoi en cours…", foreground="#555")
                p = lire_prefs()

                def travail():
                    try:
                        envoyer_confirmation(p.get("mail_smtp"), int(p.get("mail_port_smtp") or 465), p.get("mail_adresse"),
                                             deproteger(p.get("mail_mdp", "")), a, sujet, corps, recu.get("message_id", ""))
                        err = None
                    except OSError as ex:
                        err = str(ex)
                    except Exception as ex:
                        err = f"{type(ex).__name__} : {ex}"
                    self.after(0, lambda: fini(err))

                def fini(err):
                    if err:
                        try:
                            b_env.state(["!disabled"])
                            etat.config(text=f"Confirmation non envoyée : {err}.", foreground="#b00020")
                        except tk.TclError:
                            messagebox.showwarning("Confirmer la réception", f"Confirmation non envoyée : {err}.")
                        return
                    marquer(a, "direct")
                    self.statut.config(text=f"Confirmation envoyée à {a}.")
                    try:
                        fen.destroy()
                    except tk.TclError:
                        pass
                threading.Thread(target=travail, daemon=True).start()
            b = ttk.Frame(c, padding=(0, 10, 0, 0))
            b.grid(row=5, column=0, columnspan=2, sticky="we")
            b_env = ttk.Button(b, text="Envoyer" if direct else "Ouvrir dans la messagerie", command=envoyer)
            b_env.pack(side="left")
            ttk.Button(b, text="Annuler", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())
            return fen

        def fenetre_mail(self):
            """Réglages du relevé des commandes dans la boîte mail."""
            pr = lire_prefs()
            fen = tk.Toplevel(self)
            fen.title("Commandes par mail")
            fen.transient(self)
            fen.resizable(False, False)
            c = ttk.Frame(fen, padding=14)
            c.pack(fill="both", expand=True)
            ttk.Label(c, text="Commandes reçues par mail", font=("", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
            ttk.Label(c, foreground="#555", justify="left", wraplength=430, text=(
                "Le programme relève la boîte mail au démarrage puis toutes les heures, et dépose dans le dossier "
                "« commande » les bulletins envoyés par les expéditeurs ci-dessous (pièces jointes PDF dont le nom contient "
                "« bulletin de commande » ou « contrairement ») : ils sont ajoutés au planning. "
                "Il ne fait que lire : aucun message n'est effacé, déplacé ni marqué comme lu ; un message n'est envoyé "
                "que si vous cliquez sur « Confirmer la réception » (serveur d'envoi ci-dessous).")).grid(
                row=1, column=0, columnspan=2, sticky="w", pady=(2, 10))
            v_actif = tk.BooleanVar(value=bool(pr.get("mail_actif")))
            v_adr = tk.StringVar(value=pr.get("mail_adresse", ""))
            v_mdp = tk.StringVar(value="")
            exp = (pr.get("mail_expediteurs") or []) + ["", "", ""]
            v_e1, v_e2, v_e3 = (tk.StringVar(value=exp[0]), tk.StringVar(value=exp[1]), tk.StringVar(value=exp[2]))
            v_srv = tk.StringVar(value=pr.get("mail_serveur") or MAIL_SERVEUR)
            v_port = tk.StringVar(value=str(pr.get("mail_port") or MAIL_PORT))
            f_init = fournisseur_pour_serveur(v_srv.get()) or {}
            v_smtp = tk.StringVar(value=pr.get("mail_smtp") or f_init.get("smtp", ""))
            v_psmtp = tk.StringVar(value=str(pr.get("mail_port_smtp") or f_init.get("port_smtp") or 465))
            ttk.Checkbutton(c, text="Relever automatiquement (au démarrage puis toutes les heures)",
                            variable=v_actif).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 8))
            # boîte mail : le choix du fournisseur remplit le serveur ; reconnu aussi d'après l'adresse
            noms_f = [f["nom"] for f in FOURNISSEURS_MAIL]
            f0 = fournisseur_pour_serveur(v_srv.get())
            v_four = tk.StringVar(value=f0["nom"] if f0 else (noms_f[0] if noms_f else ""))
            ttk.Label(c, text="Boîte mail :").grid(row=3, column=0, sticky="w", pady=2)
            cb_four = ttk.Combobox(c, textvariable=v_four, values=noms_f, state="readonly", width=32)
            cb_four.grid(row=3, column=1, sticky="w", pady=2)
            aide = ttk.Label(c, foreground="#555", justify="left", wraplength=430)
            aide.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 6))

            def montrer_aide():
                bloque = mail_non_pris_en_charge(v_adr.get())
                f = next((x for x in FOURNISSEURS_MAIL if x["nom"] == v_four.get()), None)
                aide.config(text=bloque or (f or {}).get("aide", ""), foreground="#b00020" if bloque else "#555")

            def choisir_fournisseur(_e=None):
                f = next((x for x in FOURNISSEURS_MAIL if x["nom"] == v_four.get()), None)
                if f and f["serveur"]:
                    v_srv.set(f["serveur"])
                    v_port.set(str(f.get("port") or MAIL_PORT))
                if f and f.get("smtp"):
                    v_smtp.set(f["smtp"])
                    v_psmtp.set(str(f.get("port_smtp") or 465))
                elif f:
                    v_srv.set("" if fournisseur_pour_serveur(v_srv.get())["id"] != "autre" else v_srv.get())
                montrer_aide()

            def adresse_changee(_e=None):
                f = fournisseur_pour_adresse(v_adr.get())
                if f and f["nom"] != v_four.get():
                    v_four.set(f["nom"])
                    choisir_fournisseur()
                else:
                    montrer_aide()
            cb_four.bind("<<ComboboxSelected>>", choisir_fournisseur)
            lignes = ((5, "Adresse mail complète :", v_adr, None), (6, "Mot de passe de la boîte :", v_mdp, "•"),
                      (7, "Expéditeur des commandes 1 :", v_e1, None), (8, "Expéditeur des commandes 2 :", v_e2, None),
                      (9, "Expéditeur des commandes 3 :", v_e3, None),
                      (11, "Serveur IMAP (SSL) :", v_srv, None), (12, "Port :", v_port, None),
                      (16, "Serveur d'envoi (SMTP) :", v_smtp, None), (17, "Port d'envoi (465 SSL, 587 STARTTLS) :", v_psmtp, None))
            champs = {}
            for ligne, lib, var, cache in lignes:
                ttk.Label(c, text=lib).grid(row=ligne, column=0, sticky="w", pady=2)
                champs[ligne] = ttk.Entry(c, textvariable=var, width=34, show=cache or "")
                champs[ligne].grid(row=ligne, column=1, sticky="w", pady=2)
            v_adr.trace_add("write", lambda *_a: adresse_changee())    # frappe, collage…
            ligne_trouver = ttk.Frame(c)
            ligne_trouver.grid(row=10, column=1, sticky="w", pady=(2, 6))
            b_trouver = ttk.Button(ligne_trouver, text="Trouver les expéditeurs dans la boîte…")
            b_trouver.pack(side="left")
            montrer_aide()
            note = ttk.Label(c, foreground="#666", text=(
                "Mot de passe enregistré : laissez vide pour le garder." if pr.get("mail_mdp") else
                "Adresse complète et mot de passe de la boîte (voir l'aide ci-dessus)."))
            note.grid(row=13, column=0, columnspan=2, sticky="w", pady=(4, 0))
            etat = ttk.Label(c, foreground="#555", wraplength=430, text=pr.get("mail_etat", ""))
            etat.grid(row=15, column=0, columnspan=2, sticky="w", pady=(8, 0))

            def trouver_expediteurs():
                """Cherche dans la boîte (lecture seule) qui envoie les bulletins, puis propose de choisir."""
                import threading
                adr, mdp = v_adr.get().strip(), v_mdp.get()
                bloque = mail_non_pris_en_charge(adr)
                if bloque:
                    messagebox.showwarning("Commandes par mail", bloque, parent=fen)
                    return
                if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", adr):
                    messagebox.showwarning("Commandes par mail", "Indiquez d'abord l'adresse mail complète.", parent=fen)
                    return
                if not mdp:
                    protege = lire_prefs().get("mail_mdp", "")
                    if not protege or adr.lower() != lire_prefs().get("mail_adresse", "").lower():
                        messagebox.showwarning("Commandes par mail", "Indiquez d'abord le mot de passe de la boîte.", parent=fen)
                        return
                    try:
                        mdp = deproteger(protege)
                    except OSError as ex:
                        messagebox.showwarning("Commandes par mail", str(ex), parent=fen)
                        return
                srv = v_srv.get().strip() or MAIL_SERVEUR
                try:
                    port = int(v_port.get() or MAIL_PORT)
                except ValueError:
                    port = MAIL_PORT
                b_trouver.state(["disabled"])
                etat.config(text="Recherche des expéditeurs des bulletins dans la boîte (12 derniers mois)…", foreground="#555")

                def travail():
                    try:
                        res, err = chercher_expediteurs(adr, mdp, srv, port), None
                    except OSError as ex:
                        res, err = [], str(ex)
                    except Exception as ex:                             # réponse inattendue du serveur
                        res, err = [], f"{type(ex).__name__} : {ex}"
                    self.after(0, lambda: fini(res, err))

                def fini(res, err):
                    try:
                        b_trouver.state(["!disabled"])
                    except tk.TclError:
                        return                                          # fenêtre fermée entre-temps
                    if err:
                        etat.config(text=f"Recherche impossible : {err}", foreground="#b00020")
                        return
                    if not res:
                        etat.config(text="Aucun message avec un bulletin de commande (PDF « bulletin de commande » "
                                         "ou « contrairement ») dans les 12 derniers mois.", foreground="#b00020")
                        return
                    etat.config(text=f"{len(res)} expéditeur(s) trouvé(s).", foreground="#555")
                    choisir_expediteurs(res)
                threading.Thread(target=travail, daemon=True).start()

            def choisir_expediteurs(res):
                ch = tk.Toplevel(fen)
                ch.title("Expéditeurs des bulletins")
                ch.transient(fen)
                ch.resizable(False, False)
                f = ttk.Frame(ch, padding=14)
                f.pack(fill="both", expand=True)
                ttk.Label(f, wraplength=420, justify="left", text=(
                    "Ces adresses ont envoyé des bulletins de commande (12 derniers mois). "
                    "Cochez celles qui envoient vos commandes (trois au plus) :")).pack(anchor="w", pady=(0, 8))
                actuels = {e.strip().lower() for e in (v_e1.get(), v_e2.get(), v_e3.get()) if e.strip()}
                cases = []
                for i, t in enumerate(res[:12]):
                    v = tk.BooleanVar(value=(t["adresse"] in actuels) if actuels else i < 2)
                    der = t["dernier"].strftime("%d/%m/%Y") if t.get("dernier") else ""
                    lib = (t["adresse"] + (f"  ({t['nom']})" if t.get("nom") else "")
                           + f" — {t['nb']} bulletin{'s' if t['nb'] > 1 else ''}" + (f", dernier le {der}" if der else ""))
                    ttk.Checkbutton(f, text=lib, variable=v).pack(anchor="w", pady=1)
                    cases.append((v, t["adresse"]))

                def utiliser():
                    pris = [a for v, a in cases if v.get()]
                    if len(pris) > NB_EXPEDITEURS:
                        messagebox.showwarning("Expéditeurs", "Cochez trois adresses au plus.", parent=ch)
                        return
                    if not pris:
                        messagebox.showwarning("Expéditeurs", "Cochez au moins une adresse.", parent=ch)
                        return
                    v_e1.set(pris[0])
                    v_e2.set(pris[1] if len(pris) > 1 else "")
                    v_e3.set(pris[2] if len(pris) > 2 else "")
                    etat.config(text="Expéditeurs remplis : cliquez sur « Enregistrer ».", foreground="#555")
                    ch.destroy()
                bb = ttk.Frame(f, padding=(0, 10, 0, 0))
                bb.pack(fill="x")
                ttk.Button(bb, text="Utiliser", command=utiliser).pack(side="left")
                ttk.Button(bb, text="Annuler", command=ch.destroy).pack(side="right")
                ch.bind("<Escape>", lambda e: ch.destroy())
                ch.grab_set()
            b_trouver.config(command=trouver_expediteurs)

            def enregistrer(verifier=True):
                adr, mdp = v_adr.get().strip(), v_mdp.get()
                exps = [e.strip() for e in (v_e1.get(), v_e2.get(), v_e3.get()) if e.strip()]
                if verifier and v_actif.get():
                    if mail_non_pris_en_charge(adr):
                        messagebox.showwarning("Commandes par mail", mail_non_pris_en_charge(adr), parent=fen)
                        return False
                    if not v_srv.get().strip():
                        messagebox.showwarning("Commandes par mail", "Indiquez le serveur IMAP de votre fournisseur.", parent=fen)
                        return False
                    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", adr):
                        messagebox.showwarning("Commandes par mail", "Indiquez l'adresse mail complète (ex. prenom.nom@free.fr).", parent=fen)
                        return False
                    if not mdp and not lire_prefs().get("mail_mdp"):
                        messagebox.showwarning("Commandes par mail", "Indiquez le mot de passe de la boîte mail.", parent=fen)
                        return False
                    if not exps:
                        messagebox.showwarning("Commandes par mail", "Indiquez au moins un expéditeur des commandes.", parent=fen)
                        return False
                try:
                    port = int(v_port.get() or MAIL_PORT)
                except ValueError:
                    port = MAIL_PORT
                if adr.lower() != lire_prefs().get("mail_adresse", "").lower():      # autre boîte : on repart de zéro
                    ecrire_pref("mail_uidvalidite", 0)
                    ecrire_pref("mail_dernier_uid", 0)
                ecrire_pref("mail_actif", bool(v_actif.get()))
                ecrire_pref("mail_adresse", adr)
                ecrire_pref("mail_expediteurs", exps)
                ecrire_pref("mail_serveur", v_srv.get().strip() or MAIL_SERVEUR)
                ecrire_pref("mail_port", port)
                ecrire_pref("mail_smtp", v_smtp.get().strip())
                try:
                    ecrire_pref("mail_port_smtp", int(v_psmtp.get() or 465))
                except ValueError:
                    ecrire_pref("mail_port_smtp", 465)
                if mdp:
                    try:
                        ecrire_pref("mail_mdp", proteger(mdp))
                    except OSError as ex:
                        messagebox.showerror("Commandes par mail", str(ex), parent=fen)
                        return False
                    v_mdp.set("")
                    note.config(text="Mot de passe enregistré : laissez vide pour le garder.")
                return True

            def relever():
                actif = v_actif.get()
                v_actif.set(True)
                ok = enregistrer()
                v_actif.set(actif)
                ecrire_pref("mail_actif", bool(actif))
                if not ok:
                    return
                b_rel.state(["disabled"])
                etat.config(text="Relevé en cours…", foreground="#555")

                def fini(texte, erreur):
                    try:
                        b_rel.state(["!disabled"])
                        etat.config(text=texte, foreground="#b00020" if erreur else "#555")
                    except tk.TclError:
                        pass                                  # fenêtre fermée entre-temps
                self.relever_mail_maintenant(manuel=False, fini=fini)

            def oublier():
                ecrire_pref("mail_mdp", "")
                ecrire_pref("mail_actif", False)
                v_actif.set(False)
                note.config(text="Mot de passe oublié, relevé arrêté.")

            b = ttk.Frame(c, padding=(0, 12, 0, 0))
            b.grid(row=18, column=0, columnspan=2, sticky="we")
            ttk.Button(b, text="Enregistrer", command=lambda: enregistrer() and fen.destroy()).pack(side="left")
            b_rel = ttk.Button(b, text="Relever maintenant", command=relever)
            b_rel.pack(side="left", padx=6)
            ttk.Button(b, text="Oublier le mot de passe", command=oublier).pack(side="left")
            ttk.Button(b, text="Fermer", command=fen.destroy).pack(side="right")
            fen.bind("<Escape>", lambda e: fen.destroy())
            fen.grab_set()

        # ---- mise à jour automatique de l'exe -------------------------------------
        def verifier_maj(self, manuel=False):
            """Cherche une nouvelle PlanningPDF.exe sur GitHub (automatique : une fois par jour, en silence)."""
            import threading
            version, depot = version_build()
            fige = getattr(sys, "frozen", False) and sys.platform.startswith("win")
            if not fige or version is None:
                if manuel:
                    messagebox.showinfo("Mise à jour", (
                        "La mise à jour automatique concerne PlanningPDF.exe téléchargé depuis GitHub.\n\n"
                        + ("Ce programme a été lancé sans l'exe (planning_pdf.py)."
                           if not fige else
                           "Cet exe a été fabriqué sur ce PC (« Creer l'exe ») : il ne connaît pas votre dépôt GitHub. "
                           "Téléchargez une fois PlanningPDF.exe depuis la page « Releases » de GitHub : "
                           "les versions suivantes s'installeront ensuite toutes seules.")))
                return
            if self._maj_prete:
                if manuel:
                    messagebox.showinfo("Mise à jour", "La nouvelle version est déjà téléchargée : "
                                                       "elle s'installera à la fermeture du programme.")
                return
            aujourdhui = dt.date.today().isoformat()
            if not manuel and lire_prefs().get("maj_verifiee_le") == aujourdhui:
                return
            if manuel:
                self.statut.config(text="Recherche d'une nouvelle version…")

            def travail():
                try:
                    publiee = version_publiee(depot)
                    erreur = None
                except OSError as ex:
                    publiee, erreur = None, str(ex)
                self.after(0, lambda: self._resultat_maj(manuel, version, publiee, erreur))

            threading.Thread(target=travail, daemon=True).start()

        def _resultat_maj(self, manuel, version, publiee, erreur):
            if erreur:
                if manuel:
                    self.statut.config(text="")
                    messagebox.showwarning("Mise à jour", f"Vérification impossible : {erreur}.")
                return
            ecrire_pref("maj_verifiee_le", dt.date.today().isoformat())
            if publiee <= version:
                if manuel:
                    self.statut.config(text="")
                    messagebox.showinfo("Mise à jour", f"Vous avez la dernière version (n° {version}).")
                return
            pub = _PUBLICATIONS.get(version_build()[1]) or {}
            nom = f"version {pub['nom']}" if pub.get("nom") else f"n° {publiee}"
            notes = re.sub(r"\*\*|`", "", pub.get("notes", "")).strip()
            if len(notes) > 1200:
                notes = notes[:1200].rsplit("\n", 1)[0] + "\n…"
            if not messagebox.askyesno("Mise à jour disponible",
                                       f"Une nouvelle version de Planning PDF est disponible : {nom} "
                                       f"(vous avez la version {version_appli()}).\n\n"
                                       + (f"Nouveautés :\n{notes}\n\n" if notes else "")
                                       + "La télécharger et l'installer maintenant ?\n"
                                       "Votre planning, vos codes et vos réglages sont conservés."):
                return
            self._installer_maj(publiee)

        def _installer_maj(self, publiee):
            import subprocess
            import threading
            _, depot = version_build()
            exe = os.path.abspath(sys.executable)
            nouveau = os.path.join(os.path.dirname(exe), "PlanningPDF.nouveau.exe")

            def progression(pct):
                self.after(0, lambda: self.statut.config(
                    text=f"Téléchargement de la version {publiee}… {pct} %" if pct >= 0 else f"Téléchargement de la version {publiee}…"))

            def travail():
                try:
                    telecharger_exe(depot, nouveau, progression)
                    erreur = None
                except OSError as ex:
                    erreur = str(ex)
                self.after(0, lambda: fini(erreur))

            def fini(erreur):
                if erreur:
                    self.statut.config(text="")
                    messagebox.showerror("Mise à jour", f"Téléchargement impossible : {erreur}.")
                    return
                # PyInstaller « onefile » : deux processus (lanceur + programme) gardent l'exe ouvert
                pids = sorted({os.getpid(), os.getppid()})
                bat = os.path.join(tempfile.gettempdir(), "PlanningPDF_mise_a_jour.bat")
                try:
                    with open(bat, "w", encoding="utf-8", newline="") as f:
                        f.write(script_remplacement(exe, nouveau, pids))
                    subprocess.Popen(["cmd", "/c", bat], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                                     close_fds=True)
                except OSError as ex:
                    messagebox.showerror("Mise à jour", f"Installation impossible : {ex}")
                    return
                self._maj_prete = True
                self.statut.config(text=f"Version {publiee} prête : elle s'installera à la fermeture du programme.")
                if messagebox.askyesno("Mise à jour", f"La version {publiee} est téléchargée.\n\n"
                                                      "Fermer le programme maintenant pour l'installer ? "
                                                      "Il se relancera tout seul."):
                    self.quitter()

            threading.Thread(target=travail, daemon=True).start()

        def quitter(self):
            # reporte les dernières modifications (notes…) dans le PDF de sortie
            if self.modifie and self.pl.sortie and os.path.exists(self.pl.sortie):
                if messagebox.askyesno("Mettre à jour le PDF",
                                       "Le planning a été modifié.\n"
                                       f"Mettre à jour « {os.path.basename(self.pl.sortie)} » avant de quitter ?"):
                    self.maj_sortie()
            self.destroy()

    App().mainloop()


if __name__ == "__main__":
    lancer_interface()
