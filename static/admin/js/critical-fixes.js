/**
 * Narvest Admin - Critical JavaScript Fixes
 * Fixes for menu, navigation, and layout issues
 */

(function() {
    'use strict';

    // ============================================
    // Fix: Prevent Multiple Initializations
    // ============================================
    if (window.narvestInitialized) {
        return;
    }
    window.narvestInitialized = true;

    // ============================================
    // Fix: Mobile Menu Toggle
    // ============================================
    const fixMobileMenu = function() {
        const menuToggle = document.getElementById('mobile-menu-toggle');
        const mobileNav = document.getElementById('mobile-nav');
        const navOverlay = document.getElementById('mobile-nav-overlay');
        const navClose = document.getElementById('mobile-nav-close');

        if (!menuToggle || !mobileNav) return;

        const openMenu = function() {
            mobileNav.classList.add('active');
            document.body.classList.add('menu-open');
            document.body.style.overflow = 'hidden';
            document.body.style.position = 'fixed';
            document.body.style.width = '100%';
        };

        const closeMenu = function() {
            mobileNav.classList.remove('active');
            document.body.classList.remove('menu-open');
            document.body.style.overflow = '';
            document.body.style.position = '';
            document.body.style.width = '';
        };

        // Remove existing listeners
        const newToggle = menuToggle.cloneNode(true);
        menuToggle.parentNode.replaceChild(newToggle, menuToggle);

        const newOverlay = navOverlay ? navOverlay.cloneNode(true) : null;
        if (navOverlay && newOverlay) {
            navOverlay.parentNode.replaceChild(newOverlay, navOverlay);
        }

        const newClose = navClose ? navClose.cloneNode(true) : null;
        if (navClose && newClose) {
            navClose.parentNode.replaceChild(newClose, navClose);
        }

        // Add new listeners
        const toggle = document.getElementById('mobile-menu-toggle');
        const overlay = document.getElementById('mobile-nav-overlay');
        const close = document.getElementById('mobile-nav-close');

        if (toggle) {
            toggle.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                openMenu();
            });
        }

        if (overlay) {
            overlay.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                closeMenu();
            });
        }

        if (close) {
            close.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                closeMenu();
            });
        }

        // Close on Escape key
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && mobileNav.classList.contains('active')) {
                closeMenu();
            }
        });
    };

    // ============================================
    // Fix: Ensure Sidebar Content Moves
    // ============================================
    const fixSidebarContent = function() {
        const mobileNavBody = document.querySelector('.mobile-nav-body');
        const navSidebar = document.getElementById('nav-sidebar');

        if (!mobileNavBody || !navSidebar) return;

        const moveContent = function() {
            if (window.innerWidth <= 1024) {
                // Mobile: Move to mobile nav
                if (navSidebar.children.length > 0 && mobileNavBody.children.length === 0) {
                    while (navSidebar.firstChild) {
                        mobileNavBody.appendChild(navSidebar.firstChild);
                    }
                }
            } else {
                // Desktop: Move back to sidebar
                if (mobileNavBody.children.length > 0 && navSidebar.children.length === 0) {
                    while (mobileNavBody.firstChild) {
                        navSidebar.appendChild(mobileNavBody.firstChild);
                    }
                }
            }
        };

        moveContent();
        window.addEventListener('resize', moveContent);
    };

    // ============================================
    // Fix: Prevent JavaScript Errors
    // ============================================
    const preventErrors = function() {
        // Ensure all required elements exist before accessing
        const safeQuerySelector = function(selector) {
            try {
                return document.querySelector(selector);
            } catch (e) {
                console.warn('Selector error:', selector, e);
                return null;
            }
        };

        // Wrap all DOM operations in try-catch
        window.safeQuerySelector = safeQuerySelector;
    };

    // ============================================
    // Fix: Ensure Dashboard Charts Load
    // ============================================
    const fixDashboardCharts = function() {
        if (typeof window.DashboardCharts !== 'undefined' && window.DashboardCharts.init) {
            try {
                window.DashboardCharts.init();
            } catch (e) {
                console.warn('Dashboard charts error:', e);
            }
        }
    };

    // ============================================
    // Fix: Ensure Accordion Menu Works
    // ============================================
    const fixAccordionMenu = function() {
        const modules = document.querySelectorAll('#nav-sidebar .module, .mobile-nav-body .module');
        
        modules.forEach(module => {
            const header = module.querySelector('h2, caption');
            if (!header) return;

            // Remove existing listeners
            const newHeader = header.cloneNode(true);
            header.parentNode.replaceChild(newHeader, header);

            const newHeaderEl = module.querySelector('h2, caption');
            if (newHeaderEl) {
                newHeaderEl.style.cursor = 'pointer';
                newHeaderEl.addEventListener('click', function(e) {
                    e.preventDefault();
                    e.stopPropagation();
                    module.classList.toggle('collapsed');
                });
            }
        });
    };

    // ============================================
    // Fix: Ensure Links Work
    // ============================================
    const fixLinks = function() {
        const links = document.querySelectorAll('a[href]');
        links.forEach(link => {
            link.style.pointerEvents = 'auto';
            link.style.zIndex = '1';
            link.style.position = 'relative';
        });
    };

    // ============================================
    // Fix: Prevent Layout Breaking
    // ============================================
    const fixLayout = function() {
        // Ensure body doesn't scroll when menu is open
        const body = document.body;
        if (body) {
            body.style.overflowX = 'hidden';
            body.style.position = 'relative';
        }

        // Fix content area
        const content = document.getElementById('content');
        if (content) {
            content.style.position = 'relative';
            content.style.zIndex = '1';
        }
    };

    // ============================================
    // Fix: Login Page - Hide Mobile Elements
    // ============================================
    const fixLoginPage = function() {
        if (document.body.classList.contains('login')) {
            const mobileElements = document.querySelectorAll(
                '.mobile-header, .mobile-nav, .mobile-fab-container, .dashboard-link-container'
            );
            mobileElements.forEach(el => {
                if (el) el.style.display = 'none';
            });
        }
    };

    // ============================================
    // Initialize All Fixes
    // ============================================
    const init = function() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        // Run fixes
        preventErrors();
        fixLayout();
        fixLoginPage();
        fixMobileMenu();
        fixSidebarContent();
        fixAccordionMenu();
        fixLinks();
        fixDashboardCharts();

        // Re-run on dynamic content
        const observer = new MutationObserver(function() {
            setTimeout(function() {
                fixMobileMenu();
                fixSidebarContent();
                fixAccordionMenu();
                fixLinks();
            }, 100);
        });

        const body = document.body;
        if (body) {
            observer.observe(body, { childList: true, subtree: true });
        }
    };

    init();
})();

