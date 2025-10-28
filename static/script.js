// Slideshow functionality
class Slideshow {
    constructor() {
        this.currentSlide = 0;
        this.slideshow = document.querySelector('.slideshow');
        this.slides = document.querySelectorAll('.slide');
        this.interval = null;

        if (this.slides.length > 0) {
            this.init();
        }
    }

    init() {
        this.startAutoAdvance();
        this.addEventListeners();
    }

    startAutoAdvance() {
        this.interval = setInterval(() => {
            this.move(1);
        }, 4000);
    }

    move(direction) {
        if (this.slides.length === 0) return;

        this.currentSlide += direction;

        // Boundary checks
        if (this.currentSlide < 0) {
            this.currentSlide = this.slides.length - 1;
        } else if (this.currentSlide >= this.slides.length) {
            this.currentSlide = 0;
        }

        const slideWidth = this.slides[0].offsetWidth + 15;

        if (this.slideshow) {
            this.slideshow.style.transform = `translateX(-${this.currentSlide * slideWidth}px)`;
        }
    }

    addEventListeners() {
        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowLeft') this.move(-1);
            if (e.key === 'ArrowRight') this.move(1);
        });
    }

    destroy() {
        if (this.interval) {
            clearInterval(this.interval);
        }
    }
}

// Genre Sliding Sections
class GenreSlideshow {
    constructor(container) {
        this.container = container;
        this.slideshow = container.querySelector('.genre-movies-grid');
        this.movies = container.querySelectorAll('.genre-movie-card');
        this.prevBtn = container.querySelector('.genre-prev');
        this.nextBtn = container.querySelector('.genre-next');
        this.currentPosition = 0;
        this.moviesPerView = this.calculateMoviesPerView();

        if (this.movies.length > 0) {
            this.init();
        }
    }

    calculateMoviesPerView() {
        const containerWidth = this.container.offsetWidth;
        const movieWidth = 200 + 24; // card width + gap
        return Math.floor(containerWidth / movieWidth);
    }

    init() {
        this.addEventListeners();
        this.updateNavigation();
    }

    addEventListeners() {
        if (this.prevBtn) {
            this.prevBtn.addEventListener('click', () => this.move(-1));
        }

        if (this.nextBtn) {
            this.nextBtn.addEventListener('click', () => this.move(1));
        }

        // Recalculate on resize
        window.addEventListener('resize', () => {
            this.moviesPerView = this.calculateMoviesPerView();
            this.updatePosition();
        });
    }

    move(direction) {
        const totalMovies = this.movies.length;
        const maxPosition = Math.max(0, totalMovies - this.moviesPerView);

        this.currentPosition += direction * this.moviesPerView;

        // Boundary checks
        if (this.currentPosition < 0) {
            this.currentPosition = 0;
        } else if (this.currentPosition > maxPosition) {
            this.currentPosition = maxPosition;
        }

        this.updatePosition();
        this.updateNavigation();
    }

    updatePosition() {
        if (this.slideshow) {
            const movieWidth = 200 + 24; // card width + gap
            const translateX = this.currentPosition * movieWidth;
            this.slideshow.style.transform = `translateX(-${translateX}px)`;
        }
    }

    updateNavigation() {
        const totalMovies = this.movies.length;
        const maxPosition = Math.max(0, totalMovies - this.moviesPerView);

        if (this.prevBtn) {
            this.prevBtn.disabled = this.currentPosition === 0;
            this.prevBtn.style.opacity = this.currentPosition === 0 ? '0.5' : '1';
        }

        if (this.nextBtn) {
            this.nextBtn.disabled = this.currentPosition >= maxPosition;
            this.nextBtn.style.opacity = this.currentPosition >= maxPosition ? '0.5' : '1';
        }
    }
}

// Trailer modal functionality
class TrailerModal {
    constructor() {
        this.modal = document.getElementById('trailerModal');
        this.iframe = document.getElementById('trailerVideo');
        this.title = document.getElementById('trailerTitle');
        this.isOpen = false;

        this.init();
    }

    init() {
        // Close on escape key
        this.escapeHandler = (e) => {
            if (e.key === 'Escape' && this.isOpen) {
                this.close();
            }
        };

        document.addEventListener('keydown', this.escapeHandler);

        // Close on outside click
        if (this.modal) {
            this.modal.addEventListener('click', (e) => {
                if (e.target === this.modal) {
                    this.close();
                }
            });
        }
    }

    open(trailerKey, movieTitle = 'Movie Trailer') {
        if (!this.modal || !this.iframe) return;

        this.isOpen = true;

        if (this.title) {
            this.title.textContent = movieTitle + ' - Trailer';
        }

        this.iframe.src = `https://www.youtube.com/embed/${trailerKey}?autoplay=1&rel=0&modestbranding=1`;
        this.modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }

    close() {
        if (!this.modal || !this.iframe) return;

        this.isOpen = false;
        this.modal.classList.remove('active');
        this.iframe.src = '';
        document.body.style.overflow = '';
    }
}

