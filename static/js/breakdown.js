// static/js/breakdown.js - redraw a breakdown bar (templates/_breakdown_bar.html)
// from a /calculate result. Display only: amounts come from the server.
window.updateBreakdown = function (el, data) {
    if (!el) return;
    const gross = parseFloat(data.gross_income) || 0;
    const parts = {
        takehome: parseFloat(data.take_home) || 0,
        federal: parseFloat(data.federal_income_tax) || 0,
        state: data.state_verified ? (parseFloat(data.state_tax) || 0) : 0,
        fica: parseFloat(data.payroll ? data.payroll.total : data.fica_tax) || 0,
        payroll: data.state_verified && data.state_payroll ? (parseFloat(data.state_payroll.total) || 0) : 0
    };
    const fmt = function (x) { return '$' + Math.round(x).toLocaleString('en-US'); };
    const label = [];
    Object.keys(parts).forEach(function (k) {
        const pct = gross > 0 ? Math.max(0, parts[k]) / gross * 100 : 0;
        const seg = el.querySelector('.bd-seg[data-part="' + k + '"]');
        if (seg) seg.style.width = pct.toFixed(2) + '%';
        const li = el.querySelector('li[data-part="' + k + '"]');
        if (li) {
            li.querySelector('.bd-amt').textContent = fmt(parts[k]);
            li.querySelector('.bd-pct').textContent = (pct + 1e-9).toFixed(1) + '%';
            if (k === 'fica') li.querySelector('.bd-name').textContent = data.is_1099 ? 'Self-employment tax' : 'FICA';
            label.push(li.querySelector('.bd-name').textContent + ' ' + pct.toFixed(1) + '%');
        }
    });
    const bar = el.querySelector('.bd-bar');
    if (bar) bar.setAttribute('aria-label', label.join(', '));
};
