class UserService:
    def __init__(self):
        self.active_sessions = set()

    def login(self, username: str) -> bool:
        if not username:
            return False
        self.active_sessions.add(username)
        return True

    def logout(self, username: str) -> bool:
        self.active_sessions.discard(username)
        return True
