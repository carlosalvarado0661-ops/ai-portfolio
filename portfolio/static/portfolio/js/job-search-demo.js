/*
 * Job Search Agent chat (template: portfolio/partials/_job_search_demo.html).
 *
 * Sends each message to this site (never to n8n directly) and shows the reply and
 * job cards. Everything from the server is inserted as text, never as HTML.
 */
(function () {
  'use strict';

  var REQUEST_TIMEOUT_MS = 70000;
  var money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text) {
      node.textContent = text;
    }
    return node;
  }

  function icon(name) {
    var i = el('i', 'bi bi-' + name);
    i.setAttribute('aria-hidden', 'true');
    return i;
  }

  function salaryText(job) {
    var low = job.salary_min;
    var high = job.salary_max;
    if (low && high && low !== high) {
      return money.format(low) + ' – ' + money.format(high);
    }
    if (low || high) {
      return money.format(low || high);
    }
    return '';
  }

  function dateText(iso) {
    if (!iso) {
      return '';
    }
    var date = new Date(iso + 'T12:00:00');
    return isNaN(date) ? '' : date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  function jobCard(job) {
    var card = el('article', 'job-card' + (job.sample ? ' is-sample' : ''));
    if (job.sample) {
      card.appendChild(el('span', 'job-sample-badge', 'Sample listing'));
    }
    card.appendChild(el('h4', 'job-title', job.title));

    var facts = el('ul', 'job-facts');
    function fact(iconName, text, muted) {
      var item = el('li', muted ? 'is-muted' : '');
      item.appendChild(icon(iconName));
      item.appendChild(document.createTextNode(' ' + text));
      facts.appendChild(item);
    }
    if (job.company) {
      fact('building', job.company);
    }
    if (job.location) {
      fact('geo-alt', job.location);
    }
    var salary = salaryText(job);
    fact('cash-coin', salary || 'Salary not listed', !salary);
    card.appendChild(facts);

    if (job.description) {
      card.appendChild(el('p', 'job-desc', job.description));
    }

    var footer = el('div', 'job-card-footer');
    var posted = dateText(job.posted);
    footer.appendChild(el('span', 'job-posted', posted ? 'Posted ' + posted : ''));
    if (job.link) {
      var link = el('a', 'btn btn-sm btn-brand job-apply', 'View & apply ');
      link.href = job.link;
      link.target = '_blank';
      link.rel = 'noopener noreferrer nofollow';
      link.appendChild(icon('box-arrow-up-right'));
      link.setAttribute('aria-label', 'View and apply: ' + job.title + ' (opens Adzuna in a new tab)');
      footer.appendChild(link);
    } else if (job.sample) {
      footer.appendChild(el('span', 'job-nolink', 'Sample only: no link'));
    }
    card.appendChild(footer);
    return card;
  }

  function init(root) {
    var log = root.querySelector('[data-demo-log]');
    var form = root.querySelector('[data-demo-form]');
    var input = root.querySelector('[data-demo-input]');
    var send = root.querySelector('[data-demo-send]');
    var errorBox = root.querySelector('[data-demo-error]');
    var resetButton = root.querySelector('[data-demo-reset]');
    var examples = Array.prototype.slice.call(root.querySelectorAll('[data-demo-example]'));
    var csrfToken = form.querySelector('input[name="csrfmiddlewaretoken"]').value;
    var greeting = Array.prototype.map.call(log.children, function (node) { return node.cloneNode(true); });
    var busy = false;

    function scrollToEnd() {
      log.scrollTop = log.scrollHeight;
    }

    function setBusy(on) {
      busy = on;
      input.disabled = on;
      send.disabled = on;
      resetButton.disabled = on;
      examples.forEach(function (button) { button.disabled = on; });
      root.classList.toggle('is-busy', on);
    }

    function showError(text) {
      errorBox.textContent = text;
      errorBox.hidden = !text;
    }

    function addMessage(who, text) {
      var message = el('div', 'demo-msg is-' + who);
      message.appendChild(el('p', '', text));
      log.appendChild(message);
      scrollToEnd();
      return message;
    }

    function addTyping() {
      var message = el('div', 'demo-msg is-agent is-typing');
      var dots = el('span', 'demo-typing');
      dots.setAttribute('aria-label', 'The agent is searching');
      dots.appendChild(el('span'));
      dots.appendChild(el('span'));
      dots.appendChild(el('span'));
      message.appendChild(dots);
      log.appendChild(message);
      scrollToEnd();
      return message;
    }

    function addAnswer(data) {
      var message = addMessage('agent', data.reply || (data.jobs.length ? 'Here is what I found.' : ''));
      if (data.mode === 'demo') {
        message.insertBefore(el('span', 'demo-msg-label', 'Sample response · demonstration mode'), message.firstChild);
      }
      if (data.jobs && data.jobs.length) {
        var grid = el('div', 'job-grid');
        data.jobs.forEach(function (job) { grid.appendChild(jobCard(job)); });
        log.appendChild(grid);
      }
      if (typeof data.turns_left === 'number' && data.turns_left <= 2) {
        log.appendChild(el('p', 'demo-turns', data.turns_left === 0
          ? 'This conversation is full. Start a new conversation to keep going.'
          : data.turns_left + ' message' + (data.turns_left === 1 ? '' : 's') + ' left in this conversation.'));
      }
      scrollToEnd();
    }

    function post(url, body) {
      var controller = window.AbortController ? new AbortController() : null;
      var timer = setTimeout(function () { if (controller) { controller.abort(); } }, REQUEST_TIMEOUT_MS);
      return fetch(url, {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json', 'X-CSRFToken': csrfToken },
        body: JSON.stringify(body || {}),
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        return response.json().catch(function () {
          return {
            ok: false,
            error: response.status === 403
              ? 'Your session expired. Please reload the page and try again.'
              : 'Something went wrong. Please try again.'
          };
        });
      }).finally(function () {
        clearTimeout(timer);
      });
    }

    function ask(text) {
      text = (text || '').trim();
      if (busy) {
        return;
      }
      if (!text) {
        showError('Please type a message first.');
        input.focus();
        return;
      }
      showError('');
      addMessage('user', text);
      input.value = '';
      setBusy(true);
      var typing = addTyping();
      post(root.dataset.chatUrl, { message: text }).then(function (data) {
        typing.remove();
        if (data.ok) {
          addAnswer(data);
        } else {
          addMessage('agent is-error', data.error || 'Something went wrong. Please try again.');
        }
      }, function () {
        typing.remove();
        addMessage('agent is-error', 'The request did not finish. Check your connection and try again.');
      }).finally(function () {
        setBusy(false);
        input.focus();
      });
    }

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      ask(input.value);
    });

    examples.forEach(function (button) {
      button.addEventListener('click', function () { ask(button.textContent); });
    });

    resetButton.addEventListener('click', function () {
      if (busy) {
        return;
      }
      setBusy(true);
      post(root.dataset.resetUrl).then(function () {
        log.textContent = '';
        greeting.forEach(function (node) { log.appendChild(node.cloneNode(true)); });
        showError('');
      }, function () {
        showError('Could not start a new conversation. Please reload the page.');
      }).finally(function () {
        setBusy(false);
        input.focus();
      });
    });
  }

  function start() {
    if (!window.fetch || !window.Promise) {
      return;
    }
    Array.prototype.forEach.call(document.querySelectorAll('[data-demo-chat]'), init);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
