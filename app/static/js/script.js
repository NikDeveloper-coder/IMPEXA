document.addEventListener('DOMContentLoaded', function() {
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    const closeMobileMenuButton = document.getElementById('close-mobile-menu');

    if (mobileMenuButton && mobileMenu && closeMobileMenuButton) {
        mobileMenuButton.addEventListener('click', () => {
            mobileMenu.classList.remove('hidden');
            mobileMenu.classList.remove('-translate-x-full'); // Slide in
            document.body.style.overflow = 'hidden'; // Prevent body scroll
        });

        closeMobileMenuButton.addEventListener('click', () => {
            mobileMenu.classList.add('-translate-x-full'); // Slide out
            mobileMenu.addEventListener('transitionend', function handler() {
                mobileMenu.classList.add('hidden'); // Hide after animation
                document.body.style.overflow = ''; // Restore body scroll
                mobileMenu.removeEventListener('transitionend', handler); // Clean up listener
            });
        });
    }
});
