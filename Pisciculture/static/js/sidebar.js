// Script pour la gestion de la sidebar moderne

document.addEventListener('DOMContentLoaded', function() {
    // Fonction pour basculer la sidebar sur mobile
    window.toggleSidebar = function() {
        const sidebar = document.querySelector('.sidebar');
        sidebar.classList.toggle('show');
    }

    // Fonction pour basculer les sections
    window.toggleSection = function(element) {
        const sectionItems = element.nextElementSibling;
        const isActive = sectionItems.classList.contains('active');
        
        // Ferme toutes les sections
        document.querySelectorAll('.nav-section-items').forEach(item => {
            item.classList.remove('active');
        });
        
        // Ouvre la section cliquée si elle n'était pas active
        if (!isActive) {
            sectionItems.classList.add('active');
        }
    }

    // Marquer le lien actif et ouvrir sa section
    function setActiveLink() {
        const currentPath = window.location.pathname;
        const navLinks = document.querySelectorAll('.nav-link');
        
        navLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (href && currentPath.includes(href.replace(/\/$/, ''))) {
                link.classList.add('active');
                
                // Ouvre la section parente
                const sectionItems = link.closest('.nav-section-items');
                if (sectionItems) {
                    sectionItems.classList.add('active');
                }
            }
        });
    }

    // Fermer la sidebar sur mobile quand on clique sur un lien
    function setupMobileSidebar() {
        const navLinks = document.querySelectorAll('.nav-link');
        
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth <= 768) {
                    document.querySelector('.sidebar').classList.remove('show');
                }
            });
        });
    }

    // Gestion du redimensionnement de la fenêtre
    function handleResize() {
        const sidebar = document.querySelector('.sidebar');
        const mainContent = document.querySelector('.main-content');
        
        if (window.innerWidth > 768) {
            sidebar.classList.remove('show');
            mainContent.style.marginLeft = '250px';
        } else {
            mainContent.style.marginLeft = '0';
        }
    }

    // Animation des éléments de navigation
    function animateNavItems() {
        const navItems = document.querySelectorAll('.nav-menu li');
        
        navItems.forEach((item, index) => {
            item.style.animationDelay = `0s`;
        });
    }

    // Gestion des tooltips pour les icônes
    function setupTooltips() {
        const navLinks = document.querySelectorAll('.nav-link');
        
        navLinks.forEach(link => {
            const icon = link.querySelector('i');
            const text = link.textContent.trim();
            
            if (icon && text) {
                icon.setAttribute('title', text);
            }
        });
    }

    // Gestion des raccourcis clavier
    function setupKeyboardShortcuts() {
        document.addEventListener('keydown', function(e) {
            // Ctrl/Cmd + B pour basculer la sidebar
            if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
                e.preventDefault();
                toggleSidebar();
            }
            
            // Échap pour fermer la sidebar sur mobile
            if (e.key === 'Escape' && window.innerWidth <= 768) {
                document.querySelector('.sidebar').classList.remove('show');
            }
        });
    }

    // Gestion du scroll dans la sidebar
    function setupSidebarScroll() {
        const sidebar = document.querySelector('.sidebar');
        let isScrolling = false;
        
        sidebar.addEventListener('scroll', function() {
            if (!isScrolling) {
                isScrolling = true;
                sidebar.style.overflowY = 'auto';
                
                setTimeout(() => {
                    isScrolling = false;
                }, 50);
            }
        });
    }

    // Amélioration de l'accessibilité
    function setupAccessibility() {
        const navLinks = document.querySelectorAll('.nav-link');
        
        navLinks.forEach(link => {
            // Ajouter des attributs ARIA
            link.setAttribute('role', 'menuitem');
            link.setAttribute('tabindex', '0');
            
            // Gestion de la navigation au clavier
            link.addEventListener('keydown', function(e) {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    link.click();
                }
            });
        });
    }

    // Gestion des notifications dans la sidebar
    function setupNotifications() {
        const notificationLinks = [
            { url: 'lots_non_assignes', count: 0 },
            { url: 'achataliment_list', count: 0 },
            { url: 'sortiealiment_list', count: 0 }
        ];
        
        notificationLinks.forEach(item => {
            const link = document.querySelector(`[href*="${item.url}"]`);
            if (link && item.count > 0) {
                const badge = document.createElement('span');
                badge.className = 'badge bg-danger';
                badge.textContent = item.count;
                link.appendChild(badge);
            }
        });
    }

    // Initialisation
    function init() {
        setActiveLink();
        setupMobileSidebar();
        setupKeyboardShortcuts();
        setupSidebarScroll();
        setupAccessibility();
        setupTooltips();
        animateNavItems();
        setupNotifications();
        
        // Gestion du redimensionnement
        window.addEventListener('resize', handleResize);
        
        // Appel initial
        handleResize();
    }

    // Démarrer l'initialisation
    init();
});

// Fonction pour ajouter des notifications dynamiquement
function addNotification(url, count) {
    const link = document.querySelector(`[href*="${url}"]`);
    if (link) {
        // Supprimer l'ancien badge s'il existe
        const oldBadge = link.querySelector('.badge');
        if (oldBadge) {
            oldBadge.remove();
        }
        
        // Ajouter le nouveau badge
        if (count > 0) {
            const badge = document.createElement('span');
            badge.className = 'badge bg-danger';
            badge.textContent = count;
            link.appendChild(badge);
        }
    }
}

// Fonction pour mettre à jour les statistiques en temps réel
function updateSidebarStats() {
    console.log('Mise à jour des statistiques de la sidebar...');
}