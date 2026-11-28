# python:3.12-slim, pineada por digest para builds reproducibles (el pipeline
# corre a diario y hace commits automáticos: no queremos que una imagen nueva
# cambie de comportamiento sin que quede registrado en un PR de Dependabot).
FROM python:3.12-slim@sha256:229a2c5bfa27522db7815ea81f9bed70af17ccb9de9fc7ad142b1877b5830d36

WORKDIR /app

# Las dependencias salen de uv.lock (versiones exactas, con hashes), igual que
# en local y en CI. El entorno vive en /opt/venv, fuera de /app, para que los
# volúmenes que docker-compose monta en /app/* no lo tapen.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml uv.lock .python-version ./
RUN pip install --no-cache-dir uv==0.13.8 \
 && uv sync --frozen --no-dev --no-cache

COPY scripts/ scripts/

# data/ y web/ NO se copian: son el estado versionado en git, se montan como
# volumen al correr el contenedor para que lo que escriba el pipeline quede
# en el repo, no atrapado dentro de una capa de la imagen.
ENTRYPOINT ["python"]
CMD ["scripts/build.py"]
