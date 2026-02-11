from django import forms
from .models import Contact, Faq
from newsletter.models import NewsletterSubscriber
from platforms.models import REFRegistration, REFSummit
from events.models import EventRegistration, Event

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['full_name', 'email', 'phone', 'organization', 'subject', 'message']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number',
                'type': 'tel'  # HTML5 tel input for better mobile support
            }),
            'organization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your organization name'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter the subject'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your message',
                'rows': 4
            }),
        }

class NewsletterSubscriptionForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ['email', 'first_name', 'last_name', 'organization', 'country']
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address',
                'required': True
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name'
            }),
            'organization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Organization (optional)'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Country (optional)'
            }),
        }

class REFRegistrationForm(forms.ModelForm):
    class Meta:
        model = REFRegistration
        fields = [
            'full_name', 'email', 'phone', 'organization', 'position',
            'country', 'area_of_interest', 'dietary_requirements', 'accommodation_needed',
            'payment_mode'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name',
                'required': True
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address',
                'required': True
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number',
                'required': True
            }),
            'organization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your organization name',
                'required': True
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your position/designation',
                'required': True
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your country',
                'required': True
            }),
            'area_of_interest': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your areas of interest for the summit',
                'rows': 3,
                'required': True
            }),
            'dietary_requirements': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Any dietary requirements (optional)'
            }),
            'accommodation_needed': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'payment_mode': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
        }

class EventRegistrationForm(forms.ModelForm):
    class Meta:
        model = EventRegistration
        fields = [
            'full_name', 'email', 'phone', 'organization', 'position',
            'country', 'dietary_requirements', 'special_requirements'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name',
                'required': True
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address',
                'required': True
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number'
            }),
            'organization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your organization name'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your position/designation'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your country'
            }),
            'dietary_requirements': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Any dietary requirements (optional)'
            }),
            'special_requirements': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Any special requirements or accommodations needed',
                'rows': 3
            }),
        }

class JoinUsForm(forms.Form):
    MEMBERSHIP_TYPES = (
        ('individual', 'Individual Membership'),
        ('corporate', 'Corporate Membership'),
        ('institutional', 'Institutional Membership'),
        ('student', 'Student Membership'),
    )
    
    INTEREST_AREAS = (
        ('rural_development', 'Rural Development'),
        ('healthcare', 'Healthcare'),
        ('technology', 'Technology & Innovation'),
        ('sustainability', 'Sustainability'),
        ('investment', 'Investment & Finance'),
        ('policy', 'Policy & Governance'),
        ('education', 'Education'),
        ('entrepreneurship', 'Entrepreneurship'),
    )
    
    # Personal Information
    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address'
        })
    )
    phone = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your phone number'
        })
    )
    country = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your country'
        })
    )
    
    # Membership Details
    membership_type = forms.ChoiceField(
        choices=MEMBERSHIP_TYPES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    organization = forms.CharField(
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Organization name (if applicable)'
        })
    )
    position = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your position/designation'
        })
    )
    
    # Interest Areas
    areas_of_interest = forms.MultipleChoiceField(
        choices=INTEREST_AREAS,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input'
        })
    )
    
    # Additional Information
    bio = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Tell us about yourself and your interest in joining us',
            'rows': 4
        })
    )
    experience = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Relevant experience (optional)',
            'rows': 3
        })
    )
    
    # Agreement
    terms_accepted = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

class PartnershipForm(forms.Form):
    PARTNERSHIP_TYPES = (
        ('strategic', 'Strategic Partnership'),
        ('corporate', 'Corporate Partnership'),
        ('academic', 'Academic Partnership'),
        ('government', 'Government Partnership'),
        ('ngo', 'NGO Partnership'),
        ('media', 'Media Partnership'),
        ('sponsor', 'Event Sponsorship'),
    )
    
    # Organization Details
    organization_name = forms.CharField(
        max_length=300,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter organization name'
        })
    )
    organization_type = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Type of organization (e.g., Corporation, NGO, Government)'
        })
    )
    website = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': 'Organization website (optional)'
        })
    )
    
    # Contact Person
    contact_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contact person name'
        })
    )
    contact_email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contact email address'
        })
    )
    contact_phone = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contact phone number'
        })
    )
    position = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contact person position'
        })
    )
    
    # Partnership Details
    partnership_type = forms.ChoiceField(
        choices=PARTNERSHIP_TYPES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    partnership_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Describe the partnership opportunity and your proposals',
            'rows': 5
        })
    )
    expected_outcomes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'What outcomes do you expect from this partnership? (optional)',
            'rows': 3
        })
    )
    
    # Resources & Commitment
    resources_offered = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'What resources can you offer? (funding, expertise, network, etc.)',
            'rows': 3
        })
    )
    timeline = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Proposed timeline (optional)'
        })
    )


