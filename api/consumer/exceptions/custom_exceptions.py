class TransientEmailError(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class PermanentEmailError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
