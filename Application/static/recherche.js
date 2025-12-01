// Attend que le contenu HTML de la page soit complètement chargé et analysé.
document.addEventListener('DOMContentLoaded', function () {
    // Récupération des éléments DOM nécessaires pour la gestion des filtres et de l'affichage.
    const filterSidebar = document.getElementById('filterSidebar'); // Le panneau latéral des filtres.
    const movieResultsContainer = document.getElementById('movieResultsContainer'); // Conteneur principal pour les résultats.
    const burgerMenu = document.getElementById('burgerMenu'); // Bouton pour ouvrir/fermer le panneau des filtres.
    const validateFiltersButton = document.getElementById('validateFiltersButton'); // Bouton pour appliquer les filtres.
    const movieCardsRow = document.getElementById('movieCardsRow'); // Ligne où les cartes de films seront affichées.
    const resultsCountDisplay = document.getElementById('resultsCount'); // Élément pour afficher le nombre de résultats.
    const paginationContainer = document.getElementById('paginationContainer'); // Conteneur pour les contrôles de pagination.

    // État de la pagination, stocke la page actuelle, le nombre de films par page, etc.
    let currentPage = 1; // Page actuellement affichée.
    const filmsPerPage = 24; // Nombre de films à afficher par page (doit correspondre au backend).
    let currentTotalFilms = 0; // Nombre total de films correspondant aux filtres actuels.
    let currentTotalPages = 0; // Nombre total de pages calculé.


    // Gestion de l'ouverture/fermeture du panneau des filtres via le bouton burger.
    burgerMenu.addEventListener('click', () => {
        filterSidebar.classList.toggle('open'); // Ajoute/retire la classe 'open' pour afficher/cacher.
        burgerMenu.classList.toggle('open'); // Change l'état du bouton burger lui-même.
        // Ajuste la mise en page du conteneur des résultats si le panneau est ouvert.
        movieResultsContainer.classList.toggle('sidebar-open', filterSidebar.classList.contains('open'));
    });

    // Fermeture du panneau des filtres si un clic est détecté en dehors de celui-ci et du bouton burger.
    document.addEventListener('click', (event) => {
        if (filterSidebar.classList.contains('open') && 
            !filterSidebar.contains(event.target) && // Si le clic n'est pas dans le panneau.
            !burgerMenu.contains(event.target)) { // Et si le clic n'est pas sur le bouton burger.
            filterSidebar.classList.remove('open'); // Ferme le panneau.
            burgerMenu.classList.remove('open'); // Réinitialise l'état du bouton burger.
            movieResultsContainer.classList.remove('sidebar-open'); // Réinitialise la mise en page.
        }
    });

    // Gestion de la sélection/désélection des boutons de genre.
    const genreButtonsContainer = document.getElementById('genreButtons');
    genreButtonsContainer.addEventListener('click', function(event) {
        if (event.target.tagName === 'BUTTON') { // Si l'élément cliqué est un bouton.
            event.target.classList.toggle('active'); // Ajoute/retire la classe 'active'.
        }
    });
    
    // Gestion du filtre de note minimale (étoiles).
    // Permet de désélectionner une note si on clique à nouveau sur la même étoile cochée.
    const starRatingContainer = document.getElementById('minRating');
    const starInputs = starRatingContainer.querySelectorAll('input[name="rating"]');
    starInputs.forEach(input => {
        input.addEventListener('click', function() {
            const currentValue = this.value; // Valeur de l'étoile cliquée.
            // Si l'étoile est cochée et que c'est la dernière valeur cliquée.
            if (this.checked && starRatingContainer.dataset.lastClickedValue === currentValue) {
                this.checked = false; // Décoche l'étoile.
                starRatingContainer.dataset.lastClickedValue = null; // Réinitialise la dernière valeur.
            } else {
                starRatingContainer.dataset.lastClickedValue = currentValue; // Met à jour la dernière valeur cliquée.
            }
        });
    });

    // Fonction générique pour initialiser les sliders de plage (utilisée pour l'année et la durée).
    function initializeRangeSlider(config) {
        // Déstructuration de l'objet de configuration pour un accès facile aux paramètres.
        const { 
            toggleId, containerId, minSliderId, maxSliderId, 
            minDisplayId, maxDisplayId, rangeFillId, 
            defaultMin, defaultMax, overallMin, overallMax, labelMaxId, labelMaxText,
            unit // Unité à afficher (ex: "min" pour la durée).
        } = config;

        // Récupération des éléments DOM pour le slider.
        const filterToggle = document.getElementById(toggleId); // Checkbox pour activer/désactiver le filtre.
        const sliderContainer = document.getElementById(containerId); // Conteneur du slider.
        const minSlider = document.getElementById(minSliderId); // Input de type range pour la valeur minimale.
        const maxSlider = document.getElementById(maxSliderId); // Input de type range pour la valeur maximale.
        const minDisplay = document.getElementById(minDisplayId); // Affichage de la valeur minimale.
        const maxDisplay = document.getElementById(maxDisplayId); // Affichage de la valeur maximale.
        const rangeFill = document.getElementById(rangeFillId); // Barre de remplissage entre les deux curseurs.
        if (labelMaxId) { // Si un label pour la valeur maximale globale est fourni.
            const labelMaxElement = document.getElementById(labelMaxId);
            if (labelMaxElement && labelMaxText) labelMaxElement.textContent = labelMaxText + (unit || "");
        }

        // Configuration initiale des sliders (min, max, valeurs par défaut).
        minSlider.min = overallMin;
        minSlider.max = overallMax;
        maxSlider.min = overallMin;
        maxSlider.max = overallMax;
        minSlider.value = defaultMin;
        maxSlider.value = defaultMax;
        minDisplay.textContent = defaultMin + (unit || "");
        maxDisplay.textContent = defaultMax + (unit || "");

        // Fonction pour marquer visuellement le slider actif (celui qui est manipulé).
        function setActiveSlider(sliderElement) {
            if (sliderElement === minSlider || sliderElement === maxSlider) {
                minSlider.classList.remove('active-slider');
                maxSlider.classList.remove('active-slider');
                if (sliderElement) sliderElement.classList.add('active-slider');
            }
        }
        
        // Ajout des écouteurs pour marquer le slider actif au début de l'interaction.
        minSlider.addEventListener('mousedown', () => setActiveSlider(minSlider));
        minSlider.addEventListener('touchstart', () => setActiveSlider(minSlider), { passive: true }); // Option passive pour le tactile.
        maxSlider.addEventListener('mousedown', () => setActiveSlider(maxSlider));
        maxSlider.addEventListener('touchstart', () => setActiveSlider(maxSlider), { passive: true });

        // Fonction pour empêcher les curseurs de se croiser et mettre à jour l'affichage.
        function preventThumbOverlap(event) {
            let triggerSlider = event.target; // Le slider qui a déclenché l'événement.
            setActiveSlider(triggerSlider); // Marque ce slider comme actif.

            let minVal = parseInt(minSlider.value);
            let maxVal = parseInt(maxSlider.value);
            const minAllowableGap = 0; // Écart minimal autorisé (ici, ils peuvent se toucher).

            // Ajuste la valeur du slider si les curseurs se croisent.
            if (triggerSlider === minSlider) {
                if (minVal > maxVal - minAllowableGap) {
                    minSlider.value = Math.max(parseInt(minSlider.min), maxVal - minAllowableGap);
                }
            } else if (triggerSlider === maxSlider) {
                if (maxVal < minVal + minAllowableGap) {
                    maxSlider.value = Math.min(parseInt(maxSlider.max), minVal + minAllowableGap);
                }
            }
            // Met à jour l'affichage des valeurs.
            minDisplay.textContent = minSlider.value + (unit || "");
            maxDisplay.textContent = maxSlider.value + (unit || "");
            updateFillBar(); // Met à jour la barre de remplissage.
        }

        // Fonction pour mettre à jour la position et la largeur de la barre de remplissage.
        function updateFillBar() {
            const minVal = parseInt(minSlider.value);
            const maxVal = parseInt(maxSlider.value);
            const sliderFullMin = parseInt(minSlider.min); // Valeur minimale globale du slider.
            const sliderFullMax = parseInt(minSlider.max); // Valeur maximale globale du slider.
            const totalRange = sliderFullMax - sliderFullMin; // Étendue totale du slider.

            if (totalRange === 0) { // Cas où min et max globaux sont identiques.
                rangeFill.style.left = '0%';
                rangeFill.style.width = '100%';
                return;
            }

            // Calcule la position gauche et la largeur en pourcentage.
            const leftPercent = ((minVal - sliderFullMin) / totalRange) * 100;
            const widthPercent = ((maxVal - minVal) / totalRange) * 100;

            rangeFill.style.left = `${Math.max(0, leftPercent)}%`; // Assure que ce n'est pas négatif.
            rangeFill.style.width = `${Math.max(0, widthPercent)}%`; // Assure que ce n'est pas négatif.
        }

        // Ajout des écouteurs d'événement 'input' pour les sliders.
        minSlider.addEventListener('input', preventThumbOverlap);
        maxSlider.addEventListener('input', preventThumbOverlap);

        // Gestion de l'activation/désactivation du slider via la checkbox.
        filterToggle.addEventListener('change', function() {
            sliderContainer.classList.toggle('disabled', !this.checked); // Ajoute/retire la classe 'disabled'.
        });

        sliderContainer.classList.add('disabled'); // Désactive le slider par défaut à l'initialisation.
        updateFillBar(); // Met à jour la barre de remplissage une fois à l'initialisation.
    }

    // Initialisation du slider de plage pour l'année.
    const currentYear = new Date().getFullYear(); // Obtient l'année actuelle.
    initializeRangeSlider({
        toggleId: 'yearFilterToggle',
        containerId: 'yearSliderContainer',
        minSliderId: 'minYearSlider',
        maxSliderId: 'maxYearSlider',
        minDisplayId: 'minYearDisplay',
        maxDisplayId: 'maxYearDisplay',
        rangeFillId: 'yearSliderRangeFill',
        defaultMin: 1950, // Année minimale par défaut.
        defaultMax: currentYear, // Année maximale par défaut (actuelle).
        overallMin: 1950, // Année minimale globale possible.
        overallMax: currentYear, // Année maximale globale possible.
        labelMaxId: 'currentYearLabel', // ID de l'élément affichant l'année max globale.
        labelMaxText: currentYear.toString() // Texte pour ce label.
    });
    
    // Constantes pour la configuration du slider de durée.
    const DURATION_MIN_VAL = 0; // Durée minimale globale possible (minutes).
    const DURATION_MAX_VAL = 300; // Durée maximale globale possible (minutes).
    const DURATION_DEFAULT_MIN = 60; // Durée minimale par défaut.
    const DURATION_DEFAULT_MAX = 180; // Durée maximale par défaut.

    // Initialisation du slider de plage pour la durée.
    initializeRangeSlider({
        toggleId: 'durationFilterToggle',
        containerId: 'durationSliderContainer',
        minSliderId: 'minDurationSlider',
        maxSliderId: 'maxDurationSlider',
        minDisplayId: 'minDurationDisplay',
        maxDisplayId: 'maxDurationDisplay',
        rangeFillId: 'durationSliderRangeFill',
        defaultMin: DURATION_DEFAULT_MIN,
        defaultMax: DURATION_DEFAULT_MAX,
        overallMin: DURATION_MIN_VAL,
        overallMax: DURATION_MAX_VAL,
        labelMaxId: 'maxConfigurableDurationLabel',
        labelMaxText: DURATION_MAX_VAL.toString(),
        unit: " min" // Unité pour la durée.
    });

    // Ajout de l'écouteur d'événement pour le bouton "Valider les filtres".
    validateFiltersButton.addEventListener('click', () => {
        currentPage = 1; // Réinitialise la pagination à la première page lors d'une nouvelle recherche.
        fetchAndDisplayFilms(currentPage); // Lance la recherche et l'affichage des films.
    });
    
    // ... (implicitGenreMap - commenté car la logique de genre implicite est gérée côté backend).

    // Fonction principale pour récupérer les films depuis l'API et les afficher.
    // Accepte un numéro de page pour la pagination.
    function fetchAndDisplayFilms(page = 1) {
        currentPage = page; // Met à jour la page actuelle pour la requête.

        // Récupération des valeurs des différents champs de filtre.
        const title = document.getElementById('titleSearch').value.trim();
        const director = document.getElementById('directorSearch').value.trim();
        
        const selectedGenreButtons = genreButtonsContainer.querySelectorAll('button.active');
        const explicitSelectedGenres = Array.from(selectedGenreButtons).map(btn => btn.dataset.genre); // Récupère les genres sélectionnés.

        const durationFilterActive = document.getElementById('durationFilterToggle').checked;
        let minDurationValue = null;
        let maxDurationValue = null;
        if (durationFilterActive) { // Si le filtre de durée est actif.
            minDurationValue = document.getElementById('minDurationSlider').value;
            maxDurationValue = document.getElementById('maxDurationSlider').value;
        }

        const yearFilterActive = document.getElementById('yearFilterToggle').checked;
        let minYearValue = null;
        let maxYearValue = null;
        if (yearFilterActive) { // Si le filtre d'année est actif.
            minYearValue = document.getElementById('minYearSlider').value;
            maxYearValue = document.getElementById('maxYearSlider').value;
        }
        
        const selectedRatingInput = document.querySelector('#minRating input[name="rating"]:checked');
        const minRating = selectedRatingInput ? selectedRatingInput.value : null; // Récupère la note minimale sélectionnée.
        const minRatingCount = document.getElementById('minRatingCount').value; // Récupère le nombre de votes minimum.

        // Récupération des options de tri.
        const sortAz = document.querySelector('#sortAz input[name="sort_az_option"]:checked').value;
        const sortYearVal = document.querySelector('#sortYear input[name="sort_year_option"]:checked').value; 
        const sortDuration = document.querySelector('#sortDuration input[name="sort_duration_option"]:checked').value;

        // Construction des paramètres de l'URL pour l'appel API.
        const params = new URLSearchParams();
        if (title) params.append('title', title);
        if (director) params.append('director', director);
        
        explicitSelectedGenres.forEach(genre => params.append('explicit_genre', genre));
        
        if (durationFilterActive) { 
            if (minDurationValue) params.append('min_duration', minDurationValue);
            if (maxDurationValue) params.append('max_duration', maxDurationValue);
        }

        if (yearFilterActive) {
            if (minYearValue) params.append('min_year', minYearValue);
            if (maxYearValue) params.append('max_year', maxYearValue);
        }
        
        if (minRating) params.append('min_rating', minRating); 
        if (minRatingCount) params.append('min_rating_count', minRatingCount);

        if (sortAz) params.append('sort_az', sortAz);
        if (sortYearVal) params.append('sort_year', sortYearVal); 
        if (sortDuration) params.append('sort_duration', sortDuration); 
        
        // Ajout des paramètres de pagination à la requête.
        params.append('page', currentPage);
        params.append('per_page', filmsPerPage);
        
        const apiUrl = `/api/search_films?${params.toString()}`; // URL complète de l'API.
        console.log("Genres explicitement sélectionnés (envoyés à l'API):", explicitSelectedGenres); // Log pour le débogage.
        console.log("Appel API avec paramètres:", apiUrl); // Log pour le débogage.

        // Affiche un message de chargement et vide les résultats précédents.
        movieCardsRow.innerHTML = '<div class="loading-message">Chargement des films...</div>';
        resultsCountDisplay.textContent = '';
        paginationContainer.innerHTML = ''; // Vide les anciens contrôles de pagination.

        // Exécute la requête fetch vers l'API.
        fetch(apiUrl)
            .then(response => { // Traitement de la réponse.
                if (!response.ok) { // Si la réponse n'est pas OK (erreur HTTP).
                    // Tente de parser le corps de l'erreur JSON.
                    return response.json().then(errData => {
                        throw new Error(`Erreur HTTP: ${response.status} - ${errData.message || 'Erreur inconnue du serveur'}`);
                    }).catch(() => { // Si le corps n'est pas JSON ou autre erreur.
                        throw new Error(`Erreur HTTP: ${response.status}`);
                    });
                }
                return response.json(); // Si OK, parse la réponse JSON.
            })
            .then(data => { // Traitement des données reçues (films, informations de pagination).
                currentTotalFilms = data.total_films; // Met à jour le nombre total de films.
                currentTotalPages = data.total_pages; // Met à jour le nombre total de pages.
                currentPage = data.current_page; // S'assure que la page actuelle est celle retournée par le serveur.

                renderFilmCards(data.films); // Affiche les cartes des films de la page actuelle.
                renderPaginationControls(); // Affiche les contrôles de pagination.

                // Ferme le panneau des filtres si ouvert après une recherche réussie.
                if (filterSidebar.classList.contains('open')) { 
                    filterSidebar.classList.remove('open');
                    burgerMenu.classList.remove('open');
                    movieResultsContainer.classList.remove('sidebar-open');
                }
            })
            .catch(error => { // Gestion des erreurs de la requête fetch ou du traitement.
                console.error('Erreur lors de la récupération des films:', error);
                movieCardsRow.innerHTML = `<div class="error-message">Erreur: ${error.message}.</div>`;
                resultsCountDisplay.textContent = '0 résultat trouvé.';
                paginationContainer.innerHTML = ''; // Vide la pagination en cas d'erreur.
            });
    }

    // Fonction pour générer et afficher les cartes de films.
    function renderFilmCards(films) {
        movieCardsRow.innerHTML = ''; // Vide les cartes précédentes.
        // Affiche le nombre total de résultats trouvés.
        if (currentTotalFilms > 0) {
             resultsCountDisplay.textContent = `${currentTotalFilms} résultat(s) trouvé(s) au total.`;
        } else {
             resultsCountDisplay.textContent = '0 résultat trouvé.';
        }

        if (films && films.length > 0) { // Si des films sont présents pour la page actuelle.
            films.forEach(film => { // Boucle sur chaque film pour créer sa carte.
                // Récupération des données du film, avec des valeurs par défaut si manquantes.
                const posterUrl = film.poster_url || 'https://i.ibb.co/86Wb3fs/cinema.jpg'; // URL par défaut pour le poster.
                const title = film.name || 'Titre inconnu';
                const year = film.year || 'Année inconnue'; 
                const ratingValue = film.ratingValue;
                const ratingCount = film.ratingCount;
                const runtime = film.runtime; 
                const genre = film.genre; 
                const imdbId = film.ImdbId; // ID IMDB pour le lien vers la page de détail.

                // Formatage du texte pour les genres.
                let genreText = 'N/A';
                if (Array.isArray(genre) && genre.length > 0) {
                    genreText = genre.join(', ');
                } else if (typeof genre === 'string' && genre) {
                    genreText = genre;
                }

                // Formatage du texte pour la durée.
                let runtimeText = 'N/A';
                if (runtime) {
                    if (typeof runtime === 'number' || !isNaN(parseInt(runtime))) {
                        runtimeText = `${runtime} min`;
                    } else {
                        runtimeText = runtime; 
                    }
                }

                // Construction du HTML pour la carte du film.
                const cardHtml = `
                    <div class="col-sm-6 col-md-4 col-lg-2 mb-4"> 
                        <div class="card film-card h-100">
                            <img src="${posterUrl}" class="card-img-top" loading="lazy"> 
                            <div class="card-body">
                                <h5 class="card-title">${title}</h5> 
                                    <p class="film-info-text"><strong>Année:</strong> ${year}</p>
                        
                                ${ratingValue ? // Affiche la note si disponible.
                                    `<p class="film-info-text"><strong>Note:</strong> <i class="bi bi-star-fill" style="color: var(--gold-star, #ffc107);"></i> ${parseFloat(ratingValue).toFixed(1)} ${ratingCount ? '(' + ratingCount + ' votes)' : ''}</p>` 
                                    : 
                                    '<p class="film-info-text"><strong>Note:</strong> N/A</p>'
                                }
                                
                                <p class="film-info-text"><strong>Durée:</strong> ${runtimeText}</p>
                                <p class="film-info-text"><strong>Genre(s):</strong> ${genreText}</p>
                                
                                ${imdbId ? `<a href="/film/${imdbId}" class="btn btn-sm btn-primary btn-details mt-auto">Détails</a>` : ''}
                            </div>
                        </div>
                    </div>
                `;
                movieCardsRow.insertAdjacentHTML('beforeend', cardHtml); // Ajoute la carte au conteneur.
            });
        } else if (currentTotalFilms === 0) { // S'il n'y a aucun film au total correspondant aux filtres.
            movieCardsRow.innerHTML = '<div class="col-12"><p class="text-center">Aucun film ne correspond à vos critères.</p></div>';
        } else { // S'il y a des films au total mais aucun sur cette page (ne devrait pas se produire avec une pagination correcte).
             movieCardsRow.innerHTML = '<div class="col-12"><p class="text-center">Aucun film sur cette page.</p></div>';
        }
    }

    // Fonction pour générer et afficher les contrôles de pagination.
    function renderPaginationControls() {
        paginationContainer.innerHTML = ''; // Vide les contrôles de pagination précédents.

        if (currentTotalPages <= 1) { // Si une seule page ou moins, pas besoin de pagination.
            return;
        }

        // Création du bouton "Précédent".
        const prevButton = document.createElement('button');
        prevButton.innerHTML = '« Précédent';
        prevButton.disabled = currentPage === 1; // Désactivé si sur la première page.
        prevButton.addEventListener('click', () => {
            if (currentPage > 1) {
                fetchAndDisplayFilms(currentPage - 1); // Charge la page précédente.
            }
        });
        paginationContainer.appendChild(prevButton);

        // Logique d'affichage des numéros de page (simplifiée pour cet exemple).
        // Pour une pagination plus complexe (avec "..." pour les plages intermédiaires), une logique plus avancée serait nécessaire.
        const maxPagesToShow = 5; // Nombre maximum de boutons de page à afficher directement.
        let startPage, endPage; // Début et fin de la plage de boutons de page à afficher.

        // Calcule la plage de pages à afficher autour de la page actuelle.
        if (currentTotalPages <= maxPagesToShow) { // Si moins de pages que le max à afficher.
            startPage = 1;
            endPage = currentTotalPages;
        } else { // Si plus de pages, centre la page actuelle.
            const maxPagesBeforeCurrent = Math.floor(maxPagesToShow / 2);
            const maxPagesAfterCurrent = Math.ceil(maxPagesToShow / 2) - 1;
            if (currentPage <= maxPagesBeforeCurrent) {
                startPage = 1;
                endPage = maxPagesToShow;
            } else if (currentPage + maxPagesAfterCurrent >= currentTotalPages) {
                startPage = currentTotalPages - maxPagesToShow + 1;
                endPage = currentTotalPages;
            } else {
                startPage = currentPage - maxPagesBeforeCurrent;
                endPage = currentPage + maxPagesAfterCurrent;
            }
        }
        
        // Ajoute le bouton "1" et "..." si nécessaire au début.
        if (startPage > 1) {
            const firstButton = document.createElement('button');
            firstButton.textContent = '1';
            firstButton.addEventListener('click', () => fetchAndDisplayFilms(1));
            paginationContainer.appendChild(firstButton);
            if (startPage > 2) { // Si l'écart est suffisant pour des "..."
                const ellipsis = document.createElement('span');
                ellipsis.textContent = '...';
                ellipsis.classList.add('page-info'); // Classe pour styliser.
                paginationContainer.appendChild(ellipsis);
            }
        }

        // Crée les boutons pour chaque page dans la plage calculée.
        for (let i = startPage; i <= endPage; i++) {
            const pageButton = document.createElement('button');
            pageButton.textContent = i;
            if (i === currentPage) { // Marque le bouton de la page actuelle comme actif.
                pageButton.classList.add('active');
                pageButton.disabled = true;
            }
            pageButton.addEventListener('click', () => fetchAndDisplayFilms(i)); // Charge la page cliquée.
            paginationContainer.appendChild(pageButton);
        }

        // Ajoute le bouton de la dernière page et "..." si nécessaire à la fin.
        if (endPage < currentTotalPages) {
            if (endPage < currentTotalPages - 1) { // Si l'écart est suffisant pour des "..."
                 const ellipsis = document.createElement('span');
                ellipsis.textContent = '...';
                ellipsis.classList.add('page-info');
                paginationContainer.appendChild(ellipsis);
            }
            const lastButton = document.createElement('button');
            lastButton.textContent = currentTotalPages;
            lastButton.addEventListener('click', () => fetchAndDisplayFilms(currentTotalPages));
            paginationContainer.appendChild(lastButton);
        }

        // Création du bouton "Suivant".
        const nextButton = document.createElement('button');
        nextButton.innerHTML = 'Suivant »';
        nextButton.disabled = currentPage === currentTotalPages; // Désactivé si sur la dernière page.
        nextButton.addEventListener('click', () => {
            if (currentPage < currentTotalPages) {
                fetchAndDisplayFilms(currentPage + 1); // Charge la page suivante.
            }
        });
        paginationContainer.appendChild(nextButton);
        
        // Affiche l'information "Page X / Y".
        const pageInfo = document.createElement('span');
        pageInfo.classList.add('page-info');
        pageInfo.textContent = ` Page ${currentPage} / ${currentTotalPages} `;
        paginationContainer.appendChild(pageInfo);

    }

    // Ouvre le panneau des filtres au chargement initial de la page si l'élément existe.
    if (burgerMenu) { 
        burgerMenu.click(); 
    }
    

    // Décommentez la ligne suivante pour charger les films dès l'arrivée sur la page (sans filtres initiaux).
    // fetchAndDisplayFilms(1); 
});