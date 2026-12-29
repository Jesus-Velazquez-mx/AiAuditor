from typing import Literal

from pydantic import BaseModel, Field


class hallazgoKpi(BaseModel):
    regla_evaluada: Literal[
        "venta_vs_presupuesto",
        "clientes_contactados",
        "clientes_con_venta",
    ] = Field(
        description="Nombre exacto del KPI evaluado."
    )
    cumple: bool = Field(
        description="true si lo dicho en la junta coincide con los datos SQL y cumple la meta; false si contradice los datos o está debajo de la meta."
    )
    observacion: str | None = Field(
        description="Explicación concreta comparando lo dicho en la transcripción con los datos reales de SQL, o null si no aplica."
    )
    alerta_kpi: str | None = Field(
        description="Alerta corta cuando cumple es false (incluir cifras reales), o null cuando cumple es true."
    )


class resultadoAuditoriaKpi(BaseModel):
    hallazgos: list[hallazgoKpi] = Field(
        description="Lista de evaluaciones de KPIs (hasta 3: venta_vs_presupuesto, clientes_contactados, clientes_con_venta)."
    )
