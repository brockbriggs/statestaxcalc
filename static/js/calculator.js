// static/js/calculator.js - state pages: live recalculation, no Calculate button

document.addEventListener('DOMContentLoaded', function () {
    const incomeInput = document.getElementById('income');
    const filingSelect = document.getElementById('filing_status');
    const is1099Check = document.getElementById('is_1099');

    if (!incomeInput || !filingSelect) return;

    // Recalculate as the visitor types (short pause so we don't call on every key).
    let timer = null;
    const schedule = function () {
        clearTimeout(timer);
        timer = setTimeout(calculateTaxes, 350);
    };
    incomeInput.addEventListener('input', schedule);
    filingSelect.addEventListener('change', calculateTaxes);
    if (is1099Check) is1099Check.addEventListener('change', calculateTaxes);
    const countySelect = document.getElementById('county');
    if (countySelect) countySelect.addEventListener('change', calculateTaxes);
    const nycCheck = document.getElementById('nyc');
    if (nycCheck) nycCheck.addEventListener('change', calculateTaxes);
    const depInput = document.getElementById('dependents');
    if (depInput) depInput.addEventListener('input', calculateTaxes);
    const withheldInput = document.getElementById('state_withheld');
    if (withheldInput) withheldInput.addEventListener('input', schedule);
});

let latestRequest = 0;

async function calculateTaxes() {
    const incomeInput = document.getElementById('income');
    const filingSelect = document.getElementById('filing_status');
    const is1099Check = document.getElementById('is_1099');
    const liveNote = document.getElementById('live_note');

    const income = parseFloat(incomeInput.value) || 0;
    const filingStatus = filingSelect.value;
    const is1099 = is1099Check ? is1099Check.checked : false;
    const stateSlug = window.location.pathname.replace(/\/$/, '').split('/').pop();

    if (income <= 0) {
        if (liveNote) liveNote.textContent = 'Enter an income above $0 to see your estimate.';
        return;
    }

    const requestId = ++latestRequest;
    try {
        const response = await fetch('/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                income: income,
                filing_status: filingStatus,
                state_slug: stateSlug,
                is_1099: is1099,
                county: document.getElementById('county') ? document.getElementById('county').value : null,
                nyc: document.getElementById('nyc') ? document.getElementById('nyc').checked : false,
                dependents: document.getElementById('dependents') ? document.getElementById('dependents').value : 0,
                state_withheld: document.getElementById('state_withheld') ? document.getElementById('state_withheld').value : null
            })
        });

        if (!response.ok) throw new Error('Server error');

        const data = await response.json();
        if (requestId !== latestRequest) return;  // a newer request is on its way

        updateResults(data, income);
        if (liveNote) liveNote.textContent = 'The result updates as you type.';
    } catch (err) {
        console.error(err);
        if (liveNote) liveNote.textContent = 'Sorry, the estimate could not update. Please try again.';
    }
}

function formatCurrency(amount) {
    return '$' + parseFloat(amount).toLocaleString('en-US', {minimumFractionDigits: 0, maximumFractionDigits: 0});
}

function updateResults(data, income) {
    document.getElementById('takehome').textContent = formatCurrency(data.take_home);
    const thLabel = document.getElementById('takehome_label');
    const stateName = data.state_name || 'State';
    const hasPremiums = data.state_payroll && data.state_payroll.items && data.state_payroll.items.length;
    if (thLabel) thLabel.textContent = data.state_verified
        ? (hasPremiums ? 'after federal income tax, state tax, FICA and state payroll premiums' : 'after federal income tax, state tax and FICA')
        : 'after federal income tax and FICA (' + stateName + ' tax not included)';
    const exNote = document.getElementById('example_note');
    if (exNote) exNote.textContent = 'Your estimate: ' + formatCurrency(income) + (data.is_1099 ? ' self-employment income.' : ' in wages.');
    const exMath = document.getElementById('example_math');
    if (exMath) exMath.classList.add('d-none');
    fillTaxTable(data.table);
    // R61: state refund or amount owed when W-2 box 17 is filled in.
    const refundLine = document.getElementById('state_refund_line');
    if (refundLine) {
        if (data.state_refund === null || data.state_refund === undefined) {
            refundLine.hidden = true;
        } else {
            const st = refundLine.getAttribute('data-state');
            refundLine.textContent = data.state_refund >= 0
                ? st + ' refund: ' + formatCurrency(data.state_refund) + ' (' + formatCurrency(data.state_withheld) + ' withheld − ' + formatCurrency(data.state_only_tax) + ' state tax)'
                : 'You owe ' + st + ': ' + formatCurrency(-data.state_refund) + ' (' + formatCurrency(data.state_only_tax) + ' state tax − ' + formatCurrency(data.state_withheld) + ' withheld)';
            refundLine.hidden = false;
        }
    }
    // Keep the server-rendered state math in step with the new numbers.
    if (data.state_verified && data.state_detail) {
        const sd = data.state_detail;
        [['sm_agi', sd.agi], ['sm_ded', sd.deduction], ['sm_ex', sd.exemptions], ['sm_fed', sd.federal_tax_deduction], ['sm_excl', sd.exclusion],
         ['sm_taxable', sd.taxable], ['sm_add', sd.addbacks], ['sm_before', sd.tax_before_credits], ['sm_credit', sd.credits],
         ['sm_tax', sd.tax]].forEach(function (p) {
            const el = document.getElementById(p[0]);
            if (el) el.textContent = formatCurrency(p[1]);
        });
        const nw = document.getElementById('sm_nyc_wrap');
        if (nw) {
            nw.hidden = !sd.nyc;
            document.getElementById('sm_nyc').textContent = formatCurrency(sd.nyc ? sd.nyc.tax : 0);
        }
        // C7: top state bracket (server: app.state_top_bracket; null hides the line).
        const bl = document.getElementById('state_bracket_line');
        if (bl) {
            bl.hidden = !data.top_bracket;
            document.getElementById('sb_rate').textContent = data.top_bracket ? data.top_bracket.pct : '';
        }
        const cn = document.getElementById('sm_county');
        if (cn && sd.county) cn.textContent = sd.county.name + ' County, ' + (sd.county.rate * 100).toFixed(4).replace(/0+$/, '').replace(/\.$/, '') + '%';
    }
    if (window.updateBreakdown) window.updateBreakdown(document.getElementById('state_breakdown'), data);
}

// Breakdown table (templates/_tax_table.html): refill amounts and rates from
// the server's table (app.tax_table), row by row.
function fillTaxTable(t) {
    const table = document.getElementById('tax_table');
    if (!table || !t) return;
    const set = function (key, row) {
        const tr = table.querySelector('tr[data-row="' + key + '"]');
        if (!tr) return;
        const q = function (sel) { return tr.querySelector(sel); };
        if (row.label && q('[data-label]')) q('[data-label]').textContent = row.label;
        if (q('[data-amt]')) q('[data-amt]').textContent = formatCurrency(row.amount);
        if (q('[data-marg]') && row.marginal !== undefined) q('[data-marg]').textContent = row.marginal + '%';
        if (q('[data-eff]')) q('[data-eff]').textContent = row.effective + '%';
    };
    t.rows.forEach(function (r) { set(r.key, r); });
    set('total', t.total);
    set('takehome', {amount: t.take_home, effective: t.take_home_pct});
}

// Share function used in results_partial.html
window.shareResults = function () {
    const text = `My ${document.title} results`;
    if (navigator.share) {
        navigator.share({ title: document.title, text: text, url: window.location.href });
    } else {
        navigator.clipboard.writeText(window.location.href);
        alert("✅ Link copied to clipboard!");
    }
};

