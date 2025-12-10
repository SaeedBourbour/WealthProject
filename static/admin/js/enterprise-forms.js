/**
 * Narvest Admin - Enterprise Forms Enhancement
 * Ensures single-line titles and inline field layout
 */

(function() {
    'use strict';

    // ============================================
    // Force Single-Line Titles
    // ============================================
    const enforceSingleLineTitles = function() {
        const titles = document.querySelectorAll(
            '#content h1, #content h2, .content-title, ' +
            'fieldset.module h2, fieldset.module h3, ' +
            '.inline-group h2, .inline-related h3'
        );

        titles.forEach(title => {
            // Force single line
            title.style.whiteSpace = 'nowrap';
            title.style.overflow = 'hidden';
            title.style.textOverflow = 'ellipsis';
            title.style.width = '100%';
            title.style.display = 'block';
            
            // Prevent wrapping
            const originalText = title.textContent.trim();
            title.setAttribute('title', originalText);
        });
    };

    // ============================================
    // Ensure Inline Field Layout
    // ============================================
    const enforceInlineFields = function() {
        const formRows = document.querySelectorAll('.form-row');
        
        formRows.forEach(row => {
            // Ensure grid layout
            if (!row.style.display || row.style.display === 'block') {
                row.style.display = 'grid';
                row.style.gridTemplateColumns = '200px 1fr';
                row.style.gap = '24px';
                row.style.alignItems = 'center';
            }

            // Ensure label is single line
            const label = row.querySelector('label');
            if (label) {
                label.style.whiteSpace = 'nowrap';
                label.style.overflow = 'hidden';
                label.style.textOverflow = 'ellipsis';
                label.style.maxWidth = '200px';
            }

            // Ensure field container takes full width
            const fieldContainer = row.querySelector('> div');
            if (fieldContainer) {
                fieldContainer.style.width = '100%';
                fieldContainer.style.maxWidth = '100%';
                fieldContainer.style.display = 'flex';
                fieldContainer.style.alignItems = 'center';
                fieldContainer.style.gap = '8px';
                fieldContainer.style.flex = '1';
                fieldContainer.style.minWidth = '0';
            }

            // Ensure inputs take full width
            const inputs = row.querySelectorAll('input, select, textarea');
            inputs.forEach(input => {
                input.style.width = '100%';
                input.style.maxWidth = '100%';
                input.style.flex = '1';
                input.style.minWidth = '0';
            });
        });
    };

    // ============================================
    // Ensure Full-Width Forms
    // ============================================
    const enforceFullWidthForms = function() {
        const content = document.getElementById('content');
        const contentMain = document.getElementById('content-main');
        const forms = document.querySelectorAll('#content form');

        if (content) {
            content.style.width = '100%';
            content.style.maxWidth = '100%';
            content.style.padding = '0';
            content.style.margin = '0';
        }

        if (contentMain) {
            contentMain.style.width = '100%';
            contentMain.style.maxWidth = '100%';
            contentMain.style.padding = '0';
            contentMain.style.margin = '0';
        }

        forms.forEach(form => {
            form.style.width = '100%';
            form.style.maxWidth = '100%';
            form.style.margin = '0';
            form.style.padding = '0';
        });
    };

    // ============================================
    // Handle Dynamic Content
    // ============================================
    const handleDynamicContent = function() {
        const observer = new MutationObserver(function(mutations) {
            let shouldUpdate = false;
            
            mutations.forEach(function(mutation) {
                if (mutation.addedNodes.length > 0) {
                    mutation.addedNodes.forEach(function(node) {
                        if (node.nodeType === 1) { // Element node
                            if (node.matches && (
                                node.matches('.form-row') ||
                                node.matches('fieldset') ||
                                node.matches('h1, h2, h3') ||
                                node.querySelector('.form-row') ||
                                node.querySelector('fieldset')
                            )) {
                                shouldUpdate = true;
                            }
                        }
                    });
                }
            });

            if (shouldUpdate) {
                setTimeout(function() {
                    enforceSingleLineTitles();
                    enforceInlineFields();
                    enforceFullWidthForms();
                }, 100);
            }
        });

        const body = document.body;
        if (body) {
            observer.observe(body, {
                childList: true,
                subtree: true
            });
        }
    };

    // ============================================
    // Initialize Everything
    // ============================================
    const init = function() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        // Initial enforcement
        enforceSingleLineTitles();
        enforceInlineFields();
        enforceFullWidthForms();
        handleDynamicContent();

        // Re-run after a short delay to catch any late-loading content
        setTimeout(function() {
            enforceSingleLineTitles();
            enforceInlineFields();
            enforceFullWidthForms();
        }, 500);
    };

    init();
})();

