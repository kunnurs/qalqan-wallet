class WalletError(Exception):
    pass

class UserNotFound(WalletError):
    pass

class InvalidCredentials(WalletError):
    pass

class InsufficientBalance(WalletError):
    pass

class InvalidTransfer(WalletError):
    pass
