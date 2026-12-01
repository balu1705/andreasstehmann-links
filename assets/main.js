
// ==========================================================================
// MAIN JAVASCRIPT
// ==========================================================================

(function() {
  'use strict';

  // ==========================================================================
  // MOBILE NAVIGATION
  // ==========================================================================
  function initMobileNav() {
    const toggle = document.querySelector('.main-nav__toggle');
    const menu = document.querySelector('.main-nav__menu');
    
    if (!toggle || !menu) return;
    
    toggle.addEventListener('click', function() {
      const expanded = this.getAttribute('aria-expanded') === 'true';
      this.setAttribute('aria-expanded', !expanded);
      menu.classList.toggle('open');
      
      // Prevent body scroll when menu is open
      document.body.style.overflow = expanded ? '' : 'hidden';
    });
    
    // Close menu on link click (mobile)
    menu.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        if (window.innerWidth <= 767) {
          menu.classList.remove('open');
          toggle.setAttribute('aria-expanded', 'false');
          document.body.style.overflow = '';
        }
      });
    });
    
    // Close on escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && menu.classList.contains('open')) {
        menu.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
        toggle.focus();
      }
    });
    
    // Close on outside click
    document.addEventListener('click', (e) => {
      if (menu.classList.contains('open') && 
          !menu.contains(e.target) && 
          !toggle.contains(e.target)) {
        menu.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    });
  }

  // ==========================================================================
  // SMOOTH SCROLL FOR ANCHOR LINKS
  // ==========================================================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function(e) {
        const href = this.getAttribute('href');
        if (href === '#') return;
        
        const target = document.querySelector(href);
        if (target) {
          e.preventDefault();
          const headerHeight = document.querySelector('.site-header')?.offsetHeight || 0;
          const targetPosition = target.getBoundingClientRect().top + window.pageYOffset - headerHeight;
          
          window.scrollTo({
            top: targetPosition,
            behavior: 'smooth'
          });
          
          // Focus target for accessibility
          target.setAttribute('tabindex', '-1');
          target.focus({ preventScroll: true });
        }
      });
    });
  }

  // ==========================================================================
  // LAZY LOADING FALLBACK
  // ==========================================================================
  function initLazyLoading() {
    if ('loading' in HTMLImageElement.prototype) {
      // Native lazy loading supported
      return;
    }
    
    // Fallback for older browsers
    const images = document.querySelectorAll('img[loading="lazy"]');
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            const img = entry.target;
            img.removeAttribute('loading');
            obs.unobserve(img);
          }
        });
      }, { rootMargin: '100px' });
      
      images.forEach(img => observer.observe(img));
    } else {
      // No IntersectionObserver - load all
      images.forEach(img => img.removeAttribute('loading'));
    }
  }

  // ==========================================================================
  // ACTIVE NAV ITEM
  // ==========================================================================
  function initActiveNav() {
    const currentPath = window.location.pathname;
    document.querySelectorAll('.main-nav a, .footer-nav a').forEach(link => {
      const href = link.getAttribute('href');
      if (href && (href === currentPath || (href !== '/' && currentPath.startsWith(href)))) {
        link.style.color = 'var(--color-primary)';
        link.style.fontWeight = '600';
        link.setAttribute('aria-current', 'page');
      }
    });
  }

  // ==========================================================================
  // FAQ ACCORDION
  // ==========================================================================
  function initFaqAccordion() {
    document.querySelectorAll('.faq-question').forEach(button => {
      button.addEventListener('click', () => {
        const item = button.closest('.faq-item');
        const isOpen = item.classList.contains('open');
        
        // Close all other items
        document.querySelectorAll('.faq-item').forEach(other => {
          if (other !== item) other.classList.remove('open');
        });
        
        // Toggle current
        item.classList.toggle('open');
        button.setAttribute('aria-expanded', !isOpen);
      });
    });
  }

  // ==========================================================================
  // PRODUCT CARD INTERACTIONS
  // ==========================================================================
  function initProductCards() {
    // Wishlist buttons
    document.querySelectorAll('.product-card-wishlist').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        
        const svg = btn.querySelector('svg');
        const isActive = btn.classList.contains('active');
        
        if (isActive) {
          btn.classList.remove('active');
          btn.setAttribute('aria-label', 'Zur Wunschliste hinzufügen');
          if (svg) svg.innerHTML = '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>';
        } else {
          btn.classList.add('active');
          btn.setAttribute('aria-label', 'Von Wunschliste entfernen');
          if (svg) svg.innerHTML = '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" fill="currentColor"/>';
        }
      });
    });
  }

  // ==========================================================================
  // NEWSLETTER FORM
  // ==========================================================================
  function initNewsletterForm() {
    document.querySelectorAll('.newsletter-form').forEach(form => {
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const input = form.querySelector('input[type="email"]');
        const btn = form.querySelector('button[type="submit"]');
        const messageEl = form.querySelector('.newsletter-message');
        
        if (!input || !input.value) return;
        
        // Basic email validation
        const email = input.value.trim();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
          showMessage(messageEl, 'Bitte eine gültige E-Mail-Adresse eingeben.', 'error');
          return;
        }
        
        const originalText = btn.textContent;
        btn.disabled = true;
        btn.textContent = 'Wird eingetragen...';
        
        try {
          // In production, this would call your backend/API
          // For now, simulate success
          await new Promise(r => setTimeout(r, 1000));
          
          showMessage(messageEl, 'Danke! Du erhältst bald die ersten Empfehlungen.', 'success');
          input.value = '';
        } catch (err) {
          showMessage(messageEl, 'Etwas ist schiefgelaufen. Bitte versuche es später erneut.', 'error');
        } finally {
          btn.disabled = false;
          btn.textContent = originalText;
        }
      });
    });
    
    function showMessage(el, text, type) {
      if (!el) {
        el = document.createElement('div');
        el.className = 'newsletter-message';
        form.appendChild(el);
      }
      el.textContent = text;
      el.style.cssText = `margin-top: 12px; padding: 12px; border-radius: 8px; font-size: 14px; ${
        type === 'success' 
          ? 'background: var(--color-primary-light); color: var(--color-primary);' 
          : 'background: #fef2f2; color: #b85c4a;'
      }`;
    }
  }

  // ==========================================================================
  // COOKIE BANNER
  // ==========================================================================
  function initCookieBanner() {
    const banner = document.querySelector('.cookie-banner');
    if (!banner) return;
    
    const accepted = localStorage.getItem('cookie-consent');
    if (accepted) {
      banner.style.display = 'none';
      return;
    }
    
    const acceptBtn = banner.querySelector('[data-cookie="accept"]');
    const rejectBtn = banner.querySelector('[data-cookie="reject"]');
    
    if (acceptBtn) {
      acceptBtn.addEventListener('click', () => {
        localStorage.setItem('cookie-consent', 'accepted');
        banner.style.display = 'none';
      });
    }
    
    if (rejectBtn) {
      rejectBtn.addEventListener('click', () => {
        localStorage.setItem('cookie-consent', 'rejected');
        banner.style.display = 'none';
      });
    }
  }

  // ==========================================================================
  // SCROLL REVEAL ANIMATIONS
  // ==========================================================================
  function initScrollReveal() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      document.querySelectorAll('.animate-fade-in, .animate-slide-up').forEach(el => {
        el.style.opacity = '1';
        el.style.transform = 'none';
      });
      return;
    }
    
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.animationPlayState = 'running';
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    
    document.querySelectorAll('.animate-fade-in, .animate-slide-up').forEach(el => {
      el.style.animationPlayState = 'paused';
      observer.observe(el);
    });
  }

  // ==========================================================================
  // IMAGE ERROR HANDLING
  // ==========================================================================
  function initImageErrorHandling() {
    document.querySelectorAll('img').forEach(img => {
      img.addEventListener('error', function() {
        // Replace broken images with placeholder
        if (!this.dataset.fallbackApplied) {
          this.dataset.fallbackApplied = 'true';
          this.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" fill="%23e5e2dc"%3E%3Crect width="400" height="300" fill="%23f3f1ec"/%3E%3Ctext x="50%25" y="50%25" dominant-baseline="middle" text-anchor="middle" font-family="system-ui" font-size="16" fill="%239a9894"%3EBild nicht verfügbar%3C/text%3E%3C/svg%3E';
          this.alt = 'Bild nicht verfügbar';
        }
      });
    });
  }

  // ==========================================================================
  // INITIALIZATION
  // ==========================================================================
  document.addEventListener('DOMContentLoaded', function() {
    initMobileNav();
    initSmoothScroll();
    initLazyLoading();
    initActiveNav();
    initFaqAccordion();
    initProductCards();
    initNewsletterForm();
    initCookieBanner();
    initScrollReveal();
    initImageErrorHandling();
    
    // Add loaded class for CSS transitions
    document.body.classList.add('js-loaded');
  });

  // Handle page transitions (for future SPA-like behavior)
  window.addEventListener('pageshow', function(event) {
    if (event.persisted) {
      // Page restored from bfcache
      document.body.classList.add('js-loaded');
    }
  });
})();
