class Plugin:
    def __init__(self, can_if, params):
        self.can_if = can_if
        self.params = params

    def run(self):
        # Example: Just return the value from params
        return {'success': True, 'response': f"Custom value: {self.params.get('value', 0)}"}
