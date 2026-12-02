from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import List


class Libro:
    def __init__(self, isbn: str, titulo: str, autor: str, disponibles: int):
        if disponibles < 0:
            raise ValueError("La cantidad inicial de ejemplares no puede ser negativa.")
        self._isbn: str = isbn
        self._titulo: str = titulo
        self._autor: str = autor
        self._disponibles: int = disponibles

    @property
    def isbn(self) -> str:
        return self._isbn

    @property
    def titulo(self) -> str:
        return self._titulo

    @property
    def autor(self) -> str:
        return self._autor

    @property
    def disponibles(self) -> int:
        return self._disponibles

    def esta_disponible(self) -> bool:
        return self._disponibles > 0

    def prestar(self) -> None:
        if not self.esta_disponible():
            raise ValueError(f"No hay ejemplares disponibles del libro '{self._titulo}'.")
        self._disponibles -= 1

    def devolver(self) -> None:
        self._disponibles += 1


class Lector(ABC):
    def __init__(self, codigo: str, nombre: str):
        self._codigo: str = codigo
        self._nombre: str = nombre

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    @abstractmethod
    def tipo_perfil(self) -> str:
        pass

    @abstractmethod
    def limite_libros(self) -> int:
        pass

    @abstractmethod
    def dias_plazo(self) -> int:
        pass

    @abstractmethod
    def tarifa_mora_diaria(self) -> float:
        pass

    def calcular_mora(self, dias_retraso: int) -> float:
        if dias_retraso <= 0:
            return 0.0
        return round(dias_retraso * self.tarifa_mora_diaria(), 2)


class Estudiante(Lector):
    @property
    def tipo_perfil(self) -> str:
        return "Estudiante"

    def limite_libros(self) -> int:
        return 2

    def dias_plazo(self) -> int:
        return 7

    def tarifa_mora_diaria(self) -> float:
        return 1.00


class Docente(Lector):
    @property
    def tipo_perfil(self) -> str:
        return "Docente"

    def limite_libros(self) -> int:
        return 5

    def dias_plazo(self) -> int:
        return 15

    def tarifa_mora_diaria(self) -> float:
        return 0.50


class DetallePrestamo:
    def __init__(self, libro: Libro, fecha_devolucion_estimada: date):
        self._libro: Libro = libro
        self._fecha_devolucion_estimada: date = fecha_devolucion_estimada

    @property
    def libro(self) -> Libro:
        return self._libro

    @property
    def fecha_devolucion_estimada(self) -> date:
        return self._fecha_devolucion_estimada


class Prestamo:
    def __init__(self, id_prestamo: int, lector: Lector, fecha_inicio: date | None = None):
        self._id_prestamo: int = id_prestamo
        self._lector: Lector = lector
        self._fecha_inicio: date = fecha_inicio if fecha_inicio else date.today()
        self._detalles: List[DetallePrestamo] = []
        self._estado: str = "BORRADOR"

    @property
    def id_prestamo(self) -> int:
        return self._id_prestamo

    @property
    def lector(self) -> Lector:
        return self._lector

    @property
    def fecha_inicio(self) -> date:
        return self._fecha_inicio

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def detalles(self) -> List[DetallePrestamo]:
        return list(self._detalles)

    def agregar_libro(self, libro: Libro) -> None:
        if self._estado != "BORRADOR":
            raise ValueError("No se pueden agregar libros a un préstamo ya confirmado.")

        if not libro.esta_disponible():
            raise ValueError(f"El libro '{libro.titulo}' no cuenta con ejemplares disponibles (Stock: 0).")

        if len(self._detalles) >= self._lector.limite_libros():
            raise ValueError(
                f"El perfil {self._lector.tipo_perfil} solo permite hasta "
                f"{self._lector.limite_libros()} libros en simultáneo."
            )

        for detalle in self._detalles:
            if detalle.libro.isbn == libro.isbn:
                raise ValueError(f"El libro '{libro.titulo}' ya fue agregado a esta ficha.")

        fecha_limite = self._fecha_inicio + timedelta(days=self._lector.dias_plazo())
        nuevo_detalle = DetallePrestamo(libro, fecha_limite)
        self._detalles.append(nuevo_detalle)

    def quitar_libro(self, isbn: str) -> None:
        if self._estado != "BORRADOR":
            raise ValueError("No se pueden quitar libros de un préstamo confirmado.")

        for i, detalle in enumerate(self._detalles):
            if detalle.libro.isbn == isbn:
                self._detalles.pop(i)
                return
        raise ValueError("El libro seleccionado no se encuentra en la ficha actual.")

    def confirmar_prestamo(self) -> None:
        if self._estado != "BORRADOR":
            raise ValueError("Este préstamo ya fue procesado anteriormente.")

        if not self._detalles:
            raise ValueError("Debe agregar al menos un libro antes de confirmar el préstamo.")

        for detalle in self._detalles:
            if not detalle.libro.esta_disponible():
                raise ValueError(f"Stock insuficiente para '{detalle.libro.titulo}'.")

        for detalle in self._detalles:
            detalle.libro.prestar()

        self._estado = "ACTIVO"

    def procesar_devolucion(self, fecha_real: date) -> float:
        if self._estado != "ACTIVO":
            raise ValueError("Solo se pueden devolver préstamos que estén en estado ACTIVO.")

        dias_retraso = 0
        for detalle in self._detalles:
            detalle.libro.devolver()
            retraso_item = (fecha_real - detalle.fecha_devolucion_estimada).days
            if retraso_item > dias_retraso:
                dias_retraso = retraso_item

        self._estado = "DEVUELTO"
        return self._lector.calcular_mora(dias_retraso)