// Interactive FAQ functionality
class FAQManager {
    constructor() {
        this.faqItems = document.querySelectorAll('.faq-item');
        this.init();
    }

    init() {
        this.faqItems.forEach(item => {
            const question = item.querySelector('.faq-question');
            if (question) {
                question.addEventListener('click', () => {
                    this.toggleFAQ(item);
                });
            }
        });
    }

    toggleFAQ(item) {
        const isActive = item.classList.contains('active');

        // Close all other FAQs
        this.faqItems.forEach(faq => {
            faq.classList.remove('active');
        });

        // Toggle current FAQ
        if (!isActive) {
            item.classList.add('active');
        }
    }
}

// Enhanced search functionality
class SearchHandler {
    constructor() {
        this.searchForm = document.querySelector('.search-form');
        this.searchInput = document.querySelector('.search-input');
        this.searchExamples = document.querySelectorAll('.search-example');
        this.init();
    }

    init() {
        if (this.searchForm) {
            this.searchForm.addEventListener('submit', (e) => {
                this.handleSearch(e);
            });
        }

        // Add search examples functionality
        this.searchExamples.forEach(example => {
            example.addEventListener('click', () => {
                const searchText = example.getAttribute('data-search');
                if (this.searchInput && searchText) {
                    this.searchInput.value = searchText;
                    this.searchInput.focus();
                }
            });
        });

        this.addSearchTips();
    }

    handleSearch(e) {
        const query = this.searchInput ? this.searchInput.value.trim() : '';
        if (query === '') {
            e.preventDefault();
            if (this.searchInput) {
                this.searchInput.focus();
                this.searchInput.placeholder = 'Please enter a search term...';
                this.searchInput.style.border = '2px solid #e53e3e';
                setTimeout(() => {
                    this.searchInput.style.border = '';
                }, 2000);
            }
        }
    }

    addSearchTips() {
        const searchContainer = document.querySelector('.search-container');
        if (searchContainer && !document.querySelector('.search-tips')) {
            const tips = document.createElement('div');
            tips.className = 'search-tips';
            tips.innerHTML = `
                <strong>Try searching for:</strong> Movie titles, actors, years (2023), genres (action), or combinations like "Leonardo DiCaprio movies 2023"
            `;
            searchContainer.appendChild(tips);
        }
    }
}

// Movie cards interaction
class MovieCards {
    constructor() {
        this.cards = document.querySelectorAll('.movie-card');
        this.init();
    }

    init() {
        this.cards.forEach(card => {
            card.addEventListener('mouseenter', () => {
                card.style.transform = 'translateY(-8px)';
                card.style.boxShadow = '0 10px 25px rgba(0, 0, 0, 0.3)';
            });

            card.addEventListener('mouseleave', () => {
                card.style.transform = 'translateY(0)';
                card.style.boxShadow = 'none';
            });
        });
    }
}

// Main application
class App {
    constructor() {
        this.slideshow = null;
        this.genreSlideshows = [];
        this.trailerModal = null;
        this.faqManager = null;
        this.searchHandler = null;
        this.movieCards = null;
        this.init();
    }

    init() {
        // Initialize components
        this.trailerModal = new TrailerModal();
        this.faqManager = new FAQManager();
        this.searchHandler = new SearchHandler();

        if (document.querySelector('.slideshow')) {
            this.slideshow = new Slideshow();
        }

        // Initialize genre slideshows
        const genreContainers = document.querySelectorAll('.genre-slideshow-container');
        genreContainers.forEach(container => {
            this.genreSlideshows.push(new GenreSlideshow(container));
        });

        if (document.querySelector('.movie-card')) {
            this.movieCards = new MovieCards();
        }

        this.initializeImageLoading();
    }

    initializeImageLoading() {
        const images = document.querySelectorAll('img');
        images.forEach(img => {
            img.addEventListener('load', function () {
                this.style.opacity = '1';
            });

            img.addEventListener('error', function () {
                if (this.classList.contains('cast-photo')) {
                    this.src = '/static/placeholder-person.jpg';
                } else {
                    this.src = '/static/placeholder.jpg';
                }
            });

            img.style.opacity = '0';
            img.style.transition = 'opacity 0.3s ease';
        });
    }
}

// Global functions for HTML onclick
function openTrailer(trailerKey, movieTitle) {
    if (window.app && window.app.trailerModal) {
        window.app.trailerModal.open(trailerKey, movieTitle);
    }
}

function closeTrailer() {
    if (window.app && window.app.trailerModal) {
        window.app.trailerModal.close();
    }
}

function moveSlide(direction) {
    if (window.app && window.app.slideshow) {
        window.app.slideshow.move(direction);
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new App();
});

// Cleanup
window.addEventListener('beforeunload', () => {
    if (window.app && window.app.slideshow) {
        window.app.slideshow.destroy();
    }
});