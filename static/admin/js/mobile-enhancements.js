/**
 * Narvest Admin - Mobile Enhancements
 * Google-level UX improvements for mobile devices
 */

(function() {
    'use strict';

    // ============================================
    // Mobile Menu Toggle
    // ============================================
    const initMobileMenu = function() {
        const menuToggle = document.getElementById('mobile-menu-toggle');
        const mobileNav = document.getElementById('mobile-nav');
        const navOverlay = document.getElementById('mobile-nav-overlay');
        const navClose = document.getElementById('mobile-nav-close');

        if (!menuToggle || !mobileNav) return;

        const openMenu = () => {
            mobileNav.classList.add('active');
            document.body.style.overflow = 'hidden';
        };

        const closeMenu = () => {
            mobileNav.classList.remove('active');
            document.body.style.overflow = '';
        };

        // Remove existing listeners by cloning
        const newToggle = menuToggle.cloneNode(true);
        menuToggle.parentNode.replaceChild(newToggle, menuToggle);
        const newToggleEl = document.getElementById('mobile-menu-toggle');
        
        if (newToggleEl) {
            newToggleEl.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                openMenu();
            });
        }
        
        if (navClose) {
            const newClose = navClose.cloneNode(true);
            navClose.parentNode.replaceChild(newClose, navClose);
            const newCloseEl = document.getElementById('mobile-nav-close');
            if (newCloseEl) {
                newCloseEl.addEventListener('click', function(e) {
                    e.preventDefault();
                    e.stopPropagation();
                    closeMenu();
                });
            }
        }
        
        if (navOverlay) {
            const newOverlay = navOverlay.cloneNode(true);
            navOverlay.parentNode.replaceChild(newOverlay, navOverlay);
            const newOverlayEl = document.getElementById('mobile-nav-overlay');
            if (newOverlayEl) {
                newOverlayEl.addEventListener('click', function(e) {
                    e.preventDefault();
                    e.stopPropagation();
                    closeMenu();
                });
            }
        }

        // Close on escape key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && mobileNav.classList.contains('active')) {
                closeMenu();
            }
        });
    };

    // ============================================
    // FAB (Floating Action Button)
    // ============================================
    const initFAB = function() {
        const fab = document.getElementById('mobile-fab');
        const fabMenu = document.getElementById('mobile-fab-menu');

        if (!fab || !fabMenu) return;

        fab.addEventListener('click', (e) => {
            e.preventDefault();
            fab.classList.toggle('active');
        });

        // Close FAB menu when clicking outside
        document.addEventListener('click', (e) => {
            if (!fab.contains(e.target) && !fabMenu.contains(e.target)) {
                fab.classList.remove('active');
            }
        });
    };

    // ============================================
    // Touch Gestures
    // ============================================
    const initTouchGestures = function() {
        let touchStartX = 0;
        let touchStartY = 0;
        const threshold = 50;

        document.addEventListener('touchstart', (e) => {
            touchStartX = e.touches[0].clientX;
            touchStartY = e.touches[0].clientY;
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (!touchStartX || !touchStartY) return;

            const touchEndX = e.changedTouches[0].clientX;
            const touchEndY = e.changedTouches[0].clientY;
            const diffX = touchStartX - touchEndX;
            const diffY = touchStartY - touchEndY;

            // Swipe left to open menu (if on left edge)
            if (touchStartX < 20 && diffX < -threshold && Math.abs(diffY) < Math.abs(diffX)) {
                const mobileNav = document.getElementById('mobile-nav');
                if (mobileNav && !mobileNav.classList.contains('active')) {
                    mobileNav.classList.add('active');
                    document.body.style.overflow = 'hidden';
                }
            }

            // Swipe right to close menu
            if (diffX > threshold && Math.abs(diffY) < Math.abs(diffX)) {
                const mobileNav = document.getElementById('mobile-nav');
                if (mobileNav && mobileNav.classList.contains('active')) {
                    mobileNav.classList.remove('active');
                    document.body.style.overflow = '';
                }
            }

            touchStartX = 0;
            touchStartY = 0;
        }, { passive: true });
    };

    // ============================================
    // Form Enhancements
    // ============================================
    const initFormEnhancements = function() {
        // Auto-focus first input on mobile
        if (window.innerWidth <= 768) {
            const firstInput = document.querySelector('input[type="text"], input[type="email"], textarea');
            if (firstInput && !firstInput.value) {
                // Delay to prevent keyboard from opening immediately
                setTimeout(() => {
                    firstInput.focus();
                }, 300);
            }
        }

        // Prevent zoom on input focus (iOS)
        const inputs = document.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            if (input.style.fontSize === '' || parseInt(input.style.fontSize) < 16) {
                input.style.fontSize = '16px';
            }
        });

        // Add loading state to submit buttons
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('submit', function() {
                const submitBtn = form.querySelector('input[type="submit"], button[type="submit"]');
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.style.opacity = '0.6';
                    submitBtn.style.cursor = 'not-allowed';
                }
            });
        });
    };

    // ============================================
    // Table to Card Conversion (Small Screens)
    // ============================================
    const convertTableToCards = function() {
        if (window.innerWidth > 480) return;

        const resultList = document.getElementById('result_list');
        if (!resultList) return;

        const table = resultList.querySelector('table');
        if (!table) return;

        const thead = table.querySelector('thead');
        const tbody = table.querySelector('tbody');
        if (!thead || !tbody) return;

        const headers = Array.from(thead.querySelectorAll('th')).map(th => th.textContent.trim());
        const rows = tbody.querySelectorAll('tr');

        // Create card container
        let cardContainer = document.querySelector('.mobile-card-view');
        if (!cardContainer) {
            cardContainer = document.createElement('div');
            cardContainer.className = 'mobile-card-view';
            resultList.parentNode.insertBefore(cardContainer, resultList);
        }

        cardContainer.innerHTML = '';

        rows.forEach((row, index) => {
            const cells = row.querySelectorAll('td');
            if (cells.length === 0) return;

            const card = document.createElement('div');
            card.className = 'mobile-card';

            // Card header with actions
            const header = document.createElement('div');
            header.className = 'mobile-card-header';

            const title = document.createElement('div');
            title.className = 'mobile-card-title';
            title.textContent = cells[0]?.textContent.trim() || `رکورد ${index + 1}`;

            const actions = document.createElement('div');
            actions.className = 'mobile-card-actions';
            
            // Copy action links from first cell
            const actionLinks = cells[0]?.querySelectorAll('a');
            if (actionLinks) {
                actionLinks.forEach(link => {
                    const actionLink = link.cloneNode(true);
                    actionLink.style.marginLeft = '8px';
                    actions.appendChild(actionLink);
                });
            }

            header.appendChild(title);
            header.appendChild(actions);
            card.appendChild(header);

            // Card fields
            headers.forEach((headerText, i) => {
                if (i === 0) return; // Skip first column (already in header)

                const field = document.createElement('div');
                field.className = 'mobile-card-field';

                const label = document.createElement('div');
                label.className = 'mobile-card-label';
                label.textContent = headerText;

                const value = document.createElement('div');
                value.className = 'mobile-card-value';
                value.innerHTML = cells[i]?.innerHTML || '-';

                field.appendChild(label);
                field.appendChild(value);
                card.appendChild(field);
            });

            cardContainer.appendChild(card);
        });
    };

    // ============================================
    // Lazy Loading Images
    // ============================================
    const initLazyLoading = function() {
        if ('IntersectionObserver' in window) {
            const imageObserver = new IntersectionObserver((entries, observer) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        if (img.dataset.src) {
                            img.src = img.dataset.src;
                            img.removeAttribute('data-src');
                            observer.unobserve(img);
                        }
                    }
                });
            });

            document.querySelectorAll('img[data-src]').forEach(img => {
                imageObserver.observe(img);
            });
        }
    };

    // ============================================
    // Performance Optimizations
    // ============================================
    const initPerformanceOptimizations = function() {
        // Debounce resize events
        let resizeTimer;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(() => {
                convertTableToCards();
            }, 250);
        }, { passive: true });

        // Preload critical resources
        if ('requestIdleCallback' in window) {
            requestIdleCallback(() => {
                // Preload next page links
                const nextLinks = document.querySelectorAll('.paginator a');
                nextLinks.forEach(link => {
                    const linkEl = document.createElement('link');
                    linkEl.rel = 'prefetch';
                    linkEl.href = link.href;
                    document.head.appendChild(linkEl);
                });
            });
        }
    };

    // ============================================
    // Accessibility Enhancements
    // ============================================
    const initAccessibility = function() {
        // Add ARIA labels to icon-only buttons
        document.querySelectorAll('button:not([aria-label])').forEach(button => {
            if (button.textContent.trim() === '' && button.querySelector('.material-symbols-outlined')) {
                const icon = button.querySelector('.material-symbols-outlined');
                if (icon) {
                    button.setAttribute('aria-label', icon.textContent || 'دکمه');
                }
            }
        });

        // Improve focus management
        document.addEventListener('keydown', (e) => {
            // Trap focus in mobile menu
            const mobileNav = document.getElementById('mobile-nav');
            if (mobileNav && mobileNav.classList.contains('active')) {
                if (e.key === 'Tab') {
                    const focusableElements = mobileNav.querySelectorAll(
                        'a, button, input, select, textarea, [tabindex]:not([tabindex="-1"])'
                    );
                    const firstElement = focusableElements[0];
                    const lastElement = focusableElements[focusableElements.length - 1];

                    if (e.shiftKey && document.activeElement === firstElement) {
                        e.preventDefault();
                        lastElement.focus();
                    } else if (!e.shiftKey && document.activeElement === lastElement) {
                        e.preventDefault();
                        firstElement.focus();
                    }
                }
            }
        });
    };

    // ============================================
    // Initialize Everything
    // ============================================
    const init = function() {
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        initMobileMenu();
        initFAB();
        initTouchGestures();
        initFormEnhancements();
        initLazyLoading();
        initPerformanceOptimizations();
        initAccessibility();
        
        // Convert tables on load
        convertTableToCards();
    };

    // Run initialization
    init();

    // Re-run table conversion on window resize
    window.addEventListener('resize', convertTableToCards, { passive: true });

})();

