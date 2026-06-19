// Copyright 2026,BryanTheSynth, https://github.com/ChimaobiChubaDiobi
//Bryan Innovatives, All Rights Reserved
//Version 2.0

class WaveBackground {
    constructor(containerSelector, options = {}) {
        this.container = document.querySelector(containerSelector);
        if (!this.container) return;

        this.strokeColor = options.strokeColor || "#ffffff";
        this.backgroundColor = options.backgroundColor || "#000000";
        this.pointerSize = options.pointerSize || 0.5;

        this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        this.svg.classList.add('block', 'w-full', 'h-full', 'js-svg');
        this.svg.style.position = 'absolute';
        this.svg.style.top = '0';
        this.svg.style.left = '0';

        this.pointerDot = document.createElement('div');
        this.pointerDot.classList.add('pointer-dot');
        this.pointerDot.style.position = 'absolute';
        this.pointerDot.style.top = '0';
        this.pointerDot.style.left = '0';
        this.pointerDot.style.width = `${this.pointerSize}rem`;
        this.pointerDot.style.height = `${this.pointerSize}rem`;
        this.pointerDot.style.background = this.strokeColor;
        this.pointerDot.style.borderRadius = '50%';
        this.pointerDot.style.transform = 'translate3d(calc(var(--x) - 50%), calc(var(--y) - 50%), 0)';
        this.pointerDot.style.willChange = 'transform';
        this.pointerDot.style.pointerEvents = 'none';

        this.container.style.position = 'absolute';
        this.container.style.top = '0';
        this.container.style.left = '0';
        this.container.style.width = '100%';
        this.container.style.height = '100%';
        this.container.style.overflow = 'hidden';
        this.container.style.backgroundColor = this.backgroundColor;
        this.container.style.setProperty('--x', '-0.5rem');
        this.container.style.setProperty('--y', '50%');

        this.container.appendChild(this.svg);
        this.container.appendChild(this.pointerDot);

        this.mouse = {
            x: -10, y: 0, lx: 0, ly: 0, sx: 0, sy: 0, v: 0, vs: 0, a: 0, set: false
        };
        this.paths = [];
        this.lines = [];

        // Handle different versions of simplex-noise from CDN
        let noiseGen = null;
        if (typeof window.simplexNoise !== 'undefined' && typeof window.simplexNoise.createNoise2D === 'function') {
            noiseGen = window.simplexNoise.createNoise2D();
        } else if (typeof createNoise2D === 'function') {
            noiseGen = createNoise2D();
        } else if (typeof SimplexNoise === 'function') {
            const sn = new SimplexNoise();
            noiseGen = sn.noise2D.bind(sn);
        }

        this.noise = noiseGen;
        if (!this.noise) {
            console.error("Noise generation function is not defined. Ensure simplex-noise is loaded.");
            return;
        }

        this.raf = null;
        this.bounding = null;

        this.onResize = this.onResize.bind(this);
        this.onMouseMove = this.onMouseMove.bind(this);
        this.onTouchMove = this.onTouchMove.bind(this);
        this.tick = this.tick.bind(this);

        window.addEventListener('resize', this.onResize);
        window.addEventListener('mousemove', this.onMouseMove);
        this.container.addEventListener('touchmove', this.onTouchMove, { passive: false });

        this.init();
        this.raf = requestAnimationFrame(this.tick);
    }

    init() {
        this.setSize();
        this.setLines();
    }

    destroy() {
        if (this.raf) cancelAnimationFrame(this.raf);
        window.removeEventListener('resize', this.onResize);
        window.removeEventListener('mousemove', this.onMouseMove);
        this.container.removeEventListener('touchmove', this.onTouchMove);
        this.container.innerHTML = '';
    }

    setSize() {
        this.bounding = this.container.getBoundingClientRect();
        this.svg.style.width = `${this.bounding.width}px`;
        this.svg.style.height = `${this.bounding.height}px`;
    }

    setLines() {
        const { width, height } = this.bounding;
        this.lines = [];
        this.paths.forEach(path => path.remove());
        this.paths = [];

        const xGap = 8;
        const yGap = 8;
        const oWidth = width + 200;
        const oHeight = height + 30;

        const totalLines = Math.ceil(oWidth / xGap);
        const totalPoints = Math.ceil(oHeight / yGap);

        const xStart = (width - xGap * totalLines) / 2;
        const yStart = (height - yGap * totalPoints) / 2;

        for (let i = 0; i < totalLines; i++) {
            const points = [];
            for (let j = 0; j < totalPoints; j++) {
                points.push({
                    x: xStart + xGap * i,
                    y: yStart + yGap * j,
                    wave: { x: 0, y: 0 },
                    cursor: { x: 0, y: 0, vx: 0, vy: 0 },
                });
            }

            const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            path.classList.add('a__line', 'js-line');
            path.setAttribute('fill', 'none');
            path.setAttribute('stroke', this.strokeColor);
            path.setAttribute('stroke-width', '1');

            this.svg.appendChild(path);
            this.paths.push(path);
            this.lines.push(points);
        }
    }

