class RolesManager:
    def __init__(self, roles_list):
        self.roles = {r['id']: r for r in roles_list}

    def get(self, role_id):
        return self.roles.get(role_id)
