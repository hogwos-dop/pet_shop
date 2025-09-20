from django.contrib import messages

def clear_messages(request):
    """
    Очищает все сообщения из хранилища
    """
    storage = messages.get_messages(request)
    for _ in storage:
        pass
    storage.used = True