class MembershipApplicationForm(forms.ModelForm):
    """
    Comprehensive Django form for membership applications with validation.
    Matches the 3-step modal wizard from the join page.
    """

    class Meta:
        from .models import MembershipApplication
        model = MembershipApplication
        fields = [
            'membership_scope', 'privacy_policy_accepted',
            'contact_name', 'contact_title', 'contact_email', 'contact_phone', 'contact_linkedin',
            'org_name', 'org_industry', 'org_size', 'org_turnover', 'org_website', 'org_description',
            'membership_tier_name', 'membership_price', 'membership_category',
            'membership_interests', 'membership_motivation', 'membership_contribution',
            'preferred_start_date', 'referral_source',
            # Referral details
            'has_referral_code', 'referral_code_used', 'referral_type', 'referrer_name',
            # Document uploads (required only for national)
            'balance_sheet', 'incorporation_certificate', 'tax_certificate',
            # Agreements
            'terms_agreed', 'communications_consent'
        ]
        widgets = {
            'membership_scope': forms.HiddenInput(),
            'privacy_policy_accepted': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'contact_name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'contact_title': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'contact_email': forms.EmailInput(attrs={'class': 'form-control', 'required': True}),
            'contact_phone': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'contact_linkedin': forms.URLInput(attrs={'class': 'form-control'}),
            'org_name': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'org_industry': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'org_size': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'org_turnover': forms.TextInput(attrs={'class': 'form-control'}),
            'org_website': forms.URLInput(attrs={'class': 'form-control'}),
            'org_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'required': True}),
            'membership_interests': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'membership_motivation': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'required': True}),
            'membership_contribution': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'preferred_start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'referral_source': forms.TextInput(attrs={'class': 'form-control'}),
            # Referral fields
            'has_referral_code': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'referral_code_used': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., IC-A7K9X2M4'}),
            'referral_type': forms.TextInput(attrs={'class': 'form-control'}),
            'referrer_name': forms.TextInput(attrs={'class': 'form-control'}),
            # Document uploads
            'balance_sheet': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf'}),
            'incorporation_certificate': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf'}),
            'tax_certificate': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf'}),
            # Agreements
            'terms_agreed': forms.CheckboxInput(attrs={'class': 'form-check-input', 'required': True}),
            'communications_consent': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_contact_email(self):
        email = self.cleaned_data.get('contact_email')
        if email:
            email = email.lower().strip()
        return email

    def clean_contact_phone(self):
        phone = self.cleaned_data.get('contact_phone')
        if phone:
            phone = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return phone

    def _validate_pdf_file(self, file, field_label):
        """Validate a PDF file — checks extension, size, AND magic bytes (anti-tampering)."""
        if not file:
            return file
        # Check extension
        if not file.name.lower().endswith('.pdf'):
            raise forms.ValidationError(f'Only PDF files are allowed for {field_label}.')
        # Check size (10MB limit)
        if file.size > 10 * 1024 * 1024:
            raise forms.ValidationError(f'{field_label} file size must be less than 10MB.')
        # SECURITY: Verify PDF magic bytes — prevents renamed malicious files
        file.seek(0)
        header = file.read(5)
        file.seek(0)
        if header != b'%PDF-':
            raise forms.ValidationError(f'{field_label} is not a valid PDF file.')
        return file

    def clean_balance_sheet(self):
        return self._validate_pdf_file(self.cleaned_data.get('balance_sheet'), 'Balance sheet')

    def clean_incorporation_certificate(self):
        return self._validate_pdf_file(self.cleaned_data.get('incorporation_certificate'), 'Incorporation certificate')

    def clean_tax_certificate(self):
        return self._validate_pdf_file(self.cleaned_data.get('tax_certificate'), 'Tax certificate')

    def clean_membership_scope(self):
        """SECURITY: Ensure scope is only 'national' or 'international' — prevent tampering."""
        scope = self.cleaned_data.get('membership_scope', 'national')
        if scope not in ('national', 'international'):
            raise forms.ValidationError('Invalid membership scope.')
        return scope

    def clean(self):
        cleaned_data = super().clean()
        scope = cleaned_data.get('membership_scope', 'national')

        if scope == 'international':
            # International: privacy policy must be accepted, documents NOT required
            if not cleaned_data.get('privacy_policy_accepted'):
                self.add_error('privacy_policy_accepted', 'You must accept the privacy policy to proceed.')
        else:
            # National: documents are required
            if not cleaned_data.get('balance_sheet'):
                self.add_error('balance_sheet', 'Balance sheet is required for national membership.')
            if not cleaned_data.get('incorporation_certificate'):
                self.add_error('incorporation_certificate', 'Incorporation certificate is required for national membership.')
            if not cleaned_data.get('tax_certificate'):
                self.add_error('tax_certificate', 'Tax certificate is required for national membership.')

        return cleaned_data


