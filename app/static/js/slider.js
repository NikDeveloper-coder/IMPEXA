document.addEventListener('DOMContentLoaded', function() {
    const slider = document.querySelector('.slider');
    const prevButton = document.querySelector('.prev-button');
    const nextButton = document.querySelector('.next-button');
    const cards = document.querySelectorAll('.card');

    let currentIndex = 0;
    let cardsPerView = 1; // Default for mobile

    // Function to update cards 
    function updateCardsPerView() {
        if (window.innerWidth >= 1024) {
            cardsPerView = 3;
        } else if (window.innerWidth >= 768) {
            cardsPerView = 2;
        } else {
            cardsPerView = 1;
        }
        updateSliderPosition(); 
    }

    // Function to update the slider position
    function updateSliderPosition() {
        const cardWidth = cards[0].offsetWidth + (2 * 10); // 
        slider.style.transform = `translateX(-${currentIndex * cardWidth}px)`;
    }

    nextButton.addEventListener('click', () => {
        if (currentIndex < cards.length - cardsPerView) {
            currentIndex++;
        } else {
            currentIndex = 0; 
        }
        updateSliderPosition();
    });


    prevButton.addEventListener('click', () => {
        if (currentIndex > 0) {
            currentIndex--;
        } else {
            currentIndex = cards.length - cardsPerView;
        }
        updateSliderPosition();
    });


    updateCardsPerView();
    window.addEventListener('resize', updateCardsPerView);
});
