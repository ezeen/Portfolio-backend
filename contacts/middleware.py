from django.utils.deprecation import MiddlewareMixin

class DisableCSRFForContactForm(MiddlewareMixin):
    """
    Disable CSRF protection ONLY for the contact form creation endpoint.
    All other endpoints maintain CSRF protection.
    """
    def process_request(self, request):
        # Only disable CSRF for POST requests to /api/contacts/ (contact form submission)
        # Do NOT disable for other endpoints like /api/contacts/<id>/mark_read/
        if (request.path == '/api/contacts/' and 
            request.method == 'POST'):
            setattr(request, '_dont_enforce_csrf_checks', True)