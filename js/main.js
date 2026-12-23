
(() => {
  // Hide optional images if the file is unavailable.
  document.querySelectorAll('.optional-image').forEach(img => {
    const hide = () => {
      img.hidden = true;
    };

    img.addEventListener('error', hide);

    if (img.complete && !img.naturalWidth) {
      hide();
    }
  });

  // Project filters and search.
  const filters = [...document.querySelectorAll('[data-filter]')];

  if (!filters.length) return;

  const controls = document.querySelector('.project-controls');
  const cards = [...document.querySelectorAll('.project-card')];
  const search = document.querySelector('#project-search');
  const industryFilter = document.querySelector('#industry-filter');
  const count = document.querySelector('#project-count');
  const empty = document.querySelector('#empty-results');

  let category = 'all';

  function updateProjects() {
    const industry = industryFilter?.value || 'all';

    const keywords = (search?.value || '')
      .trim()
      .toLowerCase()
      .split(/\s+/)
      .filter(Boolean);

    let visible = 0;

    cards.forEach(card => {
      const categories = JSON.parse(card.dataset.categories);
      const projectIndustry = card.dataset.industry || 'Other';

      const searchableText = [
        card.textContent,
        categories.join(' '),
        projectIndustry
      ].join(' ').toLowerCase();

      const matchesCategory =
        category === 'all' || categories.includes(category);

      const matchesIndustry =
        industry === 'all' || industry === projectIndustry;

      const matchesSearch =
        keywords.every(keyword => searchableText.includes(keyword));

      const matches =
        matchesCategory && matchesIndustry && matchesSearch;

      card.hidden = !matches;

      if (matches) visible++;
    });

    count.textContent =
      visible + (visible === 1 ? ' project' : ' projects');

    empty.hidden = visible !== 0;

    filters.forEach(button => {
      const active = button.dataset.filter === category;

      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
  }

  filters.forEach(button => {
    button.addEventListener('click', () => {
      category = button.dataset.filter;
      updateProjects();
    });
  });

  industryFilter?.addEventListener('change', updateProjects);
  search?.addEventListener('input', updateProjects);

  updateProjects();
  controls.hidden = false;
})();
