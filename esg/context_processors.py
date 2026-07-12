from .models import ESGConfiguration, Notification


def esg_context(request):
    context = {}
    if request.user.is_authenticated:
        context['unread_notifications'] = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()

    try:
        config = ESGConfiguration.objects.first()
        if config:
            context['org_name'] = config.organization_name
    except:
        context['org_name'] = 'EcoSphere'

    return context
