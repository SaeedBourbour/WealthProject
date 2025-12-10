/**
 * Narvest Admin - Premium UI Enhancements
 * Advanced interactions and animations
 */

(function() {
    'use strict';

    // ============================================
    // Smooth Scroll Behavior
    // ============================================
    const initSmoothScroll = function() {
        document.documentElement.style.scrollBehavior = 'smooth';
    };

    // ============================================
    // Enhanced Table Row Interactions
    // ============================================
    const enhanceTableRows = function() {
        const rows = document.querySelectorAll('#result_list tbody tr');
        
        rows.forEach(row => {
            const link = row.querySelector('td a');
            if (!link) return;

            // Make entire row clickable
            row.style.cursor = 'pointer';
            row.addEventListener('click', function(e) {
                if (e.target.tagName !== 'A' && e.target.tagName !== 'INPUT') {
                    link.click();
                }
            });

            // Add hover effect
            row.addEventListener('mouseenter', function() {
                this.style.transform = 'scale(1.002)';
            });

            row.addEventListener('mouseleave', function() {
                this.style.transform = 'scale(1)';
            });
        });
    };

    // ============================================
    // Enhanced Search Input
    // ============================================
    const enhanceSearchInput = function() {
        const searchInputs = document.querySelectorAll('#changelist-search input, #nav-sidebar .sidebar-search input');
        
        searchInputs.forEach(input => {
            // Add clear button
            const wrapper = input.parentElement;
            if (wrapper.querySelector('.search-clear')) return;

            const clearBtn = document.createElement('button');
            clearBtn.className = 'search-clear';
            clearBtn.innerHTML = '×';
            clearBtn.style.cssText = `
                position: absolute;
                left: 12px;
                top: 50%;
                transform: translateY(-50%);
                background: transparent;
                border: none;
                font-size: 24px;
                color: rgba(0,0,0,0.4);
                cursor: pointer;
                display: none;
                width: 24px;
                height: 24px;
                padding: 0;
                line-height: 1;
            `;
            
            clearBtn.addEventListener('click', function() {
                input.value = '';
                input.focus();
                clearBtn.style.display = 'none';
                input.dispatchEvent(new Event('input'));
            });

            input.addEventListener('input', function() {
                clearBtn.style.display = this.value ? 'block' : 'none';
            });

            wrapper.style.position = 'relative';
            wrapper.appendChild(clearBtn);
        });
    };

    // ============================================
    // Loading States
    // ============================================
    const addLoadingStates = function() {
        const forms = document.querySelectorAll('form');
        
        forms.forEach(form => {
            form.addEventListener('submit', function() {
                const submitBtn = form.querySelector('button[type="submit"], input[type="submit"]');
                if (submitBtn) {
                    submitBtn.style.opacity = '0.6';
                    submitBtn.style.pointerEvents = 'none';
                    submitBtn.textContent = 'در حال پردازش...';
                }
            });
        });
    };

    // ============================================
    // Empty State Messages
    // ============================================
    const enhanceEmptyStates = function() {
        const tables = document.querySelectorAll('#result_list');
        
        tables.forEach(table => {
            const tbody = table.querySelector('tbody');
            if (!tbody) return;

            if (tbody.children.length === 0) {
                const emptyRow = document.createElement('tr');
                emptyRow.className = 'empty-state';
                emptyRow.innerHTML = `
                    <td colspan="100%" style="
                        text-align: center;
                        padding: 48px 24px;
                        color: rgba(0,0,0,0.38);
                        font-size: 16px;
                    ">
                        <div style="font-size: 48px; margin-bottom: 16px;">📭</div>
                        <div style="font-weight: 500; margin-bottom: 8px;">هیچ موردی یافت نشد</div>
                        <div style="font-size: 14px;">لطفاً فیلترها را تغییر دهید یا یک مورد جدید اضافه کنید</div>
                    </td>
                `;
                tbody.appendChild(emptyRow);
            }
        });
    };

    // ============================================
    // Keyboard Navigation
    // ============================================
    const enhanceKeyboardNav = function() {
        document.addEventListener('keydown', function(e) {
            // Ctrl/Cmd + K for search
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                const searchInput = document.querySelector('#changelist-search input');
                if (searchInput) {
                    searchInput.focus();
                    searchInput.select();
                }
            }

            // Escape to clear search
            if (e.key === 'Escape') {
                const activeInput = document.activeElement;
                if (activeInput && activeInput.tagName === 'INPUT' && activeInput.type === 'text') {
                    activeInput.value = '';
                    activeInput.blur();
                }
            }
        });
    };

    // ============================================
    // Performance Optimization
    // ============================================
    const optimizePerformance = function() {
        // Lazy load images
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

        // Debounce scroll events
        let scrollTimeout;
        window.addEventListener('scroll', function() {
            clearTimeout(scrollTimeout);
            scrollTimeout = setTimeout(function() {
                // Scroll-based animations can go here
            }, 100);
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

        // Initialize all enhancements
        initSmoothScroll();
        enhanceTableRows();
        enhanceSearchInput();
        addLoadingStates();
        enhanceEmptyStates();
        enhanceKeyboardNav();
        optimizePerformance();

        // Re-run on dynamic content changes
        const observer = new MutationObserver(function(mutations) {
            let shouldRerun = false;
            mutations.forEach(function(mutation) {
                if (mutation.addedNodes.length > 0) {
                    shouldRerun = true;
                }
            });
            
            if (shouldRerun) {
                setTimeout(function() {
                    enhanceTableRows();
                    enhanceEmptyStates();
                }, 100);
            }
        });

        const body = document.body;
        if (body) {
            observer.observe(body, { childList: true, subtree: true });
        }
    };

    init();
})();

