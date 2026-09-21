from app.schemas import Concurso, FiltrosIn, FiltrosOut
from typing import Optional

from sqlalchemy.orm import Session

from app.database.models import Filtros
from app.schemas import Concurso, FiltrosIn

FILTROS_ID = 1

def _serializa_estado(estado: dict[str, float]) -> str:
    return ",".join(f"{uf.upper().strip()}:{salario}" for uf, salario in estado.items())


def _deserializa_estado(texto: Optional[str]) -> Optional[dict[str, float]]:
    if not texto:
        return None
    resultado = {}
    for par in texto.split(","):
        uf, salario = par.split(":")
        resultado[uf] = float(salario)
    return resultado


def filtros_para_saida(filtros: Filtros) -> FiltrosOut:
    return FiltrosOut(
        estado=_deserializa_estado(filtros.estado),
        email=filtros.email,
    )


def obter_filtros(db: Session) -> Filtros:
    filtros = db.get(Filtros, FILTROS_ID)
    if filtros is None:
        filtros = Filtros(id=FILTROS_ID)
        db.add(filtros)
        db.commit()
        db.refresh(filtros)
    return filtros


def atualizar_filtros(db: Session, dados: FiltrosIn) -> Filtros:
    filtros = obter_filtros(db)
    filtros.estado = _serializa_estado(dados.estado) if dados.estado else None
    filtros.email = dados.email
    db.commit()
    db.refresh(filtros)
    return filtros


def _normaliza(texto: Optional[str]) -> Optional[str]:
    return texto.strip().lower() if texto else None


def concurso_atende_filtros(concurso: Concurso, filtros: Filtros) -> bool:
    estado_salarios = _deserializa_estado(filtros.estado)
    if not estado_salarios:
        return True

    estado_salarios_norm = {_normaliza(uf): salario for uf, salario in estado_salarios.items()}
    uf_concurso = _normaliza(concurso.estado)

    if uf_concurso is None:
        salario_minimo = min(estado_salarios_norm.values())
    elif uf_concurso in estado_salarios_norm:
        salario_minimo = estado_salarios_norm[uf_concurso]
    else:
        return False

    if concurso.salario is None or concurso.salario < salario_minimo:
        return False

    return True