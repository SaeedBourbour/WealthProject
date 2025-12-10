/**
 * Narvest Admin - Move Sidebar to Mobile Modal
 * Moves sidebar content to left modal in mobile view
 */

(function() {
    'use strict';

    const moveSidebarToModal = function() {
        const navSidebar = document.getElementById('nav-sidebar');
        const mobileNavBody = document.querySelector('.mobile-nav-body');
        
        if (!navSidebar || !mobileNavBody) {
            // Retry after a short delay if elements not ready
            setTimeout(moveSidebarToModal, 100);
            return;
        }

        // Check if already moved
        if (mobileNavBody.dataset.sidebarMoved === 'true') return;

        // Get all modules from sidebar
        const modules = navSidebar.querySelectorAll('.module');
        
        if (modules.length === 0) {
            // Retry if modules not loaded yet
            setTimeout(moveSidebarToModal, 200);
            return;
        }

        // Clear mobile nav body
        mobileNavBody.innerHTML = '';
        
        // Clone each module
        modules.forEach(module => {
            const moduleClone = module.cloneNode(true);
            moduleClone.style.display = 'block';
            mobileNavBody.appendChild(moduleClone);
        });
        
        // Mark as moved
        mobileNavBody.dataset.sidebarMoved = 'true';
        
        // Enhance links
        enhanceSidebarLinks(mobileNavBody);
    };

    const enhanceSidebarLinks = function(container) {
        // Style all links
        const allLinks = container.querySelectorAll('a');
        allLinks.forEach(link => {
            link.style.textDecoration = 'none';
        });
        
        // Add "Add" buttons for model links
        const modelRows = container.querySelectorAll('.module tr');
        
        modelRows.forEach(row => {
            const th = row.querySelector('th');
            const td = row.querySelector('td');
            
            if (th && td) {
                const modelLink = th.querySelector('a');
                const addLink = td.querySelector('a.addlink');
                
                if (modelLink && !addLink) {
                    // Create add button if it doesn't exist
                    const addBtn = document.createElement('a');
                    const modelHref = modelLink.getAttribute('href');
                    if (modelHref) {
                        addBtn.href = modelHref.replace(/\/$/, '/add/');
                        addBtn.className = 'addlink';
                        addBtn.innerHTML = '<span style="margin-left: 4px;">+</span> اضافه کردن';
                        
                        // Add to td
                        if (td) {
                            td.innerHTML = '';
                            td.appendChild(addBtn);
                        }
                    }
                }
            }
        });
    };

    const initMobileMenuToggle = function() {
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

        menuToggle.addEventListener('click', openMenu);
        navClose?.addEventListener('click', closeMenu);
        navOverlay?.addEventListener('click', closeMenu);

        // Close on escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && mobileNav.classList.contains('active')) {
                closeMenu();
            }
        });
    };

    const initSwipeGestures = function() {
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

            // Swipe right to open menu (from left edge)
            if (touchStartX < 20 && diffX < -threshold && Math.abs(diffY) < Math.abs(diffX)) {
                const mobileNav = document.getElementById('mobile-nav');
                if (mobileNav && !mobileNav.classList.contains('active')) {
                    mobileNav.classList.add('active');
                    document.body.style.overflow = 'hidden';
                }
            }

            // Swipe left to close menu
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

    const init = function() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        // Initialize menu toggle (always needed for mobile)
        initMobileMenuToggle();
        initSwipeGestures();

        // Move sidebar content to modal (only in mobile)
        const checkAndMove = () => {
            if (window.innerWidth <= 1024) {
                // Wait a bit for sidebar to load
                setTimeout(moveSidebarToModal, 300);
            }
        };

        checkAndMove();

        // Re-check on resize
        let resizeTimer;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(() => {
                const mobileNavBody = document.querySelector('.mobile-nav-body');
                if (mobileNavBody) {
                    mobileNavBody.dataset.sidebarMoved = 'false';
                }
                checkAndMove();
            }, 250);
        }, { passive: true });

        // Also try after a delay to ensure sidebar is loaded
        setTimeout(checkAndMove, 500);
        setTimeout(checkAndMove, 1000);
    };

    init();
})();