    onResize() {
        this.setSize();
        this.setLines();
    }

    onMouseMove(e) {
        this.updateMousePosition(e.clientX, e.clientY);
    }

    onTouchMove(e) {
        e.preventDefault();
        const touch = e.touches[0];
        this.updateMousePosition(touch.clientX, touch.clientY);
    }

    updateMousePosition(x, y) {
        if (!this.bounding) return;
        const mouse = this.mouse;
        mouse.x = x - this.bounding.left;
        mouse.y = y - this.bounding.top;

        if (!mouse.set) {
            mouse.sx = mouse.x;
            mouse.sy = mouse.y;
            mouse.lx = mouse.x;
            mouse.ly = mouse.y;
            mouse.set = true;
        }

        this.container.style.setProperty('--x', `${mouse.sx}px`);
        this.container.style.setProperty('--y', `${mouse.sy}px`);
    }

    movePoints(time) {
        if (!this.noise) return;

        this.lines.forEach(points => {
            points.forEach(p => {
                const move = this.noise(
                    (p.x + time * 0.008) * 0.003,
                    (p.y + time * 0.003) * 0.002
                ) * 8;

                p.wave.x = Math.cos(move) * 12;
                p.wave.y = Math.sin(move) * 6;

                const dx = p.x - this.mouse.sx;
                const dy = p.y - this.mouse.sy;
                const d = Math.hypot(dx, dy);
                // Increase base radius from 175 to 300 so the effect is visible around the form
                const l = Math.max(300, this.mouse.vs * 2);

                if (d < l) {
                    const s = 1 - d / l;
                    const f = Math.cos(d * 0.001) * s;

                    // Increase force multiplier slightly
                    p.cursor.vx += Math.cos(this.mouse.a) * f * l * this.mouse.vs * 0.0005;
                    p.cursor.vy += Math.sin(this.mouse.a) * f * l * this.mouse.vs * 0.0005;
                }

                p.cursor.vx += (0 - p.cursor.x) * 0.01;
                p.cursor.vy += (0 - p.cursor.y) * 0.01;

                p.cursor.vx *= 0.95;
                p.cursor.vy *= 0.95;

                p.cursor.x += p.cursor.vx;
                p.cursor.y += p.cursor.vy;

                p.cursor.x = Math.min(50, Math.max(-50, p.cursor.x));
                p.cursor.y = Math.min(50, Math.max(-50, p.cursor.y));
            });
        });
    }

    moved(point, withCursorForce = true) {
        return {
            x: point.x + point.wave.x + (withCursorForce ? point.cursor.x : 0),
            y: point.y + point.wave.y + (withCursorForce ? point.cursor.y : 0),
        };
    }

    drawLines() {
        this.lines.forEach((points, lIndex) => {
            if (points.length < 2 || !this.paths[lIndex]) return;

            const firstPoint = this.moved(points[0], false);
            let d = `M ${firstPoint.x} ${firstPoint.y}`;

            for (let i = 1; i < points.length; i++) {
                const current = this.moved(points[i]);
                d += `L ${current.x} ${current.y}`;
            }

            this.paths[lIndex].setAttribute('d', d);
        });
    }

    tick(time) {
        const mouse = this.mouse;

        mouse.sx += (mouse.x - mouse.sx) * 0.4;
        mouse.sy += (mouse.y - mouse.sy) * 0.4;

        const dx = mouse.x - mouse.lx;
        const dy = mouse.y - mouse.ly;
        const d = Math.hypot(dx, dy);

        mouse.v = d;
        mouse.vs += (d - mouse.vs) * 0.4;
        mouse.vs = Math.min(100, mouse.vs);

        mouse.lx = mouse.x;
        mouse.ly = mouse.y;
        mouse.a = Math.atan2(dy, dx);

        this.container.style.setProperty('--x', `${mouse.sx}px`);
        this.container.style.setProperty('--y', `${mouse.sy}px`);

        this.movePoints(time);
        this.drawLines();

        this.raf = requestAnimationFrame(this.tick);
    }
}
