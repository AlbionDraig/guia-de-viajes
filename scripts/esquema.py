"""
Validación de esquema para los YAML curados a mano en data/.
Falla rápido y con mensaje claro si algo quedó mal escrito, en vez de dejar
que el error aparezca silenciosamente en datos.json o en el sitio.
"""

from datetime import date
from pathlib import Path
from typing import Any, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Ciudad(BaseModel):
    # Una clave desconocida (un typo como `fuente_nivl`, o `fuente` en vez de
    # `fuente_nivel`) falla aquí en vez de perderse en silencio.
    model_config = ConfigDict(extra="forbid")

    id: str
    ciudad: str
    zona: str
    pais: str
    region: str
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    iso3: str | None = None
    iata: str | None = None
    nivel_manual: int | None = Field(default=None, ge=0, le=4)
    nivel_respaldo: int | None = Field(default=None, ge=0, le=4)
    nota: str | None = None
    # Procedencia del override subnacional. Opcionales por ahora para no romper los
    # nivel_manual existentes; pasarán a obligatorios cuando hay `nivel_manual` una vez
    # curadas sus fuentes (ADR 0010). scripts/vigilar_datos_vencidos.py ya los reporta.
    fuente_nivel: str | None = None
    verificado_nivel: date | None = None

    @model_validator(mode="after")
    def _procedencia_del_nivel(self) -> Self:
        if self.fuente_nivel is not None and not self.fuente_nivel.strip():
            raise ValueError(f"{self.id}: fuente_nivel no puede estar vacía")
        tiene_procedencia = self.fuente_nivel is not None or self.verificado_nivel is not None
        if tiene_procedencia and self.nivel_manual is None:
            raise ValueError(f"{self.id}: fuente_nivel/verificado_nivel solo aplican con nivel_manual")
        if self.verificado_nivel is not None and self.fuente_nivel is None:
            raise ValueError(f"{self.id}: verificado_nivel requiere fuente_nivel")
        return self


class CostoCiudad(BaseModel):
    vuelo: float = Field(ge=0)
    aloj_eco: float = Field(ge=0)
    pers_eco: float = Field(ge=0)
    aloj_med: float = Field(ge=0)
    pers_med: float = Field(ge=0)
    # Opcionales: no rompen las filas existentes. Ver scripts/migrar_procedencia.py
    # para poblarlos la primera vez y scripts/vigilar_datos_vencidos.py para el
    # aviso de filas que lleven mucho sin revisarse.
    fuente: str | None = None
    verificado: date | None = None


class EntradaPais(BaseModel):
    tipo: str
    texto: str
    estadia: str
    tarifa: float = Field(ge=0)
    fuente: str | None = None
    verificado: date | None = None


def cargar_ciudades(raiz: Path) -> list[dict[str, Any]]:
    crudo = yaml.safe_load((raiz / "data" / "ciudades.yml").read_text(encoding="utf-8"))
    ciudades = [Ciudad(**c) for c in crudo]
    ids = [c.id for c in ciudades]
    repetidos = {i for i in ids if ids.count(i) > 1}
    if repetidos:
        raise ValueError(f"ids de ciudad repetidos en ciudades.yml: {sorted(repetidos)}")
    return [c.model_dump(exclude_none=True) for c in ciudades]


def _cargar_dict(raiz: Path, archivo: str, modelo: type[BaseModel]) -> dict[str, dict[str, Any]]:
    crudo = yaml.safe_load((raiz / "data" / archivo).read_text(encoding="utf-8")) or {}
    return {clave: modelo(**v).model_dump() for clave, v in crudo.items()}


def cargar_costos(raiz: Path) -> dict[str, dict[str, Any]]:
    return _cargar_dict(raiz, "costos.yml", CostoCiudad)


def cargar_entradas(raiz: Path) -> dict[str, dict[str, Any]]:
    return _cargar_dict(raiz, "entradas.yml", EntradaPais)
