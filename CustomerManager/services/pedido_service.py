from __future__ import annotations

import math
from decimal import Decimal, InvalidOperation


class PedidoDadosInvalidosError(ValueError):
    pass


class PedidoService:
    @staticmethod
    def validar_valor(valor: object) -> float:
        if isinstance(valor, bool):
            raise PedidoDadosInvalidosError("O valor do pedido e invalido.")

        try:
            valor_decimal = Decimal(str(valor))
        except (InvalidOperation, ValueError):
            raise PedidoDadosInvalidosError(
                "O valor do pedido e invalido."
            ) from None

        if not valor_decimal.is_finite():
            raise PedidoDadosInvalidosError("O valor do pedido e invalido.")

        if valor_decimal < 0:
            raise PedidoDadosInvalidosError(
                "O valor do pedido nao pode ser negativo."
            )

        valor_float = float(valor_decimal)
        if not math.isfinite(valor_float):
            raise PedidoDadosInvalidosError("O valor do pedido e invalido.")

        return valor_float