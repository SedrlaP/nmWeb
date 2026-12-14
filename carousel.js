// carousel.js
// Seznam fotek se načítá z data/gallery.json, který se upravuje přes Pages CMS (.pages.yml).
const track = document.getElementById('carousel-track');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');

let slides = [];
let currentIndex = 0;

function getItemsPerView() {
  const width = window.innerWidth;
  if (width >= 1280) return 4; // xl
  if (width >= 1024) return 3;  // lg
  if (width >= 768) return 2;   // md
  return 1;                    // base
}

function updateCarousel() {
  if (!slides.length) return;
  const itemWidth = slides[0].offsetWidth;
  const itemsPerView = getItemsPerView();
  const maxIndex = Math.ceil(slides.length / itemsPerView) - 1;
  currentIndex = Math.max(0, Math.min(currentIndex, maxIndex));
  const offset = currentIndex * itemWidth * itemsPerView;
  track.style.transform = `translateX(-${offset}px)`;
}

function renderImages(images) {
  images.forEach(src => {
    const item = document.createElement('div');
    item.className = 'carousel-item w-full md:w-1/2 lg:w-1/3 xl:w-1/4 p-2 flex justify-center flex-shrink-0';

    const img = document.createElement('img');
    img.src = src;
    img.alt = 'Fotka nehtů';
    img.loading = 'lazy';
    img.className = 'w-56 h-64 rounded-2xl';

    item.appendChild(img);
    track.appendChild(item);
  });
  slides = track.querySelectorAll('.carousel-item');
  updateCarousel();
}

async function loadGallery() {
  try {
    const res = await fetch('data/gallery.json', { cache: 'no-cache' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    // Pages CMS ukládá cesty s úvodním lomítkem (/media/galerie/...), web je ale používá relativně.
    const images = data
      .map(entry => entry && entry.foto)
      .filter(Boolean)
      .map(src => src.replace(/^\//, ''));
    renderImages(images);
  } catch (err) {
    console.error('Nepodařilo se načíst galerii:', err);
  }
}

nextBtn.addEventListener('click', () => {
  currentIndex++;
  updateCarousel();
});

prevBtn.addEventListener('click', () => {
  currentIndex--;
  updateCarousel();
});

window.addEventListener('resize', updateCarousel);
window.addEventListener('load', updateCarousel);

loadGallery();
