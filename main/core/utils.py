from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core import signing

def send_html_email(subject, template_name, context, recipient_list):
    try:
        print("running Email")
        # Render HTML content
        html_content = render_to_string(template_name, context)
        text_content = strip_tags(html_content)  # Fallback text version

        # Create email
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=None,  # Uses DEFAULT_FROM_EMAIL from settings
            to=recipient_list
        )
        email.attach_alternative(html_content, "text/html")
        email.send()

    except Exception as e:
        print(e)




# Encrypt an ID
def encrypt_id(product_id):
    return signing.dumps(product_id)

# Decrypt an ID
def decrypt_id(encrypted_id):
    try:
        return signing.loads(encrypted_id)
    except signing.BadSignature:
        return None