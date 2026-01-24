from django.shortcuts import render
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from app.forms import REFRegistrationForm
from .models import REFRegistration, REFSummit
from authentication.email_utils import send_ref_registration_user_email, send_ref_registration_admin_email
from datetime import datetime
from core.exception_handler import handle_view_exceptions, log_form_submission
from core.email_validator import validate_email_comprehensive

@handle_view_exceptions
def index(request):
    return render(request, 'platforms/index.html')

@handle_view_exceptions
def investor_hub(request):
    return render(request, 'platforms/investor_hub.html')

@handle_view_exceptions
def health_dialogue_v2(request):
    return render(request, 'platforms/health_dialogue_v2.html')

@handle_view_exceptions
def rural_forum(request):
    return render(request, 'platforms/rural_forum.html')

@handle_view_exceptions
def project_future(request):
    return render(request, 'platforms/project_future.html')

@handle_view_exceptions
def gaushala(request):
    return render(request, 'platforms/gaushala.html')

@handle_view_exceptions
def summit(request):
    return render(request, 'platforms/summit.html')

@handle_view_exceptions
def ref_2025_summit(request):
    return render(request, 'platforms/ref_2025_summit.html')

@handle_view_exceptions
def ref_2024_summit(request):
    return render(request, 'platforms/ref_2024_summit.html')

@handle_view_exceptions
def registration(request):
    return render(request, 'platforms/registration.html')

@handle_view_exceptions
def sustainability(request):
    return render(request, 'platforms/sustainability.html')

@handle_view_exceptions
def brand_india(request):
    return render(request, 'platforms/brand_india.html')

@handle_view_exceptions
def innovation(request):
    return render(request, 'platforms/innovation.html')

@handle_view_exceptions
def investments(request):
    return render(request, 'platforms/investments.html')

@handle_view_exceptions
def technology(request):
    return render(request, 'platforms/technology.html')

@handle_view_exceptions
def global_trade(request):
    return render(request, 'platforms/global_trade.html')

@handle_view_exceptions
def ref_registration(request):
    if request.method == 'POST':
        print(f"\n[REF REGISTRATION] POST data received:")
        for key, value in request.POST.items():
            print(f"  {key}: {value}")

        form = REFRegistrationForm(request.POST)
        if form.is_valid():
            try:
                print("[REF REGISTRATION] Form is valid, creating registration...")

                # Validate email before saving
                email = form.cleaned_data.get('email')
                try:
                    validated_email = validate_email_comprehensive(email)
                    form.cleaned_data['email'] = validated_email
                except ValidationError as e:
                    messages.error(request, str(e))
                    log_form_submission('ref_registration', request, form.cleaned_data, success=False)
                    return render(request, 'platforms/ref_registration.html', {'form': form})

                summit = REFSummit.objects.filter(year=2026).first()  # type: ignore
                if not summit:
                    summit = REFSummit.objects.create(  # type: ignore
                        title="Rural Economic Forum 2026",
                        year=2026,
                        date_from=datetime(2026, 3, 15).date(),
                        date_to=datetime(2026, 3, 17).date(),
                        venue="To be announced",
                        description="Rural Economic Forum 2026",
                        registration_open=True
                    )

                registration = form.save(commit=False)
                registration.summit = summit
                registration.save()

                print(f"[REF REGISTRATION] Registration saved successfully - ID: {registration.id}")

                registration_details = {
                    'full_name': registration.full_name,
                    'email': registration.email,
                    'phone': registration.phone,
                    'organization': registration.organization,
                    'position': registration.position,
                    'country': registration.country,
                    'area_of_interest': registration.area_of_interest,
                    'dietary_requirements': registration.dietary_requirements,
                    'accommodation_needed': registration.accommodation_needed,
                    'payment_mode': registration.get_payment_mode_display(),
                    'payment_done': registration.payment_done,
                    'created_at': registration.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                }

                user_email_sent = send_ref_registration_user_email(
                    registration.email,
                    registration.full_name,
                    registration_details
                )

                admin_email = getattr(settings, 'ADMIN_EMAIL', None)
                admin_email_sent = False
                if admin_email:
                    admin_email_sent = send_ref_registration_admin_email(
                        admin_email,
                        registration_details
                    )

                if user_email_sent:
                    messages.success(request, 'Thank you for registering for REF 2026! A confirmation email has been sent to your email address.')
                else:
                    messages.warning(request, 'Registration saved successfully, but we encountered an issue sending the confirmation email. Our team will contact you shortly.')

                log_form_submission('ref_registration', request, registration_details, success=True)
                return render(request, 'platforms/ref_registration.html', {'success': True, 'form': REFRegistrationForm()})
            except Exception as e:
                print(f"[ERROR] Error processing REF registration: {e}")
                import traceback
                traceback.print_exc()
                messages.error(request, 'An error occurred while processing your registration. Please try again.')
                log_form_submission('ref_registration', request, form.cleaned_data if hasattr(form, 'cleaned_data') else None, success=False)
                return render(request, 'platforms/ref_registration.html', {'form': form})
        else:
            print(f"\n[ERROR] Form is INVALID. Errors:")
            for field, errors in form.errors.items():
                print(f"  {field}: {errors}")
            messages.error(request, 'Please correct the errors in the form.')
            log_form_submission('ref_registration', request, None, success=False)
            return render(request, 'platforms/ref_registration.html', {'form': form})
    else:
        form = REFRegistrationForm()
    return render(request, 'platforms/ref_registration.html', {'form': form})
