/**
 * Narvest Admin - Modern UI Enhancements
 * E-commerce style interactions
 * Mobile-optimized UX
 */

(function() {
    'use strict';

    // ============================================
    // Mobile Filter Toggle
    // ============================================
    const initMobileFilter = function() {
        const filterPanel = document.getElementById('changelist-filter');
        if (!filterPanel) return;

        // Create toggle button
        const toggleBtn = document.createElement('button');
        toggleBtn.className = 'mobile-filter-toggle';
        toggleBtn.innerHTML = '<span class="material-symbols-outlined">tune</span> فیلترها';
        toggleBtn.type = 'button';

        // Create overlay
        const overlay = document.createElement('div');
        overlay.className = 'filter-overlay';

        // Insert toggle button before filter panel
        if (filterPanel.parentNode) {
            filterPanel.parentNode.insertBefore(toggleBtn, filterPanel);
            filterPanel.parentNode.insertBefore(overlay, filterPanel);
        }

        const openFilter = () => {
            filterPanel.classList.add('active');
            overlay.classList.add('active');
            document.body.style.overflow = 'hidden';
        };

        const closeFilter = () => {
            filterPanel.classList.remove('active');
            overlay.classList.remove('active');
            document.body.style.overflow = '';
        };

        toggleBtn.addEventListener('click', openFilter);
        overlay.addEventListener('click', closeFilter);

        // Close on escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && filterPanel.classList.contains('active')) {
                closeFilter();
            }
        });
    };

    // ============================================
    // Form Card Animations
    // ============================================
    const initFormCardAnimations = function() {
        const formRows = document.querySelectorAll('.form-row');
        
        formRows.forEach((row, index) => {
            row.style.opacity = '0';
            row.style.transform = 'translateY(20px)';
            
            setTimeout(() => {
                row.style.transition = 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)';
                row.style.opacity = '1';
                row.style.transform = 'translateY(0)';
            }, index * 50);
        });
    };

    // ============================================
    // Enhanced Input Focus
    // ============================================
    const enhanceInputFocus = function() {
        const inputs = document.querySelectorAll('input, select, textarea');
        
        inputs.forEach(input => {
            const wrapper = document.createElement('div');
            wrapper.className = 'input-wrapper';
            wrapper.style.position = 'relative';
            
            input.parentNode.insertBefore(wrapper, input);
            wrapper.appendChild(input);
            
            input.addEventListener('focus', function() {
                this.parentElement.style.transform = 'scale(1.02)';
            });
            
            input.addEventListener('blur', function() {
                this.parentElement.style.transform = 'scale(1)';
            });
        });
    };

    // ============================================
    // Card Hover Effects
    // ============================================
    const initCardHoverEffects = function() {
        const cards = document.querySelectorAll('.form-row, fieldset, .inline-group');
        
        cards.forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-4px)';
                this.style.boxShadow = '0 8px 24px rgba(0,0,0,0.12)';
            });
            
            card.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0)';
                this.style.boxShadow = '';
            });
        });
    };

    // ============================================
    // Smooth Scroll for Fieldsets
    // ============================================
    const initSmoothScroll = function() {
        const fieldsets = document.querySelectorAll('fieldset.collapse h2');
        
        fieldsets.forEach(header => {
            header.addEventListener('click', function() {
                const fieldset = this.closest('fieldset');
                if (fieldset.classList.contains('collapsed')) {
                    setTimeout(() => {
                        fieldset.scrollIntoView({ 
                            behavior: 'smooth', 
                            block: 'nearest' 
                        });
                    }, 300);
                }
            });
        });
    };

    // ============================================
    // Mobile Form Optimization
    // ============================================
    const optimizeMobileForms = function() {
        if (window.innerWidth <= 768) {
            // Stack form rows
            const formRows = document.querySelectorAll('.form-row');
            formRows.forEach(row => {
                const divs = row.querySelectorAll('> div');
                divs.forEach(div => {
                    div.style.width = '100%';
                    div.style.marginBottom = '16px';
                });
            });

            // Make submit buttons full width
            const submitRow = document.querySelector('.submit-row');
            if (submitRow) {
                const buttons = submitRow.querySelectorAll('input, button, a');
                buttons.forEach(btn => {
                    btn.style.width = '100%';
                    btn.style.marginBottom = '8px';
                });
            }
        }
    };

    // ============================================
    // Touch Feedback
    // ============================================
    const initTouchFeedback = function() {
        const interactiveElements = document.querySelectorAll('button, a, input[type="submit"], .form-row, .checkbox-row, .radio-row');
        
        interactiveElements.forEach(element => {
            element.addEventListener('touchstart', function() {
                this.style.transform = 'scale(0.98)';
            }, { passive: true });
            
            element.addEventListener('touchend', function() {
                setTimeout(() => {
                    this.style.transform = '';
                }, 150);
            }, { passive: true });
        });
    };

    // ============================================
    // Form Validation Visual Feedback
    // ============================================
    const enhanceValidation = function() {
        const forms = document.querySelectorAll('form');
        
        forms.forEach(form => {
            const inputs = form.querySelectorAll('input, select, textarea');
            
            inputs.forEach(input => {
                input.addEventListener('blur', function() {
                    if (this.validity.valid && this.value) {
                        this.style.borderColor = '#28a745';
                        this.style.background = '#f0fff4';
                        
                        // Add checkmark
                        let checkmark = this.parentElement.querySelector('.valid-checkmark');
                        if (!checkmark) {
                            checkmark = document.createElement('span');
                            checkmark.className = 'valid-checkmark';
                            checkmark.textContent = '✓';
                            checkmark.style.position = 'absolute';
                            checkmark.style.left = '12px';
                            checkmark.style.top = '50%';
                            checkmark.style.transform = 'translateY(-50%)';
                            checkmark.style.color = '#28a745';
                            checkmark.style.fontSize = '18px';
                            checkmark.style.fontWeight = 'bold';
                            this.parentElement.style.position = 'relative';
                            this.parentElement.appendChild(checkmark);
                        }
                    }
                });
            });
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

        initMobileFilter();
        initFormCardAnimations();
        enhanceInputFocus();
        initCardHoverEffects();
        initSmoothScroll();
        optimizeMobileForms();
        initTouchFeedback();
        enhanceValidation();

        // Re-optimize on resize
        let resizeTimer;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(optimizeMobileForms, 250);
        }, { passive: true });
    };

    init();
})();

