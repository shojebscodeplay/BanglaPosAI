from fastapi import HTTPException, status

class BanglaPosAIException(HTTPException):
    def __init__(self, message: str, code: int = 400):
        super().__init__(status_code=code, detail=message)

class SubscriptionExpired(BanglaPosAIException):
    def __init__(self):
        super().__init__(
            message="আপনার subscription শেষ হয়েছে। Payment করুন।",
            code=status.HTTP_403_FORBIDDEN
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