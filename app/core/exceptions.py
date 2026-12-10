from fastapi import HTTPException, status

class BanglaPosAIException(HTTPException):
    def __init__(self, message: str, code: int = 400, error_code: str | None = None):
        # error_code goes in the X-Error-Code header so the frontend can react
        # (e.g. send the user to the renewal page) without parsing the message.
        headers = {"X-Error-Code": error_code} if error_code else None
        super().__init__(status_code=code, detail=message, headers=headers)

class SubscriptionExpired(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="আপনার subscription শেষ হয়েছে। Renew করুন।",
            code=status.HTTP_403_FORBIDDEN,
            error_code="subscription_expired",
        )

class AccountDisabled(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="আপনার account বন্ধ করা হয়েছে। Admin-এর সাথে যোগাযোগ করুন।",
            code=status.HTTP_403_FORBIDDEN,
            error_code="account_disabled",
        )

class AdminOnly(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="এই পাতা শুধু admin-এর জন্য।",
            code=status.HTTP_403_FORBIDDEN,
            error_code="admin_only",
        )

class Unauthorized(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="আপনি login করেননি।",
            code=status.HTTP_401_UNAUTHORIZED
        )

class NotFound(BanglaPosAIException):
    def __init__(self, item: str):
        super().__init__(
            message=f"{item} পাওয়া যায়নি।",
            code=status.HTTP_404_NOT_FOUND
        )

class BusinessError(BanglaPosAIException):
    def __init__(self, message: str):
        super().__init__(
            message=message,
            code=status.HTTP_400_BAD_REQUEST
        )
        
class InvalidCredentials(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="ফোন নম্বর বা পাসওয়ার্ড সঠিক নয়।",
            code=status.HTTP_401_UNAUTHORIZED
        )

class UserNotFound(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="এই ফোন নম্বরে কোনো account নেই। প্রথমে register করুন।",
            code=status.HTTP_404_NOT_FOUND
        )

class DemoRestricted(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="ডেমো মোডে এটা করা যায় না। নিজের account খুলে ব্যবহার করুন।",
            code=status.HTTP_403_FORBIDDEN,
            error_code="demo_restricted",
        )
