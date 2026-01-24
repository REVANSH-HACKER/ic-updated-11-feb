// WEF Join Page JavaScript Functionality

document.addEventListener('DOMContentLoaded', function() {
    // Tab functionality for membership classes
    const tabButtons = document.querySelectorAll('.wef-tab-btn');
    const tabContents = document.querySelectorAll('.wef-tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', function() {
            const targetTab = this.getAttribute('data-tab');
            
            // Remove active class from all buttons and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked button
            this.classList.add('active');
            
            // Show corresponding tab content
            const targetContent = document.getElementById(targetTab + '-tab');
            if (targetContent) {
                targetContent.classList.add('active');
            }
        });
    });
    
    // Hero button functionality
    const heroButtons = document.querySelectorAll('.wef-hero-btn');
    heroButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all hero buttons
            heroButtons.forEach(btn => btn.classList.remove('active'));
            
            // Add active class to clicked button
            this.classList.add('active');
            
            // You can add additional functionality here for form changes
            // based on whether "Individual" or "Organization" is selected
        });
    });
    
    // Smooth scroll animation for benefit items
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe all benefit items and membership tiers
    const animateElements = document.querySelectorAll('.wef-benefit-item, .wef-ease-card, .wef-membership-tier');
    animateElements.forEach(element => {
        element.style.opacity = '0';
        element.style.transform = 'translateY(30px)';
        element.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(element);
    });
    
    // Form validation for the signup form
    const signupForm = document.querySelector('.wef-signup-form');
    if (signupForm) {
        signupForm.addEventListener('submit', function(e) {
            const emailInput = this.querySelector('input[type="email"]');
            const email = emailInput.value.trim();
            
            if (!email) {
                e.preventDefault();
                alert('Please enter your email address');
                emailInput.focus();
                return;
            }
            
            if (!isValidEmail(email)) {
                e.preventDefault();
                alert('Please enter a valid email address');
                emailInput.focus();
                return;
            }
            
            // Form will submit naturally and redirect to login page
            console.log('Redirecting to login with email:', email);
        });
    }
    
    // Enhanced hover effects for tier cards
    const tierCards = document.querySelectorAll('.wef-membership-tier');
    tierCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-12px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
    
    // Parallax effect for hero section
    window.addEventListener('scroll', function() {
        const scrolled = window.pageYOffset;
        const heroBackground = document.querySelector('.wef-hero-background');
        
        if (heroBackground) {
            const rate = scrolled * -0.3;
            heroBackground.style.transform = `translateY(${rate}px)`;
        }
    });
    
    // Utility function for email validation
    function isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }
    
    // Add loading animation for CTA buttons
    const ctaButtons = document.querySelectorAll('.wef-cta-btn, .wef-continue-btn');
    ctaButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Skip if it's a form submit button and form is invalid
            if (this.type === 'submit') {
                return;
            }
            
            e.preventDefault();
            
            // Add loading state
            const originalText = this.textContent;
            this.textContent = 'Loading...';
            this.style.opacity = '0.8';
            this.disabled = true;
            
            // Simulate loading (you would replace this with actual navigation/action)
            setTimeout(() => {
                this.textContent = originalText;
                this.style.opacity = '1';
                this.disabled = false;
                
                // Here you would normally navigate to the actual signup/registration page
                console.log('Button clicked:', originalText);
            }, 2000);
        });
    });
    
    // Add subtle animations on scroll
    const fadeElements = document.querySelectorAll('.wef-ease-card, .wef-membership-tier');
    fadeElements.forEach((element, index) => {
        element.style.animationDelay = `${index * 0.1}s`;
    });
    
    // ===== MODAL FUNCTIONALITY =====
    let currentStep = 1;
    const totalSteps = 3;
    const modal = document.getElementById('membership-modal');
    const modalClose = document.querySelector('.wef-modal-close');
    
    // Open modal when membership tier button is clicked
    const tierButtons = document.querySelectorAll('.wef-tier-btn');
    console.log('Found tier buttons:', tierButtons.length);
    
    tierButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            console.log('Tier button clicked!');
            
            const membership = this.getAttribute('data-membership');
            const price = this.getAttribute('data-price');
            const category = this.getAttribute('data-category');
            const tierTitle = this.parentElement.querySelector('.wef-tier-title').textContent;
            
            // Set hidden form fields
            document.getElementById('selected-membership-type').value = membership;
            document.getElementById('selected-membership-price').value = price;
            document.getElementById('selected-membership-category').value = category;
            
            // Update modal title and summary
            document.getElementById('modal-title').textContent = tierTitle + ' Application';
            document.querySelector('.membership-tier-name').textContent = tierTitle;
            document.querySelector('.membership-tier-price').textContent = 'Annual Fee: ' + price;
            document.querySelector('.membership-tier-category').textContent = 'Category: ' + category;
            
            // Reset to step 1
            currentStep = 1;
            showStep(1);
            
            // Show modal
            modal.classList.add('active');
            modal.style.display = 'flex';
            document.body.style.overflow = 'hidden';
        });
    });
    
    // Close modal
    if (modalClose) {
        modalClose.addEventListener('click', function() {
            closeModal();
        });
    }
    
    // Close modal when clicking outside
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeModal();
            }
        });
    }
    
    function closeModal() {
        modal.classList.remove('active');
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
        // Reset form but preserve CSRF token
        const membershipForm = document.getElementById('membership-form');
        if (membershipForm) {
            // Save CSRF token before reset
            const csrfToken = membershipForm.querySelector('input[name="csrfmiddlewaretoken"]');
            const csrfValue = csrfToken ? csrfToken.value : null;

            membershipForm.reset();

            // Restore CSRF token after reset
            if (csrfToken && csrfValue) {
                csrfToken.value = csrfValue;
            }
        }
    }
    
    // Step navigation functions
    window.nextStep = function() {
        if (validateCurrentStep()) {
            if (currentStep < totalSteps) {
                currentStep++;
                showStep(currentStep);
            }
        }
    }
    
    window.prevStep = function() {
        if (currentStep > 1) {
            currentStep--;
            showStep(currentStep);
        }
    }
    
    function showStep(step) {
        // Hide all steps
        const steps = document.querySelectorAll('.wef-form-step');
        steps.forEach(s => s.classList.remove('active'));
        
        // Show current step
        const currentFormStep = document.querySelector(`.wef-form-step[data-step="${step}"]`);
        if (currentFormStep) {
            currentFormStep.classList.add('active');
        }
        
        // Update step indicators
        const stepIndicators = document.querySelectorAll('.wef-step');
        stepIndicators.forEach((indicator, index) => {
            if (index + 1 <= step) {
                indicator.classList.add('active');
            } else {
                indicator.classList.remove('active');
            }
        });
    }
    
    function validateCurrentStep() {
        const currentFormStep = document.querySelector(`.wef-form-step[data-step="${currentStep}"]`);
        if (!currentFormStep) return false;

        const requiredInputs = currentFormStep.querySelectorAll('input[required], select[required], textarea[required]');
        let isValid = true;

        requiredInputs.forEach(input => {
            // Handle checkbox validation differently
            if (input.type === 'checkbox') {
                if (!input.checked) {
                    isValid = false;
                    input.style.outline = '2px solid #dc3545';

                    // Reset outline on change
                    input.addEventListener('change', function() {
                        this.style.outline = '';
                    }, { once: true });
                }
            } else {
                // Handle text inputs, selects, textareas
                if (!input.value.trim()) {
                    isValid = false;
                    input.style.borderColor = '#dc3545';

                    // Reset border color on input
                    input.addEventListener('input', function() {
                        this.style.borderColor = '';
                    }, { once: true });
                }
            }
        });

        if (!isValid) {
            alert('Please fill in all required fields before continuing.');
        }

        return isValid;
    }
    
    // Form submission
    const membershipForm = document.getElementById('membership-form');
    if (membershipForm) {
        membershipForm.addEventListener('submit', function(e) {
            if (!validateCurrentStep()) {
                e.preventDefault();
                return;
            }
            
            // Collect interests checkboxes
            const interests = [];
            document.querySelectorAll('input[name="interests"]:checked').forEach(cb => {
                interests.push(cb.value);
            });
            
            // Add interests as hidden field
            const interestsInput = document.createElement('input');
            interestsInput.type = 'hidden';
            interestsInput.name = 'areas_of_interest';
            interestsInput.value = interests.join(',');
            this.appendChild(interestsInput);
            
            // Show loading state on submit button
            const submitBtn = this.querySelector('.wef-btn-submit');
            submitBtn.textContent = 'Submitting...';
            submitBtn.disabled = true;
        });
    }
    
    // Additional utility functions for enhanced user experience
    function smoothScrollTo(element) {
        element.scrollIntoView({
            behavior: 'smooth',
            block: 'center'
        });
    }
    
    // Export functions if needed for other scripts
    window.WEFJoinPage = {
        smoothScrollTo,
        nextStep,
        prevStep
    };
});