"""No real data or external connection."""
def read_resource(principal, resource_id):
    return {"id": resource_id, "tenant": "fixture-tenant-a", "name": "fixture"}
