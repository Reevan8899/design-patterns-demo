"""Factory Method для создания уведомлений по имени канала."""

from abc import ABC, abstractmethod


class Notification(ABC):
    @abstractmethod
    def send(self, recipient: str, message: str) -> str:
        """Возвращает результат имитации отправки уведомления."""


class EmailNotification(Notification):
    def send(self, recipient: str, message: str) -> str:
        return f"[EMAIL] Кому: {recipient} | {message}"


class SMSNotification(Notification):
    def send(self, recipient: str, message: str) -> str:
        return f"[SMS] Кому: {recipient} | {message}"


class PushNotification(Notification):
    def send(self, recipient: str, message: str) -> str:
        return f"[PUSH] Кому: {recipient} | {message}"


class NotificationCreator(ABC):
    @abstractmethod
    def create(self) -> Notification:
        """Фабричный метод. Конкретный создатель выбирает продукт."""


class EmailCreator(NotificationCreator):
    def create(self) -> Notification:
        return EmailNotification()


class SMSCreator(NotificationCreator):
    def create(self) -> Notification:
        return SMSNotification()


class PushCreator(NotificationCreator):
    def create(self) -> Notification:
        return PushNotification()


class NotificationFactory:
    """Реестр создателей для выбора канала во время работы."""

    def __init__(self) -> None:
        self._creators: dict[str, NotificationCreator] = {
            "email": EmailCreator(),
            "sms": SMSCreator(),
            "push": PushCreator(),
        }

    def register(self, channel: str, creator: NotificationCreator) -> None:
        """Подключает создателя в этом экземпляре фабрики."""
        if not channel.strip():
            raise ValueError("Укажите имя канала.")
        if channel in self._creators:
            raise ValueError(f"Канал уже зарегистрирован: {channel}")
        self._creators[channel] = creator

    def create(self, channel: str) -> Notification:
        try:
            creator = self._creators[channel]
        except KeyError:
            raise ValueError(f"Неизвестный тип уведомления: {channel}") from None
        return creator.create()
