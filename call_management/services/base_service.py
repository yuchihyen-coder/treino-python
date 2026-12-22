from typing import Generic, Optional, TypeVar


T = TypeVar("T")


class BaseService(Generic[T]):

    def __init__(self):

        self._itens: list[T] = []

    def adicionar(self, item: T) -> None:

        self._itens.append(item)

    def buscar(self, item_id: int) -> Optional[T]:

        for item in self._itens:

            if getattr(item, "id") == item_id:
                return item

        return None

    def listar(self) -> list[T]:

        return self._itens

    def remover(self, item_id: int) -> bool:

        item = self.buscar(item_id)

        if item is None:
            return False

        self._itens.remove(item)
        return True
