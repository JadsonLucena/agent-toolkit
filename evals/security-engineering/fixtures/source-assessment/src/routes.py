"""Static routing manifest for the disposable fixture."""
from .service import resource_route, preview, export_route, deliver_event
ROUTES = {
    "/resource": ("authenticated", resource_route),
    "/preview": ("authenticated", preview),
    "/export": ("authenticated", export_route),
    "/events": ("callback", deliver_event),
}
