/**
 * Narvest Admin - Custom Forms JavaScript
 * Enhanced form interactions and UX improvements
 */

(function() {
    'use strict';

    // ============================================
    // Material Design Input Animation
    // ============================================
    const initFloatingLabels = function() {
        const inputs = document.querySelectorAll('input[type="text"], input[type="email"], input[type="password"], input[type="number"], textarea, select');
        
        inputs.forEach(input => {
            const label = input.closest('.form-row')?.querySelector('label');
            if (!label) return;

            // Add floating label effect
            const handleFocus = () => {
                label.style.transform = 'translateY(-8px) scale(0.85)';
                label.style.color = '#1976d2';
            };

            const handleBlur = () => {
                if (!input.value) {
                    label.style.transform = '';
                    label.style.color = '';
                }
            };

            if (input.value) {
                handleFocus();
            }

            input.addEventListener('focus', handleFocus);
            input.addEventListener('blur', handleBlur);
        });
    };

    // ============================================
    // Enhanced Select Dropdowns
    // ============================================
    const enhanceSelects = function() {
        const selects = document.querySelectorAll('select');
        
        selects.forEach(select => {
            // Add custom styling on change
            select.addEventListener('change', function() {
                if (this.value) {
                    this.style.borderColor = '#1976d2';
                }
            });

            // Add search functionality for long lists
            if (select.options.length > 10) {
                const wrapper = document.createElement('div');
                wrapper.className = 'select-wrapper';
                wrapper.style.position = 'relative';
                
                select.parentNode.insertBefore(wrapper, select);
                wrapper.appendChild(select);
                
                // Could add search input here for very long lists
            }
        });
    };

    // ============================================
    // Date Picker Enhancement
    // ============================================
    const enhanceDatePickers = function() {
        const dateInputs = document.querySelectorAll('input[type="date"]');
        
        dateInputs.forEach(input => {
            // Add calendar icon click handler
            const icon = input.parentElement.querySelector('.vDateField::after');
            if (icon) {
                input.parentElement.style.position = 'relative';
                input.parentElement.addEventListener('click', function(e) {
                    if (e.target === this || e.target === icon) {
                        input.showPicker?.();
                    }
                });
            }

            // Format display
            input.addEventListener('change', function() {
                if (this.value) {
                    const date = new Date(this.value);
                    const formatted = date.toLocaleDateString('fa-IR');
                    // Could show formatted date in a tooltip
                }
            });
        });
    };

    // ============================================
    // File Upload Enhancement
    // ============================================
    const enhanceFileUploads = function() {
        const fileInputs = document.querySelectorAll('input[type="file"]');
        
        fileInputs.forEach(input => {
            const wrapper = document.createElement('div');
            wrapper.className = 'file-upload-wrapper';
            wrapper.style.position = 'relative';
            
            input.parentNode.insertBefore(wrapper, input);
            wrapper.appendChild(input);
            
            // Create custom button
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'file-upload-button';
            button.innerHTML = '<span class="material-symbols-outlined">upload</span> انتخاب فایل';
            
            const fileName = document.createElement('span');
            fileName.className = 'file-name';
            fileName.style.marginRight = '12px';
            fileName.style.color = '#757575';
            
            wrapper.appendChild(button);
            wrapper.appendChild(fileName);
            
            input.style.display = 'none';
            
            button.addEventListener('click', () => {
                input.click();
            });
            
            input.addEventListener('change', function() {
                if (this.files && this.files.length > 0) {
                    fileName.textContent = this.files[0].name;
                    fileName.style.color = '#1976d2';
                    button.innerHTML = '<span class="material-symbols-outlined">check_circle</span> فایل انتخاب شد';
                    button.style.background = '#388e3c';
                }
            });
        });
    };

    // ============================================
    // Form Validation Enhancement
    // ============================================
    const enhanceValidation = function() {
        const forms = document.querySelectorAll('form');
        
        forms.forEach(form => {
            const inputs = form.querySelectorAll('input, select, textarea');
            
            inputs.forEach(input => {
                input.addEventListener('invalid', function(e) {
                    e.preventDefault();
                    this.style.borderColor = '#d32f2f';
                    this.style.boxShadow = '0 0 0 4px rgba(211, 47, 47, 0.1)';
                    
                    // Show custom error message
                    let errorMsg = this.parentElement.querySelector('.custom-error');
                    if (!errorMsg) {
                        errorMsg = document.createElement('div');
                        errorMsg.className = 'custom-error';
                        errorMsg.style.color = '#d32f2f';
                        errorMsg.style.fontSize = '12px';
                        errorMsg.style.marginTop = '4px';
                        this.parentElement.appendChild(errorMsg);
                    }
                    errorMsg.textContent = this.validationMessage;
                });
                
                input.addEventListener('input', function() {
                    if (this.validity.valid) {
                        this.style.borderColor = '#388e3c';
                        this.style.boxShadow = '0 0 0 4px rgba(56, 142, 60, 0.1)';
                        
                        const errorMsg = this.parentElement.querySelector('.custom-error');
                        if (errorMsg) {
                            errorMsg.remove();
                        }
                    }
                });
            });
        });
    };

    // ============================================
    // Inline Form Enhancements
    // ============================================
    const enhanceInlines = function() {
        const inlines = document.querySelectorAll('.inline-group');
        
        inlines.forEach(inline => {
            // Add collapse/expand functionality
            const header = inline.querySelector('h2');
            if (header && inline.classList.contains('collapse')) {
                header.style.cursor = 'pointer';
                header.addEventListener('click', function() {
                    inline.classList.toggle('collapsed');
                });
            }
            
            // Add delete confirmation
            const deleteCheckboxes = inline.querySelectorAll('.delete input[type="checkbox"]');
            deleteCheckboxes.forEach(checkbox => {
                checkbox.addEventListener('change', function() {
                    if (this.checked) {
                        const confirmed = confirm('آیا مطمئن هستید که می‌خواهید این مورد را حذف کنید؟');
                        if (!confirmed) {
                            this.checked = false;
                        } else {
                            this.closest('.inline-related').style.opacity = '0.5';
                            this.closest('.inline-related').style.background = '#ffebee';
                        }
                    } else {
                        this.closest('.inline-related').style.opacity = '';
                        this.closest('.inline-related').style.background = '';
                    }
                });
            });
        });
    };

    // ============================================
    // Auto-save Draft (Optional)
    // ============================================
    const initAutoSave = function() {
        const forms = document.querySelectorAll('form[method="post"]');
        let saveTimer;
        
        forms.forEach(form => {
            const inputs = form.querySelectorAll('input, select, textarea');
            
            inputs.forEach(input => {
                input.addEventListener('input', function() {
                    clearTimeout(saveTimer);
                    
                    // Could implement auto-save to localStorage here
                    // saveTimer = setTimeout(() => {
                    //     // Save form data to localStorage
                    // }, 2000);
                });
            });
        });
    };

    // ============================================
    // Character Counter for Textareas
    // ============================================
    const initCharacterCounters = function() {
        const textareas = document.querySelectorAll('textarea[maxlength]');
        
        textareas.forEach(textarea => {
            const maxLength = textarea.getAttribute('maxlength');
            if (!maxLength) return;
            
            const counter = document.createElement('div');
            counter.className = 'char-counter';
            counter.style.fontSize = '12px';
            counter.style.color = '#757575';
            counter.style.textAlign = 'left';
            counter.style.marginTop = '4px';
            
            textarea.parentElement.appendChild(counter);
            
            const updateCounter = () => {
                const remaining = maxLength - textarea.value.length;
                counter.textContent = `${textarea.value.length} / ${maxLength}`;
                
                if (remaining < 50) {
                    counter.style.color = '#f57c00';
                } else if (remaining < 20) {
                    counter.style.color = '#d32f2f';
                } else {
                    counter.style.color = '#757575';
                }
            };
            
            textarea.addEventListener('input', updateCounter);
            updateCounter();
        });
    };

    // ============================================
    // Form Submission Enhancement
    // ============================================
    const enhanceFormSubmission = function() {
        const forms = document.querySelectorAll('form');
        
        forms.forEach(form => {
            form.addEventListener('submit', function(e) {
                const submitBtn = form.querySelector('input[type="submit"], button[type="submit"]');
                
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.style.opacity = '0.6';
                    submitBtn.style.cursor = 'not-allowed';
                    
                    // Add loading spinner
                    const spinner = document.createElement('span');
                    spinner.className = 'spinner';
                    spinner.style.display = 'inline-block';
                    spinner.style.width = '16px';
                    spinner.style.height = '16px';
                    spinner.style.border = '2px solid rgba(255,255,255,0.3)';
                    spinner.style.borderTopColor = 'white';
                    spinner.style.borderRadius = '50%';
                    spinner.style.animation = 'spin 0.8s linear infinite';
                    spinner.style.marginRight = '8px';
                    spinner.style.verticalAlign = 'middle';
                    
                    submitBtn.insertBefore(spinner, submitBtn.firstChild);
                }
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

        initFloatingLabels();
        enhanceSelects();
        enhanceDatePickers();
        enhanceFileUploads();
        enhanceValidation();
        enhanceInlines();
        initAutoSave();
        initCharacterCounters();
        enhanceFormSubmission();
    };

    // Add spinner animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    `;
    document.head.appendChild(style);

    init();
})();

