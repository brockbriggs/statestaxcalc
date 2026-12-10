// Builds static/vendor/bootstrap.purged.css: Bootstrap 5.3.3 cut down to the
// classes this site uses. Rerun after adding a Bootstrap class to a template:
//   npm i purgecss@6.0.0 bootstrap@5.3.3   (in a scratch folder)
//   npx purgecss --config scripts/purgecss.config.cjs   (from the repo root,
//   with BOOTSTRAP_CSS pointing at node_modules/bootstrap/dist/css/bootstrap.min.css,
//   or the unchanged static/vendor/bootstrap.min.css)
// tests/test_page_weight.py fails if a template uses a Bootstrap class the purged file lacks.
module.exports = {
  content: [
    'templates/**/*.html',
    'static/js/*.js',
    'app.py',
    'data/blog_posts.py',
  ],
  css: [process.env.BOOTSTRAP_CSS || 'static/vendor/bootstrap.min.css'],
  output: 'static/vendor/bootstrap.purged.css',
  // Classes added at runtime by the navbar toggle in base.html.
  safelist: {
    standard: ['show', 'collapse', 'collapsing', 'navbar-collapse'],
    greedy: [],
  },
  variables: false,
  keyframes: true,
  fontFace: true,
};
