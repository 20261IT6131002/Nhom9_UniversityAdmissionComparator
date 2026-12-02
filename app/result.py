
def ok(message="", data=None, toast="success", errors=None):
    return {
        "ok": True,
        "message": message,
        "toast": toast,
        "errors": errors or {},
        "data": data,
    }


def fail(message="", errors=None, toast="error", data=None):
    return {
        "ok": False,
        "message": message,
        "toast": toast,
        "errors": errors or {},
        "data": data,
    }
