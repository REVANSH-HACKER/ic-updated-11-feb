// Simple Navigation Bar JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const searchMenuBtn = document.getElementById('searchMenuBtn');
    const overlayMenu = document.getElementById('overlayMenu');
    const overlayClose = document.getElementById('overlayClose');
    
    // Open overlay menu
    if (searchMenuBtn) {
        searchMenuBtn.addEventListener('click', function() {
            overlayMenu.classList.add('active');
            document.body.style.overflow = 'hidden';
        });
    }
    
    // Close overlay menu
    if (overlayClose) {
        overlayClose.addEventListener('click', function() {
            overlayMenu.classList.remove('active');
            document.body.style.overflow = '';
        });
    }
    
    // Close overlay when clicking outside content
    if (overlayMenu) {
        overlayMenu.addEventListener('click', function(e) {
            if (e.target === overlayMenu) {
                overlayMenu.classList.remove('active');
                document.body.style.overflow = '';
            }
        });
    }
    
    // Handle escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && overlayMenu.classList.contains('active')) {
            overlayMenu.classList.remove('active');
            document.body.style.overflow = '';
        }
    });
    
    // Download brochure functionality
    const downloadBtn = document.querySelector('.download-brochure-btn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', function() {
            // Add download functionality here
            alert('Brochure download will be implemented');
        });
    }
});