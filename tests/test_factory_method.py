import pytest

from patterns.creational.factory_method import (
    EmailCreator,
    EmailNotification,
    Notification,
    NotificationCreator,
    NotificationFactory,
    PushNotification,
    SMSCreator,
    SMSNotification,
)


@pytest.mark.parametrize(("channel", "product", "prefix"), [
    ("email", EmailNotification, "[EMAIL]"),
    ("sms", SMSNotification, "[SMS]"),
    ("push", PushNotification, "[PUSH]"),
])
def test_builtin_channels_produce_distinct_notifications(channel, product, prefix):
    factory = NotificationFactory()
    notification = factory.create(channel)
    assert isinstance(notification, product)
    assert notification.send("user", "Заказ принят") == f"{prefix} Кому: user | Заказ принят"
    assert factory.create(channel) is not notification


def test_register_telegram_without_editing_existing_creators():
    class TelegramNotification(Notification):
        def send(self, recipient, message):
            return f"[TG] {recipient} | {message}"

    class TelegramCreator(NotificationCreator):
        def create(self):
            return TelegramNotification()

    factory = NotificationFactory()
    factory.register("telegram", TelegramCreator())
    assert factory.create("telegram").send("@demo", "Привет") == "[TG] @demo | Привет"
    assert isinstance(factory.create("sms"), SMSNotification)
    with pytest.raises(ValueError, match="Неизвестный тип уведомления: telegram"):
        NotificationFactory().create("telegram")


def test_unknown_channel_reports_the_requested_name():
    with pytest.raises(ValueError, match="Неизвестный тип уведомления: fax"):
        NotificationFactory().create("fax")


def test_duplicate_registration_preserves_existing_creator():
    factory = NotificationFactory()
    with pytest.raises(ValueError, match="уже зарегистрирован"):
        factory.register("email", SMSCreator())
    assert isinstance(factory.create("email"), EmailNotification)


def test_blank_registration_is_rejected():
    with pytest.raises(ValueError, match="Укажите имя"):
        NotificationFactory().register(" ", EmailCreator())
