"""Sesión de requests compartida por los scripts de descarga, con reintentos
y backoff para no fallar la corrida diaria por un timeout aislado."""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def sesion_con_reintentos(intentos=3, backoff=1.0):
    s = requests.Session()
    retry = Retry(
        total=intentos,
        backoff_factor=backoff,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"],
    )
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s
