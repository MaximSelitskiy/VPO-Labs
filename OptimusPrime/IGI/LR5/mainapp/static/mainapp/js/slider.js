/* global window, document */

/**
 * Slider — простой класс-слайдер без зависимостей.
 *
 * Разметка, которую ожидает класс:
 *
 * <div class="slider" id="my-slider">
 *     <div class="slider__viewport">
 *         <div class="slider__track">
 *             <a class="slider__slide" href="...">...</a>
 *             <a class="slider__slide" href="...">...</a>
 *         </div>
 *     </div>
 * </div>
 *
 * Управление (стрелки, пагинация, счётчик) создаётся автоматически.
 */
(function () {
    'use strict';

    const DEFAULT_OPTIONS = {
        loop: true,
        navs: true,
        pags: true,
        auto: true,
        stopMouseHover: true,
        delay: 5,
    };

    class Slider {
        /**
         * @param {string|HTMLElement} root — селектор или DOM-элемент контейнера .slider
         * @param {Object} options — настройки слайдера
         * @param {boolean} [options.loop=true] — зацикливание
         * @param {boolean} [options.navs=true] — показывать стрелки
         * @param {boolean} [options.pags=true] — показывать пагинацию
         * @param {boolean} [options.auto=true] — автопрокрутка
         * @param {boolean} [options.stopMouseHover=true] — пауза при наведении (только при auto=true)
         * @param {number} [options.delay=5] — задержка автопрокрутки в секундах
         */
        constructor(root, options = {}) {
            this.root = typeof root === 'string' ? document.querySelector(root) : root;

            if (!this.root) {
                throw new Error('Slider: контейнер слайдера не найден.');
            }

            this.options = Object.assign({}, DEFAULT_OPTIONS, options);
            this.options.delay = this.normalizeDelay(this.options.delay);

            this.viewport = this.root.querySelector('.slider__viewport') || this.root;
            this.track = this.root.querySelector('.slider__track');
            this.slides = this.track
                ? Array.from(this.track.querySelectorAll('.slider__slide'))
                : [];

            if (!this.track || this.slides.length === 0) {
                throw new Error('Slider: внутри .slider__track не найдено ни одного .slider__slide.');
            }

            this.current = 0;
            this.timer = null;
            this.isHovered = false;
            this.isDestroyed = false;

            this.prevButton = null;
            this.nextButton = null;
            this.pagination = null;
            this.counter = null;
            this.dots = [];

            this.onVisibilityChange = this.onVisibilityChange.bind(this);
            this.onMouseEnter = this.onMouseEnter.bind(this);
            this.onMouseLeave = this.onMouseLeave.bind(this);

            this.buildControls();
            this.bindEvents();
            this.update();
            this.startAuto();
        }

        /**
         * @param {*} value
         * @returns {number}
         */
        normalizeDelay(value) {
            const parsed = Number(value);

            if (!Number.isFinite(parsed) || parsed <= 0) {
                return DEFAULT_OPTIONS.delay;
            }

            return Math.min(Math.max(parsed, 1), 60);
        }

        buildControls() {
            this.root.classList.add('slider--ready');

            if (this.options.navs) {
                this.prevButton = this.createNavButton('prev', 'Предыдущий слайд');
                this.nextButton = this.createNavButton('next', 'Следующий слайд');
                this.viewport.append(this.prevButton, this.nextButton);
            }

            const footer = document.createElement('div');
            footer.className = 'slider__footer';

            if (this.options.pags) {
                this.pagination = document.createElement('div');
                this.pagination.className = 'slider__pagination';
                this.pagination.setAttribute('role', 'group');
                this.pagination.setAttribute('aria-label', 'Навигация по слайдам');

                this.slides.forEach((slide, index) => {
                    const dot = document.createElement('button');
                    dot.type = 'button';
                    dot.className = 'slider__dot';
                    dot.dataset.index = String(index);
                    dot.setAttribute('aria-label', `Перейти к слайду ${index + 1}`);
                    dot.addEventListener('click', () => this.goTo(index, true));

                    this.pagination.appendChild(dot);
                    this.dots.push(dot);
                });

                footer.appendChild(this.pagination);
            }

            this.counter = document.createElement('div');
            this.counter.className = 'slider__counter';
            this.counter.setAttribute('aria-live', 'polite');
            footer.appendChild(this.counter);

            this.root.appendChild(footer);
        }

        /**
         * @param {'prev'|'next'} direction
         * @param {string} label
         * @returns {HTMLButtonElement}
         */
        createNavButton(direction, label) {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = `slider__nav slider__nav--${direction}`;
            button.setAttribute('aria-label', label);
            button.innerHTML = direction === 'prev'
                ? '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
                : '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>';

            return button;
        }

        bindEvents() {
            if (this.prevButton) {
                this.prevButton.addEventListener('click', () => {
                    this.prev();
                    this.restartAuto();
                });
            }

            if (this.nextButton) {
                this.nextButton.addEventListener('click', () => {
                    this.next();
                    this.restartAuto();
                });
            }

            if (this.options.auto && this.options.stopMouseHover) {
                this.root.addEventListener('mouseenter', this.onMouseEnter);
                this.root.addEventListener('mouseleave', this.onMouseLeave);
            }

            document.addEventListener('visibilitychange', this.onVisibilityChange);
        }

        onMouseEnter() {
            this.isHovered = true;
            this.stopAuto();
        }

        onMouseLeave() {
            this.isHovered = false;
            this.startAuto();
        }

        onVisibilityChange() {
            if (document.hidden) {
                this.stopAuto();
            } else {
                this.startAuto();
            }
        }

        /**
         * @param {number} index
         * @param {boolean} [restart=false] — перезапустить таймер автопрокрутки
         * @returns {number} текущий индекс
         */
        goTo(index, restart = false) {
            const total = this.slides.length;
            let nextIndex = Number(index);

            if (!Number.isInteger(nextIndex)) {
                nextIndex = 0;
            }

            if (this.options.loop) {
                nextIndex = ((nextIndex % total) + total) % total;
            } else {
                nextIndex = Math.min(Math.max(nextIndex, 0), total - 1);
            }

            this.current = nextIndex;
            this.update();

            if (restart) {
                this.restartAuto();
            }

            return this.current;
        }

        next() {
            if (!this.options.loop && this.current >= this.slides.length - 1) {
                return;
            }

            this.goTo(this.current + 1);
        }

        prev() {
            if (!this.options.loop && this.current <= 0) {
                return;
            }

            this.goTo(this.current - 1);
        }

        update() {
            const total = this.slides.length;
            const isSingle = total <= 1;

            this.track.style.transform = `translate3d(-${this.current * 100}%, 0, 0)`;

            this.slides.forEach((slide, index) => {
                const isActive = index === this.current;
                slide.classList.toggle('is-active', isActive);
                slide.setAttribute('aria-hidden', isActive ? 'false' : 'true');
                slide.tabIndex = isActive ? 0 : -1;
            });

            this.dots.forEach((dot, index) => {
                const isActive = index === this.current;
                dot.classList.toggle('is-active', isActive);
                dot.setAttribute('aria-current', isActive ? 'true' : 'false');
            });

            if (this.counter) {
                this.counter.textContent = `${this.current + 1}/${total}`;
            }

            if (this.prevButton) {
                this.prevButton.hidden = isSingle;
                this.prevButton.disabled = isSingle || (!this.options.loop && this.current === 0);
            }

            if (this.nextButton) {
                this.nextButton.hidden = isSingle;
                this.nextButton.disabled = isSingle || (!this.options.loop && this.current === total - 1);
            }

            if (this.pagination) {
                this.pagination.hidden = isSingle;
            }

            this.root.classList.toggle('slider--single', isSingle);
        }


        startAuto() {
            this.stopAuto();

            if (
                this.isDestroyed ||
                !this.options.auto ||
                this.slides.length <= 1 ||
                this.isHovered ||
                document.hidden
            ) {
                return;
            }

            this.timer = window.setInterval(() => {
                this.next();
            }, this.options.delay * 1000);
        }

        stopAuto() {
            if (this.timer !== null) {
                window.clearInterval(this.timer);
                this.timer = null;
            }
        }

        restartAuto() {
            this.stopAuto();
            this.startAuto();
        }

        /**
         * @param {*} value — новое значение в секундах
         * @returns {number|null} применённое значение или null, если оно некорректно
         */
        setDelay(value) {
            const parsed = Number(value);

            if (!Number.isFinite(parsed) || parsed <= 0) {
                return null;
            }

            this.options.delay = this.normalizeDelay(parsed);
            this.restartAuto();

            return this.options.delay;
        }


        destroy() {
            this.isDestroyed = true;
            this.stopAuto();
            document.removeEventListener('visibilitychange', this.onVisibilityChange);
            this.root.removeEventListener('mouseenter', this.onMouseEnter);
            this.root.removeEventListener('mouseleave', this.onMouseLeave);
        }
    }

    window.Slider = Slider;
})();