# Membership tier benefits mapping
MEMBERSHIP_TIER_BENEFITS = {
    'Founding Member': [
        'Lifetime Membership with exclusive privileges',
        'Opportunity to serve on the Board of Governors',
        'Priority access to all flagship events and global dialogues',
        'Personal invitation to high-level government and international meetings',
        'Dedicated relationship manager and personalized support',
        'Recognition as a founding pillar of India Chamber',
        'Exclusive networking with global leaders and policymakers',
        'Access to India Investment Hub and global business platforms'
    ],
    'Patron Member': [
        'Premium membership with enhanced benefits',
        'Access to Board Advisory Council',
        'Priority registration for all events and programs',
        'VIP access to India-USA, India-UK, and India-EU Partnership Dialogues',
        'Direct engagement with government and policy leaders',
        'Featured listing in member directory',
        'Networking opportunities with global investors and institutions',
        'Access to thematic councils and working groups'
    ],
    'Corporate Member': [
        'Full institutional membership benefits',
        'Participation in thematic councils and task forces',
        'Access to business matching and B2B platforms',
        'Invitations to global investor roundtables',
        'Engagement in policy advocacy and reform initiatives',
        'Representation in regional and sectoral chapters',
        'Access to trade missions and international delegations',
        'Priority support for business expansion and partnerships'
    ],
    'Associate Member': [
        'Standard membership benefits',
        'Access to public forums and open dialogues',
        'Participation in selected events and webinars',
        'Networking with chamber members',
        'Access to knowledge resources and publications',
        'Opportunity to contribute to working groups',
        'Engagement in community initiatives',
        'Basic listing in member directory'
    ],
    'Student/Academic Member': [
        'Special discounted membership for students and academics',
        'Access to research resources and publications',
        'Participation in academic dialogues and conferences',
        'Networking with industry experts and scholars',
        'Opportunities for internships and mentorship',
        'Access to skill development programs',
        'Student chapter leadership opportunities',
        'Free registration for select educational events'
    ],
    'International Member': [
        'Global membership privileges',
        'Access to international business platforms',
        'Participation in India-focused global dialogues',
        'Networking with international investors and partners',
        'Support for India market entry and expansion',
        'Access to representative desks in USA, UK, and other locations',
        'Engagement in bilateral partnership initiatives',
        'Priority invitations to international trade missions'
    ]
}


def get_membership_tier_benefits(tier_name):
    """
    Get benefits list for a specific membership tier.
    Returns a list of benefits or a default list if tier not found.
    """
    return MEMBERSHIP_TIER_BENEFITS.get(
        tier_name,
        ['Access to India Chamber membership benefits', 'Networking opportunities', 'Event participation']
    )