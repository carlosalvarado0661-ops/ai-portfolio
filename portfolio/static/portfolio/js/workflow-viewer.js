/*
 * n8n workflow viewer (template: portfolio/partials/_workflow_viewer.html).
 *
 * The static diagram is part of the page, so it shows without JavaScript. When the
 * viewer scrolls into view, this script loads the official <n8n-demo> component
 * (pinned version, integrity-checked) and switches to the interactive canvas once
 * n8n's preview frame reports that it is ready. If the component or the preview
 * fails, or takes longer than 15 seconds, the static diagram stays and a short
 * note says why. "Full screen" uses the Fullscreen API where the browser has it,
 * and otherwise opens the full-page viewer.
 */
(function () {
  'use strict';

  var PREVIEW_ORIGIN = 'https://n8n-preview-service.internal.n8n.cloud';
  var TIMEOUT_MS = 15000;
  var componentPromise = null;

  function loadComponent(viewer) {
    if (window.customElements.get('n8n-demo')) {
      return Promise.resolve();
    }
    if (!componentPromise) {
      componentPromise = new Promise(function (resolve, reject) {
        var script = document.createElement('script');
        script.type = 'module';
        script.src = viewer.dataset.componentSrc;
        script.integrity = viewer.dataset.componentIntegrity;
        script.crossOrigin = 'anonymous';
        script.onerror = function () { reject(new Error('component script failed')); };
        document.head.appendChild(script);
        window.customElements.whenDefined('n8n-demo').then(resolve);
      });
    }
    return componentPromise;
  }

  function setup(viewer) {
    var data = document.getElementById(viewer.dataset.jsonId);
    var box = viewer.querySelector('[data-wf-interactive]');
    var status = viewer.querySelector('[data-wf-status]');
    var hint = viewer.querySelector('[data-wf-hint]');
    var buttons = Array.prototype.slice.call(viewer.querySelectorAll('[data-wf-mode]'));
    var interactiveButton = viewer.querySelector('[data-wf-mode="interactive"]');
    var demo = null;
    var ready = false;
    var failed = false;
    var keepStatic = false;
    var timer = null;
    var sawReady = false;
    var revealAt = Infinity;
    var revealTimer = null;

    function setMode(mode) {
      viewer.dataset.state = mode; // static | loading | interactive
      buttons.forEach(function (button) {
        var on = button.dataset.wfMode === (mode === 'loading' ? 'interactive' : mode);
        button.setAttribute('aria-pressed', on ? 'true' : 'false');
        button.classList.toggle('is-active', on);
      });
      hint.hidden = mode !== 'interactive';
    }

    function showStatus(text) {
      status.textContent = text;
      status.hidden = !text;
    }

    function fail(text) {
      if (failed || ready) {
        return;
      }
      failed = true;
      clearTimeout(timer);
      box.textContent = '';
      interactiveButton.hidden = true;
      showStatus(text);
      setMode('static');
    }

    function markReady() {
      if (failed || ready) {
        return;
      }
      ready = true;
      clearTimeout(timer);
      showStatus('');
      setMode(keepStatic ? 'static' : 'interactive');
    }

    // Schedule markReady in `ms`, unless it is already due sooner.
    function revealIn(ms) {
      var at = Date.now() + ms;
      if (ready || at >= revealAt) {
        return;
      }
      revealAt = at;
      clearTimeout(revealTimer);
      revealTimer = setTimeout(markReady, ms);
    }

    window.addEventListener('message', function (event) {
      if (event.origin !== PREVIEW_ORIGIN || !demo) {
        return;
      }
      var frame = demo.shadowRoot && demo.shadowRoot.querySelector('iframe');
      if (!frame || event.source !== frame.contentWindow) {
        return;
      }
      var message;
      try {
        message = typeof event.data === 'string' ? JSON.parse(event.data) : event.data;
      } catch (error) {
        return;
      }
      // n8n sends no "drawn" message, and a large workflow takes a moment to draw
      // after "ready". The static diagram stays on screen meanwhile, so waiting a
      // little costs nothing and avoids revealing a gray canvas. n8n closes its node
      // panel ("closeNDV") as it opens the workflow: reveal shortly after that, or
      // after a fixed delay if that message never comes.
      if (message && message.command === 'n8nReady') {
        sawReady = true;
        clearTimeout(timer); // n8n answered: no need for the give-up timeout
        revealIn(4000);
      } else if (message && message.command === 'closeNDV' && sawReady) {
        revealIn(800);
      } else if (message && message.command === 'error') {
        fail('The interactive viewer could not open this workflow, so this is a static diagram of it.');
      }
    });

    function start() {
      setMode('loading');
      showStatus('Loading the interactive viewer…');
      timer = setTimeout(function () {
        fail('The interactive viewer is taking too long to load, so this is a static diagram of the same workflow.');
      }, TIMEOUT_MS);
      loadComponent(viewer).then(function () {
        if (failed) {
          return;
        }
        demo = document.createElement('n8n-demo');
        demo.setAttribute('clicktointeract', 'true');
        demo.setAttribute('hidecanvaserrors', 'true');
        demo.setAttribute('collapseformobile', 'false');
        demo.setAttribute('theme', 'light');
        demo.setAttribute('workflow', data.textContent);
        box.appendChild(demo);
      }, function () {
        fail('The interactive viewer could not be loaded, so this is a static diagram of the same workflow.');
      });
    }

    buttons.forEach(function (button) {
      button.hidden = false;
      button.addEventListener('click', function () {
        if (button.dataset.wfMode === 'static') {
          keepStatic = true;
          setMode('static');
        } else if (ready) {
          keepStatic = false;
          setMode('interactive');
        } else if (!failed) {
          keepStatic = false;
          setMode('loading');
        }
      });
    });

    // Load only when the viewer is about to be seen.
    if ('IntersectionObserver' in window) {
      var observer = new IntersectionObserver(function (entries) {
        if (entries.some(function (entry) { return entry.isIntersecting; })) {
          observer.disconnect();
          start();
        }
      }, { rootMargin: '200px 0px' });
      observer.observe(viewer);
    } else {
      start();
    }

    // Full screen
    var fullscreenLink = viewer.querySelector('[data-wf-fullscreen]');
    var fullscreenLabel = viewer.querySelector('[data-wf-fullscreen-label]');
    if (fullscreenLink && document.fullscreenEnabled && viewer.requestFullscreen) {
      fullscreenLink.addEventListener('click', function (event) {
        event.preventDefault();
        if (document.fullscreenElement === viewer) {
          document.exitFullscreen();
        } else {
          viewer.requestFullscreen().catch(function () {
            window.location.href = fullscreenLink.href; // refused: use the full-page view
          });
        }
      });
      document.addEventListener('fullscreenchange', function () {
        var on = document.fullscreenElement === viewer;
        viewer.classList.toggle('is-fullscreen', on);
        fullscreenLabel.textContent = on ? 'Exit full screen' : 'Full screen';
      });
    }
  }

  function init() {
    if (!window.customElements || !window.Promise || !window.JSON) {
      return; // very old browser: the static diagram stays
    }
    Array.prototype.forEach.call(document.querySelectorAll('[data-wf-viewer]'), setup);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
