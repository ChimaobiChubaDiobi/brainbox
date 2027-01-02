(() => {
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const toggle = document.querySelector('.menu-toggle');
    const menu = document.getElementById('main-links');
    const account = document.querySelector('.actions details');

    function setMenu(open) {
        toggle.setAttribute('aria-expanded', String(open));
        menu.classList.toggle('open', open);
        toggle.querySelector('use').setAttribute('href', open ? '#close' : '#menu');
    }

    document.addEventListener('click', event => {
        setMenu(toggle.contains(event.target) && !menu.classList.contains('open'));
        if (account && !account.contains(event.target)) account.open = false;
    });
    document.addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        if (menu.classList.contains('open')) {
            setMenu(false);
            toggle.focus();
        }
        if (account?.open) {
            account.open = false;
            account.querySelector('summary').focus();
        }
    });

    const slider = document.querySelector('.spotlight');
    const slides = [...slider.querySelectorAll('.feature')];
    const controls = slider.querySelector('.controls');
    const [previous, next, play] = controls.querySelectorAll('button');
    const dots = slider.querySelector('.dots');
    let position = 0;
    let timer;
    let playing = !reducedMotion.matches;

    function schedule() {
        clearTimeout(timer);
        play.setAttribute('aria-label', playing ? 'Pause slideshow' : 'Play slideshow');
        play.querySelector('use').setAttribute('href', playing ? '#pause' : '#play');
        if (playing && !document.hidden) {
            timer = setTimeout(() => show(position + 1), 8000);
        }
    }

    function show(index, manual = false) {
        position = (index + slides.length) % slides.length;
        if (manual) playing = false;
        slides.forEach((slide, i) => {
            slide.hidden = position !== i;
            dots.children[i].setAttribute('aria-current', String(position === i));
        });
        schedule();
    }

    slides.forEach((slide, i) => {
        const dot = document.createElement('button');
        dot.setAttribute('aria-label', 'Show ' + slide.querySelector('h2').textContent);
        dot.addEventListener('click', () => show(i, true));
        dots.append(dot);
    });
    previous.addEventListener('click', () => show(position - 1, true));
    next.addEventListener('click', () => show(position + 1, true));
    play.addEventListener('click', () => {
        playing = !playing;
        schedule();
    });
    slider.addEventListener('focusin', event => {
        if (event.target.closest('.feature')) {
            playing = false;
            schedule();
        }
    });
    document.addEventListener('visibilitychange', schedule);
    let touch;
    slider.addEventListener('touchstart', event => { touch = event.touches[0]; }, { passive: true });
    slider.addEventListener('touchend', event => {
        const end = event.changedTouches[0];
        const distance = end.clientX - touch.clientX;
        if (Math.abs(distance) > Math.max(45, Math.abs(end.clientY - touch.clientY))) {
            show(position + (distance > 0 ? -1 : 1), true);
        }
    });
    controls.hidden = false;
    show(0);

    const rail = document.querySelector('.departments');
    document.querySelectorAll('.department-bar button').forEach((button, i) => {
        button.addEventListener('click', () => {
            const max = rail.scrollWidth - rail.clientWidth;
            let left = rail.scrollLeft + (i ? 1 : -1) * rail.clientWidth;
            if (i && rail.scrollLeft >= max - 1) left = 0;
            if (!i && rail.scrollLeft <= 1) left = max;
            rail.scrollTo({ left, behavior: reducedMotion.matches ? 'instant' : 'smooth' });
        });
    });

    const dialog = document.querySelector('.availability');
    document.querySelectorAll('[data-department]').forEach(link => {
        link.addEventListener('click', event => {
            if (!dialog.showModal || event.ctrlKey || event.metaKey) return;
            event.preventDefault();
            dialog.querySelector('h2').textContent = link.dataset.department;
            dialog.querySelector('img').src = link.dataset.photo;
            dialog.showModal();
        });
    });
})();
