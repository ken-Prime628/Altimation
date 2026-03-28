from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User, Opportunity, Application, EmployerProfile, StudentProfile, JobseekerProfile


def index(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'index.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        role = request.POST.get('role')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, 'auth/register.html', {'error': 'Username already taken. Please choose another.'})

        user = User.objects.create_user(username=username, email=email, password=password, role=role)

        if role == 'employer':
            EmployerProfile.objects.create(user=user, company_name=f"{username} Corp")
        elif role == 'student':
            StudentProfile.objects.create(user=user)
        else:
            JobseekerProfile.objects.create(user=user)

        auth_login(request, user)
        return redirect('dashboard')

    return render(request, 'auth/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            auth_login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'auth/login.html', {'error': 'Invalid username or password.'})

    return render(request, 'auth/login.html')


def logout_view(request):
    auth_logout(request)
    return redirect('index')


@login_required(login_url='/login/')
def dashboard(request):
    user = request.user
    if user.role == 'employer':
        opportunities = Opportunity.objects.filter(employer=user).order_by('-created_at')
        stats = {
            'active_jobs': opportunities.filter(is_active=True).count(),
            'total_applications': sum(opp.applications.count() for opp in opportunities)
        }
        return render(request, 'dashboards/employer.html', {'opportunities': opportunities, 'stats': stats})
    else:
        opportunities = Opportunity.objects.filter(is_active=True).order_by('-created_at')[:6]
        for opp in opportunities:
            opp.tags_list = opp.tags.split(',') if opp.tags else []
        return render(request, 'dashboards/student.html', {'opportunities': opportunities})


def search_view(request):
    query = request.GET.get('q', '').strip()
    opp_type = request.GET.get('type', '').strip()

    results = Opportunity.objects.filter(is_active=True)

    if query:
        from django.db.models import Q
        results = results.filter(
            Q(title__icontains=query) |
            Q(tags__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query)
        )

    if opp_type:
        results = results.filter(opportunity_type=opp_type)

    results = results.distinct().order_by('-created_at')

    for opp in results:
        opp.tags_list = opp.tags.split(',') if opp.tags else []

    return render(request, 'search.html', {'results': results, 'query': query, 'opp_type': opp_type})


@login_required(login_url='/login/')
def post_job(request):
    if request.user.role != 'employer':
        return redirect('dashboard')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        opp_type = request.POST.get('opportunity_type', 'job')
        location = request.POST.get('location', '').strip()
        description = request.POST.get('description', '').strip()
        requirements = request.POST.get('requirements', '').strip()
        tags = request.POST.get('tags', '').strip()

        if not title or not location or not description:
            return render(request, 'dashboards/post_job.html', {
                'error': 'Please fill in all required fields.',
                'form_data': request.POST
            })

        Opportunity.objects.create(
            employer=request.user,
            title=title,
            opportunity_type=opp_type,
            location=location,
            description=description,
            requirements=requirements,
            tags=tags,
            is_active=True
        )

        return render(request, 'dashboards/post_job.html', {
            'success': f'"{title}" has been published successfully!'
        })

    return render(request, 'dashboards/post_job.html')


@login_required(login_url='/login/')
def applications_view(request):
    user = request.user
    if user.role == 'employer':
        opportunities = Opportunity.objects.filter(employer=user).prefetch_related('applications__applicant').order_by('-created_at')
        return render(request, 'dashboards/applications.html', {'opportunities': opportunities})
    else:
        applications = Application.objects.filter(applicant=user).select_related('opportunity__employer').order_by('-applied_at')
        return render(request, 'dashboards/applications.html', {'applications': applications})


def opportunity_detail(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk, is_active=True)
    tags = opportunity.tags.split(',') if opportunity.tags else []

    already_applied = False
    apply_error = None

    if request.user.is_authenticated:
        already_applied = Application.objects.filter(applicant=request.user, opportunity=opportunity).exists()

        if request.method == 'POST' and not already_applied and request.user != opportunity.employer:
            cover_letter = request.POST.get('cover_letter', '').strip()
            Application.objects.create(
                applicant=request.user,
                opportunity=opportunity,
                cover_letter=cover_letter
            )
            already_applied = True

    return render(request, 'opportunity_detail.html', {
        'opportunity': opportunity,
        'tags': tags,
        'already_applied': already_applied,
        'apply_error': apply_error
    })


@login_required(login_url='/login/')
def profile_view(request):
    user = request.user
    profile = None

    if user.role == 'employer':
        profile, _ = EmployerProfile.objects.get_or_create(user=user, defaults={'company_name': f"{user.username} Corp"})
    elif user.role == 'student':
        profile, _ = StudentProfile.objects.get_or_create(user=user)
    else:
        profile, _ = JobseekerProfile.objects.get_or_create(user=user)

    success = False
    if request.method == 'POST':
        # Update email
        email = request.POST.get('email', '').strip()
        if email:
            user.email = email
            user.save()

        if user.role == 'employer':
            profile.company_name = request.POST.get('company_name', profile.company_name)
            profile.company_website = request.POST.get('company_website', profile.company_website)
            profile.description = request.POST.get('description', profile.description)
        elif user.role == 'student':
            profile.university = request.POST.get('university', profile.university)
            profile.major = request.POST.get('major', profile.major)
            profile.skills = request.POST.get('skills', profile.skills)
        else:
            profile.current_title = request.POST.get('current_title', profile.current_title)
            profile.experience_years = int(request.POST.get('experience_years', profile.experience_years) or 0)
            profile.skills = request.POST.get('skills', profile.skills)

        profile.save()
        success = True

    return render(request, 'dashboards/profile.html', {'profile': profile, 'success': success})


@login_required(login_url='/login/')
def saved_view(request):
    return render(request, 'dashboards/saved.html')

