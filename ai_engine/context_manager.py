
class ContextManager:

    def __init__(self, max_messages=20):
        self.max_messages = max_messages

    def get_context(self, history):

        if len(history) <= self.max_messages:
            return history

        return history[-self.max_messages:]
