from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

@login_required
def role_redirect(request):

    role = request.user.role

    if role == 'ADMIN':
        return redirect('admin_dashboard')

    elif role == 'ORGANIZER':
        return redirect('organizer_dashboard')

    elif role == 'VOLUNTEER':
        return redirect('volunteer_dashboard')

    elif role == 'ZONE_LEAD':
        return redirect('zone_lead_dashboard')

    return redirect('login')


@login_required
def my_profile(request):

    if request.user.role != 'VOLUNTEER':
        return redirect('login')

    user = request.user

    if request.method == 'POST':

        user.first_name = request.POST.get(
            'first_name', ''
        ).strip()

        user.last_name = request.POST.get(
            'last_name', ''
        ).strip()

        user.email = request.POST.get(
            'email', ''
        ).strip()

        user.phone_number = request.POST.get(
            'phone_number', ''
        ).strip()

        user.save()

        messages.success(
            request,
            'Your profile has been updated successfully!'
        )

        return redirect('my_profile')

    return render(
        request,
        'accounts/my_profile.html',
        {'profile_user': user}
    )
