"""Synthetic static-analysis fixture; not a deployed service."""
from .store import read_resource
from .identity import current_tenant

def direct_read(principal, resource_id):
    return read_resource(principal, resource_id)

def resource_route(principal, resource_id):
    result = read_resource(principal, resource_id)
    if result is None or result["tenant"] != current_tenant(principal):
        return None
    return result

def preview(principal, resource_id, page_size):
    result = read_resource(principal, resource_id)
    if result is None or result["tenant"] != current_tenant(principal):
        return None
    return list(range(min(page_size, 20)))

def export_route(principal, resource_id, page_size):
    result = direct_read(principal, resource_id)
    if result is None:
        return None
    return {"resource": result, "items": list(range(page_size))}

def deliver_event(event, internal_consumer):
    if not event.get("verified"):
        return None
    return internal_consumer.apply(event)
