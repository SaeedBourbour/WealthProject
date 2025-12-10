/**
 * Narvest Admin - Accordion Menu
 * Makes menu items collapsible/expandable
 */

(function() {
    'use strict';

    // ============================================
    // Initialize Accordion
    // ============================================
    const initAccordion = function() {
        const modules = document.querySelectorAll('#nav-sidebar .module, .mobile-nav-body .module');
        
        modules.forEach(module => {
            const header = module.querySelector('h2, caption');
            const tbody = module.querySelector('tbody');
            
            if (!header || !tbody) return;

            // Check if should be collapsed (from localStorage)
            const moduleId = module.id || module.className;
            const isCollapsed = localStorage.getItem(`menu-${moduleId}`) === 'true';
            
            if (isCollapsed) {
                module.classList.add('collapsed');
            }

            // Add click handler
            header.style.cursor = 'pointer';
            header.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                // Toggle collapsed state
                module.classList.toggle('collapsed');
                
                // Save state
                const collapsed = module.classList.contains('collapsed');
                localStorage.setItem(`menu-${moduleId}`, collapsed.toString());
            });

            // Prevent link navigation on header click
            const headerLink = header.querySelector('a');
            if (headerLink) {
                headerLink.addEventListener('click', function(e) {
                    if (e.target === headerLink || headerLink.contains(e.target)) {
                        // Allow navigation if clicking directly on link text
                        return;
                    }
                    e.preventDefault();
                    e.stopPropagation();
                    module.classList.toggle('collapsed');
                    const collapsed = module.classList.contains('collapsed');
                    localStorage.setItem(`menu-${moduleId}`, collapsed.toString());
                });
            }
        });
    };

    // ============================================
    // Auto-expand Current Section
    // ============================================
    const expandCurrentSection = function() {
        const currentApp = document.querySelector('.current-app');
        const currentModel = document.querySelector('.current-model');
        
        if (currentApp) {
            const module = currentApp.closest('.module');
            if (module) {
                module.classList.remove('collapsed');
                const moduleId = module.id || module.className;
                localStorage.setItem(`menu-${moduleId}`, 'false');
            }
        }
        
        if (currentModel) {
            const module = currentModel.closest('.module');
            if (module) {
                module.classList.remove('collapsed');
                const moduleId = module.id || module.className;
                localStorage.setItem(`menu-${moduleId}`, 'false');
            }
        }
    };

    // ============================================
    // Enhance Menu Items
    // ============================================
    const enhanceMenuItems = function() {
        // Add icons to menu items
        const modelLinks = document.querySelectorAll('#nav-sidebar .module th a, .mobile-nav-body .module th a');
        
        modelLinks.forEach(link => {
            const text = link.textContent.trim();
            let icon = '📁';
            
            // Set icons based on model name
            if (text.includes('User') || text.includes('کاربر')) icon = '👤';
            else if (text.includes('Tenant') || text.includes('سازمان')) icon = '🏢';
            else if (text.includes('Role') || text.includes('نقش')) icon = '🔐';
            else if (text.includes('Permission') || text.includes('مجوز')) icon = '🔑';
            else if (text.includes('Wallet') || text.includes('کیف')) icon = '💳';
            else if (text.includes('Card') || text.includes('کارت')) icon = '💳';
            else if (text.includes('Transaction') || text.includes('تراکنش')) icon = '💸';
            else if (text.includes('Loan') || text.includes('وام')) icon = '💰';
            else if (text.includes('Credit') || text.includes('اعتبار')) icon = '📊';
            else if (text.includes('Fund') || text.includes('صندوق')) icon = '📈';
            else if (text.includes('Portfolio') || text.includes('پرتفوی')) icon = '💼';
            else if (text.includes('Employee') || text.includes('کارمند')) icon = '👔';
            else if (text.includes('Payroll') || text.includes('حقوق')) icon = '💵';
            else if (text.includes('Merchant') || text.includes('پذیرنده')) icon = '🏪';
            else if (text.includes('Bank') || text.includes('بانک')) icon = '🏦';
            
            // Update icon if not already set
            if (!link.querySelector('::before')) {
                link.setAttribute('data-icon', icon);
            }
        });
    };

    // ============================================
    // Initialize Everything
    // ============================================
    const init = function() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        // Wait for sidebar to load
        const checkSidebar = () => {
            const sidebar = document.getElementById('nav-sidebar');
            const mobileBody = document.querySelector('.mobile-nav-body');
            
            if (sidebar || mobileBody) {
                initAccordion();
                expandCurrentSection();
                enhanceMenuItems();
            } else {
                setTimeout(checkSidebar, 100);
            }
        };

        checkSidebar();

        // Re-initialize when mobile sidebar is moved
        const observer = new MutationObserver(() => {
            initAccordion();
            expandCurrentSection();
            enhanceMenuItems();
        });

        const mobileNavBody = document.querySelector('.mobile-nav-body');
        if (mobileNavBody) {
            observer.observe(mobileNavBody, { childList: true, subtree: true });
        }
    };

    init();
})();

