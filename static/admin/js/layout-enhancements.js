/**
 * Narvest Admin - Layout Enhancements
 * Adds search to right sidebar and improves layout
 */

(function() {
    'use strict';

    // ============================================
    // Add Search to Right Sidebar
    // ============================================
    const addSidebarSearch = function() {
        const navSidebar = document.getElementById('nav-sidebar');
        if (!navSidebar) return;

        // Check if search already exists
        if (navSidebar.querySelector('.sidebar-search')) return;

        // Create search input
        const searchContainer = document.createElement('div');
        searchContainer.className = 'sidebar-search';
        searchContainer.innerHTML = `
            <input type="text" 
                   placeholder="آغار به کار نوشتن برای فیلتر کردن ..." 
                   id="sidebar-search-input"
                   autocomplete="off">
        `;

        // Insert at the beginning
        navSidebar.insertBefore(searchContainer, navSidebar.firstChild);

        // Add search functionality
        const searchInput = document.getElementById('sidebar-search-input');
        if (searchInput) {
            searchInput.addEventListener('input', function(e) {
                const query = e.target.value.toLowerCase();
                const modules = navSidebar.querySelectorAll('.module');
                
                modules.forEach(module => {
                    const links = module.querySelectorAll('th a, td a');
                    let hasMatch = false;
                    
                    links.forEach(link => {
                        const text = link.textContent.toLowerCase();
                        if (text.includes(query)) {
                            hasMatch = true;
                            link.closest('tr').style.display = '';
                        } else {
                            link.closest('tr').style.display = 'none';
                        }
                    });
                    
                    // Show/hide module based on matches
                    if (query === '' || hasMatch) {
                        module.style.display = '';
                    } else {
                        module.style.display = 'none';
                    }
                });
            });
        }
    };

    // ============================================
    // Enhance Filter Panel
    // ============================================
    const enhanceFilterPanel = function() {
        const filterPanel = document.getElementById('changelist-filter');
        if (!filterPanel) return;

        // Ensure add button is at the top
        const addButtonContainer = filterPanel.querySelector('.add-button-container');
        if (!addButtonContainer) {
            // Try to find object-tools and move add button
            const objectTools = document.querySelector('.object-tools');
            if (objectTools) {
                const addLink = objectTools.querySelector('a.addlink');
                if (addLink) {
                    const container = document.createElement('div');
                    container.className = 'add-button-container';
                    const button = addLink.cloneNode(true);
                    button.className = 'add-button';
                    button.textContent = addLink.textContent.trim();
                    container.appendChild(button);
                    filterPanel.insertBefore(container, filterPanel.firstChild);
                }
            }
        }
    };

    // ============================================
    // Improve Layout Spacing
    // ============================================
    const improveLayout = function() {
        const content = document.getElementById('content');
        if (!content) return;

        // Ensure proper flex layout
        if (!content.style.display) {
            content.style.display = 'flex';
        }

        // Add proper gap if not exists
        if (!content.style.gap) {
            content.style.gap = '24px';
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

        // Wait a bit for Django to render
        setTimeout(() => {
            addSidebarSearch();
            enhanceFilterPanel();
            improveLayout();
        }, 100);

        // Re-run on dynamic content changes
        const observer = new MutationObserver(() => {
            addSidebarSearch();
            enhanceFilterPanel();
            improveLayout();
        });

        const body = document.body;
        if (body) {
            observer.observe(body, { childList: true, subtree: true });
        }
    };

    init();
})();

