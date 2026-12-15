import datetime
from api_geoprofs.models import AuditLog, Notification

def log(comment: str, user_id: int = None) -> bool:
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    if timestamp == None:
        return False
    if comment == None:
        return False
    if comment.__len__() > 255:
        return False

    log = AuditLog(comment=comment, timestamp=timestamp, user_id=user_id)
    log.save()
    return True

def notify(title: str, description: str, user_id: int) -> bool:
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    if timestamp == None:
        return False
    if title == None or description == None or user_id == None:
        return False

    notification = Notification(title=title, description=description, user_id=user_id, timestamp=timestamp)
    notification.save()
    return True