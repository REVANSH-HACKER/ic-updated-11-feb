from django.contrib import admin
from django.contrib import messages
from django.utils import timezone
from django.utils.html import format_html
from django import forms
from .models import *
from authentication.email_utils import send_contact_reply_email

# Register your models here.

admin.site.register(Faq)


# ============================================
# ENHANCED REFERRAL CODE ADMIN
# ============================================

class ReferralCodeAdminForm(forms.ModelForm):
    """Custom form for creating/editing referral codes"""

    class Meta:
        model = ReferralCode
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make owner_name required for Partner/Governance
        if self.instance and self.instance.pk:
            if self.instance.referral_type in ['partner', 'governance']:
                self.fields['owner_name'].required = True


@admin.register(ReferralCode)
class ReferralCodeAdmin(admin.ModelAdmin):
    form = ReferralCodeAdminForm

    list_display = ('code_display', 'referral_type_badge', 'owner_display', 'owner_email',
                    'status_badge', 'usage_display', 'expires_display', 'created_at')
    list_filter = ('referral_type', 'status', 'is_active', 'created_at', 'expires_at')
    search_fields = ('code', 'owner_name', 'owner_email', 'owner_user__username',
                     'owner_user__email', 'owner_user__first_name', 'owner_user__last_name')
    readonly_fields = ('code', 'code_hash', 'times_used', 'created_at', 'updated_at',
                       'revoked_at', 'revoked_by', 'created_by')
    ordering = ['-created_at']
    list_per_page = 25

    fieldsets = (
        ('🎫 Referral Code Details', {
            'fields': ('code', 'referral_type', 'status'),
            'description': 'Code is auto-generated. IC-PD=President, IC-CT=Consultant, IC-PT=Partner, IC-GV=Governance'
        }),
        ('👤 Owner - Just Fill Name & Email (User dropdown is OPTIONAL)', {
            'fields': ('owner_name', 'owner_email', 'owner_phone', 'owner_designation', 'owner_user'),
            'description': '✅ Fill Owner Name & Email. User dropdown is OPTIONAL - leave empty if person has no website account.'
        }),
        ('⚙️ Usage Settings', {
            'fields': ('max_uses', 'times_used', 'expires_at'),
            'description': 'Set max_uses to 0 for unlimited. Leave expires_at empty for no expiry.'
        }),
        ('🔒 Security (Read-Only)', {
            'fields': ('code_hash',),
            'classes': ('collapse',),
            'description': 'SHA-256 hash used for secure verification'
        }),
        ('📝 Admin Notes', {
            'fields': ('admin_notes',),
        }),
        ('🔴 Revocation Details', {
            'fields': ('revoke_reason', 'revoked_by', 'revoked_at'),
            'classes': ('collapse',),
            'description': 'Details if this code has been revoked'
        }),
        ('📅 Timestamps', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def code_display(self, obj):
        """Display code with copy button"""
        return format_html(
            '<code style="background:#f3f4f6; padding:4px 8px; border-radius:4px; font-size:13px;">{}</code>',
            obj.code
        )
    code_display.short_description = "Code"
    code_display.admin_order_field = 'code'

    def referral_type_badge(self, obj):
        """Display type with colored badge"""
        colors = {
            'president': '#dc2626',    # Red
            'consultant': '#3b82f6',   # Blue
            'partner': '#8b5cf6',      # Purple
            'governance': '#059669',   # Green
        }
        labels = {
            'president': '🎖️ President',
            'consultant': '👤 Consultant',
            'partner': '🤝 Partner',
            'governance': '🏛️ Governance',
        }
        color = colors.get(obj.referral_type, '#6b7280')
        label = labels.get(obj.referral_type, obj.referral_type)
        return format_html(
            '<span style="background:{}; color:white; padding:3px 10px; border-radius:12px; font-size:11px; font-weight:500;">{}</span>',
            color, label
        )
    referral_type_badge.short_description = "Type"
    referral_type_badge.admin_order_field = 'referral_type'

    def owner_display(self, obj):
        """Display owner name"""
        return obj.get_owner_display_name()
    owner_display.short_description = "Owner"
    owner_display.admin_order_field = 'owner_name'

    def status_badge(self, obj):
        """Display status with colored badge"""
        colors = {
            'active': '#10b981',      # Green
            'inactive': '#6b7280',    # Gray
            'revoked': '#ef4444',     # Red
            'expired': '#f59e0b',     # Amber
        }
        color = colors.get(obj.status, '#6b7280')
        icon = '✓' if obj.status == 'active' else '✗' if obj.status in ['revoked', 'expired'] else '○'
        return format_html(
            '<span style="background:{}; color:white; padding:3px 10px; border-radius:12px; font-size:11px;">{} {}</span>',
            color, icon, obj.status.title()
        )
    status_badge.short_description = "Status"
    status_badge.admin_order_field = 'status'

    def usage_display(self, obj):
        """Display usage count"""
        if obj.max_uses > 0:
            percentage = (obj.times_used / obj.max_uses) * 100
            color = '#ef4444' if percentage >= 90 else '#f59e0b' if percentage >= 70 else '#10b981'
            return format_html(
                '<span style="color:{};">{} / {}</span>',
                color, obj.times_used, obj.max_uses
            )
        return format_html('<span>{} / ∞</span>', obj.times_used)
    usage_display.short_description = "Usage"
    usage_display.admin_order_field = 'times_used'

    def expires_display(self, obj):
        """Display expiry date"""
        if not obj.expires_at:
            return format_html('<span style="color:#6b7280;">Never</span>')
        if obj.expires_at < timezone.now():
            return format_html('<span style="color:#ef4444;">Expired</span>')
        return obj.expires_at.strftime('%Y-%m-%d')
    expires_display.short_description = "Expires"
    expires_display.admin_order_field = 'expires_at'

    # Admin Actions
    actions = ['activate_codes', 'deactivate_codes', 'revoke_codes', 'generate_member_codes']

    def activate_codes(self, request, queryset):
        """Activate selected referral codes"""
        updated = queryset.update(status='active', is_active=True)
        self.message_user(request, f"✓ Activated {updated} referral code(s).", messages.SUCCESS)
    activate_codes.short_description = "✓ Activate selected codes"

    def deactivate_codes(self, request, queryset):
        """Deactivate selected referral codes"""
        updated = queryset.update(status='inactive', is_active=False)
        self.message_user(request, f"○ Deactivated {updated} referral code(s).", messages.WARNING)
    deactivate_codes.short_description = "○ Deactivate selected codes"

    def revoke_codes(self, request, queryset):
        """Revoke selected referral codes"""
        for code in queryset:
            code.revoke(request.user, reason="Bulk revoked by admin")
        self.message_user(request, f"✗ Revoked {queryset.count()} referral code(s).", messages.ERROR)
    revoke_codes.short_description = "✗ Revoke selected codes (permanent)"

    def generate_member_codes(self, request, queryset):
        """Generate referral codes for all members without one"""
        from Users.models import USER
        users_without_codes = USER.objects.filter(referral_codes__isnull=True)
        count = 0
        for user in users_without_codes:
            ReferralCode.objects.create(
                referral_type='consultant',
                owner_user=user,
                owner_name=user.get_full_name() or user.username,
                owner_email=user.email,
                created_by=request.user
            )
            count += 1
        self.message_user(request, f"✓ Generated {count} new member referral code(s).", messages.SUCCESS)
    generate_member_codes.short_description = "⚡ Generate codes for all members"

    def save_model(self, request, obj, form, change):
        """Set created_by on new codes"""
        if not change:  # New object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ReferralUsage)
class ReferralUsageAdmin(admin.ModelAdmin):
    list_display = ('referral_code', 'referral_type_display', 'applicant_name', 'applicant_email',
                    'referrer_display', 'ip_address', 'used_at')
    list_filter = ('used_at', 'referral_code__referral_type')
    search_fields = ('applicant_name', 'applicant_email', 'referral_code__code',
                     'referral_code__owner_name', 'ip_address')
    readonly_fields = ('referral_code', 'membership_application', 'applicant_name',
                       'applicant_email', 'applicant_phone', 'ip_address', 'user_agent', 'used_at')
    ordering = ['-used_at']

    fieldsets = (
        ('Referral Details', {
            'fields': ('referral_code', 'membership_application')
        }),
        ('Applicant Info', {
            'fields': ('applicant_name', 'applicant_email', 'applicant_phone')
        }),
        ('Security Info', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('used_at',)
        }),
    )

    def referral_type_display(self, obj):
        return obj.referral_code.get_referral_type_display()
    referral_type_display.short_description = "Type"

    def referrer_display(self, obj):
        return obj.referral_code.get_owner_display_name()
    referrer_display.short_description = "Referred By"


@admin.register(ReferralValidationAttempt)
class ReferralValidationAttemptAdmin(admin.ModelAdmin):
    """Admin for viewing validation attempts - security audit"""
    list_display = ('ip_address', 'code_masked', 'was_valid_display', 'failure_reason', 'attempted_at')
    list_filter = ('was_valid', 'attempted_at')
    search_fields = ('ip_address', 'code_attempted')
    readonly_fields = ('ip_address', 'code_attempted', 'code_hash_attempted', 'was_valid',
                       'referral_code', 'user_agent', 'failure_reason', 'attempted_at')
    ordering = ['-attempted_at']
    list_per_page = 50

    def code_masked(self, obj):
        """Show masked code for security"""
        if len(obj.code_attempted) > 6:
            return f"{obj.code_attempted[:6]}****"
        return obj.code_attempted
    code_masked.short_description = "Code Attempted"

    def was_valid_display(self, obj):
        if obj.was_valid:
            return format_html('<span style="color:#10b981;">✓ Valid</span>')
        return format_html('<span style="color:#ef4444;">✗ Invalid</span>')
    was_valid_display.short_description = "Result"

    def has_add_permission(self, request):
        return False  # Cannot manually add attempts

    def has_change_permission(self, request, obj=None):
        return False  # Cannot edit attempts

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser  # Only superuser can delete

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'subject', 'status', 'created_at', 'replied_at')
    list_filter = ('status', 'created_at', 'replied_at')
    search_fields = ('full_name', 'email', 'subject', 'message', 'organization')
    readonly_fields = ('full_name', 'email', 'phone', 'organization', 'subject', 'message', 'created_at', 'updated_at', 'replied_at')
    
    fieldsets = (
        ('Query Information', {
            'fields': ('full_name', 'email', 'phone', 'organization', 'subject', 'message', 'created_at')
        }),
        ('Admin Response', {
            'fields': ('status', 'admin_reply', 'replied_by', 'replied_at', 'updated_at'),
            'description': 'Enter your reply in the "Admin reply" field below. When you save, an email will automatically be sent to the user.'
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if change and 'admin_reply' in form.changed_data and obj.admin_reply:
            old_reply = form.initial.get('admin_reply', '')
            if obj.admin_reply != old_reply:
                obj.replied_at = timezone.now()
                obj.replied_by = request.user
                obj.status = 'resolved'
                
                super().save_model(request, obj, form, change)
                
                try:
                    send_contact_reply_email(
                        recipient_email=obj.email,
                        user_name=obj.full_name,
                        reply_message=obj.admin_reply
                    )
                    self.message_user(request, f'Reply sent successfully to {obj.email}')
                except Exception as e:
                    self.message_user(request, f'Contact saved but email failed: {str(e)}', level=messages.WARNING)
            else:
                super().save_model(request, obj, form, change)
        else:
            super().save_model(request, obj, form, change)


@admin.register(MembershipApplication)
class MembershipApplicationAdmin(admin.ModelAdmin):
    list_display = ('contact_name', 'contact_email', 'org_name', 'membership_scope', 'membership_tier_name', 'membership_category',
                    'has_referral_display', 'has_documents_display', 'status', 'created_at')
    list_filter = ('status', 'membership_scope', 'membership_category', 'membership_tier_name', 'has_referral_code', 'created_at')
    search_fields = ('contact_name', 'contact_email', 'org_name', 'contact_phone', 'org_industry',
                     'referral_code_used', 'referrer_name')
    readonly_fields = ('created_at', 'updated_at', 'reviewed_at',
                       'balance_sheet_link', 'incorporation_certificate_link', 'tax_certificate_link')
    list_editable = ('status',)
    ordering = ['-created_at']

    fieldsets = (
        ('Membership Scope', {
            'fields': ('membership_scope', 'privacy_policy_accepted'),
            'description': 'National members upload documents. International members accept privacy policy.'
        }),
        ('Contact Information', {
            'fields': ('contact_name', 'contact_title', 'contact_email', 'contact_phone', 'contact_linkedin')
        }),
        ('Organization Details', {
            'fields': ('org_name', 'org_industry', 'org_size', 'org_turnover', 'org_website', 'org_description')
        }),
        ('Membership Details', {
            'fields': ('membership_tier_name', 'membership_price', 'membership_category')
        }),
        ('Preferences & Motivation', {
            'fields': ('membership_interests', 'membership_motivation', 'membership_contribution', 'preferred_start_date', 'referral_source')
        }),
        ('Referral Information', {
            'fields': ('has_referral_code', 'referral_code_used', 'referred_by', 'referral_type', 'referrer_name'),
            'description': 'Details about who referred this applicant (if applicable)'
        }),
        ('Uploaded Documents', {
            'fields': ('balance_sheet', 'balance_sheet_link',
                       'incorporation_certificate', 'incorporation_certificate_link',
                       'tax_certificate', 'tax_certificate_link'),
            'description': 'Documents uploaded by applicant (PDF only)'
        }),
        ('Agreements', {
            'fields': ('terms_agreed', 'communications_consent')
        }),
        ('Application Status', {
            'fields': ('status', 'admin_notes', 'reviewed_by', 'reviewed_at'),
            'description': 'Update the status and add notes about this membership application.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def has_referral_display(self, obj):
        if obj.has_referral_code and obj.referral_code_used:
            if obj.referred_by:
                return format_html('<span style="color: green;">✓ {}</span>', obj.referral_code_used)
            return f"✓ {obj.referral_code_used}"
        return "—"
    has_referral_display.short_description = "Referral"
    has_referral_display.admin_order_field = 'has_referral_code'

    def has_documents_display(self, obj):
        docs = []
        if obj.balance_sheet:
            docs.append("BS")
        if obj.incorporation_certificate:
            docs.append("IC")
        if obj.tax_certificate:
            docs.append("TC")
        return ", ".join(docs) if docs else "—"
    has_documents_display.short_description = "Docs"

    def balance_sheet_link(self, obj):
        if obj.balance_sheet:
            from django.utils.html import format_html
            return format_html('<a href="{}" target="_blank">📄 View Balance Sheet</a>', obj.balance_sheet.url)
        return "Not uploaded"
    balance_sheet_link.short_description = "Balance Sheet Link"

    def incorporation_certificate_link(self, obj):
        if obj.incorporation_certificate:
            from django.utils.html import format_html
            return format_html('<a href="{}" target="_blank">📄 View Incorporation Certificate</a>', obj.incorporation_certificate.url)
        return "Not uploaded"
    incorporation_certificate_link.short_description = "Incorporation Certificate Link"

    def tax_certificate_link(self, obj):
        if obj.tax_certificate:
            from django.utils.html import format_html
            return format_html('<a href="{}" target="_blank">📄 View Tax Certificate</a>', obj.tax_certificate.url)
        return "Not uploaded"
    tax_certificate_link.short_description = "Tax Certificate Link"

    def save_model(self, request, obj, form, change):
        if change and 'status' in form.changed_data:
            old_status = form.initial.get('status', '')
            if obj.status != old_status and obj.status in ['approved', 'rejected']:
                obj.reviewed_at = timezone.now()
                obj.reviewed_by = request.user
        super().save_model(request, obj, form, change)


