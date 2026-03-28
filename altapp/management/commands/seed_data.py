from django.core.management.base import BaseCommand
from altapp.models import User, EmployerProfile, StudentProfile, JobseekerProfile, Opportunity


class Command(BaseCommand):
    help = 'Seeds the database with demo opportunities and users'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding demo data...')

        # --- Create demo employer users ---
        employers_data = [
            {'username': 'techflow', 'company': 'TechFlow Inc.', 'email': 'hr@techflow.io'},
            {'username': 'nexacorp', 'company': 'Nexa Corporation', 'email': 'jobs@nexacorp.com'},
            {'username': 'globalreach', 'company': 'Global Reach Ltd.', 'email': 'careers@globalreach.org'},
        ]
        employers = []
        for ed in employers_data:
            user, created = User.objects.get_or_create(
                username=ed['username'],
                defaults={'email': ed['email'], 'role': 'employer'}
            )
            if created:
                user.set_password('Demo1234!')
                user.save()
                EmployerProfile.objects.create(user=user, company_name=ed['company'])
            employers.append(user)
            self.stdout.write(f'  {"Created" if created else "Found"} employer: {ed["username"]}')

        # --- Create demo student user ---
        student, created = User.objects.get_or_create(
            username='demostudent',
            defaults={'email': 'student@example.com', 'role': 'student'}
        )
        if created:
            student.set_password('Demo1234!')
            student.save()
            StudentProfile.objects.create(user=student, university='MIT', major='Computer Science', skills='Python,React,Machine Learning')
        self.stdout.write(f'  {"Created" if created else "Found"} student: demostudent')

        # --- Create Opportunities ---
        opportunities = [
            {
                'employer': employers[0],
                'title': 'Senior Frontend Engineer',
                'opportunity_type': 'job',
                'location': 'San Francisco, CA (Remote)',
                'description': 'Join our world-class engineering team to build next-generation web experiences using React, TypeScript, and modern tooling. You will work closely with product and design teams to deliver stunning, high-performance interfaces.',
                'requirements': '3+ years React experience, TypeScript, solid CSS fundamentals, experience with design systems.',
                'tags': 'React,TypeScript,Remote,Frontend,Engineering',
                'is_active': True,
            },
            {
                'employer': employers[0],
                'title': 'Machine Learning Intern',
                'opportunity_type': 'internship',
                'location': 'Remote',
                'description': 'Work alongside our AI research team on cutting-edge ML models. You will contribute to data pipelines, model training, evaluation, and deployment for real-world production systems.',
                'requirements': 'Currently pursuing CS/Data Science degree, Python, familiarity with PyTorch or TensorFlow.',
                'tags': 'Python,Machine Learning,Internship,AI,Remote',
                'is_active': True,
            },
            {
                'employer': employers[1],
                'title': 'Product Designer',
                'opportunity_type': 'job',
                'location': 'New York, NY',
                'description': 'Shape the future of our enterprise SaaS product. You will own end-to-end design flows from research and ideation through to detailed UI specs and handoff, using Figma and our own design system.',
                'requirements': '2+ years product design experience, proficiency in Figma, strong portfolio demonstrating systems thinking.',
                'tags': 'Design,Figma,UX,Product,New York',
                'is_active': True,
            },
            {
                'employer': employers[1],
                'title': 'STEM Excellence Scholarship',
                'opportunity_type': 'scholarship',
                'location': 'Global (Online Application)',
                'description': 'Nexa Corporation awards $15,000 in scholarships annually to outstanding STEM students worldwide. Recipients also gain access to exclusive mentorship sessions with our engineering leadership.',
                'requirements': 'Current undergraduate or graduate student, 3.5+ GPA, STEM major, essay submission.',
                'tags': 'Scholarship,STEM,Engineering,Global,Student',
                'is_active': True,
            },
            {
                'employer': employers[2],
                'title': 'Full-Stack Freelance Developer',
                'opportunity_type': 'freelance',
                'location': 'Remote (Worldwide)',
                'description': 'We are looking for talented freelance developers for ongoing project-based work. Projects range from landing pages to complex SaaS features. Flexible hours and competitive rates.',
                'requirements': 'Strong portfolio, proficiency in at least one backend (Django, Node, Rails) and one frontend framework.',
                'tags': 'Freelance,Remote,Django,Node,Full-Stack',
                'is_active': True,
            },
            {
                'employer': employers[2],
                'title': 'Global Marketing Coordinator',
                'opportunity_type': 'job',
                'location': 'London, UK (Hybrid)',
                'description': 'Drive our global marketing campaigns across digital channels. You will manage content calendars, paid campaigns, community partnerships, and analyse performance data to maximise reach and conversion.',
                'requirements': 'Marketing degree or 2+ years experience, experience with Google Ads and Meta Ads Manager, strong analytics skills.',
                'tags': 'Marketing,London,Hybrid,Analytics,Growth',
                'is_active': True,
            },
        ]

        for opp_data in opportunities:
            opp, created = Opportunity.objects.get_or_create(
                title=opp_data['title'],
                employer=opp_data['employer'],
                defaults={k: v for k, v in opp_data.items() if k not in ('title', 'employer')}
            )
            self.stdout.write(f'  {"Created" if created else "Found"} opportunity: {opp.title}')

        self.stdout.write(self.style.SUCCESS('\nDone! Database seeded with demo data.'))
        self.stdout.write('\nDemo credentials:')
        self.stdout.write('  Employer: techflow / Demo1234!')
        self.stdout.write('  Student:  demostudent / Demo1234!')
